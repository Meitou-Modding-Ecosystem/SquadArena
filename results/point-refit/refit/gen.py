# Refit set for the point calculator on Meitou 0.47 (Dec 2026): fit squads (weapon classes, size curve, races at low stats, armour
# quality, low-stat weapon grades, mixed squads, every ladder rung re-rated) and a held-out set of random squads the fit never sees.
# Writes refit/squads/*.json, refit/plan.json and jobs/vanilla-refit-NN.txt (Dust Bandit yardstick) / -vNN (vets yardstick).
import json, math, os, copy, random
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H)
TIERS = [(10,177),(20,270),(30,507),(50,1158),(70,2233)]
WHI = [(5,.65),(25,.73),(40,1),(70,1.34),(100,1.64)]; WLO = [(5,.82),(40,1)]
AHI = dict(medium=1, light=.76, none=.67, heavy=.66); ALO = dict(medium=1, light=.85, none=.82, heavy=.66)
RACE = dict(greenlander=(None,1), skeleton=('17946-stick_people.mod',3.24), soldierbot=('57782-Newwworld.mod',2.65),
            shek=('5276-chareditor.mod',1.19), hive_soldier=('18961-gamedata.base',1.07), cannibal=('2603-gamedata.base',.95),
            scorchlander=('18019-gamedata.base',.93), hive_worker=('18960-gamedata.base',.82), fogman=('42027-rebirth.mod',.55))
def loglerp(tab, x):
    i = len(tab)-2 if x >= tab[-1][0] else 0
    while x < tab[-1][0] and i < len(tab)-2 and x > tab[i+1][0]: i += 1
    (a,pa),(b,pb) = tab[i], tab[i+1]; return pa*(pb/pa)**((x-a)/(b-a))
def clamp(tab, x): return loglerp(tab, min(tab[-1][0], max(tab[0][0], x)))
def blend(s, lo, hi):
    if s <= 20: return lo
    if s >= 30: return hi
    t = (s-20)/10; return lo**(1-t)*hi**t
def weapon(s, l): hi = clamp(WHI, l); return blend(s, clamp(WLO, l) if l <= 40 else hi, hi)
def value(s, l, a, r): return loglerp(TIERS, s)*weapon(s, l)*blend(s, ALO[a], AHI[a])*RACE[r][1]
def points(rows):  # rows: (count, stats, level, armour, race)
    n = sum(r[0] for r in rows); vbar = sum(r[0]*value(*r[1:5]) for r in rows)/n; return 5*vbar*(n/5)**1.30
# kit
MAKER = {5:('912-gamedata.base','913-gamedata.base'), 15:('917-gamedata.base','918-gamedata.base'), 25:('917-gamedata.base','926-gamedata.base'),
         40:('1057-gamedata.base','1060-gamedata.base'), 70:('1070-gamedata.base','1068-gamedata.base'), 100:None}
ARM = dict(none=[], light=['1169-gamedata.base','1394-gamedata.base'], medium=['544-gamedata.base','2283-gamedata.base','1393-gamedata.base'],
           heavy=['544-gamedata.base','2122-gamedata.base','2145-gamedata.base','2150-gamedata.base','549-gamedata.base'])
STATS = ["strength","toughness","dexterity","melee attack","melee defence","dodge","athletics","katanas","sabres","hackers","heavy weapons","blunt","polearms","martial arts"]
meitou = json.load(open(f'{ROOT}/lcv/weapon/g5-meitou-30.json'))['members'][0]['gear'][0]
def member(c, s, l, a, r, item='Katana', q=50):
    w = copy.deepcopy(meitou) if l == 100 else dict(item=item, maker=MAKER[l][0], model=MAKER[l][1], level=l)
    w['item'] = item
    m = dict(character='510-gamedata.base', race=RACE[r][0] or '17-gamedata.quack', count=c,
             gear=[w]+[dict(item=i, quality=q) for i in ARM[a]], stats={k: s for k in STATS})
    return m
RACE.update(scorchlander=('18019-gamedata.base',.93))
CLS = dict(katana='Katana', sabre='Ringed Sabre', hacker='Long Cleaver', heavy='Fragment Axe', blunt='2064-gamedata.base', polearm='52308-rebirth.mod')
def mem(c, s, l=40, a='medium', r='greenlander', cls='katana', q=50, strength=None):
    m = member(c, s, l, a, r, item=CLS[cls], q=q)
    if strength: m['stats']['strength'] = strength
    return m
def est(rows):  # rough current-engine points for routing: calculator x0.8 at stats 30 and below
    p = points([(r[0], r[1], r[2], r[3], r[4]) for r in rows]); s = sum(r[0]*r[1] for r in rows)/sum(r[0] for r in rows)
    return p*(0.8 if s <= 30 else 1.0)
S = {}  # key -> (rows: (count, stats, level, armour, race, cls, q, strength), tag)
def add(k, rows, tag): S[k] = ([tuple(r)+(('katana',50,None)[len(r)-5:] if len(r) < 8 else ()) for r in rows], tag)
for cls in CLS:
    for s in (30, 50): add(f'cls-{cls}-{s}', [(5,s,40,'medium','greenlander',cls)], 'class')
for cls in ('sabre','heavy','blunt','polearm','hacker'): add(f'cls-{cls}-20', [(5,20,40,'medium','greenlander',cls)], 'class')
for cls in ('heavy','blunt'): add(f'cls-{cls}-30-str60', [(5,30,40,'medium','greenlander',cls,50,60)], 'strength')
for n in (3,8,10,15,20): add(f'size-20-x{n}', [(n,20,40,'medium','greenlander')], 'size')
for n in (3,8,15): add(f'size-30-x{n}', [(n,30,40,'medium','greenlander')], 'size')
for n in (8,10): add(f'size-50-x{n}', [(n,50,40,'medium','greenlander')], 'size')
for r in ('skeleton','shek','hive_soldier','cannibal','scorchlander','fogman','soldierbot'): add(f'race-{r}-20', [(5,20,40,'medium',r)], 'race')
for r in ('skeleton','shek','fogman'): add(f'race-{r}-30', [(5,30,40,'medium',r)], 'race')
for s, q in ((20,20),(20,80),(30,95),(50,20),(50,80)): add(f'q{q}-medium-{s}', [(5,s,40,'medium','greenlander','katana',q)], 'quality')
for a in ('heavy','light'): add(f'q80-{a}-30', [(5,30,40,a,'greenlander','katana',80)], 'quality')
for l in (25,100): add(f'grade{l}-20', [(5,20,l,'medium','greenlander')], 'grade')
add('mix-leader60-4x20', [(1,60,70,'heavy','greenlander'),(4,20,40,'medium','greenlander')], 'mixed')
add('mix-2x50-6x10', [(2,50,40,'medium','greenlander'),(6,10,40,'light','greenlander')], 'mixed')
add('mix-70-9x15', [(1,70,70,'medium','greenlander'),(9,15,25,'none','greenlander')], 'mixed')
# held out: random squads, never fitted
rng = random.Random(20261225); races = ['greenlander']*4+['shek','hive_soldier','scorchlander','cannibal','skeleton','hive_worker']
for i in range(18):
    rows = []
    for _ in range(rng.choice((1,1,1,2))):
        rows.append((rng.randint(2,8), rng.randint(15,55), rng.choice((5,25,40,40,70)), rng.choice(('none','light','medium','medium','heavy')),
                     rng.choice(races), rng.choice(list(CLS)), rng.choice((20,50,50,80)), None))
    add(f'hold-{i+1:02d}', rows, 'holdout')
os.makedirs(f'{H}/squads', exist_ok=True)
plan = {}
for k, (rows, tag) in S.items():
    json.dump(dict(name=f'RF {k}', members=[mem(*r) for r in rows]), open(f'{H}/squads/{k}.json','w'), indent=1)
    plan[f'RF {k}'] = dict(file=f'refit/squads/{k}.json', tag=tag, rows=rows, calc=round(points([r[:5] for r in rows])), est=round(est(rows)))
# ladder rungs re-rated on the current engine
for d in ('armour','weapon','race','low'):
    for f in sorted(os.listdir(f'{ROOT}/lcv/{d}')):
        sq = json.load(open(f'{ROOT}/lcv/{d}/{f}')); n = sum(m.get('count',1) for m in sq['members']); s = sq['members'][0]['stats']['melee attack']
        mult = 3.2 if 'skeleton' in f else 2.7 if 'soldierbot' in f else 1.5 if 'meitou' in f else 1.3 if 'edge' in f else 1
        plan[sq['name']] = dict(file=f'lcv/{d}/{f}', tag='ladder', est=round(est([(n,s,40,'medium','greenlander')])*mult))
# holdout head-to-heads: nearest estimate pairs
hold = sorted([k for k in plan if plan[k]['tag']=='holdout'], key=lambda k: plan[k]['est'])
pairs = [(hold[i], hold[i+1]) for i in range(0, len(hold)-1, 2)]
plan['_pairs'] = pairs
json.dump(plan, open(f'{H}/plan.json','w'), indent=1)
db = [f"rate {p['file']} --fights 24" for k,p in plan.items() if k!='_pairs' and p['est'] <= 4500]
vets = [f"rate {p['file']} --fights 16" for k,p in plan.items() if k!='_pairs' and p['est'] > 4500]
db += [f"compare {plan[a]['file']} {plan[b]['file']} --fights 20" for a,b in pairs]
W, V = 16, 6
for i in range(W): open(f'{ROOT}/jobs/vanilla-refit-{i+1:02d}.txt','w').write('\n'.join(db[i::W])+'\n')
for i in range(V): open(f'{ROOT}/jobs/vanilla-refit-v{i+1}.txt','w').write('yardstick lcv/armour/medium-50.json\n'+'\n'.join(vets[i::V])+'\n')
print(len(db),'db lines',len(vets),'vets lines')
for k,p in plan.items():
    if k!='_pairs' and p['tag']=='holdout': print(k,p['est'],p['rows'])
