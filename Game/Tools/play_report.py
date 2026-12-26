"""Prints the rounds that were written down while somebody played. See docs/play-log.md.

  python play_report.py                 the last 10 rounds, one line each, and what they have in common
  python play_report.py -n 1 -w         the last one, wave by wave, with everything that happened
  python play_report.py <file.jsonl>    this one
  python play_report.py --all           also rounds in which F1 changed the rules, rounds of robots, and kept moments
  python play_report.py --runs <folder> another folder, like Game/Saved/Runs for robots
"""
import argparse, glob, json, os
from collections import Counter, defaultdict

def default_folder(part):
    root = os.environ.get('LOCALAPPDATA') or os.path.expanduser('~/Library/Application Support/Epic')
    return os.path.join(root, 'WipeoutBuggy', 'Saved', part)

def read(path):
    """A crash may have cut the last line, so whatever can't be read is left out."""
    out = {'file': path, 'start': {}, 'waves': [], 'events': [], 'spikes': [], 'end': None}
    with open(path, encoding='utf-8-sig') as lines:
        for text in lines:
            try: line = json.loads(text)
            except ValueError: continue
            kind = line.get('line')
            if kind == 'start': out['start'] = line
            elif kind == 'wave': out['waves'].append(line)
            elif kind == 'event': out['events'].append(line)
            elif kind == 'spike': out['spikes'].append(line)
            elif kind == 'end': out['end'] = line
    return out

def counts(r):
    return bool(r['waves']) and all(w.get('counts', True) for w in r['waves']) and r['start'].get('who') == 'person' and not r['start'].get('from_moment')

def top(by, n=3): return ', '.join(f'{k} {v:.0f}' for k, v in sorted(by.items(), key=lambda x: -x[1])[:n]) or 'nothing'

def one(r):
    s, w = r['start'], r['waves']
    seconds = sum(x['seconds'] for x in w)
    lost = sum(x['car_lost'] for x in w)
    result = r['end']['result'] if r['end'] else 'no end, so the game was closed or crashed'
    marks = [m for m, on in (('robot', s.get('who') != 'person'), ('kept moment', s.get('from_moment')), ('F1 changed the rules', any(not x.get('counts', True) for x in w))) if on]
    return (f"{s.get('when', '?')}  {s.get('map')} {s.get('difficulty')}, {s.get('car')} with {s.get('driver')}: {result}, wave {w[-1]['wave'] if w else 0} of {s.get('waves')}, "
            f"{seconds / 60:.1f} min of fights, car damage {lost / max(seconds, 1) * 60:.0f} a minute{' (' + ', '.join(marks) + ')' if marks else ''}")

def waves(r):
    for w in r['waves']:
        print(f"  wave {w['wave']:2}: {w['seconds']:4.0f} s after {w['before']:3.0f} s of building, tank {w['tank_from']:3.0f} to {w['tank_to']:3.0f}% ({top(w['tank_lost_by'])}), car lost {w['car_lost']:3.0f} ({top(w['car_lost_by'])}), "
              f"{w['kills']} beaten, most at once {w['peak']}, XP {w['xp_from']} to {w['xp_to']}, damage: {top(w['done_by'], 4)}, {w['speed']:.0f} m/s, slowest 1% {w.get('slowest_1_ms', '?')} ms")
        for e in (e for e in r['events'] if e['wave'] == w['wave']):
            skip = ('line', 'what', 't', 'wave', 'x', 'y', 'z')
            print(f"      {e['t']:5.0f} s at {e['x']:.0f}, {e['y']:.0f}: {e['what']}  " + ', '.join(f"{k} {v}" for k, v in e.items() if k not in skip))
    end = r.get('end') or {}
    spread = end.get('fps_spread')
    if spread:
        print(f"  BLACK BOX FPS SPREAD: avg {spread.get('avg_fps')} fps ({spread.get('avg_ms')} ms), p50 {spread.get('p50_ms')} ms, 1% low {spread.get('low_1_fps')} fps ({spread.get('low_1_ms')} ms), 0.1% low {spread.get('low_0_1_fps')} fps ({spread.get('low_0_1_ms')} ms), worst {spread.get('worst_ms')} ms | <60fps {spread.get('pct_under_60_fps')}%, <144fps {spread.get('pct_under_144_fps')}% | {spread.get('spikes')} spikes")
    worst20 = end.get('worst_20_moments') or []
    if worst20:
        print(f"  TOP {len(worst20)} WORST MOMENTS:")
        for idx, m in enumerate(worst20, 1):
            c = m.get('counts') or {}
            print(f"    #{idx:2} {m.get('ms'):5.1f} ms (vs {m.get('neighbor_ms'):4.1f} ms) W{m.get('wave')} @{m.get('t'):5.1f}s | G {m.get('game_ms'):4.1f} D {m.get('draw_ms'):4.1f} GPU {m.get('gpu_ms'):4.1f} W {m.get('wait_ms'):4.1f} | {c.get('surfers_alive',0)}/{c.get('surfers_seen',0)}s {c.get('towers',0)}t {c.get('draw_calls',0)}dc | {m.get('reason')}")

def together(rounds):
    if not rounds: return
    all_waves = [w for r in rounds for w in r['waves']]
    minutes = sum(w['seconds'] for w in all_waves) / 60
    print(f"\n{len(rounds)} rounds together, {minutes:.0f} minutes of fights. One person's rounds are examples, not statistics.")
    print(f"  car damage a minute: {sum(w['car_lost'] for w in all_waves) / max(minutes, .01):.0f}. The simulation needs this number to be right, see docs/balance.md")
    tank, car = Counter(), Counter()
    for w in all_waves: tank.update(w['tank_lost_by']); car.update(w['car_lost_by'])
    print('  what hurt the tank:', top(tank, 6)); print('  what hurt the car: ', top(car, 6))
    offered, took = Counter(), Counter()
    for r in rounds:
        for e in r['events']:
            if e['what'] != 'chest' or 'offered' not in e: continue
            names = {o.rsplit(' ', 1)[0] for o in e['offered']}
            offered.update(names); took.update(n for n in names if n in e['took'].split())
    if offered: print('  picked when offered:', ', '.join(f'{n} {took[n]} of {c}' for n, c in sorted(offered.items(), key=lambda x: (-took[x[0]] / x[1], -x[1]))[:12]))
    places = defaultdict(int)
    for r in rounds:
        for e in r['events']:
            if e['what'] in ('stuck', 'put back'): places[r['start'].get('map'), round(e['x'] / 10) * 10, round(e['y'] / 10) * 10] += 1
    if places: print('  got stuck or was put back:', ', '.join(f'{m} near {x}, {y}: {n}x' for (m, x, y), n in sorted(places.items(), key=lambda p: -p[1])[:8]))
    slow = [(s[0], r['start'].get('map'), w['wave'], s) for r in rounds for w in r['waves'] for s in w.get('slow', [])]
    for ms, m, n, s in sorted(slow, key=lambda x: -x[0])[:5]: print(f'  slow picture: {ms:.0f} ms (game {s[1]:.0f}, drawing {s[2]:.0f}) on {m}, wave {n}, at {s[4]:.0f}, {s[5]:.0f} with {s[6]} surfers')
    for r in rounds:
        for e in r['events']:
            if e['what'] == 'rule broken': print(f"  RULE BROKEN: {e['rule']} (problem {e['problem']})")

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('files', nargs='*'); p.add_argument('-n', type=int, default=10); p.add_argument('-w', action='store_true'); p.add_argument('--all', action='store_true'); p.add_argument('--runs', default=default_folder('Runs'))
    a = p.parse_args()
    rounds = [read(f) for f in a.files or sorted(glob.glob(os.path.join(a.runs, '*.jsonl')))]
    if not a.files: rounds = [r for r in rounds if a.all or counts(r)][-a.n:]
    if not rounds: print('No rounds in', a.runs)
    for r in rounds:
        print(one(r))
        if a.w: waves(r)
    together(rounds)
