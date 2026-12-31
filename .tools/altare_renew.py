#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Altare 会话自动续期

用 /opt/altare-rewards/.cred 里保存的账号密码调用 POST /api/auth/login 换取新的
altare_session，校验有效后写回 session.json 并重启 altare-afk，实现免手工续期。

用法:
  altare_renew.py            # 剩余不足 RENEW_BEFORE_DAYS 天才续期，否则跳过
  altare_renew.py --force    # 强制续期（用于首次验证）
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE_DIR = "/opt/altare-rewards"
SESSION_FILE = os.path.join(BASE_DIR, "session.json")
CRED_FILE = os.path.join(BASE_DIR, ".cred")
LOG_FILE = os.path.join(BASE_DIR, "altare.log")

API = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
SCT_KEY = "SCT430733TOmSyf7ZkyxJzE3IRkOm9oh6c"
RENEW_BEFORE_DAYS = 3.0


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


def api(path, token=None, token_header=True):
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


def login(identifier, password):
    body = json.dumps({"identifier": identifier, "password": password}).encode()
    req = urllib.request.Request(API + "/api/auth/login", data=body, method="POST")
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
                    raw = a.split("=", 1)[1]
                    try:
                        dt = datetime.strptime(raw, "%a, %d %b %Y %H:%M:%S %Z")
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


def main():
    force = "--force" in sys.argv

    sess = load_session()
    left = days_left(sess)
    if not force and left is not None and left > RENEW_BEFORE_DAYS:
        log("剩余 %.1f 天，未到续期阈值(%s 天)，跳过" % (left, RENEW_BEFORE_DAYS))
        return 0

    try:
        identifier, password = load_cred()
    except Exception as e:
        log("读取凭据失败: %s（请写入 %s）" % (e, CRED_FILE))
        push("⚠️ Altare 自动续期未配置", "缺少或无法读取 `%s`。\n\n当前会话剩余 %s 天，"
             "到期后需重新导出 `altare_session`。" % (CRED_FILE, "%.1f" % left if left else "未知"))
        return 2

    log("开始续期（当前剩余 %s 天，阈值 %s 天）"
        % ("%.1f" % left if left is not None else "未知", RENEW_BEFORE_DAYS))
    status, headers, body = login(identifier, password)
    if status == 429:
        log("登录被限流(429)，本次跳过")
        return 0
    if status != 200:
        log("登录失败 HTTP %s：%s" % (status, body[:200]))
        push("❌ Altare 自动续期失败",
             "登录接口返回 HTTP %s。\n\n`%s`\n\n旧 token 仍在使用，到期前请检查密码是否正确。"
             % (status, body[:200]))
        return 1

    token, expires = pick_token(headers, body)
    if not token:
        log("登录成功但未拿到 token：%s" % body[:200])
        push("❌ Altare 自动续期失败", "登录返回 200 但没有 `altare_session`。\n\n`%s`"
             % body[:200])
        return 1

    code, _ = api("/api/tenants", token=token)
    if code != 200:
        log("新 token 校验失败 HTTP %s" % code)
        push("❌ Altare 自动续期失败", "登录拿到的新 token 校验失败（HTTP %s），未写入。"
             % code)
        return 1

    old = sess.get("token")
    sess["token"] = token
    if expires:
        sess["token_expires_at"] = expires
    sess["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    save_session(sess)

    subprocess.run(["systemctl", "restart", "altare-afk.service"],
                   timeout=60, capture_output=True)

    new_left = days_left(sess)
    log("续期完成：token %s... -> %s...，剩余 %s 天%s"
        % ((old or "")[:6], token[:6],
           "%.1f" % new_left if new_left is not None else "未知",
           "（旧 token 已替换）" if old != token else "（token 未变，服务端仅延长了有效期）"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
