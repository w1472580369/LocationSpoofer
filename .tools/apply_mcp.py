import json, urllib.request, urllib.error

T = open("/root/.artex_token").read().strip()
BASE = "http://127.0.0.1:8787"


def call(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Authorization": "Bearer " + T,
                                          "Content-Type": "application/json",
                                          "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode() or "{}"
            return r.status, (json.loads(raw) if raw.strip().startswith(("{", "[")) else raw)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:200]


ARSENAL = ["neurosploit", "rea", "ida-pro-mcp", "ghidra-mcp", "radare2-mcp",
           "binaryninja-mcp", "frida-mcp", "burp-mcp", "metasploit-mcp",
           "c2-adapters", "redirector", "redirector-relay"]

code, body = call("GET", "/api/mcp")
servers = body.get("servers", body) if isinstance(body, dict) else body
by_name = {s.get("name"): s for s in servers}

print("=== enable 12 presets ===")
for name in ARSENAL:
    rec = by_name.get(name)
    if not rec:
        print(name, "NOT FOUND")
        continue
    payload = dict(rec)
    payload["enabled"] = True
    st, resp = call("POST", "/api/mcp", payload)
    print("%-18s HTTP %s %s" % (name, st, "" if st == 200 else str(resp)[:120]))

VIS = {
    "mainagent": ARSENAL,
    "pentest": ["burp-mcp", "metasploit-mcp", "neurosploit", "rea",
                "c2-adapters", "redirector", "redirector-relay"],
    "worker": ["ida-pro-mcp", "ghidra-mcp", "radare2-mcp", "binaryninja-mcp",
               "frida-mcp", "neurosploit", "rea", "c2-adapters"],
    "retester": ["burp-mcp", "metasploit-mcp", "redirector"],
}

print("=== agent visibility ===")
for agent, mcps in VIS.items():
    st, cur = call("GET", "/api/agents/%s/visibility" % agent)
    skills = cur.get("skill", []) if isinstance(cur, dict) else []
    st2, resp = call("PUT", "/api/agents/%s/visibility" % agent, {"mcp": mcps, "skill": skills})
    print("%-10s HTTP %s mcp=%d skill_kept=%d" % (agent, st2, len(mcps), len(skills)))

print("=== verify ===")
code, body = call("GET", "/api/mcp")
servers = body.get("servers", body) if isinstance(body, dict) else body
on = [s.get("name") for s in servers if s.get("enabled")]
print("enabled total:", len(on))
print("arsenal enabled:", len([n for n in on if n in ARSENAL]), "/12")
for agent in VIS:
    st, cur = call("GET", "/api/agents/%s/visibility" % agent)
    print(agent, "mcp:", cur.get("mcp"), "skill:", len(cur.get("skill") or []))
