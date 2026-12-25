# Refit of the point calculator on the current engine (Meitou 0.47). Fits a per-head value model to every fight in results/vanilla-val-*
# and results/vanilla-refit-* except those with a held-out squad, then scores the held-out squads and pairs. Writes refit/fit.json.
# Per head: ln v = T(stats) + class + grade + armour + quality + race + strength, each gear/race term blended low (stats<=20) to high (>=30).
# Squad: points = 5 * M_p(v) * (min(n,5)/5)^k1 * (max(n,5)/5)^k2, M_p = power mean over heads. Odds: R_A^b / (R_A^b + R_B^b).
import json, glob, math, os, sys
import numpy as np
from scipy.optimize import minimize
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H)
plan = json.load(open(H+'/plan.json')); hold_pairs = plan.pop('_pairs')
HOLD = set() if os.environ.get('FIT_ALL') else {k for k, v in plan.items() if v['tag'] == 'holdout'}
# ---- squads: name -> members (count, s, strength, cls, level, armour, q, race)
CLS = {'Katana':'katana','Nodachi':'katana','Ringed Sabre':'sabre','Long Cleaver':'hacker','Fragment Axe':'heavy','2064-gamedata.base':'blunt','52308-rebirth.mod':'polearm'}
ARMSET = {(): 'none', ('1169-gamedata.base','1394-gamedata.base'): 'light'}
RACE = {'17-gamedata.quack':'greenlander','17946-stick_people.mod':'skeleton','57782-Newwworld.mod':'soldierbot','5276-chareditor.mod':'shek',
        '18961-gamedata.base':'hive_soldier','2603-gamedata.base':'cannibal','18019-gamedata.base':'scorchlander','18960-gamedata.base':'hive_worker',
        '42027-rebirth.mod':'fogman'}
def armour(items):
    t = tuple(i['item'] for i in items)
    if t in ARMSET: return ARMSET[t]
    return 'heavy' if '2122-gamedata.base' in t else 'medium'
def parse(f):
    d = json.load(open(f)); out = []
    for m in d['members']:
        w = m['gear'][0]; arm = m['gear'][1:]
        if w['item'] not in CLS or m.get('race', '17-gamedata.quack') not in RACE or 'level' not in w: return d['name'], None
        q = arm[0]['quality'] if arm else 50
        out.append((m.get('count', 1), m['stats']['melee attack'], m['stats']['strength'], CLS[w['item']], w['level'], armour(arm), q, RACE[m.get('race','17-gamedata.quack')]))
    return d['name'], out
SQ = {}
for f in glob.glob(ROOT+'/refit/squads/*.json')+glob.glob(ROOT+'/val/squads/*.json')+glob.glob(ROOT+'/lcv/*/*.json')+glob.glob(ROOT+'/factions/*.json'):
    try: n, mem = parse(f)
    except Exception: continue
    SQ.setdefault(n, mem)
# ---- fights
fights = []
for f in sorted(glob.glob(ROOT+'/results/vanilla-val-*/fights.jsonl')+glob.glob(ROOT+'/results/vanilla-refit-*/fights.jsonl')):
    vets = '/vanilla-val-13/' in f or '/vanilla-refit-v' in f
    seen = set()
    for line in open(f):
        d = json.loads(line)
        if d['id'] in seen or d['winner'] not in (0, 1): continue
        seen.add(d['id'])
        for s in d['sides']:
            if 'yardstickCount' in s and vets: s['unit'] = 'm50'
        fights.append(d)
def names(d): return [s['name'] for s in d['sides'] if 'yardstickCount' not in s]
fit_f = [d for d in fights if not any(n in HOLD for n in names(d))]
hold_f = [d for d in fights if any(n in HOLD for n in names(d))]
# ---- parameters
RACES = ['skeleton','soldierbot','shek','hive_soldier','cannibal','scorchlander','hive_worker','fogman']
P = ['lb','k1','k2','p'] + ['T10','T20','T30','T50','T70']
for lvl in ('lo','hi'):
    P += [f'{lvl}:{c}' for c in ('sabre','hacker','heavy','blunt','polearm')]
    P += [f'{lvl}:g5',f'{lvl}:g25',f'{lvl}:g70',f'{lvl}:g100',f'{lvl}:a:none',f'{lvl}:a:light',f'{lvl}:a:heavy',f'{lvl}:q']
    P += [f'{lvl}:r:{r}' for r in RACES]
P += ['str']
idx = {p: i for i, p in enumerate(P)}
M50 = [(5, 50, 50, 'katana', 40, 'medium', 50, 'greenlander')]
def head_row(m):
    c, s, st, cls, lv, arm, q, race = m; r = np.zeros(len(P))
    kn = [10, 20, 30, 50, 70]; sc = min(max(s, 10), 70)
    for a, b in zip(kn, kn[1:]):
        if a <= sc <= b: t = (sc-a)/(b-a); r[idx[f'T{a}']] += 1-t; r[idx[f'T{b}']] += t; break
    if s < 10: r[idx['T10']] += 0; r[idx['T10']] -= 0  # below 10 clamps
    hi = min(max((s-20)/10, 0), 1)
    for lvl, w in (('lo', 1-hi), ('hi', hi)):
        if w == 0: continue
        if cls != 'katana': r[idx[f'{lvl}:{cls}']] += w
        # weapon grade: piecewise linear in maker level through 5, 25, 40 (=0), 70, 100
        g = [(5, 'g5'), (25, 'g25'), (40, None), (70, 'g70'), (100, 'g100')]
        for (a, pa), (b, pb) in zip(g, g[1:]):
            if a <= lv <= b:
                t = (lv-a)/(b-a)
                if pa: r[idx[f'{lvl}:{pa}']] += w*(1-t)
                if pb: r[idx[f'{lvl}:{pb}']] += w*t
                break
        if arm != 'medium': r[idx[f'{lvl}:a:{arm}']] += w
        if arm != 'none': r[idx[f'{lvl}:q']] += w*(q-50)/50
        if race != 'greenlander': r[idx[f'{lvl}:r:{race}']] += w
    if cls in ('heavy', 'blunt'): r[idx['str']] += (st-s)/30
    return r
# member matrix
free = sorted({n for d in fights for n in names(d) if SQ.get(n) is None})
P += ['f:'+n for n in free]; idx.update({'f:'+n: len(idx)+i for i, n in enumerate(free)})
def pad(r): return np.concatenate([r, np.zeros(len(P)-len(r))])
modeled = sorted(n for n in SQ if SQ[n])
rows, cnt, owner = [], [], []
for j, n in enumerate(modeled+['__m50']):
    for m in (SQ[n] if n != '__m50' else M50): rows.append(pad(head_row(m))); cnt.append(m[0]); owner.append(j)
Fm = np.array(rows); cnt = np.array(cnt, float); owner = np.array(owner)
NS = len(modeled)+1; heads = np.bincount(owner, cnt, NS)
sid = {n: j for j, n in enumerate(modeled)}
def squad_lnR(x):
    lv = Fm@x; p = x[idx['p']]; p = p if abs(p) > 1e-3 else 1e-3
    a = np.log(cnt)+p*lv; mx = np.full(NS, -1e9); np.maximum.at(mx, owner, a)
    s = np.bincount(owner, np.exp(a-mx[owner]), NS); lm = (np.log(s)+mx-np.log(heads))/p
    return math.log(5)-math.log(100)+lm+x[idx['k1']]*np.log(np.minimum(heads,5)/5)+x[idx['k2']]*np.log(np.maximum(heads,5)/5)  # DB units
def side(x, s, L):
    if 'yardstickCount' in s:
        if s.get('unit') == 'm50': return L[-1]+x[idx['k2']]*math.log(s['yardstickCount'])
        return math.log(s['yardstickCount'])
    n = s['name']
    return L[sid[n]] if n in sid else x[idx['f:'+n]]
def nll(x, F, reg=0.02):
    L = squad_lnR(x); b = math.exp(x[0]); z = np.array([side(x, d['sides'][0], L)-side(x, d['sides'][1], L) for d in F])*b
    y = np.array([1.0 if d['winner'] == 0 else 0.0 for d in F])
    ll = np.sum(np.logaddexp(0, -z)*y+np.logaddexp(0, z)*(1-y))
    g = np.array([0 if (p in ('lb','k1','k2','p') or p.startswith('T') or p.startswith('f:')) else 1 for p in P])
    return ll+reg*np.sum((x*g)**2)
x0 = np.zeros(len(P)); x0[0] = math.log(7); x0[idx['k1']] = 1.3; x0[idx['k2']] = 1.2; x0[idx['p']] = 1
for t, v in zip(['T10','T20','T30','T50','T70'], [177,270,507,1158,2233]): x0[idx[t]] = math.log(v)
for n in free: x0[idx['f:'+n]] = math.log(20)
if __name__ == '__main__':
    res = minimize(nll, x0, args=(fit_f,), method='L-BFGS-B', options={'maxiter': 3000, 'maxfun': 400000})
    x = res.x; L = squad_lnR(x); beta = math.exp(x[0])
    print(len(fit_f), 'fit fights', len(hold_f), 'held-out fights', 'beta', round(beta, 2), res.message)
    for p in P:
        if not p.startswith('f:'): print(f'{p:>16} {x[idx[p]]: .3f}  x{math.exp(x[idx[p]]):.2f}')
    # held-out: measure each holdout squad from its fights with the model fixed, compare with prediction
    out = {'fights_fit': len(fit_f), 'fights_holdout': len(hold_f), 'beta': beta, 'params': {p: float(x[idx[p]]) for p in P}, 'holdout': {}}
    from scipy.optimize import minimize_scalar
    errs = []
    for n in sorted(HOLD):
        F = [d for d in hold_f if n in names(d) and all(m == n or m not in HOLD for m in names(d))]
        if not F: continue
        def f1(v):
            L2 = L.copy(); L2[sid[n]] = v; z = []
            for d in F: z.append(side(x, d['sides'][0], L2)-side(x, d['sides'][1], L2))
            z = np.array(z)*beta; y = np.array([1.0 if d['winner'] == 0 else 0.0 for d in F])
            return float(np.sum(np.logaddexp(0, -z)*y+np.logaddexp(0, z)*(1-y)))
        r = minimize_scalar(f1, bounds=(-3, 7), method='bounded'); m, pr = math.exp(r.x)*100, math.exp(L[sid[n]])*100
        errs.append(math.log(m/pr)); out['holdout'][n] = dict(measured=round(m), predicted=round(pr), old_calc=plan[n]['calc'], fights=len(F))
        print(n, round(m), round(pr), plan[n]['calc'], round(m/pr, 2), len(F))
    if errs:
        e = np.array(errs); oc = np.array([math.log(v['measured']/v['old_calc']) for v in out['holdout'].values()])
        out['holdout_err'] = dict(n=len(e), rms=float(np.sqrt((e**2).mean())), bias=float(e.mean()), within25=int(np.sum(abs(e) < math.log(1.25))),
                                  old_rms=float(np.sqrt((oc**2).mean())), old_within25=int(np.sum(abs(oc) < math.log(1.25))))
        print(out['holdout_err'])
    # held-out pairs: actual vs model odds vs old calculator A/(A+D)
    pr_out = []
    for a, b in hold_pairs:
        F = [d for d in hold_f if set(names(d)) == {a, b}]
        if not F: continue
        w = sum(1 for d in F if d['sides'][d['winner']]['name'] == a); pa, pb = math.exp(L[sid[a]]), math.exp(L[sid[b]])
        pm = 1/(1+(pb/pa)**beta); ca, cb = plan[a]['calc'], plan[b]['calc']
        pr_out.append(dict(a=a, b=b, fights=len(F), actual=w/len(F), model=pm, old_calc=ca/(ca+cb)))
        print(a, b, len(F), round(w/len(F), 2), round(pm, 2), round(ca/(ca+cb), 2))
    if pr_out:
        N = sum(p['fights'] for p in pr_out)
        out['pair_brier'] = {k: sum(p['fights']*(p['actual']-p[k])**2 for p in pr_out)/N for k in ('model', 'old_calc')}; out['pairs'] = pr_out
        print('brier', out['pair_brier'])
    json.dump(out, open(H+('/fit-all.json' if os.environ.get('FIT_ALL') else '/fit.json'), 'w'), indent=1)
