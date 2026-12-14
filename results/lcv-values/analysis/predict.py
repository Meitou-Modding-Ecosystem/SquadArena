# The fitted factors applied to a template's members (per head, 5-man squad scale, before calibration).
import json, math, sys
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from features import members, char_features, db
F=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../fit.json')); p={k:v[0] for k,v in F['params'].items()}; se={k:v[1] for k,v in F['params'].items()}
k=p['k']
def pph_tier(T): return 100*math.exp(k*math.log(5)+p['T%d'%T])/5
def interp(x, xs, ys):
    if x<=xs[0]: i=0
    elif x>=xs[-1]: i=len(xs)-2
    else: i=max(j for j in range(len(xs)-1) if xs[j]<=x)
    return ys[i]+(ys[i+1]-ys[i])*(x-xs[i])/(xs[i+1]-xs[i])
TS=[30,50,70]; LT=[math.log(pph_tier(t)) for t in TS]
GL=[5,25,40,70,100]; GY=[p['g1'],p['g2'],0,p['g4'],p['g5']]
AS=[0,2,5,14]; AY=[p['none'],p['light'],0,p['heavy']]
RACE={"17-gamedata.quack":"greenlander","18019-gamedata.base":"scorchlander","5276-chareditor.mod":"shek","5346-stick_people.mod":"hive-prince",
 "18961-gamedata.base":"hive-soldier","18960-gamedata.base":"hive-worker","57771-Newwworld.mod":"south-hive-soldier","17946-stick_people.mod":"skeleton",
 "57782-Newwworld.mod":"soldierbot","42027-rebirth.mod":"fogman","2603-gamedata.base":"cannibal"}
def lnr(race): n=RACE.get(race); return p.get('r:'+n,0) if n and n!='greenlander' else 0
def clampG(x): return min(max(x,5),100)
def predict(tid, parts=False):
    tot=w=0; rows=[]
    for m,n in members(tid):
        c=char_features(m)
        if not c or c['cs'] is None: continue
        if db[m]['type']!=db['510-gamedata.base']['type']: continue  # people only
        l=interp(c['cs'],TS,LT); g=interp(clampG(c['wlevel'] or 40),GL,GY); a=interp(min(c['armour'],14),AS,AY); r=lnr(c['race'])
        v=math.exp(l+g+a+r); tot+=n*v; w+=n; rows.append((c['name'],n,c['cs'],c['wlevel'],round(c['armour'],1),RACE.get(c['race'],c['race']),round(v)))
    return (tot/w if w else None), rows
