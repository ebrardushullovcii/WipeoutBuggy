"""The wave he sends: a rolling wall of water that wears his crown in foam. Origin on the ground in the middle of its front, forward is -Y."""
from base import *
import water as W
BONES = {'root': ((0, 0, 0), (0, 0, 1), None), 'mid': ((0, 2.2, .2), (0, 2.2, 3), 'root'), 'lip': ((0, 1.6, 4.0), (0, .4, 5.2), 'mid'), 'crown': ((0, 1.2, 5.2), (0, 1.2, 7.4), 'lip')}
for s, t in ((1, '.L'), (-1, '.R')): BONES.update({'wing' + t: ((s * 4.6, 2.6, .2), (s * 4.6, 2.6, 2.6), 'mid'), 'tip' + t: ((s * 4.6, 2.2, 3.0), (s * 4.6, 1.2, 4.0), 'wing' + t)})


def model(M):
    w = W.Water(); wide = 9.0
    def sec(x):
        a = abs(x); e = max(0, 1 - a ** 3) ** .5; H = max(.15, 5.2 * e * (1 - .22 * a)); y = 2.4 * a ** 2
        return [(x * wide, y + p * (.35 + .65 * e), z * H / 5.2) for p, z in ((0, 0), (.5, .35), (1.25, 1.3), (1.55, 2.6), (1.15, 3.9), (.2, 4.75), (-.35, 4.7), (-.2, 5.15), (.9, 5.2), (2.2, 4.4), (3.4, 2.6), (4.8, 1.0), (6.2, 0))]
    S = [cr(sec(sin(pi / 2 * q)), 2) for q in np.linspace(-1, 1, 33)]; n = len(S[0]) - 1; P = w.grid(lambda u, v: S[int(round(u * 32))][int(round(v * n))], 32, n, lambda p, u, v: W.shade(p.z, 5.2)); a = w.build('KW_Water', M['water']); m = Mesh(); W.foam_line(m, [p + V((0, -.1, .02)) for p in P[12][2:-2]], .42, M, 1); W.foam_line(m, [p + V((0, -.2, 0)) for p in P[0]], .5, M, 2); W.foam_line(m, [p + V((0, -.7, -.05)) for p in P[0][3:-3:2]], .34, M, 3, .8)
    for i, (x, h) in enumerate(((-3.6, 2.2), (-1.85, 2.8), (0, 3.6), (1.85, 2.8), (3.6, 2.2))):      # the crown: broad points on one band
        b = V((x, .75 + .05 * x * x, 4.7 - .05 * x * x)); up = V((x * .1, -.1, 1)); m.loft([(b + up * h * t, X * r, Y * r * .5) for t, r in ((0, 1.12), (.25, .98), (.5, .68), (.75, .36), (.94, .1))], M['foam' if i % 2 == 0 else 'foam2'], 14); m.ball(b + up * h, .3, M['foam'], 10, 7)
    W.foam_line(m, [V((x, .3 + .05 * x * x, 5.25 - .05 * x * x)) for x in np.linspace(-4.5, 4.5, 15)], .5, M, 5)
    b = m.build('KW_Foam')
    for o in (a, b):
        c = coords(o); x, y, z = c.T; ax = np.abs(x); L = (x > 0) * 1.; side = st(ax, 2.6, 5.2)[:, 0]; up = st(z, 2.4, 4.4)[:, 0]; cw = st(z, 5.35, 5.9)[:, 0] * (1 - st(ax, 4.6, 5.2)[:, 0]); q = {'crown': cw, 'lip': up * (1 - side) * (1 - cw), 'mid': (1 - up) * (1 - side) * (1 - cw)}
        for t, k in (('.L', L), ('.R', 1 - L)): q['wing' + t] = side * (1 - up) * k * (1 - cw); q['tip' + t] = side * up * k * (1 - cw)
        put(o, q)
    return [a, b]


def clips(arm):
    def p(rise=1, t=0, lean=0, low=0):
        q = my.Pose(BONES); q.set('mid', lean, 0, 0, off=(0, 0, -7.6 * (1 - rise) - low)); q.set('lip', 8 * sin(t) + lean * .8); q.set('crown', 9 * sin(t - .9), 5 * sin(t + 1), 0)
        for i, (s, k) in enumerate(((1, '.L'), (-1, '.R'))): q.set('wing' + k, 0, s * 3 * sin(t + i), 0, off=(0, .25 * sin(t + 1.4 + i), 0)); q.set('tip' + k, 9 * sin(t + .8 + i) + lean * .8)
        return q
    my.clip(arm, 'Roll', 24, True, lambda f: p(1, tau * f / 24), floor=False); my.clip(arm, 'Rise', 14, False, lambda f: p(my.track(f, (0, 0), (10, 1.1, 'out'), (14, 1)), tau * f / 24 - tau * 14 / 24, -10 * (1 - f / 14)), floor=False); my.clip(arm, 'Break', 26, False, lambda f: p(1 - ease_(f / 26), tau * f / 24, 46 * ease_(f / 18)), floor=False)
def ease_(t): return my.ease(t)
