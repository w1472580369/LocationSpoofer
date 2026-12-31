#!/usr/bin/env python3
"""找 Altare 的登录接口：看 platform.tryaltare.ai 与控制台 /login 的认证流程。"""
import json
import re
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}),
                                    timeout=25) as r:
            return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)
    except Exception as e:
        return 0, str(e), {}


for host in ["https://platform.tryaltare.ai", "https://altare.gg"]:
    s, body, h = get(host + "/")
    title = re.search(r"<title[^>]*>([^<]*)</title>", body)
    print("%-32s %s  title=%r  server=%s" % (host, s, title.group(1) if title else "", h.get("server")))

s, body, _ = get("https://console.altare.gg/login")
forms = re.findall(r"<form[^>]*>", body)
print("\n/login 表单:", forms[:3])
print("/login 内 https 主机:", sorted(set(re.findall(r"https://([a-z0-9.\-]+\.(?:ai|gg|com))", body)))[:10])
print("/login 内 /api 路径:", sorted(set(re.findall(r'["\'](/api/[a-zA-Z0-9_\-/]+)', body)))[:10])

# 控制台登录页的 chunk 再细看 auth 相关
scripts = re.findall(r'src="([^"]+\.js)"', body)
for js in scripts[:40]:
    s2, txt, _ = get(js if js.startswith("http") else "https://console.altare.gg" + js)
    for m in re.findall(r'.{40}(?:/auth/|/oauth/|signin|login-form|turnstile|captcha).{80}', txt, re.I):
        print("  JS:", m.replace("\n", " ")[:150])
