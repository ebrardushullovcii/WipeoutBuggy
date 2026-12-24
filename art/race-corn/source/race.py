"""Is the second lap really better because of what got flattened in the first one? The player and seven rivals race both laps, and every car on the ground lays the corn
flat within 3 m, for the rest of the race. Standing corn slows down, flat corn drives like grass.

  python source/race.py        after land.py. Writes data/corn-results.json, in about half a minute on 4 cores

Kept simple on purpose: every car follows its line, speeds up and gets slowed down as in the game, and rivals catch up with the numbers in data/race_rules.csv and
race_rivals.csv. No items, no ramming, no spins. So compare the rows with each other, and don't read the seconds as lap times."""
import csv, json, sys
sys.path[:0] = ['source']
import numpy as np
from math import *
from numba import njit, prange
import route as R
from land import roads
q = np.load('work/land.npz'); CORN = q['corn'].astype(np.uint8); X0, Y0 = (float(v) for v in q['corn0']); CELL = 3.
rules = {r['Name']: float(r['Value']) for r in csv.DictReader(open('../../data/race_rules.csv'))}; rivals = list(csv.DictReader(open('../../data/race_rivals.csv')))
PACE = np.array([1.] + [float(r['Pace']) * rules['LevelPace'] for r in rivals]); BRAVE = np.array([0.] + [float(r['Brave']) for r in rivals]); GRID = np.array([0.] + [float(r['Grid']) for r in rivals]); PACK = np.array([rules[k] for k in ('PackNear', 'PackFar', 'PackHelp', 'PackHold', 'PackLag')])
SA = np.arange(-40, R.L + 60, 1.); LX, LY, LT = R.line(SA); CUT = np.array([(a, b, R.cutlen(i), *R.line(a)) for i, (a, b) in enumerate(R.cuts)], float); LIPS = np.array([(p, g[4]) for p, g in zip(R.J, R.jumps)])
TOP, BOOST, GRASS, HALF = 21., 26.4, .94, 3.                # today's car and its boost, what grass leaves of the speed, and how far to each side the corn goes flat
ROAD, MOW, WAIT, ONCE, LOOK = range(5)                      # what the player does at a shortcut: never, always, only in lap 2, only in lap 1, or whenever half of it is flat
TODAY, FOLLOW, RIA, GHOSTS = range(4)                       # rivals: throw the dice as they do now, or take only what's half flat, or that but the bravest one goes in anyway, or as now without flattening anything


@njit(cache=True)
def place(s, u, cut, l, LX, LY, LT, CUT):
    if cut >= 0: _, _, _, x, y, t = CUT[cut]; return x + l * cos(t) + u * sin(t), y + l * sin(t) - u * cos(t), t
    k = min(max(int(s + 40), 0), len(LX) - 2); f = s + 40 - k; t = LT[k]; return LX[k] * (1 - f) + LX[k + 1] * f + sin(t) * u, LY[k] * (1 - f) + LY[k + 1] * f - cos(t) * u, t


@njit(cache=True)
def stands(C, x, y): i, j = int(floor((x - X0) / CELL)), int(floor((y - Y0) / CELL)); return C[j, i] if 0 <= i < C.shape[1] and 0 <= j < C.shape[0] else 0


@njit(cache=True)
def flat_share(C, whole, cut, CUT, wide=1.5):
    """How much of the corn on a car's way through this shortcut is already flat."""
    n = f = 0; _, _, d, x, y, t = CUT[cut]
    for l in np.arange(0., d, 1.5):
        for u in (-wide, 0., wide):
            a, b = x + l * cos(t) + u * sin(t), y + l * sin(t) - u * cos(t)
            if stands(whole, a, b): n += 1; f += 1 - stands(C, a, b)
    return f / max(n, 1)


@njit(cache=True)
def race(seed, slow, player, rule, skill, C0, LX, LY, LT, CUT, LIPS, PACE, BRAVE, GRID, PACK, L):
    np.random.seed(seed); C = C0.copy(); N = len(PACE); dt = 1 / 30.; s = -3. - 3.5 * GRID; s[0] = -3. - 3.5 * 7; v = np.zeros(N); cut = np.full(N, -1); l = np.zeros(N); asked = np.full(N, -1); take = np.zeros(N, np.bool_); done = np.zeros(N); fuel = np.random.uniform(2., 9., N); fire = np.zeros(N)
    lane = np.random.normal(0, 1.3, N); wob = np.random.uniform(.3, 1.6, N); ph = np.random.uniform(0, 6.28, N); air = np.zeros(N); seen = np.zeros(4); through = np.full(4, np.nan)
    for step in range(30 * 260):
        t = step * dt
        for i in range(N):
            if done[i] > 0: continue
            ahead = s[i] - s[0] + PACK[4]; k = min(max((abs(ahead) - PACK[0]) / (PACK[1] - PACK[0]), 0.), 1.); k = k * k * (3 - 2 * k); pace = PACE[i] * (1 + (-PACK[3] if ahead > 0 else PACK[2]) * k) if i else skill
            for c in range(4):                             # the choice falls 40 m before the fork
                if asked[i] < c and 0 < CUT[c, 0] - s[i] < 40:
                    asked[i] = c; lane[i] = np.random.normal(0, 1.5); f = flat_share(C, C0, c, CUT)
                    if i == 0: seen[c] = f; take[i] = player == 1 or (player == 2 and c > 1) or (player == 3 and c < 2) or (player == 4 and f >= .5)
                    elif rule in (1, 2) and f < .5: take[i] = rule == 2 and BRAVE[i] > .8
                    else: take[i] = np.random.random() < (max(BRAVE[i], .6) if rule in (1, 2) else BRAVE[i]) * (.95 if c == 0 else .75)
            if cut[i] < 0 and take[i] and s[i] >= CUT[asked[i], 0]: cut[i] = asked[i]; l[i] = 0.; take[i] = False
            c = cut[i]; u = lane[i] + wob[i] * sin(t * .7 + ph[i]); x, y, h = place(s[i], u, c, l[i], LX, LY, LT, CUT); m = 1.
            if c >= 0:
                m = GRASS; n = 0.
                for e in (-1., 1.): n += .5 * stands(C, x + 5.2 * cos(h) + e * sin(h), y + 5.2 * sin(h) - e * cos(h))
                if air[i] <= 0: m *= 1 - (1 - slow) * n
                if c % 2 and l[i] < CUT[c, 2] / 2 <= l[i] + v[i] * dt: air[i] = 2 * .2 * v[i] / 9.81        # off the ridge of the barn
            else:
                for p, gap in LIPS:
                    if s[i] < p <= s[i] + v[i] * dt: air[i] = max(gap, 1.7 * v[i]) / max(v[i], 1.)
            air[i] -= dt; fuel[i] -= dt
            if fuel[i] < 0 and c < 0 and air[i] <= 0: fire[i] = 3.2 if i == 0 or np.random.random() < .8 else 1.6; fuel[i] = np.random.uniform(11, 17)
            fire[i] -= dt; top = (BOOST if fire[i] > 0 else TOP) * pace * m
            if air[i] <= 0:
                v[i] = max(0., v[i] + (13. * m * min((1 - v[i] / top) * 2.4, 1.) if v[i] < top else -min((v[i] - top) * .9, 7.)) * dt)
                if c >= 0 and not (rule == 3 and i > 0):
                    a0, b0 = int(floor((x - X0) / CELL)), int(floor((y - Y0) / CELL))
                    for b in range(max(b0 - 1, 0), min(b0 + 2, C.shape[0])):
                        for a in range(max(a0 - 1, 0), min(a0 + 2, C.shape[1])):
                            if (X0 + (a + .5) * CELL - x) ** 2 + (Y0 + (b + .5) * CELL - y) ** 2 <= HALF * HALF: C[b, a] = 0
            if c >= 0:
                l[i] += v[i] * dt; s[i] = CUT[c, 0] + l[i] / CUT[c, 2] * (CUT[c, 1] - CUT[c, 0])
                if l[i] >= CUT[c, 2]: s[i] = CUT[c, 1] + l[i] - CUT[c, 2]; cut[i] = -1
            else: s[i] += v[i] * dt
            if s[i] >= L: done[i] = t + dt * (1 - (s[i] - L) / max(v[i] * dt, 1e-6))
        if done[0] > 0: break
    return done[0], 1. + np.sum((done[1:] > 0) & (done[1:] < done[0])), seen


@njit(cache=True, parallel=True)
def many(n, slow, player, rule, C0, LX, LY, LT, CUT, LIPS, PACE, BRAVE, GRID, PACK, L):
    out = np.zeros((n, 6))
    for k in prange(n):
        skill = .82 + .08 * ((k * .618) % 1.)               # about as fast as the rivals
        a, b, f = race(k, slow, player, rule, skill, C0, LX, LY, LT, CUT, LIPS, PACE, BRAVE, GRID, PACK, L); out[k, 0] = a; out[k, 1] = b; out[k, 2:] = f
    return out


def runs(slow, player, rule, n=480): return many(n, slow, player, rule, CORN, LX, LY, LT, CUT, LIPS, PACE, BRAVE, GRID, PACK, float(R.L))


if __name__ == '__main__':
    out = []; names = ['stay on the road', 'both shortcuts, both laps', 'shortcuts only in lap 2', 'shortcuts only in lap 1', 'whatever is half flat']; who = ['rivals as today', 'rivals only take flat lanes', 'rivals only take flat lanes, except Ria', 'rivals as today, but only the player flattens']
    for rule in range(4):
        for slow in (.5, .55, .6, .7) if rule < 2 else (.55,):
            base = runs(slow, ROAD, rule); print('\n%s, standing corn leaves %d%% of the speed' % (who[rule], slow * 100))
            for p in range(5):
                r = runs(slow, p, rule); d = r[:, 0] - base[:, 0]; row = dict(rivals=who[rule], standing_corn_leaves=slow, player=names[p], seconds=round(float(r[:, 0].mean()), 1), against_the_road=round(float(d.mean()), 1), place=round(float(r[:, 1].mean()), 1), first=round(float((r[:, 1] == 1).mean()), 2), flat_when_the_player_comes=[round(float(v), 2) for v in r[:, 2:].mean(0)]); out.append(row)
                print('  %-26s %6.1f s  %+5.1f s  place %.1f  first %3d%%  flat on arrival: lap 1 %3d%% %3d%%, lap 2 %3d%% %3d%%' % (names[p], row['seconds'], row['against_the_road'], row['place'], row['first'] * 100, *[100 * v for v in row['flat_when_the_player_comes']]))
    json.dump(out, open('data/corn-results.json', 'w'), indent=1)
