#!/usr/bin/env python3
"""查 /api/user/me 等接口是否暴露会话过期信息，以及前端引用的其它服务域名。"""
import json
import re
import urllib.error
import urllib.request

BASE = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
TOKEN = json.load(open("/opt/altare-rewards/session.json"))["token"]


def call(path, method="GET", bearer=True):
    req = urllib.request.Request(BASE + path, method=method)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "application/json")
    if bearer:
        req.add_header("Authorization", "Bearer %s" % TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read(3000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read(3000).decode("utf-8", "replace")
    except Exception as e:
        return 0, str(e)


for p, m in [("/api/user/me", "GET"), ("/api/auth/suspension", "GET"),
             ("/api/auth/warning", "GET"), ("/api/plans", "GET")]:
    s, b = call(p, m)
    print("%-24s %s  %s" % (p, s, b[:260].replace("\n", " ")))

# 前端资源里出现的域名
html = urllib.request.urlopen(
    urllib.request.Request(BASE + "/", headers={"User-Agent": UA}), timeout=25
).read().decode("utf-8", "replace")
scripts = re.findall(r'src="([^"]+\.js)"', html)
hosts = set()
for s in scripts[:40]:
    try:
        txt = urllib.request.urlopen(
            urllib.request.Request(BASE + s if s.startswith("/") else s,
                                   headers={"User-Agent": UA}), timeout=25
        ).read().decode("utf-8", "replace")
    except Exception:
        continue
    hosts |= set(re.findall(r"https://([a-z0-9.\-]*altare[а-яa-z0-9.\-]*)", txt))
print("\n前端引用域名:", sorted(hosts)[:15])
