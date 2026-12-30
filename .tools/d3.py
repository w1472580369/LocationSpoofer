import subprocess
def sh(c,t=60):
    try: return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
    except Exception: return "TIMEOUT"
print("=== unit ===")
print(sh("systemctl status ofm-standalone --no-pager -l 2>&1 | head -20"))
print("=== unit file ===")
print(sh("systemctl cat ofm-standalone 2>&1 | head -30"))
print("=== logs ===")
print(sh("journalctl -u ofm-standalone -n 40 --no-pager 2>&1 | tail -30"))
print("=== listen ===")
print(sh("ss -lntp 2>/dev/null | grep -v '127.0.0.53' | head -12"))
print("=== dir ===")
print(sh("ls -la /opt/dsh-our-free-model | head -20"))
