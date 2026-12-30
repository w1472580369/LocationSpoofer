import json, subprocess
def sh(c,t=60):
    try: return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
    except Exception: return "TIMEOUT"
cfg=json.load(open("/opt/artex/config.json"))
print("config:", json.dumps(cfg, ensure_ascii=False)[:400])
db=cfg.get("database",{})
print("db keys:", list(db) if isinstance(db,dict) else db)
dsn=None
if isinstance(db,dict):
    dsn=db.get("dsn") or db.get("url") or db.get("dsn_env")
print("dsn env/val:", str(dsn)[:80])
print("env file:", sh("ls -la /opt/artex/*.env /etc/artex* 2>/dev/null"))
print("pg tables:", sh("sudo -u postgres psql -d artex -c '\\dt' 2>&1 | head -20") or "")
