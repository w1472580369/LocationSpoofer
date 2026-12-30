import json, urllib.request, urllib.error, time
D="/root/.our-free-model"
cred=json.load(open(D+"/channel-credentials.json"))
print("cred top keys:", list(cred)[:12] if isinstance(cred,dict) else type(cred))
def accts(o):
    out=[]
    def walk(v):
        if isinstance(v,dict):
            if any(k in v for k in ("provider","channel","type")) and any(k in v for k in ("access_token","refresh_token","id","account")):
                out.append(v)
            for x in v.values(): walk(x)
        elif isinstance(v,list):
            for x in v: walk(x)
    walk(o); return out
A=accts(cred)
print("accounts:", len(A))
for a in A[:12]:
    prov=a.get("provider") or a.get("channel") or a.get("type")
    name=a.get("id") or a.get("account") or a.get("name") or a.get("email")
    rt=bool(a.get("refresh_token")); at=bool(a.get("access_token"))
    exp=a.get("expires_at") or a.get("expiry") or a.get("expiresAt")
    st=a.get("status") or a.get("state")
    print("  %-12s %-22s at=%s rt=%s exp=%s st=%s" % (prov,str(name)[:22],at,rt,exp,st))
key=json.load(open(D+"/settings.json"))["forwardKey"]
def get(path):
    r=urllib.request.Request("http://127.0.0.1:18900"+path,headers={"Authorization":"Bearer "+key})
    with urllib.request.urlopen(r,timeout=25) as resp: return json.loads(resp.read().decode())
m=get("/v1/models")["data"]
print("model entry sample:", json.dumps(m[0], ensure_ascii=False)[:400])
print("ids:", [x["id"] for x in m])
