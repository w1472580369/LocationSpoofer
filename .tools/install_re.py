import json, subprocess

def sh(c, t=600):
    r = subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t)
    return (r.stdout + r.stderr).strip()

MCP = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                  "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                             "clientInfo": {"name": "c", "version": "1"}}})
open("/tmp/mcp_init.json", "w").write(MCP + "\n")

print("=== apt: radare2 ===")
print(sh("apt-get install -y -qq radare2 2>&1 | tail -3", 600))
print("r2:", sh("command -v r2 && r2 -v | head -1"))

print("=== npm: frida-mcp, r2mcp ===")
print(sh("npm i -g frida-mcp@1.0.0 r2mcp@0.7.0 --silent 2>&1 | tail -3", 600))
print("bins:", sh("command -v frida-mcp; command -v r2mcp; command -v r2mcp-setup"))

print("=== stdio handshake tests ===")
for name in ("frida-mcp", "r2mcp"):
    out = sh("timeout 15 %s < /tmp/mcp_init.json 2>&1 | head -c 300" % name, 40)
    print(name, "->", out.replace("\n", " ")[:280])
