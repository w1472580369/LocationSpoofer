import subprocess
print(subprocess.run(["bash", "-lc", "shred -u /root/.artex_token 2>/dev/null; ls /root/.artex_token 2>&1 | tail -1"], capture_output=True, text=True).stdout)
