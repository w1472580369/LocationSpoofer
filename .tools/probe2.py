import json, subprocess

def sh(c, t=25):
    try:
        return subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t).stdout.strip()
    except Exception as e:
        return "TIMEOUT"

print("=== outbound network ===")
for url in ["https://pypi.org/simple/", "https://pypi.tuna.tsinghua.edu.cn/simple/",
            "https://registry.npmjs.org/", "https://mirrors.huaweicloud.com/",
            "http://archive.ubuntu.com/ubuntu/", "https://mirrors.aliyun.com/ubuntu/"]:
    print("%-46s %s" % (url, sh("curl -s -o /dev/null -w '%%{http_code} %%{time_total}s' --max-time 8 %s" % url)))

print("=== resources ===")
print(sh("free -m | head -3"))
print(sh("df -h / | tail -1"))
print(sh("nproc; python3 -V; node -v 2>/dev/null; java -version 2>&1 | head -1; ruby -v 2>/dev/null | head -1"))

print("=== preset configs ===")
p = json.load(open("/opt/artex-arsenal-kit/mcps/presets.json"))
for m in p:
    print(json.dumps({k: m.get(k) for k in ("name", "transport", "command", "args", "url", "env", "insecure")}, ensure_ascii=False))
