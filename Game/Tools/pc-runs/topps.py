"""topps.py <topps-2.json>: Tank Topps' six rounds, one line each, with what his team did. Exit code 1 when a round is missing, ended early, or has no team numbers."""
import json, sys

# What the same start files gave in the real game on 25 December (next b8c251bb), and the simulation on the same seeds.
THEN = {1: 19404, 2: 21294, 3: 17325, 4: 21105, 5: 14490, 6: 12789}
SIM = {1: 12285, 2: 15057, 3: 13923, 4: 10395, 5: 17199, 6: 7623}
try:
    rounds = json.load(open(sys.argv[1], encoding='utf-8-sig'))['rounds']
except Exception as e:
    print("the report can't be read, " + type(e).__name__)
    sys.exit(1)
bad, total = 0, 0.0
print(f"{'seed':>4} {'damage':>8} {'25 Dec':>8} {'simulation':>10} {'beaten':>6}   his team")
for r in sorted(rounds, key=lambda r: r.get('from', '')):
    name = r.get('from', '')
    seed = int(name[3:8]) if name[3:8].isdigit() else 0
    damage = (r.get('tower_damage') or 0) + (r.get('car_damage') or 0)
    total += damage
    t = r.get('topps')
    team = ', '.join(f"{k.replace('_', ' ')} {t[k]}" for k in ('shirts', 'hits', 'beaten', 'reach_seconds', 'after_seconds', 'steps_refused') if k in t) if t else 'NO TEAM NUMBERS in the report'
    same = '' if THEN.get(seed) == round(damage) else '  (other than on 25 Dec)'
    print(f"{seed:>4} {damage:>8,.0f} {THEN.get(seed, 0):>8,} {SIM.get(seed, 0):>10,} {r.get('kills', 0):>6}   {team}{same}")
    if r.get('result') != 'time is up':
        print(f"     ended: {r.get('result')}")
        bad = 1
    if not t or not t.get('shirts'):
        bad = 1
    # Lines of the F1 menu that differed from the game's own while the round ran, and cheats the round switched off itself. A test loads nobody's F1 file, so both should be empty.
    for key, what in (('f1', 'F1 lines that differed from the game\'s own'), ('f1_off', 'cheats the round switched off')):
        if r.get(key):
            print(f"     {what}: " + '; '.join(map(str, r[key])))
    if r.get('car_damage'):
        print(f"     the car did {r['car_damage']:,.0f} damage. It should stand there with a Fire trail that never fires")
        bad = 1
if rounds and 'f1' not in rounds[0]:
    print("the report doesn't say which F1 lines differed, so this build is from before that was added")
if len(rounds) != 6:
    print(f"{len(rounds)} rounds instead of 6")
    bad = 1
if rounds:
    print(f"mean {total / len(rounds):,.0f}, on 25 December {sum(THEN.values()) / 6:,.0f}, the simulation {sum(SIM.values()) / 6:,.0f}")
sys.exit(bad)
