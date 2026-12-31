#!/usr/bin/env python3
"""用空 POST 探测登录/令牌接口是否存在（不会尝试真实凭据）。"""
import json
import socket
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

HOSTS = ["console.altare.gg", "api.altare.gg", "auth.altare.gg",
         "accounts.altare.gg", "platform.tryaltare.ai"]

print("== DNS ==")
for h in HOSTS:
    try:
        print("  %-24s %s" % (h, socket.gethostbyname(h)))
    except Exception as e:
        print("  %-24s 解析失败" % h)

PATHS = ["/api/auth/login", "/api/auth/signin", "/api/auth/password",
         "/api/auth/password/login", "/api/auth/email/login", "/api/auth/token",
         "/api/auth/authenticate", "/api/auth/otp", "/api/auth/register"]

print("\n== POST 空 JSON ==")
for base in ["https://console.altare.gg", "https://api.altare.gg"]:
    for p in PATHS:
        req = urllib.request.Request(base + p, data=b"{}", method="POST")
        req.add_header("User-Agent", UA)
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                code, body = r.status, r.read(200).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            code, body = e.code, e.read(200).decode("utf-8", "replace")
        except Exception as e:
            code, body = 0, str(e)[:60]
        if code not in (404,):
            print("  %-28s %-24s %s  %s" % (base.replace("https://", ""), p, code,
                                            body.replace("\n", " ")[:110]))
