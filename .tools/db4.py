import subprocess
def q(sql,t=60):
    c="PGPASSWORD=6ShMPBvyixLRcIkpVdbFWB2O psql -h 127.0.0.1 -U artex -d artex -At -F'|' -c \"%s\""%sql.replace('"','\\"')
    r=subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t)
    return (r.stdout+r.stderr).strip()
print("=== profiles ===")
print(q("select id,name,base_url,model,api_key_hint,is_default,priority from llm_profiles order by id"))
print("=== settings model refs ===")
print(q("select key,left(value,120) from settings where key ilike '%model%' or key ilike '%llm%' limit 10")[:500])
