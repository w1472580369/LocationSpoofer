import subprocess

def sh(c):
    return subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=40).stdout.strip()

print("=== redirector/config.example.json ===")
print(sh("cat /opt/artex-arsenal-kit/redirector/config.example.json"))
print("=== relay-config.example.json ===")
print(sh("cat /opt/artex-arsenal-kit/redirector/relay-config.example.json"))
print("=== agent.py args ===")
print(sh("grep -nE 'add_argument|token_env|--config|--port|port' /opt/artex-arsenal-kit/redirector/agent.py | head -18"))
print("=== relay.py args ===")
print(sh("grep -nE 'add_argument|token_env|port' /opt/artex-arsenal-kit/redirector/relay.py | head -12"))
