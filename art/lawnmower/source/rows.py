"""Prints the lawnmower's suggested rows for data/garage_stats.csv and data/garage_upgrades.csv: the buggy's levels, scaled to the lawnmower's starting numbers.   rows.py > rows.csv"""
import csv, os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'data'); read = lambda n: list(csv.DictReader(open(os.path.join(D, n), encoding='utf-8-sig')))
OLD = next(r for r in read('cars.csv') if r['Name'] == 'Buggy')
NEW = dict(TopSpeed=13, Acceleration=9.5, BoostSpeed=17, BoostAcceleration=13, BoostSeconds=2.2, TrickBoost=.7, DriftBoost=.7, JumpPower=.9, Damping=.75, SoftGroundSlowdown=1.6, SoftGroundGrip=.95, BrakePower=1.1, CornerGrip=1.1, Health=100, RamDamage=14, RepairTime=1.25)
show = lambda x: ('%.4f' % x).rstrip('0').rstrip('.')
have = {(k): v for k, v in NEW.items()}; was = {}; stats = [r for r in read('garage_stats.csv') if r['Car'] == 'Buggy']; rows = []
for r in stats:
    k = r['Stat']; v = float(r['Value']) * NEW[k] / float(OLD[k]); v = round(v) if k == 'Health' else round(v, 1 if k in ('TopSpeed', 'Acceleration', 'BoostSpeed', 'BoostAcceleration', 'BoostSeconds', 'RamDamage') else 2); rows.append((r['Part'], r['Level'], k, v))
print('Name,Car,Part,Level,Stat,Value')
for p, l, k, v in rows: print('Lawnmower_%s_%s_%s,Lawnmower,%s,%s,%s,%s' % (p, l, k, p, l, k, show(v)))
print('\nName,Car,Part,Level,Cost,What')
for r in read('garage_upgrades.csv'):
    if r['Car'] != 'Buggy': continue
    old = dict(have); now = {k: v for p, l, k, v in rows if (p, l) == (r['Part'], r['Level'])}; have.update(now); w = r['What']; k = next(iter(now)); a, b = old[k], now[k]
    if 'km/h' in w: w = re.sub(r'[\d.]+ to [\d.]+ km/h', '%d to %d km/h' % (round(a * 3.6), round(b * 3.6)), w)
    elif 'health' in w: w = 'Car health %d to %d' % (a, b)
    elif 'seconds' in w and 'Boost' in w: w = 'Boost lasts %s to %s seconds' % (show(a), show(b))
    elif 'Repairs' in w: w = 'Repairs take %s to %s seconds' % (show(round(a * 4, 1)), show(round(b * 4, 1)))
    elif '%' in w and 'both' not in w: w = re.sub(r'\d+%', '%d%%' % round((b / a - 1) * 100), w)
    print('Lawnmower_%s_%s,Lawnmower,%s,%s,%s,%s' % (r['Part'], r['Level'], r['Part'], r['Level'], r['Cost'], w))
