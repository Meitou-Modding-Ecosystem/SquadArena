# Joint Bradley-Terry fit of results/lcv-values (docs: results/lcv-values/README.md). Reads fights.jsonl (Dust Bandit yardstick),
# fights-vets.jsonl (yardstick unit = squads/lcv/armour/medium-50.json) and heads.json (mean fighters per template roll); writes fit.json.
# Usage: python3 fit.py   (needs numpy, scipy)
import json, glob, re, math, sys, collections
import numpy as np
from scipy.optimize import minimize
import os
HERE=os.path.dirname(os.path.abspath(__file__))+'/../'
fights=[]; seen=set()
for f in [HERE+'fights.jsonl',HERE+'fights-vets.jsonl']:
    cap='vets' in f
    for line in open(f):
        d=json.loads(line)
        for s_ in d['sides']:
            if cap and 'yardstickCount' in s_: s_['unit']='medium50'
        if d['id'] in seen: continue
        seen.add(d['id']); fights.append(d)
# heads per template side from results
pat=re.compile(r'LCV (armour|weapon|race) (.+) s(\d+) x(\d+)')
heads0=json.load(open(HERE+'heads.json'))
names=sorted({s['name'] for d in fights for s in d['sides'] if 'yardstickCount' not in s})
GR={'Rusted Junk':'g1','Refitted Blade':'g2','Edge Type 1':'g4','Meitou':'g5'}
meta={}
for n in names:
    m=pat.match(n)
    if m:
        kind,val,t,sz=m.group(1),m.group(2),int(m.group(3)),int(m.group(4))
        bare=val.endswith(' no armour'); val=val.removesuffix(' no armour')  # weapon rung without armour (stats 10/20)
        meta[n]=dict(T=t,size=sz,grade=GR.get(val,'g3') if kind=='weapon' else 'g3',
                     armour=val if kind=='armour' else 'none' if bare else 'medium',race=val if kind=='race' else 'greenlander')
    else: meta[n]=dict(template=True)
# parameters
P=['logbeta','k','T10','T20','T30','T50','T70','g1','g2','g4','g5','none','light','heavy']
# Stats 10/20 squads get their own gear factors (gear counts for less at low skill): lo:none, lo:light, lo:g1
P+=['lo:none','lo:light','lo:g1']
races=sorted({m['race'] for m in meta.values() if 'race' in m and m['race']!='greenlander'})
P+=['r:'+r for r in races]
templ=[n for n in names if meta[n].get('template')]
P+=['t:'+n for n in templ]
idx={p:i for i,p in enumerate(P)}
free=[n for n in names if not meta[n].get('template')]
def lnR(x,n):
    m=meta[n]
    if m.get('template'): return x[idx['t:'+n]]
    v=x[idx['k']]*math.log(m['size'])+x[idx['T%d'%m['T']]]
    if m['grade']!='g3': v+=x[idx[m['grade']]]
    if m['armour']!='medium': v+=x[idx[m['armour']]]
    if m['race']!='greenlander': v+=x[idx['r:'+m['race']]]
    return v
def side_ln(x,s):
    if s.get('unit')=='medium50': return x[idx['k']]*math.log(5*s['yardstickCount'])+x[idx['T50']]
    return math.log(s['yardstickCount']) if 'yardstickCount' in s else lnR(x,s['name'])
# vectorised: each side is a sparse row over params plus a constant; yardstick unit sides use k*ln(5n)+T50
def side_row(s):
    r=np.zeros(len(P)); c=0.0
    if 'yardstickCount' in s:
        if s.get('unit')=='medium50': r[idx['k']]=math.log(5*s['yardstickCount']); r[idx['T50']]=1
        else: c=math.log(s['yardstickCount'])
        return r,c
    m=meta[s['name']]
    if m.get('template'): r[idx['t:'+s['name']]]=1; return r,c
    r[idx['k']]=math.log(m['size']); r[idx['T%d'%m['T']]]=1
    lo='lo:' if m['T']<=20 else ''
    if m['grade']!='g3': r[idx[lo+m['grade']]]=1
    if m['armour']!='medium': r[idx[lo+m['armour']]]=1
    if m['race']!='greenlander': r[idx['r:'+m['race']]]=1
    return r,c
D=[];Cc=[];Y=[]
for d in fights:
    (ra,ca),(rb,cb)=side_row(d['sides'][0]),side_row(d['sides'][1])
    D.append(ra-rb); Cc.append(ca-cb); w=d['winner']; Y.append(1.0 if w==0 else 0.0 if w==1 else 0.5)
D=np.array(D); Cc=np.array(Cc); Y=np.array(Y)
def nll(x):
    b=math.exp(x[0]); z=np.clip(b*(D@x+Cc),-30,30)
    lp=-np.logaddexp(0,-z); lq=-np.logaddexp(0,z)
    return float(-(Y*lp+(1-Y)*lq).sum()+0.01*np.sum(x[2:]**2))
x0=np.zeros(len(P)); x0[0]=math.log(1.3); x0[1]=1; x0[idx['T10']]=-0.6; x0[idx['T20']]=0; x0[idx['T30']]=0.6; x0[idx['T50']]=1.6; x0[idx['T70']]=2.4
for n in templ: x0[idx['t:'+n]]=2.5
res=minimize(nll,x0,method='L-BFGS-B',options={'maxiter':5000})
x=res.x
# Laplace standard errors via numeric Hessian diag (approx)
from scipy.optimize import approx_fprime
def se(i):
    h=1e-3; e=np.zeros(len(x)); e[i]=h
    d2=(nll(x+e)-2*nll(x)+nll(x-e))/h/h
    return 1/math.sqrt(d2) if d2>0 else float('nan')
out={'fights':len(fights),'beta':math.exp(x[0]),'params':{p:(float(x[i]),se(i)) for i,p in enumerate(P)},
     'heads':heads0, 'nll':res.fun}
json.dump(out,open(HERE+'fit.json','w'),indent=1)
print(len(fights),'fights beta',round(out['beta'],2),'k',round(x[1],2))
for p in P: print(p, round(out['params'][p][0],3), '+-', round(out['params'][p][1],3))
