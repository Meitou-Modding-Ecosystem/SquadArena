# Validation analysis: per-squad DB ratings on the current engine vs the calculator, head-to-head pairs vs calculator odds.
import json, glob, math, os, sys
import numpy as np
from scipy.optimize import minimize
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H)
pred=json.load(open(H+'/predictions.json')); pairs=pred.pop('_pairs')
fights=[]; seen=set()
for f in sorted(glob.glob(ROOT+'/results/vanilla-val-*/fights.jsonl')):
    vets=f.endswith('vanilla-val-13/fights.jsonl')
    for line in open(f):
        d=json.loads(line)
        if d['id']+f in seen: continue
        seen.add(d['id']+f)
        for s in d['sides']:
            if 'yardstickCount' in s and vets: s['unit']='m50'
        fights.append(d)
names=sorted({s['name'] for d in fights for s in d['sides'] if 'yardstickCount' not in s})
K=1.279  # size exponent for the vets yardstick (n copies of medium-50 = n^k x medium-50)
M50='LCV armour medium s50 x5'
idx={n:i+1 for i,n in enumerate(names)}  # x[0]=log beta
def row(s):
    r=np.zeros(len(names)+1); c=0.0
    if 'yardstickCount' in s:
        if s.get('unit')=='m50': r[idx[M50]]=1; c=K*math.log(s['yardstickCount'])
        else: c=math.log(s['yardstickCount'])
    else: r[idx[s['name']]]=1
    return r,c
D=[];C=[];Y=[]
for d in fights:
    if d['winner'] not in (0,1): continue
    (ra,ca),(rb,cb)=row(d['sides'][0]),row(d['sides'][1])
    D.append(ra-rb); C.append(ca-cb); Y.append(1.0 if d['winner']==0 else 0.0)
D=np.array(D);C=np.array(C);Y=np.array(Y)
def nll(x,fixb=None):
    b=fixb if fixb else math.exp(x[0]); z=np.clip(b*(D@x+C),-30,30)  # D[:,0] is 0
    return float(np.sum(np.logaddexp(0,-z)*Y+np.logaddexp(0,z)*(1-Y)))+0.001*np.sum(x[1:]**2)
x0=np.zeros(len(names)+1); x0[0]=math.log(5); x0[1:]=3
res=minimize(nll,x0,method='L-BFGS-B'); x=res.x; beta=math.exp(x[0])
def se(i):
    h=1e-3; e=np.zeros(len(x)); e[i]=h; d2=(nll(x+e)-2*nll(x)+nll(x-e))/h/h
    return 1/math.sqrt(d2) if d2>0 else float('nan')
# beta from head-to-head fights only (both sides named), ratings fixed
hh=[i for i,d in enumerate([d for d in fights if d['winner'] in (0,1)]) if all('yardstickCount' not in s for s in d['sides'])]
def nll_hh(lb):
    b=math.exp(lb[0]); z=np.clip(b*(D[hh]@x+C[hh]),-30,30); y=Y[hh]
    return float(np.sum(np.logaddexp(0,-z)*y+np.logaddexp(0,z)*(1-y)))
bhh=math.exp(minimize(nll_hh,[math.log(5)]).x[0])
# also beta=1 likelihood for comparison of odds rule
out={'fights':len(Y),'beta':beta,'beta_head_to_head':bhh,'squads':{}}
errs=[];rows=[]
for n in names:
    i=idx[n]; R=math.exp(x[i])*100; s=se(i)
    p=pred.get(n,{}).get('points'); kind=pred.get(n,{}).get('kind','?')
    nf=int(np.sum(D[:,i]!=0))
    e=math.log(R/p) if p else None
    if e is not None and kind=='novel': errs.append(e)
    out['squads'][n]=dict(measured=round(R),lo90=round(R*math.exp(-1.645*s)),hi90=round(R*math.exp(1.645*s)),calc=p,ratio=round(R/p,2) if p else None,kind=kind,fights=nf)
    rows.append((kind,n,round(R),out['squads'][n]['lo90'],out['squads'][n]['hi90'],p,out['squads'][n]['ratio'],nf))
for r in sorted(rows): print(*r,sep='\t')
e=np.array(errs); out['novel_log_error']=dict(n=len(e),mean=float(e.mean()),sd=float(e.std()),rms=float(math.sqrt((e**2).mean())),
   within25=int(np.sum(abs(e)<math.log(1.25))),within50=int(np.sum(abs(e)<math.log(1.5))))
print('beta',round(beta,2),'beta h2h',round(bhh,2),'novel',out['novel_log_error'])
# pairs
fl=[d for d in fights if all('yardstickCount' not in s for s in d['sides'])]
pout=[];sc=dict(calc=0,bt=0,meas=0,base=0)
for p in pairs:
    w=n_=0
    for d in fl:
        a,b=d['sides'][0]['name'],d['sides'][1]['name']
        if {a,b}!={p['a'],p['b']}: continue
        n_+=1
        if d['winner'] in (0,1) and d['sides'][d['winner']]['name']==p['a']: w+=1
        elif d['winner'] not in (0,1): w+=0.5
    if not n_: continue
    ra=out['squads'].get(p['a'],{}).get('measured'); rb=out['squads'].get(p['b'],{}).get('measured')
    pm=1/(1+(rb/ra)**beta) if ra and rb else None
    act=w/n_
    for k,q in (('calc',p['calc']),('bt',p['bt']),('meas',pm),('base',0.5)):
        if q is not None: sc[k]+=n_*(act-q)**2
    pout.append(dict(a=p['a'],b=p['b'],pa=p['pa'],pb=p['pb'],fights=n_,actual=round(act,2),calc=p['calc'],bt=p['bt'],from_measured=round(pm,2) if pm else None))
    print(p['a'],'|',p['b'],p['pa'],p['pb'],n_,round(act,2),p['calc'],p['bt'],round(pm,2) if pm else None,sep='\t')
N=sum(q['fights'] for q in pout)
out['pairs']=pout; out['pair_brier']={k:v/N for k,v in sc.items()}; out['pair_fights']=N
print('brier',{k:round(v/N,3) for k,v in sc.items()},N)
json.dump(out,open(H+'/analysis.json','w'),indent=1)
