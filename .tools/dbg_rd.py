import subprocess

def sh(c, t=40):
    return subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t).stdout.strip()

for u in ("artex-redirector", "artex-redirector-relay"):
    print("=== %s ===" % u)
    print(sh("systemctl status %s --no-pager -l 2>&1 | tail -12" % u))
    print("--- journal ---")
    print(sh("journalctl -u %s -n 15 --no-pager 2>&1 | tail -15" % u))
print("=== ports ===")
print(sh("ss -lntp 2>/dev/null | head -12"))
print("=== manual run test ===")
print(sh("cd /opt/artex-redirector && set -a && . /etc/artex-redirector.env && set +a && "
         "timeout 5 /usr/bin/python3 agent.py --config redirector-config.json 2>&1 | head -12", 30))
