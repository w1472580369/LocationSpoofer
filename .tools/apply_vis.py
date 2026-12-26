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


st, body = call("GET", "/api/mcp")
servers = body.get("servers", body) if isinstance(body, dict) else body
ids = {s["name"]: s["id"] for s in servers}

VIS = {
    "mainagent": ["neurosploit", "rea", "ida-pro-mcp", "ghidra-mcp", "radare2-mcp",
                  "binaryninja-mcp", "frida-mcp", "burp-mcp", "metasploit-mcp",
                  "c2-adapters", "redirector", "redirector-relay"],
    "pentest": ["burp-mcp", "metasploit-mcp", "neurosploit", "rea",
                "c2-adapters", "redirector", "redirector-relay"],
    "worker": ["ida-pro-mcp", "ghidra-mcp", "radare2-mcp", "binaryninja-mcp",
               "frida-mcp", "neurosploit", "rea", "c2-adapters"],
    "retester": ["burp-mcp", "metasploit-mcp", "redirector"],
}

print("=== write visibility (by id) ===")
for agent, names in VIS.items():
    ids_list = [ids[n] for n in names if n in ids]
    st, cur = call("GET", "/api/agents/%s/visibility" % agent)
    skills = cur.get("skill") or []
    st2, resp = call("PUT", "/api/agents/%s/visibility" % agent, {"mcp": ids_list, "skill": skills})
    print("%-10s HTTP %s mcp_ids=%d skill=%d" % (agent, st2, len(ids_list), len(skills)))

print("=== verify ===")
back = {v: k for k, v in ids.items()}
for agent, names in VIS.items():
    st, cur = call("GET", "/api/agents/%s/visibility" % agent)
    got = [back.get(i, i) for i in (cur.get("mcp") or [])]
    print("%-10s skills=%2d mcp=%d %s" % (agent, len(cur.get("skill") or []), len(got), sorted(got)))
