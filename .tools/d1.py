import subprocess
def sh(c,t=60):
    try: return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
    except Exception: return "TIMEOUT"
print("=== state ===")
print(sh("systemctl show artex -p MemoryCurrent -p MemoryHigh -p MemoryMax -p NRestarts -p ActiveEnterTimestamp"))
print("=== oom ===")
print(sh("journalctl -k --since '-40min' --no-pager | grep -iE 'oom-kill|out of memory' | tail -4") or "(none)")
print("=== pressure/load ===")
print("PSI:", sh("cat /proc/pressure/memory 2>/dev/null | tr '\\n' ' '"))
print("load:", sh("cut -d' ' -f1-3 /proc/loadavg"))
print("=== mem ===")
print(sh("free -m | head -2"))
print("=== top rss ===")
print(sh("ps -eo pid,rss,pcpu,comm --sort=-rss | head -6"))
print("=== tasks ===")
print(sh("pgrep -af 'data/tasks' | head -4") or "(no task process)")
print("=== local resp ===")
print(sh("for i in 1 2; do curl -s -o /dev/null -w 'http=%{http_code} ttfb=%{time_starttransfer}s\\n' --max-time 20 http://127.0.0.1:8787/function/tasks; done",60))
