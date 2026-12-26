import subprocess

def sh(c):
    return subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=40).stdout.strip()

print(sh("sed -n '1,80p' /opt/artex-arsenal-kit/redirector/README.md"))
print("=== example configs ===")
print(sh("cat /opt/artex-arsenal-kit/redirector/config.example.json"))
print(sh("cat /opt/artex-arsenal-kit/redirector/relay-config.example.json"))
