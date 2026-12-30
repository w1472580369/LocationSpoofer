import subprocess
def sh(c,t=60):
    try: return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
    except Exception: return "TIMEOUT"
print("root files:", sh("ls -a /root | head -20"))
print("ofm dirs:", sh("find / -maxdepth 4 -iname '*ofm*' -not -path '*/node_modules/*' 2>/dev/null | head -10"))
print("keys files:", sh("find /root /opt/dsh-our-free-model -maxdepth 3 \\( -name '*.json' -o -name '.env*' \\) 2>/dev/null | grep -vi node_modules | grep -iE 'key|token|account|config|auth|cred' | head -10"))
print("=== cli help ===")
print(sh("cd /opt/dsh-our-free-model && node packages/standalone/cli.mjs --help 2>&1 | head -30"))
print("=== standalone pkg ===")
print(sh("ls /opt/dsh-our-free-model/packages/standalone | head -15"))
