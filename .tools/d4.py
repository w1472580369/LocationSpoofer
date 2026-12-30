import subprocess, json
def sh(c,t=60):
    try: return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
    except Exception: return "TIMEOUT"
print("date:", sh("date"))
print("=== /v1/models ===")
out=sh("curl -s -m 15 http://127.0.0.1:18900/v1/models")
print(out[:1200])
print("=== health/status ===")
for p in ("/health","/status","/api/status","/v1/health"):
    print(p, "->", sh("curl -s -m 8 -o /dev/null -w '%{http_code}' http://127.0.0.1:18900"+p))
print("=== chat test ===")
body='{"model":"deepseek-v4.1-flash","messages":[{"role":"user","content":"hi"}],"max_tokens":8}'
print(sh("curl -s -m 25 -X POST http://127.0.0.1:18900/v1/chat/completions -H 'Content-Type: application/json' -d '%s' | head -c 700" % body))
print("=== configs ===")
print(sh("ls /opt/dsh-our-free-model; ls /opt/dsh-our-free-model/packages 2>/dev/null | head"))
print(sh("find /opt/dsh-our-free-model -maxdepth 2 -name '*.json' -o -maxdepth 2 -name '.env*' -o -maxdepth 2 -name '*.yaml' 2>/dev/null | grep -v node_modules | head -12"))
