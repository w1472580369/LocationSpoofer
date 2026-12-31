#!/usr/bin/env python3
"""探测 Altare 会话是否可续期：是否会下发新的 altare_session（滑动过期/刷新接口）。"""
import json
import urllib.error
import urllib.request

BASE = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
sess = json.load(open("/opt/altare-rewards/session.json"))
TOKEN = sess["token"]


def probe(path, method="GET", use_cookie=False, body=None):
    url = BASE + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "application/json")
    if use_cookie:
        req.add_header("Cookie", "altare_session=%s" % TOKEN)
    else:
        req.add_header("Authorization", "Bearer %s" % TOKEN)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            status, headers, raw = r.status, r.headers, r.read(400)
    except urllib.error.HTTPError as e:
        status, headers, raw = e.code, e.headers, e.read(400)
    except Exception as e:
        print("%-42s ERR %s" % (path, e))
        return
    sc = headers.get_all("set-cookie") or []
    print("%-42s %s  set-cookie:%d" % (path, status, len(sc)))
    for c in sc:
        name = c.split("=")[0]
        exp = ""
        for part in c.split(";"):
            if "expires=" in part.lower() or "max-age=" in part.lower():
                exp = part.strip()
        print("      cookie %s  %s" % (name, exp))
    if b"exp" in raw:
        print("      body:", raw[:120].decode("utf-8", "replace").replace("\n", " "))


print("token 前缀: %s... 长度 %d" % (TOKEN[:6], len(TOKEN)))
probe("/api/tenants")
probe("/api/tenants", use_cookie=True)
probe("/api/auth/session", use_cookie=True)
probe("/api/auth/refresh", "POST", use_cookie=True, body={})
probe("/api/auth/me", use_cookie=True)
probe("/api/user", use_cookie=True)
