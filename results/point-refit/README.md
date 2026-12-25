# Point calculator refit (Meitou 0.47)

Base game data, Meitou v0.47.1, SquadArena beta after PR 124, cloud, 2026-12-24 and 25. Dust Bandit yardstick (100 points = 1 Dust Bandit);
squads past about 45 Dust Bandits were rated against 5 veterans (`lcv/armour/medium-50.json`) instead (`vanilla-val-13`, `vanilla-refit-v*`).

- **Validation** (`val/`, jobs `vanilla-val-01` to `13`, 1,589 fights): 23 new squads, 22 earlier squads and 28 head-to-heads, priced by
  the old calculator first (`val/predictions.json`). `val/analyse.py` writes `val/analysis.json`. The old calculator put 13 of 23 new squads
  within 25%; its odds A / (A + D) scored a Brier of 0.140 on 517 head-to-head fights against 0.166 for a coin toss.
- **Refit** (`refit/`, jobs `vanilla-refit-01` to `16` and `v1` to `v6`): 94 squads tagged by what they measure (`refit/plan.json`: weapon
  class, strength, size, race, armour quality, weapon grade, mixed squads, ladder rungs) plus 18 random held-out squads and 9 held-out
  head-to-heads (seed 20261225).
- **Fit** (`refit/fit.py`): per head `ln v` = stats tier + weapon class + weapon grade + armour + armour quality + race + strength, each
  gear and race factor blended from a stats-20 value to a stats-30 value; squad points = `5 x M x (min(n,5)/5)^k1 x (max(n,5)/5)^k2`, M the
  power mean of the heads' values; odds `A^b / (A^b + D^b)`. Without settings it leaves the held-out squads out and writes `refit/fit.json`;
  `FIT_ALL=1` fits every fight (4,269 with the validation) and writes `refit/fit-all.json`, the published formula. `refit/calc2.py` prices a squad with it.

## Result

| | Held out (18 squads) |
| --- | --- |
| Typical miss (rms of ln measured / formula) | x1.22 (old calculator x1.70) |
| Within 25% | 14 (old calculator 7) |
| Bias | squads measure 9% above the formula |
| Head-to-head Brier (9 pairs) | 0.008 (old calculator 0.159) |

Published formula (`fit-all.json`): odds b = 5.4, p = 0.75, k1 = 1.05, k2 = 1.03. Per head at stats 10 / 20 / 30 / 50 / 70: 142 / 229 /
433 / 1,136 / 2,106. Weapon class at stats 30+ (20 and below): sabre 1.04 (1.04), hacker 1.23 (0.97), polearm 1.35 (1.14), heavy 0.75
(0.46), blunt 0.71 (0.76); heavy and blunt x1.85 per 30 strength above the other stats. Armour quality x1.39 (x1.11) per 50 above
Standard. Race: Skeleton 1.67 (1.46), Soldierbot 1.66 (1.58), Shek 1.27 (1.02), Hive soldier 1.22, Fogman 0.64 (0.70).
Weakest spot: heavy armour with good quality (held-out Hive workers in Specialist heavy armour measured x1.68).

`lcv` and `factions` link to `../squads/` so the scripts find the earlier squads. Reproduce: `python3 refit/fit.py` from this folder
(numpy, scipy).
