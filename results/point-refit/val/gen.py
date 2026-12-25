# Validation set for the point-buy calculator (Dec 2026): novel squads, their calculator prediction, head-to-head pairs and anchor re-rates.
# Writes val/squads/*.json, val/predictions.json and jobs/vanilla-val-*.txt (+ .ref = no pin: current SquadArena beta).
import json, math, os, copy, itertools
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
# novel squads: key -> (rows, extra member options, note). rows = (count, stats, level, armour, race)
N = {
 'stats40': ([(5,40,40,'medium','greenlander')], {}, 'stats between rungs'),
 'stats60-x3': ([(3,60,40,'medium','greenlander')], {}, 'stats between rungs, 3 heads'),
 'stats25-light': ([(5,25,40,'light','greenlander')], {}, 'gear blend zone'),
 's30-x10': ([(10,30,40,'medium','greenlander')], {}, 'size 10'),
 's20-x15': ([(15,20,40,'medium','greenlander')], {}, 'size 15'),
 's50-x3': ([(3,50,40,'medium','greenlander')], {}, 'size 3'),
 'warlord-rabble': ([(1,60,70,'heavy','greenlander'),(6,20,5,'none','greenlander')], {}, 'mixed: leader and rabble'),
 'elite-mix': ([(2,50,100,'medium','greenlander'),(3,20,40,'light','greenlander')], {}, 'mixed stats and kit'),
 'race-mix-30': ([(2,30,40,'medium','shek'),(2,30,40,'medium','hive_soldier'),(1,30,40,'medium','scorchlander')], {}, 'mixed races'),
 'shek-20': ([(5,20,40,'medium','shek')], {}, 'race factor away from stats 50'),
 'skeleton-20-x3': ([(3,20,40,'medium','skeleton')], {}, 'race factor away from stats 50'),
 'hive-soldier-40-light-x6': ([(6,40,40,'light','hive_soldier')], {}, 'race x light x stats 40'),
 'cannibal-30-junk-x8': ([(8,30,5,'none','cannibal')], {}, 'race x junk kit'),
 'sabre-30': ([(5,30,40,'medium','greenlander')], {'item':'Ringed Sabre'}, 'weapon class: sabre'),
 'heavy-axe-30': ([(5,30,40,'medium','greenlander')], {'item':'Fragment Axe'}, 'weapon class: heavy weapon'),
 'hacker-30': ([(5,30,40,'medium','greenlander')], {'item':'Long Cleaver'}, 'weapon class: hacker'),
 'blunt-30': ([(5,30,40,'medium','greenlander')], {'item':'2064-gamedata.base'}, 'weapon class: blunt (Iron Club)'),
 'naginata-30': ([(5,30,40,'medium','greenlander')], {'item':'52308-rebirth.mod'}, 'weapon class: polearm (Naginata)'),
 'nodachi-30': ([(5,30,40,'medium','greenlander')], {'item':'Nodachi'}, 'katana class, other blade'),
 'shoddy-30': ([(5,30,40,'medium','greenlander')], {'q':20}, 'armour quality 20 (Shoddy)'),
 'specialist-30': ([(5,30,40,'medium','greenlander')], {'q':80}, 'armour quality 80 (Specialist)'),
 'heavy-20': ([(5,20,40,'heavy','greenlander')], {}, 'heavy armour at stats 20 (unmeasured)'),
 'edge-20': ([(5,20,70,'medium','greenlander')], {}, 'weapon above level 40 at stats 20 (unmeasured)'),
}
# anchors: existing squad files re-rated on the current engine, with the calculator's prediction where the formula applies
A = {
 'lcv/low/medium-10.json': [(5,10,40,'medium','greenlander')], 'lcv/low/medium-20.json': [(5,20,40,'medium','greenlander')],
 'lcv/armour/medium-30.json': [(5,30,40,'medium','greenlander')], 'lcv/armour/medium-50.json': [(5,50,40,'medium','greenlander')],
 'lcv/armour/medium-70.json': [(2,70,40,'medium','greenlander')], 'lcv/armour/medium-50-x2.json': [(2,50,40,'medium','greenlander')],
 'lcv/armour/none-30.json': [(5,30,40,'none','greenlander')], 'lcv/armour/light-30.json': [(5,30,40,'light','greenlander')],
 'lcv/armour/heavy-30.json': [(5,30,40,'heavy','greenlander')], 'lcv/weapon/g1-rusted-junk-30.json': [(5,30,5,'medium','greenlander')],
 'lcv/weapon/g5-meitou-30.json': [(5,30,100,'medium','greenlander')], 'lcv/race/shek-50.json': [(5,50,40,'medium','shek')],
 'lcv/race/fogman-50.json': [(5,50,40,'medium','fogman')], 'lcv/race/scorchlander-50.json': [(5,50,40,'medium','scorchlander')],
 'lcv/skills/guard.json': [(8,15,40,'medium','greenlander')], 'lcv/skills/raiders.json': [(6,11,40,'light','greenlander')],
 'lcv/skills/watch.json': None, 'lcv/bench/samurai-conscripts-5.json': [(2,28,20,'medium','greenlander'),(2,28,20,'medium','scorchlander'),(1,28,20,'medium','shek')],
 'lcv/direct/drifters.json': None, 'lcv/direct/krals-chosen.json': None, 'factions/mercenaries.json': [(1,45,35,'heavy','greenlander'),(5,35,20,'heavy','greenlander')],
 'factions/dust-bandits.json': None,
}
OLD = {}  # measured points on 5078678 (lcv-values fit), filled from fit.json if present
os.makedirs(f'{H}/squads', exist_ok=True)
pred = {}
for k, (rows, opt, note) in N.items():
    mem = [member(*r, **opt) for r in rows]
    json.dump(dict(name=f'VAL {k}', members=mem), open(f'{H}/squads/{k}.json', 'w'), indent=1)
    pred[f'VAL {k}'] = dict(file=f'val/squads/{k}.json', points=round(points(rows)), heads=sum(r[0] for r in rows), note=note, kind='novel')
for f, rows in A.items():
    name = json.load(open(f'{ROOT}/{f}'))['name']
    pred[name] = dict(file=f, points=round(points(rows)) if rows else None, kind='anchor')
# head-to-head pairs: novel squads against each other and against anchors, nearest predicted points first, some deliberately uneven
pool = [(n, p) for n, p in pred.items() if p['points'] and p['kind'] == 'novel']
anc = [(n, p) for n, p in pred.items() if p['points'] and p['kind'] == 'anchor']
pairs, used = [], set()
for n, p in sorted(pool, key=lambda x: x[1]['points']):
    best = min((q for q in pool + anc if q[0] != n and (n, q[0]) not in used and (q[0], n) not in used),
               key=lambda q: abs(math.log(q[1]['points']/p['points'])))
    used.add((n, best[0])); pairs.append((n, best[0]))
uneven = [('VAL stats40','VAL s30-x10'),('VAL s50-x3','VAL stats25-light'),('VAL elite-mix','VAL shek-20'),('VAL warlord-rabble','VAL cannibal-30-junk-x8'),
          ('VAL sabre-30','VAL shoddy-30'),('VAL heavy-20','VAL edge-20')]
pairs += [u for u in uneven if u not in used and (u[1], u[0]) not in used]
for a, b in pairs:
    pa, pb = pred[a]['points'], pred[b]['points']
    pred.setdefault('_pairs', []).append(dict(a=a, b=b, pa=pa, pb=pb, calc=round(pa/(pa+pb), 3), bt=round(1/(1+(pb/pa)**5.7), 3)))
json.dump(pred, open(f'{H}/predictions.json', 'w'), indent=1)
# jobs: 23 novel rates + 22 anchor rates + pairs, spread over 12 workers
lines = [f"rate {p['file']} --fights 24" for n, p in pred.items() if n != '_pairs']
lines += [f"compare {pred[x['a']]['file']} {pred[x['b']]['file']} --fights 20" for x in pred['_pairs']]
W = 12
for i in range(W):
    j = f'{ROOT}/jobs/vanilla-val-{i+1:02d}'
    open(j+'.txt', 'w').write('\n'.join(lines[i::W])+'\n')
    if os.path.exists(j+'.ref'): os.remove(j+'.ref')
print(len(lines), 'lines;', len(pred['_pairs']), 'pairs')
for x in pred['_pairs']: print(x)
