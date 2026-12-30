import json, urllib.request, urllib.error
D="/root/.our-free-model"
key=json.load(open(D+"/settings.json"))["forwardKey"]
def chat(model,t=22):
    body=json.dumps({"model":model,"messages":[{"role":"user","content":"hi"}],"max_tokens":6}).encode()
    r=urllib.request.Request("http://127.0.0.1:18900/v1/chat/completions",data=body,
        headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    try:
        with urllib.request.urlopen(r,timeout=t) as resp:
            d=json.loads(resp.read().decode()); c=d.get("choices",[{}])[0].get("message",{}).get("content") or ""
            return "OK | "+c[:25].replace("\n"," ")
    except urllib.error.HTTPError as e:
        try: return "%d %s"%(e.code, json.loads(e.read().decode())["error"]["message"][:65])
        except Exception: return str(e.code)
    except Exception as e: return type(e).__name__
tests=["cline/scaledown/toolcall:free","cline/z-ai/glm-5.3:free","cline/google/gemma-4-31b-it:free",
       "nvidia/nemotron-3.5-super-vl:free","nvidia/nemotron-3.5-lightning:free","upstage/solar-mini-4-5-free",
       "liquid/lfm-3-1.7b:free","scaledown/toolcall:free","prime-intellect/intellect-4:free",
       "gemini-web/gemini-4-auto","opencode/iceman-free","nvidia/nemotron-3.5-bolt-e4b"]
for m in tests: print("%-38s %s"%(m,chat(m)))
