"""Prints the results of automatic rounds: python round_report.py <tag> [<tag> ...]"""
import json, os, sys
from collections import defaultdict
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Saved', 'RoundTests')
rounds = [r for t in [a for a in sys.argv[1:] if a != '-w'] or ['last'] for r in json.load(open(os.path.join(here, t + '.json'), encoding='utf8'))['rounds']]
by = defaultdict(list)
for r in rounds:
    if r['style'] == 'crowd': print(f"crowd: {r['alive']} surfers, median {r['median_fps']} fps, slowest 1% {r['low_1_fps']} fps, worst frame {r['worst_ms']} ms"); continue
    by[r['difficulty'], r['style']].append(r)
    print(f"{r['style']:6} {r['difficulty']:7} {r['result']:12} wave {r['wave']} {r['seconds']:5.0f}s tank {r['tank']:3.0f}% (lost {r['tank_lost']:4.0f}) car {r['car']:3.0f} (lost {r['car_lost']:4.0f}, {r['repairs']} repairs) kills {r['kills']} most at once {r['peak']} "
          f"damage car {r['car_damage']:.0f} towers {r['tower_damage']:.0f} xp {r['xp_earned']:.0f} paid {r['paid']} free {r['free']} out {r['knocked_out']} stood {r['stood_still']} resets {r['resets']} | {', '.join(r['towers'])}")
    if '-w' in sys.argv: [print('         ', t) for t in r.get('troubles', [])]
    for w in r['waves']: print(f"         wave {w['wave']}: {w['seconds']:3.0f}s, {w['kills']} wiped out, tank {w['tank']:.0f}%, car {w['car']:.0f}, {w['xp']} XP, {w['towers']} towers")
for k, l in sorted(by.items()): print(k, f"won {sum(r['result'] == 'won' for r in l)} of {len(l)}, tank on average {sum(r['tank'] for r in l) / len(l):.0f}%, {sum(r['seconds'] for r in l) / len(l) / 60:.1f} minutes")
