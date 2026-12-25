# Results

Fight runs kept as evidence for balance decisions. Each folder holds the `fights.jsonl` of one run and the table the tool fits from it.

| Folder | Sheet | Fights | Reproduce |
| --- | --- | --- | --- |
| `melee-basics` | [examples/melee-basics.price.json](../examples/melee-basics.price.json) | 1,240 (40 per fighter, Meitou 0.24.0, cloud) | copy `fights.jsonl` into a folder's `squad-rating-runs/`, then `SquadRating price <sheet> --fights 40 --table --csv prices.csv` |
| `weapons-<target>` | `job.txt` (squads in `squads/weapons`) | 70 per target: 2 fighters of each weapon class, all skills 50, rated against 1 target unit (Meitou 0.24.3, cloud) | `SquadRating rate <attackers> --fights 10` with the `yardstick` setting set to the target squad file |
| `groups-a`, `groups-b` | `job.txt` (squads in `squads/groups`) | rate ladders of recruit (30), veteran (50) and elite (70) groups, then head-to-head `compare` of 10 fights | the `job.txt` lines, Dust Bandit yardstick |
| `chase` | `squads/chase` | 40 chases: light bandits after heavy traders, heavy bandits after light traders, traders with 2 loaded Pack Beasts | `SquadRating chase <chasers> <runners> --fights 20 --gap 200` |
| `vanilla-factions-*`, `vanilla-animals-*`, `vanilla-neighbours-*` | `job.txt` (squads in `squads/factions`, `squads/animals`) | faction patrols and single animals rated in Dust Bandits, 8 neighbour compares of 20 fights; base game data only (`mods.cfg` = SquadArena.mod) | the `job.txt` lines; summary in [point-values.md](point-values.md) |
| `factions-*`, `animals-*`, `neighbours-*` | same | the same runs on the test mod list | the `job.txt` lines |
| `lcv-values` | `jobs/` (squads in `squads/lcv`, `squads/factions`) | 2,251: stats 10 to 70, Samurai Conscripts benchmark, +20 dodge / melee attack skill goods, defence gear, armour, weapon grade and race ladders, 36 templates (20 most-stocked garrisons, 16 patrols) at 24 fights, squads past 60 DB again against 5 veterans; base game data, Meitou v0.26.3-nightly.20261206, cloud | `analysis/fit.py`; summary in [lcv-values/README.md](lcv-values/README.md) |
| `point-refit` | `jobs/` (squads in `point-refit/val/squads`, `point-refit/refit/squads`) | 4,269 fights (1,589 validation, 2,680 refit) for the squad point calculator: new squads against the old formula, then weapon class, strength, size, low-stats race, armour quality and 18 held-out squads; base game data, Meitou v0.47.1, cloud | `refit/fit.py`; summary in [point-refit/README.md](point-refit/README.md) |

`squads/` holds every squad file these runs used. `job.txt` is the list of commands one cloud worker ran; a `yardstick <file>` line sets the yardstick for the lines after it.
