import subprocess
def q(sql,t=60):
    c="PGPASSWORD=6ShMPBvyixLRcIkpVdbFWB2O psql -h 127.0.0.1 -U artex -d artex -At -F'|' -c \"%s\""%sql.replace('"','\\"')
    r=subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t)
    return (r.stdout+r.stderr).strip()
print("cols:", q("select column_name from information_schema.columns where table_name='llm_profiles' order by ordinal_position").replace("\n"," "))
print("=== profiles ===")
print(q("select id,name,base_url,model,enabled from llm_profiles order by id"))
print("=== health ===")
print(q("select * from llm_profile_health order by 1 desc limit 6")[:600])
print("=== who uses ===")
print("agents:", q("select key,llm_profile_id from agents limit 10")[:400])
