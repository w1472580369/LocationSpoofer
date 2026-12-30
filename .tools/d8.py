import json, urllib.request, urllib.error
D="/root/.our-free-model"
key=json.load(open(D+"/settings.json"))["forwardKey"]
av=json.load(open(D+"/availability.json"))
print("availability type:", type(av).__name__)
def summ(o):
    if isinstance(o,dict):
        items=list(o.items())[:30]
        for k,v in items:
            if isinstance(v,dict):
                print(" ",k,"->",{kk:v.get(kk) for kk in ("available","status","reason","resetAt","limitedUntil") if kk in v})
            else:
                print(" ",k,"=",str(v)[:100])
summ(av)
print("=== dead models ===")
try:
    dm=json.load(open(D+"/channel-pack/dead-models.json"))
    summ(dm)
except Exception as e: print(e)
print("=== chat tests ===")
def chat(model):
    body=json.dumps({"model":model,"messages":[{"role":"user","content":"hi"}],"max_tokens":8}).encode()
    r=urllib.request.Request("http://127.0.0.1:18900/v1/chat/completions",data=body,
        headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    try:
        with urllib.request.urlopen(r,timeout=40) as resp: return resp.status, resp.read().decode()[:200]
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:250]
    except Exception as e: return 0, type(e).__name__
for m in ("big-pickle","deepseek-v4.1-flash","kimi-k3.2-flash","gemini-2.5-flash"):
    print(m,"->",chat(m))
