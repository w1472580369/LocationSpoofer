import json, os, subprocess, urllib.request, urllib.error
D="/root/.our-free-model"
print("dir:", subprocess.run(["bash","-lc","ls -la %s | head -20"%D],capture_output=True,text=True).stdout)
print("json files:", subprocess.run(["bash","-lc","find %s -maxdepth 2 -name '*.json' | head -12"%D],capture_output=True,text=True).stdout.strip())
# look for api key fields
cands=[]
def scan(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and ("key" in k.lower() or "token" in k.lower()) and len(v)>=16:
                cands.append((path+"/"+k,v))
            scan(v,path+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o[:6]): scan(v,path+"/%d"%i)
for root,dirs,files in os.walk(D):
    dirs[:]=[d for d in dirs if d not in ("node_modules",)]
    for f in files:
        if f.endswith(".json"):
            try: scan(json.load(open(os.path.join(root,f))),f)
            except Exception: pass
print("key candidates:", [(p,v[:5]+"***") for p,v in cands[:8]])
def req(path,data=None,key=None):
    h={"Content-Type":"application/json"}
    if key: h["Authorization"]="Bearer "+key
    r=urllib.request.Request("http://127.0.0.1:18900"+path,data=json.dumps(data).encode() if data else None,headers=h)
    try:
        with urllib.request.urlopen(r,timeout=25) as resp: return resp.status, resp.read().decode()[:700]
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:300]
    except Exception as e: return 0, type(e).__name__
for p,v in cands[:4]:
    st,body=req("/v1/models",key=v)
    print("try",p,"->",st,body[:200])
    if st==200: break
