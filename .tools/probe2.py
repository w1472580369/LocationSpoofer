#!/usr/bin/env python3
"""继续探测 Altare 的认证体系：BetterAuth / NextAuth / 自定义。"""
import json
import re
import urllib.error
import urllib.request

BASE = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
TOKEN = json.load(open("/opt/altare-rewards/session.json"))["token"]


def get(path, cookie=None, bearer=None, method="GET"):
    req = urllib.request.Request(BASE + path, method=method)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "application/json")
    if cookie:
        req.add_header("Cookie", cookie)
    if bearer:
        req.add_header("Authorization", "Bearer %s" % bearer)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.headers, r.read(200000)
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read(200000)
    except Exception as e:
        return 0, {}, str(e).encode()


for p in ["/api/auth/get-session", "/api/auth/ok", "/api/version", "/api/health"]:
    s, h, b = get(p, cookie="altare_session=%s" % TOKEN)
    print("%-28s %s  %s" % (p, s, b[:90].decode("utf-8", "replace").replace("\n", " ")))

s, h, b = get("/")
html = b.decode("utf-8", "replace")
print("\nGET / -> %s  bytes=%d  server=%s" % (s, len(html), h.get("server")))
eps = sorted(set(re.findall(r'"(/api/[a-zA-Z0-9_\-/\[\]{}.:]+)"', html)))
print("首页内联的 /api 路径:", eps[:25])
for kw in ["better-auth", "__NEXT_DATA__", "next-auth", "supabase", "clerk"]:
    if kw in html.lower():
        print("  命中关键字:", kw)
