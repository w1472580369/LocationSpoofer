#!/usr/bin/env python3
"""下载 console 首页引用的 JS，检索认证/续期相关接口。"""
import json
import re
import urllib.error
import urllib.request

BASE = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
TOKEN = json.load(open("/opt/altare-rewards/session.json"))["token"]


def fetch(url, cookie=False):
    req = urllib.request.Request(url if url.startswith("http") else BASE + url)
    req.add_header("User-Agent", UA)
    if cookie:
        req.add_header("Cookie", "altare_session=%s" % TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.read().decode("utf-8", "replace")
    except Exception as e:
        return ""


html = fetch("/", cookie=True)
scripts = re.findall(r'src="([^"]+\.js)"', html)
print("首页 script 数:", len(scripts))

bag = ""
for s in scripts[:40]:
    txt = fetch(s if s.startswith("http") else s)
    bag += "\n" + txt

for pat in [r'"/api/[a-zA-Z0-9_\-/]+"', r"'/api/[a-zA-Z0-9_\-/]+'"]:
    for m in sorted(set(re.findall(pat, bag))):
        print("API", m.strip("\"'"))

for kw in ["refresh", "reauth", "extend", "keepalive", "renew"]:
    hits = re.findall(r'.{60}%s.{60}' % kw, bag, re.I)
    print("\n== %s 命中 %d" % (kw, len(hits)))
    seen = set()
    for h in hits[:6]:
        if h not in seen:
            seen.add(h)
            print("  ", h.replace("\n", " ")[:150])
