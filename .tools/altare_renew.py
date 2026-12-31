#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Altare 会话自动续期

用 /opt/altare-rewards/.cred 里保存的账号密码调用 POST /api/auth/login 换取新的
altare_session，校验有效后写回 session.json 并重启 altare-afk。

若登录触发邮箱验证（new_location 等风控），脚本会把 challenge 待办写到
.challenge.json 并推送，等你收到验证码后执行：
  altare_renew.py --code 123456

用法:
  altare_renew.py                 # 剩余不足 RENEW_BEFORE_DAYS 天才续期
  altare_renew.py --force         # 强制续期（首次验证用）
  altare_renew.py --code 123456   # 提交邮箱验证码完成本次登录
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

BASE_DIR = "/opt/altare-rewards"
SESSION_FILE = os.path.join(BASE_DIR, "session.json")
CRED_FILE = os.path.join(BASE_DIR, ".cred")
PENDING_FILE = os.path.join(BASE_DIR, ".challenge.json")
LOG_FILE = os.path.join(BASE_DIR, "altare.log")

API = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
SCT_KEY = "SCT430733TOmSyf7ZkyxJzE3IRkOm9oh6c"
RENEW_BEFORE_DAYS = 3.0
CHALLENGE_TTL = 900  # 秒


def log(msg):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    line = "[%s] [renew] %s" % (ts, msg)
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def push(title, desp):
    data = urllib.parse.urlencode({"title": title, "desp": desp}).encode()
    req = urllib.request.Request("https://sctapi.ftqq.com/%s.send" % SCT_KEY,
                                 data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            res = json.loads(r.read().decode("utf-8", "replace"))
        log("推送%s" % ("成功" if res.get("code") == 0 else "异常: %s" % res))
    except Exception as e:
        log("推送失败: %s" % e)


def load_session():
    with open(SESSION_FILE, encoding="utf-8") as f:
        return json.load(f)


def save_session(sess):
    tmp = SESSION_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sess, f, ensure_ascii=False, indent=2)
    os.chmod(tmp, 0o600)
    os.replace(tmp, SESSION_FILE)


def load_cred():
    with open(CRED_FILE, encoding="utf-8") as f:
        raw = f.read().strip()
    if raw.startswith("{"):
        d = json.loads(raw)
    else:
        parts = [x for x in raw.splitlines() if x.strip()]
        if len(parts) < 2:
            raise ValueError("凭据格式错误，应为 JSON 或两行：identifier / password")
        d = {"identifier": parts[0].strip(), "password": parts[1].strip()}
    if not d.get("identifier") or not d.get("password"):
        raise ValueError("凭据缺少 identifier 或 password")
    return d["identifier"], d["password"]


def days_left(sess):
    exp = sess.get("token_expires_at")
    if not exp:
        return None
    try:
        dt = datetime.fromisoformat(exp.replace("Z", "+00:00"))
        return (dt - datetime.now(timezone.utc)).total_seconds() / 86400.0
    except Exception:
        return None


def api(path, token=None):
    req = urllib.request.Request(API + path)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "application/json")
    if token:
        req.add_header("Authorization", "Bearer %s" % token)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, str(e)


def post_json(path, payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(API + path, data=body, method="POST")
    req.add_header("User-Agent", UA)
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    req.add_header("Origin", "https://console.altare.gg")
    req.add_header("Referer", "https://console.altare.gg/login")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.headers, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, {}, str(e)


def pick_token(headers, body):
    """优先取 Set-Cookie 里的 altare_session，其次看 JSON 返回。"""
    token, expires = None, None
    for c in (headers.get_all("Set-Cookie") or []):
        head = c.split(";")[0]
        if "=" not in head:
            continue
        name, val = head.split("=", 1)
        if "altare_session" in name:
            token = urllib.parse.unquote(val.strip().strip('"'))
            for attr in c.split(";")[1:]:
                a = attr.strip()
                if a.lower().startswith("expires="):
                    try:
                        dt = datetime.strptime(a.split("=", 1)[1],
                                               "%a, %d %b %Y %H:%M:%S %Z")
                        expires = dt.replace(tzinfo=timezone.utc).strftime(
                            "%Y-%m-%dT%H:%M:%S.000Z")
                    except Exception:
                        pass
            break
    if not token:
        try:
            d = json.loads(body)
        except Exception:
            d = {}
        for k in ("token", "sessionToken", "session", "accessToken"):
            v = d.get(k)
            if isinstance(v, str) and len(v) > 20:
                token = v
                break
        exp = d.get("expiresAt") or d.get("expires")
        if isinstance(exp, str) and "T" in exp:
            expires = exp
    return token, expires


def finish(token, expires, note=""):
    """校验新 token 并落盘、重启 AFK。"""
    code, _ = api("/api/tenants", token=token)
    if code != 200:
        log("新 token 校验失败 HTTP %s" % code)
        push("❌ Altare 自动续期失败", "拿到的新 token 校验失败（HTTP %s），未写入。" % code)
        return 1

    sess = load_session()
    old = sess.get("token")
    sess["token"] = token
    if not expires:
        # 服务端不下发 Expires（会话型 cookie），按实测的 7 天窗口推算，避免过期时间永不过期
        expires = (datetime.now(timezone.utc) + timedelta(days=7)).strftime(
            "%Y-%m-%dT%H:%M:%S.000Z")
    sess["token_expires_at"] = expires
    sess["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    save_session(sess)

    subprocess.run(["systemctl", "restart", "altare-afk.service"],
                   timeout=60, capture_output=True)

    left = days_left(sess)
    log("续期完成%s：%s... -> %s...，剩余 %s 天"
        % (note, (old or "")[:6], token[:6],
           "%.1f" % left if left is not None else "未知"))
    if os.path.exists(PENDING_FILE):
        os.remove(PENDING_FILE)
    return 0


def submit_code(code):
    try:
        pending = json.load(open(PENDING_FILE, encoding="utf-8"))
    except Exception:
        log("没有待验证的登录（.challenge.json 不存在），请先执行一次续期")
        return 2

    age = time.time() - pending.get("ts", 0)
    if age > CHALLENGE_TTL:
        log("验证码会话已过期（%.0f 秒前发起），请重新执行一次续期" % age)
        return 2

    log("提交验证码，challenge=%s" % pending.get("id"))
    status, headers, body = post_json("/api/auth/login/challenge",
                                      {"challengeId": pending["id"], "code": code})
    if status != 200:
        log("验证码校验失败 HTTP %s：%s" % (status, body[:200]))
        push("❌ Altare 验证码校验失败", "HTTP %s\n\n`%s`" % (status, body[:200]))
        return 1

    token, expires = pick_token(headers, body)
    if not token:
        log("验证通过但未拿到 token：%s" % body[:200])
        return 1
    return finish(token, expires, "（邮箱验证后）")


def main():
    argv = sys.argv[1:]
    if "--code" in argv:
        i = argv.index("--code")
        code = argv[i + 1] if len(argv) > i + 1 else ""
        if not code.strip():
            log("缺少验证码：altare_renew.py --code 123456")
            return 2
        return submit_code(code.strip())

    force = "--force" in argv
    sess = load_session()
    left = days_left(sess)
    if not force and left is not None and left > RENEW_BEFORE_DAYS:
        log("剩余 %.1f 天，未到续期阈值(%s 天)，跳过" % (left, RENEW_BEFORE_DAYS))
        return 0

    try:
        identifier, password = load_cred()
    except Exception as e:
        log("读取凭据失败: %s（请写入 %s）" % (e, CRED_FILE))
        push("⚠️ Altare 自动续期未配置",
             "缺少或无法读取 `%s`。当前剩余 %s 天，到期后需重新导出 `altare_session`。"
             % (CRED_FILE, "%.1f" % left if left is not None else "未知"))
        return 2

    log("开始续期（当前剩余 %s 天，阈值 %s 天）"
        % ("%.1f" % left if left is not None else "未知", RENEW_BEFORE_DAYS))
    status, headers, body = post_json("/api/auth/login",
                                      {"identifier": identifier, "password": password})
    if status == 429:
        log("登录被限流(429)，本次跳过")
        return 0
    if status != 200:
        log("登录失败 HTTP %s：%s" % (status, body[:200]))
        push("❌ Altare 自动续期失败",
             "登录接口返回 HTTP %s。\n\n`%s`\n\n旧 token 仍在使用，请检查密码。"
             % (status, body[:200]))
        return 1

    try:
        parsed = json.loads(body)
    except Exception:
        parsed = {}

    if isinstance(parsed.get("challenge"), dict):
        ch = parsed["challenge"]
        with open(PENDING_FILE, "w", encoding="utf-8") as f:
            json.dump({"id": ch.get("id"), "email": ch.get("email"),
                       "reason": ch.get("reason"), "ts": time.time()}, f)
        os.chmod(PENDING_FILE, 0o600)
        log("登录触发邮箱验证（%s / %s），已推送，等待验证码"
            % (ch.get("email"), ch.get("reason")))
        push("📮 Altare 登录需要邮箱验证码",
             "原因：`%s`，验证码已发到 `%s`（15 分钟内有效）。\n\n"
             "收到后执行：`/opt/altare-rewards/altare_renew.py --code 123456`\n\n"
             "旧 token 仍在正常工作，本次不续期也不影响签到。"
             % (ch.get("reason"), ch.get("email")))
        return 3

    token, expires = pick_token(headers, body)
    if not token:
        log("登录成功但未拿到 token：%s" % body[:200])
        push("❌ Altare 自动续期失败", "登录返回 200 但没有 `altare_session`。\n\n`%s`"
             % body[:200])
        return 1
    return finish(token, expires)


if __name__ == "__main__":
    sys.exit(main())
