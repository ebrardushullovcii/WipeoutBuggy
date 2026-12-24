"""Race a pack through the ship with the coast's test car, on the shapes that the game's own export makes solid. Drivers weave, cut corners
and get shoved sideways, as in a fight. Also checks the crests, both shortcuts, every jump, a leaning ship and the room for the chase camera.
python source/drive.py [quick]   after solids.py. Four cores need about a minute. Writes drive-results.json"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(HERE)]
import numpy as np
from numba import njit
sys.path.append(str(ROOT / '../map-coast/source')); import roam
from math import *
from multiprocessing import Pool
from scipy.spatial import cKDTree
import route as R

w = roam.load(str(ROOT / 'work/collision.npz')); A = roam.args(w); seen = roam.load(str(ROOT / 'work/seen.npz')); B = roam.args(seen); FREE = np.zeros((0, 4)); WHY = ['time', 'sea', 'STOPPED', 'edge', 'arrived']
S = np.arange(-30, R.L + 60, 1.); _x, _y, _ = R.line(S); tree = cKDTree(np.c_[_x, _y, R.grade(S)])                    # with the height, because the course crosses under itself
SPEEDS = (15.3, 17.2, 21., 26.4, 27.5, 29.)                                # 55, 62 (new car), 76 (today's car), 95 (boost), 99 and 104 km/h
QUICK = 'quick' in sys.argv; LAPS = 40 if QUICK else 100


def station(x, y, z): d, i = tree.query((x, y, z)); return float(S[i]), d
def xy(a, u): x, y, t = R.line(a); return np.c_[x + np.sin(t) * u, y - np.cos(t) * u]
def go(p, v, limit, z):
    t = np.full((int(limit * 60), 4), np.nan); r = roam.drive(*A, p[0, 0], p[0, 1], atan2(p[1, 1] - p[0, 1], p[1, 0] - p[0, 0]), v, limit, t, p[1:].copy(), 13., -1., above=float(z)); return r, t[np.isfinite(t[:, 0])]


def lap_line(u0, u1, wob, ph, push, tilt=0.):
    a = np.arange(6, R.L - 4, 8.); u = u0 + (u1 - u0) * (a / R.L) + wob * np.sin(a / 41 + ph) + .6 * wob * np.sin(a / 17 + 2 * ph)
    for p, d in push: u = u + d * np.exp(-((a - p) / 16) ** 2)
    if tilt: u = u + tilt * np.sin(a / 21. * 2 * pi / 45 + ph) * (a > R.INSIDE[0]) * (a < R.INSIDE[1])                    # what a lean does to a car nobody corrects
    air = np.zeros(len(a), bool)                                          # nobody can steer in the air, so there's nothing to aim for over a gap. The test car would turn round for it
    for p, *_, gap in R.jumps: air |= (a > p - 6) & (a < p + gap + 28)
    return xy(a, np.clip(u, -R.shoulder(a) + 2.5, R.shoulder(a) - 2.5))[~air]
def cut_line(i, off, wob, ph):
    a0, a1 = R.cuts[i]; l = np.arange(0, R.cutlen(i) + 1, 6.); W = np.clip(R.shortcut_width(i, l) - 1.6, 0, 99); x, y, _ = R.short(i, l, np.clip(off + wob * np.sin(l / 23 + ph), -W, W)); return np.r_[xy(np.arange(max(a0 - 40, 2), a0 - 12, 8.), 0), np.c_[x, y], xy(np.arange(a1 + 14, a1 + 28, 6.), 0)]


def missed(t, i):
    """The game puts a car back that drops 1.6 m below the far edge before it gets there. True for a car that never gets there, too."""
    p, *_, gap = R.jumps[i]; x, y, h = (float(k) for k in R.line(p)); l = (t[:, 0] - x) * cos(h) + (t[:, 1] - y) * sin(h); far = (l > gap + .5) & (abs(l) < 200)
    return not far.any() or bool(t[far.argmax(), 2] < R.grade(p + gap) - 1.6)


def tally(ends):
    o = {}
    for r, t in ends:
        if r[0] == 4: continue
        s, _ = station(*t[-1, :3]); k = '%s%s near %d' % (WHY[r[0]], (' ' + w['names'][int(r[6])]) if r[6] >= 0 else '', s // 10 * 10); o[k] = o.get(k, 0) + 1
    return dict(sorted(o.items(), key=lambda k: -k[1]))


@njit(cache=True)
def look(T, start, items, m, lo, P, Q):
    """Share of the way from each P to Q that is free. 1 is a clear view."""
    out = np.ones(len(P))
    for i in range(len(P)):
        d = Q[i] - P[i]; n = np.sqrt((d ** 2).sum()); s, j = roam.ray(T, start, items, m, lo, P[i], d / n, n)
        if j >= 0: out[i] = s / n
    return out
def camera(t, v):
    """The chase camera as BuggyPawn.cpp places it: 8.4 m back, 1.5 m more in the air, and 4.7 m up."""
    k = np.arange(30, len(t), 5); p = t[k, :3] + [0, 0, .6]; way = t[k, :2] - t[k - 12, :2]; way /= np.linalg.norm(way, axis=1)[:, None] + 1e-9; s = np.array([station(*q)[0] for q in t[k, :3]]); up = t[k, 2] - R.grade(s) > .5
    back = 8.4 + .7 * min(v / 29., 1) + 1.5 * up + .5 * (v > 25); eye = p + np.c_[-way * back[:, None], np.full(len(k), 4.7)]; aim = p + [0, 0, .7]; inside = (s > R.INSIDE[0]) & (s < R.INSIDE[1])
    wall = look(w['T'], w['start'], w['items'], w['m'], w['lo'], aim, eye); board = look(seen['T'], seen['start'], seen['items'], seen['m'], seen['lo'], aim, eye); sky = 30. * look(seen['T'], seen['start'], seen['items'], seen['m'], seen['lo'], eye, eye + [0, 0, 30.]); return np.c_[s, wall, board, sky, inside]


def job(j):
    kind, v = j[:2]; g = np.random.default_rng(int(v * 10) + len(kind)); kmh = round(v * 3.6)
    if kind in ('lap', 'lean'):
        rs = [go(lap_line(g.uniform(-7, 7), g.uniform(-7, 7), g.uniform(0, 4), g.uniform(0, 6), [(g.uniform(60, R.L - 60), g.choice([-1, 1]) * g.uniform(5, 11)) for _ in range(5)], 3.2 if kind == 'lean' else 0.), v, 240., R.grade(6)) for _ in range(LAPS)]
        d = sum(r[1] for r, _ in rs); o = dict(test='full laps with shoves' + (', pushed about by the lean' if kind == 'lean' else ''), kmh=kmh, arrived=sum(r[0] == 4 for r, _ in rs), of=LAPS, seconds=round(float(np.median([r[8] / 60 for r, _ in rs if r[0] == 4] or [0])), 1), air_percent=round(100 * sum(r[2] for r, _ in rs) / (d / v)), metres_between_jumps=round(d / max(1, sum(r[9] for r, _ in rs))), bumps_per_lap=round(sum(r[3] for r, _ in rs) / (d / R.L), 2), stopped=tally(rs))
        if kind == 'lap':
            c = np.vstack([camera(t, v) for _, t in rs[:20]]); c = c[c[:, 4] > 0]; near = c[c[:, 1] < .98]; board = c[c[:, 2] < .98]
            o['camera'] = dict(view_free_percent=round(100 * float((c[:, 1] >= .98).mean()), 1), pulled_in_to_half_percent=round(100 * float((c[:, 1] < .5).mean()), 2), worst_near=int(np.median(near[:, 0])) if len(near) else None, roof_or_sign_in_view_percent=round(100 * float((c[:, 2] < .98).mean()), 2), signs_near=sorted({int(k // 20 * 20) for k in board[:, 0]})[:8], least_room_above_m=round(float(c[:, 3].min()), 1), least_at=int(c[c[:, 3].argmin(), 0]))
        return o
    if kind == 'cut':
        i = j[2]; rs = [go(cut_line(i, g.uniform(-4, 4), g.uniform(0, 3.5), g.uniform(0, 6)), v, 40., R.grade(max(R.cuts[i][0] - 40, 2))) for _ in range(60)]; return dict(test='shortcut ' + R.cut_names[i], kmh=kmh, arrived=sum(r[0] == 4 for r, _ in rs), of=60, seconds=round(float(np.median([r[8] / 60 for r, _ in rs])), 1), stopped=tally(rs))
    if kind == 'jump':
        i = j[2]; p, *_, gap = R.jumps[i]; bad = []; leaps = []
        for u in np.linspace(-13, 13, 9):
            for q in (-14, -7, 0, 7, 14):
                x, y, t = R.line(p - 34.); tr = np.full((252, 4), np.nan); r = roam.drive(*A, float(x + sin(t) * u), float(y - cos(t) * u), float(t + radians(q)), v, 4.2, tr, above=float(R.grade(p - 34.))); tr = tr[np.isfinite(tr[:, 0])]; s = station(*tr[-1, :3])[0]; leaps.append(r[7])
                if r[0] in (1, 2) or missed(tr, i): bad.append((r, tr))
        return dict(test='jump %d, %s, %d m gap' % (i + 1, R.jump_names[i], gap), kmh=kmh, arrived=45 - len(bad), of=45, flight_m=round(float(np.median(leaps))), stopped=tally(bad))
    if kind == 'crest':
        out = []
        for p, q in R.crests:
            n = 0
            for u in np.linspace(-6, 6, 7):
                for wob in (0., 1.5, 3.):
                    a = np.arange(max(p - 45, 0), min(p + 100, R.L + 30), 8.); r, t = go(xy(a, u + wob * np.sin(a / 15)), v, 3., R.surface(a[0], u + wob * sin(a[0] / 15)) + .3); s, d = station(*t[-1, :3]); n += r[0] in (1, 2) or d > R.shoulder(s) + 12
            if n: out.append('station %d: %d of 21' % (p, n))
        return dict(test='crests', kmh=kmh, arrived=len(R.crests) - len(out), of=len(R.crests), stopped=out)
    if kind == 'slow':                                                     # the slowest car that still gets across
        i = j[2]; p, *_, gap = R.jumps[i]; x, y, t = (float(k) for k in R.line(p - 34.))
        for k in np.arange(6, 20, .25):
            tr = np.full((400, 4), np.nan); r = roam.drive(*A, x, y, t, k, 6., tr, above=float(R.grade(p - 34.))); tr = tr[np.isfinite(tr[:, 0])]
            if r[0] not in (1, 2) and not missed(tr, i): return dict(test='slowest car over jump %d' % (i + 1), kmh=round(k * 3.6), arrived=1, of=1, stopped={})
        return dict(test='slowest car over jump %d' % (i + 1), kmh=0, arrived=0, of=1, stopped={})
    if kind == 'gate': rs = [go(xy(np.arange(R.L - 70, R.L + (37 if q else 58), 6.), u), v, 12., R.grade(R.L - 70)) for u in np.linspace(-8, 8, 9) for q in (0, 1)]; return dict(test='over the line and up to the gate', kmh=kmh, arrived=sum(r[0] == 4 for r, _ in rs), of=18, stopped=tally(rs))


if __name__ == '__main__':
    jobs = [('lap', v) for v in (17.2, 21., 26.4)] + [('lap', v) for v in (() if QUICK else (15.3,))] + [('lean', v) for v in (17.2, 21.)] + [('cut', v, i) for i in (0, 1) for v in SPEEDS] + [('jump', v, i) for i in range(4) for v in SPEEDS] + [('slow', 0, i) for i in range(4)] + [('crest', 26.4), ('crest', 29.)] + [('gate', v) for v in (17.2, 26.4)]
    job(('gate', 17.2)); camera(go(lap_line(0, 0, 0, 0, []), 17.2, 5., R.grade(6))[1], 17.2)                                # compile once before the work is shared out
    with Pool(4) as p: out = p.map(job, jobs, 1)
    for o in out: print(*['%s=%s' % k for k in o.items() if k[1] or k[0] != 'stopped'])
    if not QUICK: (ROOT / 'drive-results.json').write_text(json.dumps(out, indent=1, ensure_ascii=False, default=int) + '\n')
