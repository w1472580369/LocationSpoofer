import subprocess
def sh(c,t=90):
    try: return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
    except Exception: return "TIMEOUT"
url="http://127.0.0.1:18910/oauth/callback?code=NwwxSzrtJ5lwZsiZsQmKCrbxCMPy9kcF&state=6eb1696644afd89e631fa2243269af32389b7ab4efff326cf4b1f26156a835d2d50a5b02"
print("=== callback ===")
print(sh("curl -s -m 40 -i '%s' | head -25" % url))
print("=== recent logs ===")
print(sh("journalctl -u ofm-standalone -n 12 --no-pager | tail -12"))
print("=== creds mtime ===")
print(sh("ls -la /root/.our-free-model/channel-credentials.json"))
