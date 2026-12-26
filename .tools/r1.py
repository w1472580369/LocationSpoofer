import json, subprocess, urllib.request

T = open("/root/.artex_token").read().strip()


def get(path):
    r = urllib.request.Request("http://127.0.0.1:8787" + path, headers={"Authorization": "Bearer " + T})
    return json.loads(urllib.request.urlopen(r, timeout=25).read().decode() or "{}")


presets = json.load(open("/opt/artex-arsenal-kit/mcps/presets.json"))
print("=== presets requirements ===")
for m in presets:
    cmd = m.get("command") or ""
    args = " ".join(str(a) for a in (m.get("args") or [])[:2])
    exe = cmd.split()[0] if cmd else ""
    exists = ""
    if exe.startswith("/"):
        exists = "exists" if __import__("os").path.exists(exe) else "MISSING"
    elif exe:
        exists = subprocess.run(["bash", "-lc", "command -v %s" % exe], capture_output=True, text=True).stdout.strip() or "MISSING"
    print("%-18s %-6s cmd=%-22s %-16s url=%s" % (m.get("name"), m.get("transport"), cmd or "-", exists or "-", m.get("url") or "-"))

print("=== visibility ===")
for a in ["worker", "pentest", "mainagent", "retester"]:
    try:
        d = get("/api/agents/%s/visibility" % a)
        if isinstance(d, list):
            print(a, "-> list", len(d), d[:6])
        else:
            keys = sorted(d)
            print(a, "-> keys", keys, "| sample", str(d)[:200])
    except Exception as e:
        print(a, "ERR", type(e).__name__, str(e)[:100])
