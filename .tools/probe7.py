#!/usr/bin/env python3
"""看登录页究竟把凭据发到哪里（独立认证服务？）。"""
import re
import urllib.error
import urllib.request

BASE = "https://console.altare.gg"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}),
                                    timeout=25) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        return ""


html = get(BASE + "/login")
scripts = re.findall(r'src="([^"]+\.js)"', html)
bag = ""
for js in scripts[:40]:
    bag += get(js if js.startswith("http") else BASE + js)

hosts = sorted(set(re.findall(r"https://([a-zA-Z0-9.\-]+)", bag)))
print("JS 内 https 主机:", hosts[:20])

for kw in ["fetch(", "credentials", "discord.com/oauth", "google", "otp", "magic"]:
    hits = re.findall(r".{45}%s.{85}" % re.escape(kw), bag, re.I)
    print("\n== %s (%d)" % (kw, len(hits)))
    for h in hits[:3]:
        print("   ", h.replace("\n", " ")[:160])
