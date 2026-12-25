"""race_pair.py <track> <plain.json> <long.json>: the robot's race as it is and with long pictures, side by side. Exit code 1 when the second went clearly worse."""
import json, sys

track, a, b = sys.argv[1:4]


def you(f):
    try:
        racers = json.load(open(f, encoding='utf-8-sig'))['races'][0]['racers']
    except Exception as e:
        return None
    return next((r for r in racers if r.get('name') == 'You'), None)


plain, long = you(a), you(b)
if not plain or not long:
    print(f"{track}: " + ('no race as it is' if not plain else 'no race with long pictures'))
    sys.exit(1)
trouble = lambda r: sum(r.get(k, 0) for k in ('falls', 'stuck', 'wipeouts'))
for name, r in (('as it is', plain), ('with long pictures', long)):
    print(f"{track} {name:19} {r.get('time', 0):7.2f} s, place {r.get('place')}, fell {r.get('falls', 0)}, stuck {r.get('stuck', 0)}, wiped out {r.get('wipeouts', 0)}")
bad = 0
if not plain.get('time') or not long.get('time'):
    print(f"{track}: NOT FINISHED " + ('as it is' if not plain.get('time') else 'with long pictures'))
    bad = 1
else:
    more = (long['time'] / plain['time'] - 1) * 100
    print(f"{track}: {more:+.1f}% time with long pictures" + ('' if more <= 5 else ', MORE THAN 5%'))
    bad = more > 5
if trouble(long) > trouble(plain) + 2:
    print(f"{track}: MORE TROUBLE with long pictures, {trouble(long)} against {trouble(plain)}")
    bad = 1
sys.exit(1 if bad else 0)
