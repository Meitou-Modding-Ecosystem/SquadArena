# Template members' combat stats, race, weapon grade (their 'weapon level' maker's mean model level) and an armour score
# (per slot, the chance-weighted mean armour class 1-3 of the listed clothing, summed over slots), from the base game files.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fcs_reader import load
_K = os.environ['KENSHI_PATH'] + '/data/'
db = load([_K + n for n in ('gamedata.base', 'Newwworld.mod', 'Dialogue.mod', 'rebirth.mod')])
ARM_TYPE=db['2122-gamedata.base']['type']
def maker_level(mid):
    m=db.get(mid); 
    if not m: return None
    lv=[v for t,v,_,_ in m['refs'].get('weapon models',[]) if v>0]
    return sum(lv)/len(lv) if lv else None
def armour_score(clothing):
    slots={}
    for t,v0,v1,_ in clothing:
        it=db.get(t)
        if not it or it['type']!=ARM_TYPE: continue
        cls=it['int'].get('class',0); slot=it['int'].get('slot',-1)
        if slot not in (3,5,8,6,7,2,4,1,0): pass
        p=min(max(v1,0),100)/100 if v1 else 1.0
        slots.setdefault(slot,[]).append((cls,p))
    score=0
    for s,l in slots.items():
        w=sum(p for c,p in l) or 1
        score+=sum(c*p for c,p in l)/max(w,1.0)
    return score, slots
def set_score(ids):
    return armour_score([(i,1,100,0) for i in ids])[0]
def char_features(cid):
    c=db.get(cid)
    if not c: return None
    race=[t for t,*_ in c['refs'].get('race',[])]
    wl=[t for t,*_ in c['refs'].get('weapon level',[])]
    return dict(id=cid,name=c['name'],cs=c['int'].get('combat stats'),race=race[0] if race else '17-gamedata.quack',
                wlevel=maker_level(wl[0]) if wl else None, armour=armour_score(c['refs'].get('clothing',[]))[0])
def entry_count(v0,v1):
    if v0<=0 and v1<=0: return 0
    if v1 in (0,100) or v1<v0: return v0
    return max(1,(v0+v1)/2)
def members(tid):
    t=db[tid]; out=[]
    for t2,v0,v1,_ in t['refs'].get('leader',[]): out.append((t2,1))
    for k in ('squad','squad2','animals','animals2'):
        for t2,v0,v1,_ in t['refs'].get(k,[]): out.append((t2,entry_count(v0,v1)))
    ch=t['refs'].get('choosefrom list',[])
    if ch:
        mn=t['int'].get('num random chars',0); mx=max(mn,t['int'].get('num random chars max',0)); picks=(mn+mx)/2
        tot=sum((100 if v0==0 else max(0,v0)) for _,v0,_,_ in ch)
        if picks>0 and tot>0:
            for t2,v0,_,_ in ch: out.append((t2,picks*(100 if v0==0 else max(0,v0))/tot))
    return [(m,n) for m,n in out if n>0]
