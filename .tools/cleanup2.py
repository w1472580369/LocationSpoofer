import subprocess

def sh(c, t=120):
    try:
        r = subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t)
        return (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return "TIMEOUT"

print("kill stuck npm:", sh("pkill -f 'npm i frida-mcp' ; pkill -f 'scripts/install.js' ; sleep 2; pgrep -af 'npm|install.js' | head -3") or "(clean)")
print("remove partial:", sh("npm rm -g frida-mcp r2mcp --silent 2>&1 | tail -2; command -v frida-mcp; command -v r2mcp") or "(none)")
print("--- health ---")
print("artex:", sh("systemctl is-active artex"))
print("rd:", sh("systemctl is-active artex-redirector artex-redirector-relay | tr '\\n' ' '"))
print("resp:", sh("curl -s -o /dev/null -w '%{http_code} %{time_starttransfer}s' --max-time 10 http://127.0.0.1:8787/"))
print("mem:", sh("free -m | sed -n 2p"))
print("load:", sh("cut -d' ' -f1-3 /proc/loadavg"))
