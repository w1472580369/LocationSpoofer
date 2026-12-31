#!/usr/bin/env python3
"""找登录页，并从前端资源里挖出登录接口。"""
import json
import re
import urllib.error
import urllib.request

BASE = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
TOKEN = json.load(open("/opt/altare-rewards/session.json"))["token"]


def get(url, cookie=False):
    req = urllib.request.Request(url if url.startswith("http") else BASE + url)
    req.add_header("User-Agent", UA)
    if cookie:
        req.add_header("Cookie", "altare_session=%s" % TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, str(e)


for p in ["/login", "/sign-in", "/auth/login", "/signin"]:
    s, _ = get(p)
    print("%-14s %s" % (p, s))

s, html = get("/login", cookie=True)
scripts = re.findall(r'src="([^"]+\.js)"', html)
bag = ""
for js in scripts[:40]:
    _, txt = get(js)
    bag += txt

paths = sorted(set(re.findall(r'["\'](/api/[a-zA-Z0-9_\-/]+)["\']', bag)))
print("\n登录页 JS 里的 /api 路径:")
for p in paths:
    print("  ", p)

for kw in ["password", "signIn", "sign-in", "login"]:
    m = re.findall(r'.{50}%s.{70}' % kw, bag)
    print("\n== %s: %d 条" % (kw, len(m)))
    for x in m[:4]:
        print("   ", x.replace("\n", " ")[:170])
