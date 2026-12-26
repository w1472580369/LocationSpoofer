import json, subprocess

def sh(c, t=240):
    try:
        r = subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t)
        return (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return "TIMEOUT"

print("existing bins:", sh("command -v frida-mcp; command -v r2mcp") or "(none)")
print("npm procs:", sh("pgrep -af 'npm|node.*install' | head -3") or "(none)")
print("mirror:", sh("curl -s -o /dev/null -w '%{http_code} %{time_total}s' --max-time 8 https://registry.npmmirror.com/frida-mcp"))
print("=== install frida-mcp via npmmirror ===")
print(sh("npm i -g frida-mcp --registry=https://registry.npmmirror.com --no-audit --no-fund 2>&1 | tail -4", 300))
print("bin:", sh("command -v frida-mcp") or "(missing)")
MCP = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                  "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                             "clientInfo": {"name": "c", "version": "1"}}})
open("/tmp/mcp_init.json", "w").write(MCP + "\n")
print("handshake:", sh("timeout 20 frida-mcp < /tmp/mcp_init.json 2>&1 | head -c 260", 40).replace("\n", " "))
