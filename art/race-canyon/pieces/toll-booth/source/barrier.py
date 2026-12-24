"""The barrier: paper across the whole road, painted to look like more. Every letter is on a piece of its own, so it flies apart between the letters, wherever the car goes through."""
from base import *

WORDS = ['S', 'T', 'O', 'P', '!', None, '1', None, 'S', 'H', 'E', 'L', 'L']; HALF, LOW, HIGH = 12.45, .40, 3.05; SLOPE = .29
W_ = [1.0 if c else .55 for c in WORDS]; W_ = [w * 2 * HALF / sum(W_) for w in W_]; EDGE = [-HALF + sum(W_[:i]) for i in range(len(W_) + 1)]; N = len(WORDS)
MID = [V(((a + b) / 2, 0, (LOW + HIGH) / 2)) for a, b in zip(EDGE, EDGE[1:])]
name = lambda i: 'flap.L' if i == 0 else 'flap.R' if i == N - 1 else 'bit%d' % i
BONES = {'root': ((0, 0, 0), None), **{name(i): (V((EDGE[0], 0, MID[i].z)) if i == 0 else V((EDGE[-1], 0, MID[i].z)) if i == N - 1 else MID[i], 'root') for i in range(N)}}


def build(b):
    b.m = PAINT; r = brush.Random(8); m = 6 if b.level < 2 else 3
    for k in (-1, 1):                                    # two posts beside the road, the only solid thing about it
        x = k * (HALF + .28); b.bone = 'root'; b.lathe([(.42, -1.4), (.42, .22), (.30, .30)], 14, '6f8a92', at(x, 0, 0))
        b.d = -1 if b.level else 0; b.lathe([(.21, .3 + j * .55) for j in range(7)], 12 if b.level < 2 else 7, [CREAM, CORAL], at(x, 0, 0)); b.d = 0
        b.m = LAMP; b.ball((x, 0, 3.85), .34, 'ffc93a', 14, 9); b.m = PAINT; b.lathe([(.26, 3.55), (.34, 3.62), (.26, 3.7)], 12, NAVY2, at(x, 0, 0))
        for z in (.7, 1.75, 2.8): b.box((x - k * .20, -.03, z), (.50, .16, .20), 'b9d3da', None, .02)           # sticky tape
    zz = [[r.uniform(-.13, .13) for j in range(m + 1)] for _ in EDGE]; zz[0] = zz[-1] = [0] * (m + 1); b.d = -1 if b.level else 0
    for i, ch in enumerate(WORDS):
        b.bone = name(i); a, c = EDGE[i], EDGE[i + 1]; n = 3; H = [LOW + (HIGH - LOW) * j / m for j in range(m + 1)]; sag = lambda x: -.14 * (1 - (x / HALF) ** 2)
        P = [V((a + zz[i][j] + (c + zz[i + 1][j] - a - zz[i][j]) * q / n, .03 * sin(3 * (a + (c - a) * q / n) + j), H[j] + sag(a + (c - a) * q / n))) for j in range(m + 1) for q in range(n + 1)]; F = [[j * (n + 1) + q, j * (n + 1) + q + 1, (j + 1) * (n + 1) + q + 1, (j + 1) * (n + 1) + q] for j in range(m) for q in range(n)]
        b.add(P, F, [('d9361f' if (int((sum(P[k].x for k in f) / 4 + 40) / .75) % 2) else 'fff4dc') if m > 3 and (fi < n or fi >= n * (m - 1)) else 'fff4dc' for fi, f in enumerate(F)], False, None, .015); b.add([p + V((0, .035, 0)) for p in P], [f[::-1] for f in F], 'ead9b4', False, None, .02)
        if ch: q = (a + c) / 2; b.letters(ch, 2.25, 'd9361f' if i < 5 else '24404f', lambda x, y, z: V((q + x, -.05 - z, (LOW + HIGH) / 2 + sag(q) + y)), .03, res=2, fit=None)
    b.d = 0; b.soften(.3, .6)


def clips(rig):
    r = brush.Random(5); FLY = [((1 if MID[i].x > 0 else -1) * r.uniform(9., 14.) + MID[i].x * .2, r.uniform(9., 15.), r.uniform(6., 11.), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(9, 17) * r.choice((-1, 1)), r.uniform(0, tau)) for i in range(N)]
    def torn(f, k):
        """The two ends stay on their posts and hang down behind. k: 0 tight, 1 torn."""
        for i, s in ((0, 1), (N - 1, -1)): move(rig, name(i), turn=(('Y', s * 9 * k), ('Z', s * (58 + 12 * sin(tau * f / 30) + 5 * sin(tau * f / 15 + 1)) * k)), shift=(0, 0, -.06 * k))
    def wave(f):
        for i in range(N): move(rig, name(i), shift=(0, .07 * sin(tau * (f - 1) / 60 * 2 + MID[i].x * .45) * (1 - (MID[i].x / HALF) ** 2), 0))
    clip(rig, 'Toll_Paper', 61, wave, 3)
    def burst(f):
        t = (f - 1) / 30; torn((f - 1) % 60, ease((f - 1) / 6) + .45 * spring(f, 7, .7, 6) * (f >= 7))
        for i in range(1, N - 1):
            vx, vy, vz, a, b_, sp, ph = FLY[i]; dr = (1 - exp(-1.7 * t)) / 1.7; p = V((vx * dr * 1.5 + .5 * sin(5 * t + ph) * min(1, t * 1.5), vy * dr * 1.6 + 9 * dr * .35, vz * dr * 1.25 - 2.9 * t * t * .85)); floor_ = p.y * SLOPE - MID[i].z + .5; out = lin(f, 26 + 14 * abs(a), 58)
            p.z = max(p.z, floor_); move(rig, name(i), shift=p, turn=(('X', -(sp * 22) * (1 - exp(-1.4 * t)) ), ('Z', 60 * a * min(1, t * 2)), ('Y', 70 * b_ * min(1, t * 1.6) + 20 * sin(7 * t + ph))), size=max(GONE, 1 - out * (1 - GONE)))
    clip(rig, 'Toll_Paper_Burst', 61, burst, 1)
    def flap(f): torn(f - 1, 1); [move(rig, name(i), size=GONE) for i in range(1, N - 1)]
    clip(rig, 'Toll_Paper_Torn', 61, flap, 2)
