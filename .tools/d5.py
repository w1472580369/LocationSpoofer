import json, subprocess, urllib.request, urllib.error
cfg=json.load(open("/opt/artex/config.json"))
print("top keys:", sorted(cfg)[:20])
found=[]
def walk(o,path=""):
    if isinstance(o,dict):
        for k,v in o.items():
            walk(v,path+"/"+k)
    elif isinstance(o,list):
        for i,v in enumerate(o[:5]): walk(v,path+"/%d"%i)
    elif isinstance(o,str) and ("18900" in o or "ofm" in o.lower()):
        found.append((path,o))
walk(cfg)
print("ofm refs:")
for p,v in found[:8]: print(" ",p,"=",v[:80])
# locate api key
keys=set()
def walkk(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str) and ("sk-" in v or "key" in k.lower() and len(v)>12): keys.add((k,v))
            walkk(v)
    elif isinstance(o,list):
        for v in o: walkk(v)
walkk(cfg)
print("key fields:", [(k,v[:6]+"***") for k,v in list(keys)[:6]])
key=None
for k,v in keys:
    if "model" in json.dumps(cfg)[:0] or True: key=key or v
base="http://127.0.0.1:18900"
def req(path,data=None,key=None):
    r=urllib.request.Request(base+path,data=json.dumps(data).encode() if data else None,
        headers={"Content-Type":"application/json","Authorization":"Bearer "+key} if key else {"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(r,timeout=25) as resp: return resp.status, resp.read().decode()[:600]
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:300]
    except Exception as e: return 0, type(e).__name__
if key:
    print("models:", req("/v1/models",key=key))
    print("chat:", req("/v1/chat/completions",{"model":"deepseek-v4.1-flash","messages":[{"role":"user","content":"hi"}],"max_tokens":8},key=key))
else:
    print("no key found in config")
