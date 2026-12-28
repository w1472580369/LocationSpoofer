import pathlib, subprocess, time
def sh(c,t=180):
    return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
d=pathlib.Path("/etc/systemd/system/artex.service.d"); d.mkdir(parents=True,exist_ok=True)
(d/"memory.conf").write_text("[Service]\nEnvironment=GOMEMLIMIT=800MiB\nEnvironment=GOGC=50\n")
print(sh("systemctl daemon-reload"))
print("restart:", sh("systemctl restart artex"))
time.sleep(8)
print("state:", sh("systemctl is-active artex"))
for i in range(4):
    print("mem:", sh("systemctl show artex -p MemoryCurrent").split("=")[1], end=" ")
    print("resp:", sh("curl -s -o /dev/null -w '%{http_code} %{time_starttransfer}s' --max-time 15 http://127.0.0.1:8787/function/tasks"))
    time.sleep(6)
print("PSI:", sh("cat /proc/pressure/memory | tr '\\n' ' '"))
print("free:", sh("free -m | sed -n 2p"))
