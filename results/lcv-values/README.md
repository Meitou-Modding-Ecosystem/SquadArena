# Squad values for Logistics Core

Base game data, Meitou v0.26.3-nightly.20261206 (SquadArena 5078678), cloud, 2026-12-07 and 08. 2,251 fights, Dust Bandit yardstick (100 points = 1 Dust Bandit); squads that beat 60 Dust Bandits were rated again against 5 veterans (medium armour, Catun No.3 katana, stats 50) as the yardstick unit. One joint Bradley-Terry fit ([analysis/fit.py](analysis/fit.py), result [fit.json](fit.json)): a squad's rating is `size^k x tier x grade x armour x race`, every fight counts, ranges are 90%. Stats 10 and 20 squads have their own
armour and grade factors (below).

## Ladders

Baseline fighter: Dust Bandit body, Greenlander, every combat stat at the tier, Catun No.3 katana (level 40), medium armour (Chain Shirt, Mercenary Leather Armour, Cargopants [reinforced], quality 50). Each ladder changes one thing. 5-man squads at stats 10, 20, 30 and 50, 2-man at 70 (5 elites beat the 60-bandit ladder), and a 2-man stats 50 squad to measure size.

- **Size**: rating grows as size^1.28 (5 men are worth 3.2 x 2 men, not 2.5 x).
- **Stats tier** (per head in a 5-man squad, 90% about x1.07 at 10, 20 and 70, x1.03 at 50): 10: 177, 20: 270, 30: 506, 50: 1,150,
  70: 2,185 points. 10 to 20 is x1.53, 20 to 30 x1.87, 30 to 50 x2.28, 50 to 70 x1.90.
- **Gear at stats 10 and 20** counts for less: no armour x0.82 (0.77-0.88), light x0.85 (0.77-0.94), Rusted Junk with no armour x0.82
  (0.75-0.91) a Catun No.3 with no armour. The tables below are stats 30 to 70.

| Weapon grade (katana) | Level | Factor | 90% |
| --- | --- | --- | --- |
| Unknown / Rusted Junk | 5 | 0.65 | 0.59-0.71 |
| Metal Purity / Refitted Blade | 25 | 0.73 | 0.66-0.80 |
| Catun Scrapmaster / Catun No.3 | 40 | 1.00 | baseline |
| Edgewalkers / Edge Type 1 | 70 | 1.34 | 1.22-1.49 |
| Cross / Meitou | 100 | 1.64 | 1.48-1.83 |

| Armour (quality 50) | Pieces | Factor | 90% |
| --- | --- | --- | --- |
| None |  | 0.67 | 0.62-0.74 |
| Light | Leather Shirt, Cargopants [padded] | 0.76 | 0.70-0.84 |
| Medium | Chain Shirt, Mercenary Leather Armour, Cargopants [reinforced] | 1.00 | baseline |
| Heavy | Chain Shirt, Samurai Armour, Helmet, Legplates, Boots | 0.66 | 0.60-0.72 |

| Race (stats 50, baseline kit) | Factor | 90% |
| --- | --- | --- |
| skeleton | 3.24 | 2.64-3.97 |
| soldierbot | 2.65 | 2.20-3.20 |
| south-hive-soldier | 1.25 | 1.04-1.50 |
| shek | 1.19 | 0.98-1.43 |
| hive-soldier | 1.07 | 0.91-1.26 |
| greenlander | 1.00 | baseline |
| cannibal | 0.95 | 0.81-1.11 |
| scorchlander | 0.93 | 0.80-1.09 |
| hive-prince | 0.89 | 0.76-1.05 |
| hive-worker | 0.82 | 0.69-0.97 |
| fogman | 0.55 | 0.47-0.65 |

## Templates rated directly

Each fight rolls the template once at full size; per head = rating x 100 / mean fighters. `Fit` is the ladder factors applied to the template's members (combat stats, race, their weapon maker's grade, an armour score from their clothing lists), times one calibration (1.18). `LC 0.2` is Logistics Core's current value: the 0.24.3 measurement for the 16 patrols, else the calibrated stats estimate.

| Squad | Heads | Rating (DB) | 90% | Per head | Fit | LC 0.2 |
| --- | --- | --- | --- | --- | --- | --- |
| Anti-Slavers: base attack weak (`64397-Dialogue.mod`) | 10.0 | 1862.8 | 1518.7-2284.7 | 18,628 | 1,287 | 915 (measured) |
| swamp gate guards (`51836-rebirth.mod`) | 7.0 | 307.6 | 256.2-369.3 | 4,394 | 1,982 | 1,608 (estimated) |
| empire gate guard (`1196-gamedata.base`) | 7.9 | 243.4 | 200.2-295.9 | 3,080 | 1,131 | 1,192 (estimated) |
| crab infestation (`56115-rebirth.mod`) | 12.4 | 352.9 | 293.5-424.4 | 2,846 |  | 481 (estimated) |
| Shek Kingdom: Shek Patrol (`51321-rebirth.mod`) | 7.9 | 165.0 | 136.2-200.0 | 2,096 | 1,006 | 767 (measured) |
| police station tower (`1120-gamedata.base`) | 13.1 | 169.9 | 141.3-204.2 | 1,297 | 1,281 | 1,025 (estimated) |
| barracks uc (`54289-rebirth.mod`) | 20.5 | 231.1 | 192.1-278.0 | 1,129 | 802 | 968 (estimated) |
| holy guards (`1407-gamedata.base`) | 13.0 | 145.7 | 118.7-178.9 | 1,121 | 900 | 1,001 (estimated) |
| Southern Hive: south hive patrol (`62375-rebirth.mod`) | 9.0 | 91.1 | 67.9-122.2 | 1,012 | 816 | 667 (measured) |
| Western Hive: hive soldiers campaign (`96133-Dialogue.mod`) | 9.0 | 91.1 | 67.9-122.2 | 1,012 | 465 | 667 (measured) |
| drifters (`3950-gamedata.base`) | 5.1 | 42.1 | 36.0-49.3 | 829 | 1,130 | 1,607 (measured) |
| krals chosen (`51360-rebirth.mod`) | 6.8 | 56.1 | 47.7-66.0 | 821 | 577 | 1,359 (measured) |
| skin house (`66541-rebirth.mod`) | 9.8 | 66.8 | 56.3-79.4 | 683 | 660 | 951 (estimated) |
| United Cities: Empire army (`1127-gamedata.base`) | 12.4 | 80.3 | 61.2-105.2 | 649 | 718 | 859 (measured) |
| holy gate guards (`18881-rebirth.mod`) | 9.0 | 46.3 | 39.6-54.1 | 514 | 549 | 604 (estimated) |
| error police library hidden (`95529-rebirth.mod`) | 12.4 | 60.8 | 51.4-72.0 | 490 | 938 | 481 (estimated) |
| thieves guild (`51709-rebirth.mod`) | 9.5 | 43.5 | 37.3-50.8 | 458 | 582 | 541 (estimated) |
| Reavers: reaver patrol (`65261-rebirth.mod`) | 7.2 | 32.7 | 27.9-38.4 | 454 | 652 | 691 (measured) |
| Flotsam Ninjas: flotsam patrol (`50353-rebirth.mod`) | 7.1 | 30.9 | 26.4-36.1 | 433 | 778 | 437 (measured) |
| reaver residents camp (`96149-Dialogue.mod`) | 5.8 | 24.8 | 21.1-29.2 | 432 | 560 | 551 (estimated) |
| Holy Nation: Holy Army Patrol (`1406-gamedata.base`) | 14.2 | 53.7 | 45.9-62.9 | 379 | 496 | 573 (measured) |
| Mercenary patrol (`2671-gamedata.base`) | 6.0 | 21.4 | 18.3-25.0 | 357 | 537 | 462 (measured) |
| south hive workers guards (`62187-rebirth.mod`) | 5.5 | 17.1 | 14.4-20.3 | 311 | 154 | 194 (estimated) |
| work camp gate guard (`5217-gamedata.base`) | 5.0 | 13.5 | 11.6-15.7 | 270 | 322 | 383 (estimated) |
| Swamp Ninjas: genins (`51639-rebirth.mod`) | 9.2 | 24.8 | 21.2-29.0 | 268 | 263 | 370 (measured) |
| Slave Traders: slaver town guard patrol (`54542-rebirth.mod`) | 14.0 | 32.3 | 28.8-36.4 | 231 | 322 | 320 (measured) |
| south hive workers solo (`62785-rebirth.mod`) | 11.0 | 22.1 | 19.0-25.7 | 200 | 154 | 194 (estimated) |
| library canyon spiders (`50320-rebirth.mod`) | 10.4 | 17.9 | 15.3-21.0 | 172 |  | 604 (estimated) |
| hive workers (`42193-rebirth.mod`) | 13.3 | 22.5 | 19.8-25.4 | 169 | 102 | 154 (estimated) |
| cannibal home guards (`2609-gamedata.base`) | 11.8 | 19.1 | 16.4-22.1 | 161 | 168 | 226 (estimated) |
| gurgler town squad (`96392-Dialogue.mod`) | 5.7 | 9.1 | 7.9-10.5 | 161 | 269 | 246 (estimated) |
| manhunter barracks (`54589-rebirth.mod`) | 10.9 | 17.0 | 14.5-19.8 | 156 | 255 | 255 (estimated) |
| Cannibals: Cannibal raid 1 (`2605-gamedata.base`) | 13.1 | 19.3 | 16.5-22.6 | 148 | 158 | 229 (measured) |
| Dust Bandits: Dust Bandit squad (`1302-gamedata.base`) | 10.7 | 12.9 | 11.1-15.1 | 121 | 199 | 144 (measured) |
| fogmen (`41588-rebirth.mod`) | 13.6 | 10.8 | 9.3-12.6 | 79 | 79 | 91 (measured) |
| cannibal scrawny (`50520-rebirth.mod`) | 23.2 | 14.2 | 12.2-16.6 | 61 | 111 | 148 (estimated) |

## Benchmarks

| Squad | Heads | Rating (DB) | 90% | Per head | Formula |
| --- | --- | --- | --- | --- | --- |
| Vanilla Samurai Conscripts Benchmark: 5 Samurai Conscripts (`54292-rebirth.mod`) with record race, gear and stats | 5 | 17.6 | 15.3-20.2 | 352 | 335 |

Rated as a free squad in the joint fit (24 fights; alone they give 17.8, 2.7-119.1). `Formula` is the Logistics Core plan's estimate.

## Skill goods

Logistics Core role squads (Greenlanders, every combat stat, athletics and strength at the role's level) with and without +20 in one skill:
Flotsam Ninjas' instructors (+20 dodge on a node's raiders) and Skin Bandits' Dread (+20 melee attack on a node's defenders). City watch
is vanilla Dust Bandits (`510-gamedata.base`, own gear) with stats set to 15. Free squads in the joint fit, 24 fights each.

| Squad | Heads | Without (per head, 90%) | With +20 | Ratio |
| --- | --- | --- | --- | --- |
| City raiders, stats 11, light, Catun No.3; +20 dodge | 6 | 160 (140-182) | 168 (146-194) | x1.05 (0.87-1.28) |
| City guard, stats 15, medium, Catun No.3; +20 melee attack | 8 | 220 (193-250) | 344 (302-393) | x1.57 (1.30-1.89) |
| City watch, Dust Bandits, stats 15; +20 melee attack | 12 | 105 (93-120) | 189 (165-215) | x1.79 (1.49-2.15) |

+20 dodge at stats 11 makes no measurable difference; +20 melee attack at stats 15 is worth about the step from stats 15 to stats 25.

## Defence gear

Defender gear at crafted grade qualities (engine `ArmourTooltip`: Shoddy 20, Standard 40; the ladder's quality 50 is also Standard). Weapon
grade names follow the maker's level: Metal Purity level 15 is Mid-Grade Salvage. Free squads in the joint fit, 24 fights each.

| Squad | Heads | Per head (90%) | Baseline | Ratio |
| --- | --- | --- | --- | --- |
| City guard, stats 15, Shoddy medium set, Mid-Grade Salvage katana | 8 | 199 (174-227) | city guard, quality 50 medium, Catun No.3: 220 | x0.90 (0.75-1.09) |
| City watch, stats 15, Standard medium set, Catun No.3 | 12 | 223 (196-254) | city watch in Dust Bandit kit: 105 | x2.12 (1.77-2.53) |

## What it means for Logistics Core

- **Measured coverage**: these 36 templates are 55% of the base game's stocked people (4,569 of 8,260) and about half their points; before,
  measurements covered 144 people (1.7%). Use them as `Measured` in `LogisticsSeed/vanilla-squad-points.json`, replacing the 0.24.3 values.
- **The engine moved the elites**: Kral's Chosen 1,359 -> 821 per head, Drifters 1,607 -> 829, Fogmen 91 -> 79, Holy Army Patrol 573 -> 379,
  Shek Patrol > 750 -> 2,096. Against today's values Logistics Core's calibrated stats estimate is off by 1.05 (Drifters, was 0.54),
  0.61 (Kral's, was 0.37) and 2.46 (Fogmen, was 2.1); the new fit gives 1.36, 0.70 and 1.00.
- **The formula does not beat the stats estimate on templates**. Over the 33 people templates (Anti-Slavers left out), the spread of
  fit / measured is x1.56 (geometric sd) for stats x grade x armour x race and x1.67 for stats alone; Logistics Core 0.2's calibrated stats
  estimate scores x1.59 on the 18 garrison types. Race is the one record field that helps every time; the weapon maker and the clothing lists
  describe what a character may wear, not what it wears, so they add little. Keep the stats estimate for unmeasured types, add the race factor.
- **The ladders price kit exactly** where the kit is known: a dependent that defines its own squad type (`DefineSquadType`) with set stats
  and gear can price it as tier x grade x armour x race, scaled by size^1.28 for its head count (at stats 10 and 20, with the low-stats gear factors).

## Findings worth a look

- **Heavy armour is worth less than medium** (x0.66, the same at every tier: free ratings 18.6 / 38.6 / 19.8 against medium's 27.4 / 57.2 /
  37.5). The Samurai set cuts damage output (x0.85), combat speed (x0.94) and dodge (x0.6 on armour and helmet) more than it saves.
  No armour and light armour come out alike.
- **Skeletons and Soldierbots** are worth x3.2 and x2.7 a Greenlander at the same stats and kit.
- **Anti-Slavers** (base attack weak, 10 heads) beat 14 units of 5 veterans: 18,600 points a head, over 20 times the next patrol. They carry
  crossbows; the arena lines up melee squads 40 apart, which favours ranged squads. Treat it as an arena effect until a ranged ladder exists.
- About half the fights (as in earlier runs) take a few hits from wildlife passing the arena (3% of hits); it adds noise, not bias.

## Files

| File | What |
| --- | --- |
| `fights.jsonl` | 2,011 fights against Dust Bandits (jobs `01`-`10`, `patrols`, `low-a`, `low-b`, `conscripts`, `skills-a`, `skills-b`, `defgear-a`, `defgear-b`) |
| `fights-vets.jsonl` | 240 fights against the 5-veteran unit (`cap`, `cap2`, `cap3`): squads that beat 60 Dust Bandits |
| `heads.json` | mean fighters per template roll |
| `fit.json`, `templates.csv`, `ladders.csv` | the joint fit, the template values (from the 1,843-fight fit; the refit moves none by more than 9%), each ladder squad rated on its own fights (squads at 60 are floors) |
| `jobs/` | the `job.sh` lines each cloud worker ran (`rate <squad> --fights 24`, 16 against the veterans) |
| `analysis/` | `fit.py` (numpy, scipy), `templates.py` (the fit column; needs `KENSHI_PATH`) |

Squads: [`squads/lcv`](../squads/lcv) and [`squads/factions`](../squads/factions). Reproduce a rating: copy a fights file into a folder's
`squad-rating-runs/` and run `SquadRating report` (Dust Bandit yardstick) or set `"yardstick"` to `squads/lcv/armour/medium-50.json` for the
veterans file.
