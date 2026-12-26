import json, urllib.request, urllib.error

T = open("/root/.artex_token").read().strip()
BASE = "http://127.0.0.1:8787"
RD_TOK = [l.split("=", 1)[1] for l in open("/etc/artex-redirector.env").read().splitlines()
          if l.startswith("REDIRECTOR_TOKEN=")][0]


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
by = {s["name"]: s for s in servers}

updates = {
    "redirector": {"url": "http://127.0.0.1:8790/mcp",
                   "env": {"Authorization": "Bearer " + RD_TOK}},
    "redirector-relay": {"url": "http://127.0.0.1:8791/mcp",
                         "env": {"Authorization": "Bearer " + RD_TOK,
                                 "X-Redirector-Target": "redirector-1"}},
    "c2-adapters": {"env": {"ARTEX_C2_CONFIG": "/opt/artex-c2/c2-config.json"}},
}

for name, patch in updates.items():
    rec = dict(by.get(name) or {})
    if not rec:
        print(name, "NOT FOUND")
        continue
    rec.update(patch)
    rec["enabled"] = True
    st, resp = call("POST", "/api/mcp", rec)
    print("%-18s HTTP %s %s" % (name, st, "" if st == 200 else str(resp)[:120]))

print("=== verify ===")
st, body = call("GET", "/api/mcp")
servers = body.get("servers", body) if isinstance(body, dict) else body
for s in servers:
    if s.get("name") in updates:
        env = s.get("env") or {}
        masked = {k: ("***" if "authorization" in k.lower() else v) for k, v in env.items()}
        print("%-18s enabled=%s url=%s env=%s" % (s.get("name"), s.get("enabled"), s.get("url"), masked))
