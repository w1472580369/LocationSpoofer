import json, urllib.request, urllib.error
D="/root/.our-free-model"
key=json.load(open(D+"/settings.json"))["forwardKey"]
cred=json.load(open(D+"/channel-credentials.json"))
print("cred keys:", list(cred.keys()))
def chat(model,t=25):
    body=json.dumps({"model":model,"messages":[{"role":"user","content":"hi"}],"max_tokens":6}).encode()
    r=urllib.request.Request("http://127.0.0.1:18900/v1/chat/completions",data=body,
        headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    try:
        with urllib.request.urlopen(r,timeout=t) as resp:
            d=json.loads(resp.read().decode())
            return "OK  " + (d.get("choices",[{}])[0].get("message",{}).get("content") or "")[:30].replace("\n"," ")
    except urllib.error.HTTPError as e:
        try: return "%d %s"%(e.code, json.loads(e.read().decode())["error"]["message"][:70])
        except Exception: return str(e.code)
    except Exception as e: return type(e).__name__
tests=["combo:recommended-free","deepseek-v4.1-flash-free","mimo-v2.6-flash-free","hy4-flash-free",
       "kilo-auto/free","openrouter/free","gemini-web/gemini-3.5-flash","gemini/gemini-3.8-flash",
       "workbuddy/hy4.1-flash","qoder/qfmodel"]
for m in tests:
    print("%-30s %s"%(m,chat(m)))
