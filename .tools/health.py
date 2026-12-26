import subprocess

def sh(c):
    return subprocess.run(["bash", "-lc", c], capture_output=True, text=True).stdout.strip()

print("active:", sh("systemctl is-active artex"))
print("mem:", sh("systemctl show artex -p MemoryCurrent"))
print("resp:", sh("curl -s -o /dev/null -w 'http=%{http_code} ttfb=%{time_starttransfer}s' --max-time 15 http://127.0.0.1:8787/"))
print("--- mcp errors last 10min ---")
print(sh("journalctl -u artex --since '-10min' --no-pager 2>/dev/null | grep -iE 'mcp|spawn|exec:' | tail -8") or "(none)")
print("--- global mem ---")
print(sh("free -m | head -2"))
