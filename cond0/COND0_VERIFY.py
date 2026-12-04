#!/usr/bin/env python3
"""COND-0 verifier.  Imports no CAIN code.  Re-executes the measurement."""
from __future__ import annotations
import hashlib, json, statistics, sys
from pathlib import Path
import numpy as np

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
N=40; R_TRUE=3; BASE=0.50; EFFECTS=(0.20,0.16,0.12); BUDGET=2400; NB=40; MAXM=12; PANEL=4
REGIMES=("plain","shock","hetero"); SESOI=0.10; SEALED=list(range(90000,90000+1031))

def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()

def world(salt,split,family):
    regime=REGIMES[int(hashlib.sha256(f"{salt}|{split}|{family}|regime".encode()).hexdigest()[:8],16)%3]
    h=hashlib.sha256(f"{salt}|{split}|{family}|world".encode()).digest()
    r=np.random.default_rng(int.from_bytes(h[:8],"big"))
    eff=np.zeros(N); idx=r.choice(N,R_TRUE,replace=False)
    for i,e in zip(idx,EFFECTS): eff[int(i)]=e
    if regime=="plain": load=np.zeros(N); sd=0.0
    elif regime=="shock": load=np.ones(N); sd=0.55
    else: load=r.uniform(0.4,2.0,N); sd=0.55
    shock=r.normal(0.0,sd,NB) if sd else np.zeros(NB)
    p=np.clip(BASE+eff[:,None]+shock[None,:]*load[:,None],0,1); pp=np.clip(BASE+shock,0,1)
    U=r.random((N,NB,MAXM)); Up=r.random((NB,MAXM,PANEL))
    return {"eff":eff,"X":(U<p[:,:,None]).astype(np.float32),
            "P":(Up<pp[:,None,None]).astype(np.float32).mean(axis=2)}

def campaign(pol,W,budget=BUDGET):
    X,P=W["X"],W["P"]; csum=np.zeros(N); ccount=np.zeros(N); psum=0.0; pcount=0
    bm=[]; spent=0; b=0; det=False
    mode=pol["pair"] if pol["pair"]!="off" else pol["cv"]; ad=mode=="auto"; wants=mode in ("on","auto")
    def take(cs,m,up):
        nonlocal b,spent,psum,pcount
        if b>=NB or m<=0: return False
        room=budget-spent
        if room<=0: return False
        unit=len(cs)+(PANEL if up else 0)
        if unit*m>room:
            m=room//unit
            if m<=0: return False
        cs=np.asarray(list(cs),dtype=int)
        csum[cs]+=X[cs,b,:m].sum(axis=1); ccount[cs]+=m
        if up:
            pv=P[b,:m]; psum+=float(pv.sum()); pcount+=m; bm.append(float(pv.mean()))
        spent+=unit*m; b+=1; return True
    def sc():
        s=np.where(ccount>0,csum/np.maximum(ccount,1),0.0); pm=psum/pcount if pcount else BASE
        if pol["pair"]=="on" or (pol["pair"]=="auto" and det): s=s-(pm-BASE)
        elif pol["cv"]=="on" or (pol["cv"]=="auto" and det): s=s-0.5*(pm-BASE)
        return s
    if not take(range(N),pol["screen"],wants and not ad): return [],spent
    if ad:
        alive=list(np.argsort(-sc())[:pol["alive"]])
        for _ in range(3):
            if not take(alive,4,True): break
        if len(bm)>=3:
            pm=psum/pcount if pcount else BASE
            det=float(np.var(bm))>1.6*(pm*(1-pm)/(PANEL*4.0))+1e-9
    up=wants and (not ad or det); g=0
    while g<200:
        g+=1; s=sc(); alive=list(np.argsort(-s)[:pol["alive"]]); tgt=alive
        if pol["realloc"]:
            near=[c for c in alive if abs(s[c]-pol["thresh"])<=0.10]
            if len(near)>=4: tgt=near
        if not take(tgt,pol["confirm"],up): break
    s=sc(); good=[c for c in range(N) if s[c]>=pol["thresh"]]
    return sorted(good,key=lambda c:-s[c])[:3],spent

def yld(W,pr): return float(sum(1.0 if W["eff"][c]>0 else -0.5 for c in pr))

def _p(a,b,c,d,r="mean",pa="off",cv="off"):
    return {"screen":a,"alive":b,"confirm":c,"thresh":d,"rank":r,"pair":pa,"cv":cv,"realloc":False}
BASE5=_p(4,16,4,.60); BASE2=_p(4,12,6,.60); BASE3=_p(6,12,6,.60)
def var(p,kind):
    q=dict(p)
    if kind=="pair_auto": q["pair"]="auto"; q["cv"]="off"
    elif kind=="cv_auto": q["pair"]="off"; q["cv"]="auto"
    return q
SPACE={"b05_wide16":BASE5,"b05_wide16+pair_auto":var(BASE5,"pair_auto"),"b05_wide16+cv_auto":var(BASE5,"cv_auto"),
       "b02_screen4":BASE2,"b02_screen4+pair_auto":var(BASE2,"pair_auto"),"b02_screen4+cv_auto":var(BASE2,"cv_auto"),
       "b03_screen6":BASE3,"b03_screen6+pair_auto":var(BASE3,"pair_auto"),"b03_screen6+cv_auto":var(BASE3,"cv_auto")}

def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
    ck,fail=[],[]
    def check(n,ok,d=""):
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:160]})
        if not ok: fail.append(n)
    m=json.loads((root/"COND0_MEASUREMENT.json").read_text())
    body={k:v for k,v in m.items() if k!="record_sha256"}
    check("record hash",sha(canon(body))==m["record_sha256"])
    check("status line",m["status"]==STATUS)
    check("no model calls",m["model_calls"]==0)
    check("n sealed",m["n_sealed"]==len(SEALED))
    for s in m["salts"]:
        per={}
        for name,pol in SPACE.items():
            ys=[]
            for f in SEALED:
                W=world(s,"x",f); pr,_=campaign(pol,W); ys.append(yld(W,pr))
            per[name]=round(statistics.mean(ys),6)
            check(f"{s[:6]}/{name}",abs(per[name]-m["per_salt"][s][name])<1e-5,
                  f"{per[name]} vs {m['per_salt'][s][name]}")
        fixed="b05_wide16"
        cond=[n for n in per if n.startswith(fixed+"+")]
        bc=max(cond,key=lambda n:per[n])
        check(f"{s[:6]} best conditional",bc==m["policies"][s]["best_conditional"],bc)
        check(f"{s[:6]} gain",abs(round(per[bc]-per[fixed],6)-m["policies"][s]["gain"])<1e-6)
    gains=[m["policies"][s]["gain"] for s in m["salts"]]
    check("max gain",abs(max(gains)-m["max_gain"])<1e-6)
    check("below SESOI",max(gains)<SESOI,f"{max(gains):.4f} < {SESOI}")
    check("decision",m["decision"]=="BELOW_SESOI",m["decision"])
    print(json.dumps({"checks":len(ck),"failed":fail,"ok":not fail,
                      "decision":m["decision"],"max_gain":m["max_gain"]},indent=1))
    return 0 if not fail else 1

if __name__=="__main__":
    sys.exit(main())
