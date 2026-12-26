import json, os, pathlib, secrets, shutil, subprocess

KIT = pathlib.Path("/opt/artex-arsenal-kit")
RD = pathlib.Path("/opt/artex-redirector")
C2 = pathlib.Path("/opt/artex-c2")

def sh(c, t=90):
    return subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t).stdout.strip()

RD.mkdir(exist_ok=True)
for f in ("agent.py", "core.py", "mcp_bridge.py", "mcp_proto.py", "relay.py"):
    shutil.copy2(KIT / "redirector" / f, RD / f)

tok = secrets.token_hex(24)
agent_tok = secrets.token_hex(24)
pathlib.Path("/etc/artex-redirector.env").write_text(
    "REDIRECTOR_TOKEN=%s\nREDIRECTOR_AGENT_TOKEN=%s\n" % (tok, agent_tok))
os.chmod("/etc/artex-redirector.env", 0o600)

(RD / "redirector-config.json").write_text(json.dumps({
    "mode": "direct", "listen_host": "0.0.0.0", "listen_port": 8790,
    "token_env": "REDIRECTOR_TOKEN", "agent_name": "redirector-1",
    "audit_log": "/var/log/artex-redirector/audit.jsonl",
    "allow_private": False, "scope_domains": [], "scope_cidrs": [],
    "allowed_commands": ["nmap", "curl", "wget", "dig", "whois", "httpx", "nuclei",
                         "ffuf", "subfinder", "katana", "sqlmap", "python3", "bash",
                         "sh", "ls", "cat", "jq", "grep", "awk", "sed"],
    "allow_shell": True, "default_timeout_s": 30, "max_output_bytes": 65536,
    "verify_tls": True, "use_env_proxy": False, "tls_cert": "", "tls_key": "",
}, indent=2))
(RD / "relay-config.json").write_text(json.dumps({
    "listen_host": "0.0.0.0", "listen_port": 8791,
    "api_token_env": "REDIRECTOR_TOKEN", "agent_token_env": "REDIRECTOR_AGENT_TOKEN",
    "audit_log": "/var/log/artex-redirector/relay-audit.jsonl",
    "default_timeout_s": 30, "tls_cert": "", "tls_key": "",
}, indent=2))
sh("mkdir -p /var/log/artex-redirector")

def unit(name, desc, cmd):
    pathlib.Path("/etc/systemd/system/%s.service" % name).write_text(
        "[Unit]\nDescription=%s\nAfter=network.target\n\n[Service]\nType=simple\n"
        "EnvironmentFile=/etc/artex-redirector.env\nWorkingDirectory=%s\n"
        "ExecStart=%s\nRestart=always\nRestartSec=5\nMemoryMax=256M\n\n"
        "[Install]\nWantedBy=multi-user.target\n" % (desc, RD, cmd))

unit("artex-redirector", "ARTEX redirector agent (direct, :8790)",
     "/usr/bin/python3 %s/agent.py --config %s/redirector-config.json" % (RD, RD))
unit("artex-redirector-relay", "ARTEX redirector relay (:8791)",
     "/usr/bin/python3 %s/relay.py --config %s/relay-config.json" % (RD, RD))
sh("systemctl daemon-reload; systemctl enable --now artex-redirector artex-redirector-relay 2>&1 | tail -2")

print("SVC:", sh("systemctl is-active artex-redirector artex-redirector-relay | tr '\\n' ' '"))
print("PORT:", sh("ss -lntp 2>/dev/null | grep -E '8790|8791' | awk '{print $4}' | tr '\\n' ' '"))

MCP = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                  "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                             "clientInfo": {"name": "c", "version": "1"}}})
pathlib.Path("/tmp/mcp_init.json").write_text(MCP + "\n")

for port, extra in ((8790, ""), (8791, " -H 'X-Redirector-Target: redirector-1'")):
    out = sh("curl -s -m 10 -X POST http://127.0.0.1:%s/mcp -H 'Authorization: Bearer %s'%s "
             "-H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' "
             "--data-binary @/tmp/mcp_init.json -w ' HTTP=%%{http_code}'" % (port, tok, extra))
    print("MCP %s -> %s" % (port, out[:240].replace("\n", " ")))

C2.mkdir(exist_ok=True)
for item in ("c2_mcp_server.py", "c2_adapter.py", "adapters", "configs"):
    src, dst = KIT / "c2" / item, C2 / item
    if src.is_dir():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)
cfg = json.loads((KIT / "c2" / "c2-config.example.json").read_text())
for v in cfg.values():
    if isinstance(v, dict) and "audit_log" in v:
        v["audit_log"] = "/var/log/artex-c2/audit.jsonl"
(C2 / "c2-config.json").write_text(json.dumps(cfg, indent=2))
sh("mkdir -p /var/log/artex-c2")
out = sh("cd /opt/artex-c2 && ARTEX_C2_CONFIG=/opt/artex-c2/c2-config.json "
         "timeout 10 python3 c2_mcp_server.py < /tmp/mcp_init.json 2>&1 | head -c 300", 40)
print("C2 ->", out[:300].replace("\n", " "))
print("TOKEN=%s" % tok)
