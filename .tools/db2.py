import subprocess
def q(sql,t=60):
    c="PGPASSWORD=6ShMPBvyixLRcIkpVdbFWB2O psql -h 127.0.0.1 -U artex -d artex -At -c \"%s\""%sql.replace('"','\\"')
    return subprocess.run(["bash","-lc",c],capture_output=True,text=True,timeout=t).stdout.strip()
print("tables:", q("select tablename from pg_tables where schemaname='public' order by 1").replace("\n"," "))
print("=== model-ish columns ===")
print(q("select table_name||'.'||column_name from information_schema.columns where table_schema='public' and (column_name ilike '%model%' or column_name ilike '%provider%' or column_name ilike '%base_url%' or column_name ilike '%api_key%') order by 1").replace("\n"," "))
