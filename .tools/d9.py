import json, urllib.request, urllib.error
D="/root/.our-free-model"
key=json.load(open(D+"/settings.json"))["forwardKey"]
def req(data=None):
    h={"Content-Type":"application/json","Authorization":"Bearer "+key}
    r=urllib.request.Request("http://127.0.0.1:18900/v1/models",data=json.dumps(data).encode() if data else None,headers=h)
    with urllib.request.urlopen(r,timeout=25) as resp: return json.loads(resp.read().decode())
models=[m["id"] for m in req()["data"]]
print("models(%d):"%len(models), models)
def chat(model):
    body=json.dumps({"model":model,"messages":[{"role":"user","content":"hi"}],"max_tokens":6}).encode()
    r=urllib.request.Request("http://127.0.0.1:18900/v1/chat/completions",data=body,
        headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    try:
        with urllib.request.urlopen(r,timeout=45) as resp: return "200 OK"
    except urllib.error.HTTPError as e:
        try: return "%d %s"%(e.code, json.loads(e.read().decode())["error"]["message"][:80])
        except Exception: return str(e.code)
    except Exception as e: return type(e).__name__
for m in models:
    print("%-28s %s"%(m,chat(m)))
