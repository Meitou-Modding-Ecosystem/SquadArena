# Fitted template values against their measurements: writes the fit and calibration columns of ../templates.csv to stdout.
# Usage: KENSHI_PATH=<Kenshi> python3 templates.py
import csv, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from predict import predict
HERE = os.path.dirname(os.path.abspath(__file__)) + '/../'
rows = [r for r in csv.DictReader(open(HERE + 'templates.csv'))]
pred = {r['template']: predict(r['template'])[0] for r in rows}
use = [r for r in rows if pred[r['template']] and 'Anti-Slavers' not in r['squad']]
logs = [math.log(float(r['pointsPerHead']) / pred[r['template']]) for r in use]
c = math.exp(sum(logs) / len(logs))
sd = math.exp(math.sqrt(sum((x - math.log(c)) ** 2 for x in logs) / len(logs)))
print(f"calibration {c:.3f}, geometric sd {sd:.2f} over {len(use)} templates (people only, Anti-Slavers left out)")
for r in rows:
    v = pred[r['template']]
    print(f"{r['squad']},{r['pointsPerHead']},{round(c * v) if v else ''}")
