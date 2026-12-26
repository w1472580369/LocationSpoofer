import subprocess

def sh(c):
    return subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=40).stdout.strip()

print("=== c2 config example ===")
print(sh("cat /opt/artex-arsenal-kit/c2/c2-config.example.json"))
print("=== c2 readme start cmds ===")
print(sh("grep -nE 'python3|--port|--config|listen|run ' /opt/artex-arsenal-kit/c2/README.md | head -12"))
print("=== redirector configs ===")
print(sh("cat /opt/artex-arsenal-kit/redirector/config.example.json; echo ---; cat /opt/artex-arsenal-kit/redirector/relay-config.example.json"))
print("=== redirector start cmds ===")
print(sh("grep -nE 'python3 |--port|--config|--token|8790|8791' /opt/artex-arsenal-kit/redirector/README.md | head -16"))
