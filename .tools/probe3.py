#!/usr/bin/env python3
"""看网页层是否会在带 altare_session 访问时刷新 Set-Cookie（滑动续期）。"""
import json
import urllib.error
import urllib.request

BASE = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
TOKEN = json.load(open("/opt/altare-rewards/session.json"))["token"]


def page(path):
    req = urllib.request.Request(BASE + path)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "text/html,application/xhtml+xml")
    req.add_header("Cookie", "altare_session=%s" % TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            s, h = r.status, r.headers
            body = r.read(3000)
    except urllib.error.HTTPError as e:
        s, h, body = e.code, e.headers, e.read(3000)
    sc = h.get_all("set-cookie") or []
    print("GET %-26s -> %s  set-cookie:%d  loc:%s" % (path, s, len(sc), h.get("location")))
    for c in sc:
        head = c.split(";")[0]
        attrs = [p.strip() for p in c.split(";")[1:]]
        keep = [a for a in attrs if a.lower().startswith(("expires", "max-age", "path"))]
        name = head.split("=")[0]
        val = head.split("=", 1)[1] if "=" in head else ""
        print("   %s = %s...  %s" % (name, val[:10], " | ".join(keep)))
    return s, sc


page("/")
page("/billing/rewards/daily")
page("/account")
