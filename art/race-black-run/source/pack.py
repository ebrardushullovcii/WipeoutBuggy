"""Race the coast's simple test car over Black Run, on everything the game collides with. Drivers weave, cut corners and get shoved sideways.
Shows what stops them. Normal gravity, no springs. Run source/check.py first. python source/pack.py   (about a minute; adds to drive-results.json)"""
import sys, json; sys.path[:0] = ['source']; import numpy as np, numba; sys.path.append('../map-coast/source'); import roam
from math import *
from multiprocessing import Pool
from scipy.spatial import cKDTree
import route as R
w = roam.load('work/collision.npz'); A = roam.args(w); Q = np.zeros((0, 4)); WHY = ['time', 'sea', 'STOPPED', 'edge', 'arrived', 'turned round']
S = np.arange(-30, R.L + 60, 1.); tree = cKDTree(np.c_[R.line(S)[0], R.line(S)[1]]); SPEEDS = (17.2, 21., 26.4, 29.)      # 62, 76, 95 and 104 km/h
def xy(a, u): x, y, t = R.line(a); return np.c_[x + np.sin(t) * u, y - np.cos(t) * u]
def go(p, v, limit, top):
    """Why it ended, where, what, seconds, share in the air. A car that flies past one of its marks turns round for it. That's the driver's fault: a lap goes on from there with the next mark."""
    t = np.full((int(limit * 60), 4), np.nan); r = roam.drive(*A, p[0, 0], p[0, 1], atan2(p[1, 1] - p[0, 1], p[1, 0] - p[0, 0]), v, limit, t, p[1:].copy(), 13., -1., above=float(top)); s = S[tree.query(t[:r[8] + 1, :2])[1]]; m = np.r_[s[:15].repeat(1), s[:-15]][:len(s)]; back = np.flatnonzero((m - s > 4) & (m - s < 30))
    if len(back) and limit > 100: k = back[0]; return 5, int(s[:k].max()), -1, k / 60, r[2] * k / r[8]
    return r[0], int(s[-1]), int(r[6]), r[8] / 60, r[2]
def lap(g):
    a = np.arange(6, R.L - 4, 8.); u0, u1 = g.uniform(-7, 7, 2); b = g.uniform(0, 4); f = g.uniform(0, 6); u = u0 + (u1 - u0) * (a / R.L) + b * np.sin(a / 41 + f) + .6 * b * np.sin(a / 17 + 2 * f)
    for _ in range(5): u = u + g.choice([-1, 1]) * g.uniform(5, 11) * np.exp(-((a - g.uniform(60, R.L - 60)) / 16) ** 2)
    for p, *_ in R.jumps: u, a = u[(a < p - 24) | (a > p + 90)], a[(a < p - 24) | (a > p + 90)]      # nobody steers in the air
    return a, xy(a, np.clip(u, -R.shoulder(a) + 2.5, R.shoulder(a) - 2.5))
def whole(a, p, v):
    time = air = again = 0
    while True:
        r = go(p, v, 240., R.grade(float(a[0]))); time += r[3]; air += r[4]; k = a > r[1] + 8
        if r[0] != 5 or k.sum() < 4: return (4 if r[0] == 5 else r[0], r[1], r[2], time, air, again)
        a, p = a[k], p[k]; again += 1
def cut(i, off, wob, ph): a0, a1 = R.cuts[i]; l = np.arange(0, R.cutlen(i) + 1, 6.); W = np.clip(R.shortcut_width(i, l) - 1.6, 0, 99); x, y, _ = R.short(i, l, np.clip(off + wob * np.sin(l / 23 + ph), -W, W)); return np.r_[xy(np.arange(max(a0 - 90, 2), a0 - 12, 8.), 0), np.c_[x, y], xy(np.arange(a1 + 14, a1 + 80, 8.), 0)]
def tally(rs):
    o = {}
    for r in rs: k = '%s %s near %d' % (WHY[r[0]], w['names'][r[2]] if r[2] >= 0 else 'ground' if r[0] == 2 else '', r[1] // 10 * 10); o[k] = o.get(k, 0) + 1
    return dict(sorted(o.items(), key=lambda t: -t[1]))
def job(j):
    kind, v, i = j; g = np.random.default_rng(int(v * 10) + len(kind)); kmh = round(v * 3.6)
    if kind == 'jump':
        p, *_, gap = R.jumps[i]; ok = 0; bad = []; far = []
        for u in np.linspace(-13, 13, 9):
            for q in (-14, -7, 0, 7, 14):
                x, y, t = R.line(p - 34.); r = roam.drive(*A, float(x + sin(t) * u), float(y - cos(t) * u), float(t + radians(q)), v, 6., Q, above=float(R.grade(p - 34.))); at = int(S[tree.query((r[4], r[5]))[1]]); good = r[0] not in (1, 2) and at > p + gap; ok += good; far.append(r[7]); bad += [] if good else [(r[0], at, int(r[6]))]
        return dict(test='jump %d, %d m gap' % (i + 1, gap), kmh=kmh, arrived=ok, of=45, flight_m=round(float(np.median(far))), stopped=tally(bad))
    n = 60; paths = [lap(g) for _ in range(n)] if kind == 'lap' else [cut(i, g.uniform(-4, 4), g.uniform(0, 3.5), g.uniform(0, 6)) for _ in range(n)]
    rs = [whole(*p, v) if kind == 'lap' else go(p, v, 40., R.grade(float(S[tree.query(p[0])[1]]))) + (0,) for p in paths]; done = [r for r in rs if r[0] == 4]
    return dict(test='full laps with shoves' if kind == 'lap' else R.cut_names[i], kmh=kmh, arrived=len(done), of=n, missed_marks=sum(r[5] for r in rs), seconds=round(float(np.median([r[3] for r in done] or [0])), 1), air_percent=round(100 * sum(r[4] for r in done) / max(sum(r[3] for r in done), 1)), stopped=tally([r for r in rs if r[0] != 4]))
if __name__ == '__main__':
    jobs = [('lap', v, 0) for v in SPEEDS] + [('cut', v, i) for i in (0, 1) for v in SPEEDS] + [('jump', v, i) for i in range(3) for v in (13., 15., *SPEEDS)]; job(('jump', 17.2, 0))
    with Pool(3) as p: out = p.map(job, jobs, 1)
    for o in out: print(*['%s=%s' % k for k in o.items()])
    try: old = json.load(open('drive-results.json', encoding='utf8'))
    except FileNotFoundError: old = {}
    json.dump({**old, 'the simple test car': out}, open('drive-results.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False, default=int)
