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
        return e.code, e.read().decode()[:400]


st, body = call("GET", "/api/mcp")
servers = body.get("servers", body) if isinstance(body, dict) else body
ids = {s["name"]: s["id"] for s in servers if s.get("id")}
print("sample ids:", list(ids.items())[:2])

st, cur = call("GET", "/api/agents/mainagent/visibility")
skills = cur.get("skill") or []
print("current:", {k: (type(v).__name__, len(v) if isinstance(v, list) else v) for k, v in cur.items()})

trials = [
    ("names", {"mcp": ["metasploit-mcp"], "skill": skills}),
    ("ids", {"mcp": [ids.get("metasploit-mcp")], "skill": skills}),
    ("empty-list", {"mcp": [], "skill": skills}),
    ("only-mcp", {"mcp": [ids.get("metasploit-mcp")]}),
]
for label, payload in trials:
    st, resp = call("PUT", "/api/agents/mainagent/visibility", payload)
    print(label, "->", st, str(resp)[:220])
    if st == 200:
        break

st, chk = call("GET", "/api/agents/mainagent/visibility")
print("after:", chk.get("mcp"), "| skills:", len(chk.get("skill") or []))
