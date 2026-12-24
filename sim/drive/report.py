"""Turns everything the test drivers ran into into a short list of spots, worst first.

    python report.py Coast ../../work/drive [how many spots]

Writes <map>-spots.json: every spot with its place, what happened, how often, and one moment to look at (car, place, direction, speed, time).
Things that go wrong within a few metres of each other are one spot. A careful driver on the road counts more than somebody who pokes into every corner,
and driving into a house at full speed counts little, because that is what houses do.
"""
import collections, json, math, os, sys

WEIGHT = dict(trapped=12, flip=5, stop=3, snag=2.5, hop=2, bump=1, launch=1.5, slide=2, left=0, deep=.3, dull=.5, fell=4, missed=5, stuck=8)
DRIVER = dict(careful=3, fast=2, jumper=1, random=.3, offroad=.6, explorer=.25, racer=2)


def load(name, work):
    jobs = {j['id']: j for j in json.load(open(f'{work}/{name}-jobs.json'))}; out = []
    for l in open(f'{work}/{name}-events.txt'):
        e = json.loads(l)
        if e['what'] in ('landed', 'finish'): continue
        if 'x' not in e: print('broken drive:', e); continue
        j = jobs[e['job']]; e.update(car=e.get('car', j['car']), driver=e.get('driver', j['driver']), stage=j.get('stage', 1), seed=j['seed']); e['rolled'] = e['what'] == 'flip' and e['up'] < .5; out.append(e)
    return out


def weight(e):
    w = WEIGHT[e['what']] * DRIVER[e['driver']]
    if e['what'] in ('stop', 'bump', 'hop') and e.get('top', 0) > 1.6 and abs(e.get('nz', 1)) < .3: w *= .15  # a wall that anybody can see
    if e['what'] == 'stop' and e.get('after', 9) < .6 and e.get('air', 0) > .6: w *= .7  # a hard landing
    if e['what'] == 'flip' and not e['rolled']: w *= .6  # hangs on something but still stands upright
    return w


def spots(E, reach=5.5):
    """The heaviest place first, everything around it belongs to it, then the next."""
    grid = collections.defaultdict(list)
    for e in E:
        if e['what'] != 'dull' and weight(e): e['w'] = weight(e); grid[(int(e['x'] // reach), int(e['y'] // reach))].append(e)
    near = lambda x, y: [e for a in (-1, 0, 1) for b in (-1, 0, 1) for e in grid.get((int(x // reach) + a, int(y // reach) + b), []) if 'spot' not in e and math.hypot(e['x'] - x, e['y'] - y) < reach]
    def total(q):  # a drive that hangs in one place for a minute counts once for each kind of trouble
        once = {}
        for e in q: once[e['job'], e['what']] = max(e['w'], once.get((e['job'], e['what']), 0))
        return sum(once.values()) * (.5 + min(len({e['car'] for e in q}), 6) / 6)
    out = []
    order = sorted(grid, key=lambda k: -sum(e['w'] for e in grid[k]))
    while True:
        best = None
        for k in order[:400]:
            q = [e for e in grid[k] if 'spot' not in e]
            if not q: continue
            x, y = sum(e['x'] * e['w'] for e in q) / sum(e['w'] for e in q), sum(e['y'] * e['w'] for e in q) / sum(e['w'] for e in q); n = near(x, y); s = total(n)
            if n and (best is None or s > best[0]): best = (s, x, y, n)
        if best is None or best[0] < 12 or len(out) >= 60: return out
        for e in best[3]: e['spot'] = len(out)
        out.append(best)


def moment(q):
    """The one to look at: of the heaviest kind, in the middle of the others, and in the buggy if there is one."""
    by = collections.Counter()
    for e in q: by[e['what']] += e['w']
    kind = by.most_common(1)[0][0]; same = [e for e in q if e['what'] == kind]; mx, my = (sorted(e[a] for e in same)[len(same) // 2] for a in ('x', 'y'))
    e = min(same, key=lambda e: math.hypot(e['x'] - mx, e['y'] - my) + (0 if e['car'] == 'Buggy' else 9 if e['car'] in ('Dragster', 'TowTruck', 'IceCreamTruck') else 1.5) + (0 if e['driver'] in ('careful', 'fast', 'racer') else 1) + (e['v0'] < 6 and kind == 'stop')); return e


def main(name, work, most=25):
    E = load(name, work); hours = sum(j['seconds'] for j in json.load(open(f'{work}/{name}-jobs.json'))) / 3600; S = []
    for s, x, y, q in spots(E)[:most]:
        c = collections.Counter; e = moment(q); all_ = q; q = list({(o['job'], o['what']): o for o in q}.values()); mid = lambda k: (lambda v: round(v[len(v) // 2], 2) if v else None)(sorted(o[k] for o in q if k in o))
        S.append(dict(rank=len(S) + 1, drives=len({o['job'] for o in q}), times=len(all_), x=round(x, 1), y=round(y, 1), z=mid('cz'), score=round(s), happened=dict(c(o['what'] for o in q).most_common()), rolled=sum(o['rolled'] for o in q), hit=dict(c(o.get('hit') or '-' for o in q if 'hit' in o).most_common(3)), why=dict(c(o['why'] for o in q if 'why' in o)),
                      cars=len({o['car'] for o in q}), drivers=dict(c(o['driver'] for o in q).most_common()), top=mid('top'), under=mid('under'), nz=mid('nz'), slope=mid('slope'), yaw=mid('yaw'), moment={k: e[k] for k in e if k not in ('w', 'spot', 'job')}))
    json.dump(dict(map=name, hours=hours, events=dict(collections.Counter(e['what'] for e in E)), spots=S), open(f'{work}/{name}-spots.json', 'w'), indent=1); return S


if __name__ == '__main__':
    name, work = sys.argv[1], os.path.abspath(sys.argv[2])
    for s in main(name, work, int(sys.argv[3]) if len(sys.argv) > 3 else 25): m = s['moment']; print('%2d (%6.1f,%6.1f,%5.1f) %4d' % (s['rank'], s['x'], s['y'], s['z'], s['score']), s['drives'], 'drives', s['happened'], 'rolled', s['rolled'], s['hit'], 'cars', s['cars'], s['drivers'], 'top', s['top'], 'under', s['under'], 'nz', s['nz'], '|', m['what'], m['car'], m['driver'])
