import json, subprocess

def curl(url):
    r = subprocess.run(["bash", "-lc", "curl -s --max-time 10 %s" % url], capture_output=True, text=True)
    return r.stdout.strip()

names = ["neurosploit-mcp", "ida-pro-mcp", "ghidra-mcp", "r2mcp", "binaryninja-mcp",
         "frida-mcp", "msf-mcp", "rea-task"]
print("=== pypi ===")
for n in names:
    out = curl("https://pypi.org/pypi/%s/json" % n)
    try:
        d = json.loads(out)
        info = d["info"]
        print("%-18s FOUND %s | py=%s | summary=%s" % (n, info.get("version"), info.get("requires_python"), (info.get("summary") or "")[:60]))
    except Exception:
        print("%-18s not-on-pypi" % n)

print("=== npm ===")
for n in names:
    out = curl("https://registry.npmjs.org/%s/latest" % n)
    try:
        d = json.loads(out)
        print("%-18s FOUND %s | bin=%s" % (n, d.get("version"), list((d.get("bin") or {}).keys())[:2]))
    except Exception:
        print("%-18s not-on-npm" % n)

print("=== kit own servers ===")
print(subprocess.run(["bash","-lc","ls /opt/artex-arsenal-kit/redirector /opt/artex-arsenal-kit/c2 | head -30"],capture_output=True,text=True).stdout)
print("artex-c2 exists:", subprocess.run(["bash","-lc","ls /opt/artex-c2 2>&1 | head -3"],capture_output=True,text=True).stdout.strip())
