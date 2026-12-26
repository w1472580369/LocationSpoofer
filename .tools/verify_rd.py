import json, subprocess

def sh(c, t=40):
    return subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t).stdout.strip()

tok = [l.split("=", 1)[1] for l in open("/etc/artex-redirector.env").read().splitlines() if l.startswith("REDIRECTOR_TOKEN=")][0]
print("ports:", sh("ss -lntp 2>/dev/null | grep -E ':8790|:8791' | awk '{print $4}' | tr '\\n' ' '"))
for port, extra in ((8790, ""), (8791, " -H 'X-Redirector-Target: redirector-1'")):
    out = sh("curl -s -m 10 -X POST http://127.0.0.1:%s/mcp -H 'Authorization: Bearer %s'%s "
             "-H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' "
             "--data-binary @/tmp/mcp_init.json -w ' HTTP=%%{http_code}'" % (port, tok, extra))
    print("MCP %s -> %s" % (port, out[:300].replace("\n", " ")))
print("unauth test 8790:", sh("curl -s -o /dev/null -w '%{http_code}' -m 8 -X POST http://127.0.0.1:8790/mcp -H 'Content-Type: application/json' --data-binary @/tmp/mcp_init.json"))
