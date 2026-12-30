import subprocess
def sh(c,t=60):
    try: return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
    except Exception: return "TIMEOUT"
print("=== artex now ===")
print(sh("systemctl is-active artex; systemctl show artex -p MemoryCurrent -p NRestarts; free -m | sed -n 2p"))
print("=== find ofm ===")
print("opt:", sh("ls /opt"))
print("units:", sh("systemctl list-units --type=service --all --no-pager 2>/dev/null | grep -iE 'ofm|ollama|llm|model|vllm' | head -8") or "(none)")
print("procs:", sh("ps -eo pid,comm,args --sort=-rss | grep -iE 'ofm|ollama|llm|vllm' | grep -v grep | head -6") or "(none)")
print("ports:", sh("ss -lntp 2>/dev/null | awk '{print $4,$6}' | grep -E '11434|8000|8080|3000|8787|5000' | head"))
print("docker:", sh("command -v docker >/dev/null && docker ps --format '{{.Names}} {{.Status}} {{.Ports}}' | head -8") or "(no docker)")
print("=/opt/artex tree:", sh("ls /opt/artex | head -20"))
print("ofm files:", sh("grep -ril 'ofm' /opt/artex --include='*.json' --include='*.yaml' --include='*.yml' 2>/dev/null | head -5") or "(none)")
