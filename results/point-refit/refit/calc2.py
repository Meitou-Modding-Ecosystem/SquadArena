# The refitted calculator formula (fit-all.json), as published: points for a list of (count, stats, level, cls, armour, q, race, strength).
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(H+'/fit-all.json'))['params']
def blendw(s): return min(max((s-20)/10, 0), 1)
def tier(s):
    kn = [10,20,30,50,70]; s = min(max(s,10),70)
    for a,b in zip(kn,kn[1:]):
        if a <= s <= b: t=(s-a)/(b-a); return math.exp((1-t)*P[f'T{a}']+t*P[f'T{b}'])
def gear(lvl, s, l, cls, arm, q, race, st):
    x = 0
    if cls != 'katana': x += P[f'{lvl}:{cls}']
    g = [(5,'g5'),(25,'g25'),(40,None),(70,'g70'),(100,'g100')]; l = min(max(l,5),100)
    for (a,pa),(b,pb) in zip(g,g[1:]):
        if a <= l <= b: t=(l-a)/(b-a); x += (P[f'{lvl}:{pa}'] if pa else 0)*(1-t)+(P[f'{lvl}:{pb}'] if pb else 0)*t; break
    if arm != 'medium': x += P[f'{lvl}:a:{arm}']
    if arm != 'none': x += P[f'{lvl}:q']*(q-50)/50
    if race != 'greenlander': x += P.get(f'{lvl}:r:{race}', 0)
    return x
def value(s, l=40, cls='katana', arm='medium', q=50, race='greenlander', st=None):
    st = s if st is None else st; h = blendw(s)
    x = math.log(tier(s)) + (1-h)*gear('lo', s, l, cls, arm, q, race, st) + h*gear('hi', s, l, cls, arm, q, race, st)
    if cls in ('heavy','blunt'): x += P['str']*(st-s)/30
    return math.exp(x)
def points(rows):  # rows: dicts with c and value() kwargs
    n = sum(r['c'] for r in rows); p = P['p']
    m = (sum(r['c']*value(**{k:v for k,v in r.items() if k!='c'})**p for r in rows)/n)**(1/p)
    return 5*m*(min(n,5)/5)**P['k1']*(max(n,5)/5)**P['k2']
if __name__ == '__main__':
    print('beta', json.load(open(H+'/fit-all.json'))['beta'])
    g50 = points([dict(c=5, s=50)])
    for k,v in P.items():
        if k.startswith('f:'): print(k, round(math.exp(v)*100), 'x vs greenlander s50 5-man:', round(math.exp(v)*100/g50,2))
    R = {'Workers (5, stats 8, junk, none)': [dict(c=5,s=8,l=5,arm='none')],
         'Weak caravan': [dict(c=3,s=26,arm='light')], 'City raiders': [dict(c=6,s=11,arm='light')],
         'City guard': [dict(c=8,s=15)], 'Leader retinue': [dict(c=6,s=29)],
         'Merc patrol': [dict(c=1,s=45,l=35,arm='heavy'),dict(c=5,s=35,l=20,arm='heavy')],
         'Conscripts': [dict(c=2,s=28,l=20,cls='polearm'),dict(c=2,s=28,l=20,cls='polearm',race='scorchlander'),dict(c=1,s=28,l=20,cls='polearm',race='shek')]}
    for k,r in R.items(): print(k, round(points(r)))
