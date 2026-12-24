"""All of Clamantha's moves. pose(g, clip, seconds) gives the local matrix of every part that moves, and what is shown or hidden for the moment.
g is what build.py leaves behind. python build.py save writes them into moves.json and the .blend."""
import json
from math import *
from mathutils import Matrix, Vector as V
FPS = 30
Z = V((0, 0, 1)); HOLD = V((4.75, .2, 6.55))                                    # her right shoulder


def blend(a, b, k):
    'between two arm poses. The wrist travels around the shoulder, never through it'
    if not isinstance(a[0], V): return tuple(x + (y - x) * k for x, y in zip(a, b))
    arc = lambda p, q: p.normalized().slerp(q.normalized(), k, p.normalized().lerp(q.normalized(), k)); p, q = a[0] - HOLD, b[0] - HOLD
    return (HOLD + arc(p, q) * (p.length * (1 - k) + q.length * k),) + tuple(arc(x, y) for x, y in zip(a[1:], b[1:]))


def K(t, *keys):
    'keys: (time, value). Soft in and out between them'
    if t <= keys[0][0]: return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = (t - a) / (b - a); k = k * k * (3 - 2 * k); return blend(u, v, k) if isinstance(u, tuple) else u * (1 - k) + v * k
    return keys[-1][1]


def S(t, period, size=1, start=0): return size * sin(tau * t / period + start)
def A(wrist, elbow, fingers, palm): return V(wrist), V(elbow), V(fingers), V(palm)       # for the arm at +X. The other one is mirrored


STAR = A((4.35, -3.5, 9.0), (1, .3, -.8), (-.40, -.30, .85), (-.4, -.9, -.2)); PEARLS = A((4.6, -5.0, 6.7), (1, .1, -.7), (-.75, -.45, .25), (-.3, .8, -.3))
STAR_UP = A((4.55, -3.2, 9.6), (1, .3, -.7), (-.35, -.35, .85), (-.4, -.9, -.2)); DROP = A((3.0, -3.7, 9.1), (1, .2, -.3), (-.45, -.20, -.85), (-.5, .7, -.1)); POINT = A((4.2, -3.6, 8.5), (1, .3, -.8), (-.8, -.2, .2), (-.2, -.9, -.4))
AWAY = A((5.55, -4.0, 7.3), (1, .1, -.6), (.15, -.6, .75), (-.3, -.9, -.2)); SHOCK = A((5.6, -3.0, 10.2), (1, .3, -.3), (.1, -.2, 1), (-.3, -1, 0)); WIDE = A((6.2, -3.2, 9.6), (1, .3, -.6), (.1, -.35, .9), (-.4, -.9, -.2)); HEART = A((3.4, -5.7, 7.5), (1, 0, -.2), (-.9, .1, .3), (0, 1, -.2))
BACK = A((6.0, -2.2, 9.7), (1, .5, -.4), (-.2, .5, .8), (-.8, .2, 0)); THROW = A((4.6, -4.6, 8.3), (1, .1, -.6), (.05, -1, .15), (0, -.1, -1)); LIFT = A((4.9, -3.6, 9.2), (1, .3, -.6), (-.3, -.9, .1), (-.4, -.1, -.9)); LIMP = A((5.60, -.95, 3.75), (.6, .8, .1), (.1, -.1, -1), (-1, 0, 0)); LIMP2 = A((5.52, -1.10, 3.75), (.6, .8, .1), (.05, -.2, -1), (-1, 0, 0))
CAP = A((3.6, -4.9, 7.9), (1, .2, -.6), (-.5, .2, .8), (-.3, .9, .2))


def base(**k):
    'one moment. open: 0 shut, 1 as built. eye: how far the lids are closed, 0 as built, 78 shut'
    d = dict(tilt=0, roll=0, twist=0, up=0, open=1, hat=0, look=(0, 0), eye=(0, 0), brow=((0, 0), (0, 0)), L=PEARLS, R=STAR, pearls=0, stretch=(1, 1, 1, 1), wave=(0, 0, 0, 0), wheel=0, drawer=0, star=1, show=(), hide=(), lock=0, sign=0, spill=0)
    d.update(k); return d


def blink(t, *at): return sum(80 * max(0, 1 - abs(t - a) / .10) for a in at)


def idle(t):                                    # 6 s. Counts, looks over both shoulders, counts again
    look = K(t, (0, 0), (.5, -14), (.9, -14), (1.2, 0), (1.6, 0), (1.9, 14), (2.3, 14), (2.7, 0), (3.1, 30), (3.7, 30), (4.0, -30), (4.6, -30), (5.0, 0), (6, 0)); down = K(t, (0, -4), (.5, -20), (2.3, -20), (2.8, 0), (4.7, 0), (6, -4)); q = K(t, (2.8, 0), (3.1, 1), (4.6, 1), (5.0, 0)); b = blink(t, 1.05, 2.75, 5.4)
    return base(tilt=S(t, 3, .7), roll=S(t, 6, .8), open=1 + S(t, 3, .025) - .10 * q, look=(look, down), eye=(b + 18 * q, b + 18 * q), brow=((-.08 * q + S(t, 3, .02), 9 * q), (.10 * q + S(t, 3, .02), -4 * q)), R=blend(STAR, STAR_UP, .3 + .3 * sin(tau * t / 3)), L=blend(PEARLS, HEART, .5 * q),
                pearls=S(t, 3, 2.5, 1), stretch=tuple(1 + .05 * sin(tau * t / 3 + i * 1.6) for i in range(4)), wave=tuple(4 * sin(tau * t / 3 + i * 1.6) for i in range(4)), hat=S(t, 3, 1.5))


def collect(t):                                 # 1 s. The star falls at 0.45 s
    k = K(t, (0, 0), (.30, 1), (.5, 1), (1, 0)); g = K(t, (0, 1), (.32, .82), (.55, .82), (1, 1)); joy = K(t, (.40, 0), (.55, 1), (.8, 1), (1, 0))
    return base(R=K(t, (0, STAR), (.32, DROP), (.52, DROP), (1, STAR)), star=1 if t < .45 or t > .90 else .001, look=(8 * k, -20 * k), eye=(-10 * k + 40 * joy, -10 * k + 40 * joy), brow=((.12 * k, -4 * k), (.18 * k, -6 * k)), open=1 + .07 * k, tilt=2 * k, up=.10 * joy, pearls=-5 * k, wheel=72 * K(t, (.1, 0), (.9, 1)),
                stretch=(g, 1 + .3 * (g - 1), g, 1 + .3 * (g - 1)), wave=(-10 * k, 0, 10 * k, 0), drawer=K(t, (.35, 0), (.5, 1), (.75, 1), (.95, 0)), hat=4 * joy)


def snap(t):                                    # 1.1 s. Shut at 0.22 s, a look through the crack until 0.7 s
    o = 1 + .14 * sin(pi * t / .10) if t < .10 else max(0, 1 - ((t - .10) / .12) ** 2) if t < .22 else .035 * sin((t - .22) * 40) ** 2 * exp(-(t - .22) * 14) if t < .42 else K(t, (.42, 0), (.52, .20), (.72, .20), (1.02, 1.03), (1.1, 1)); e = K(t, (.10, 0), (.20, 78), (.42, 78), (.54, 34), (.74, 34), (.95, 0)); hit = exp(-(t - .22) * 9) * sin((t - .22) * 42) if t > .22 else 0
    return base(open=o, tilt=K(t, (0, 0), (.09, -4), (.22, 6), (.45, 2), (1.1, 0)) + 1.5 * hit, up=.12 * hit, eye=(e, e), look=(K(t, (.50, 0), (.56, -24), (.62, 24), (.70, 24), (.85, 0)), 0), L=K(t, (0, PEARLS), (.16, AWAY), (.70, AWAY), (1.1, PEARLS)), R=K(t, (0, STAR), (.18, WIDE), (.80, WIDE), (1.1, STAR)), brow=((0, 14 * (o < .5)), (0, -14 * (o < .5))) if 0 else ((K(t, (0, 0), (.2, -.2), (.7, -.2), (1.1, 0)), K(t, (0, 0), (.15, 14), (.7, 14), (1.1, 0))), (K(t, (0, 0), (.2, -.2), (.7, -.2), (1.1, 0)), K(t, (0, 0), (.15, -14), (.7, -14), (1.1, 0)))),
                hat=16 * hit, pearls=10 * hit, show=('CL_Glow',) if .20 < t < .76 else ())


def payout(t):                                  # 1.5 s. A deep sigh, then the sack leaves her hand at 0.95 s
    sigh = K(t, (0, 0), (.35, 1), (.6, 1), (.85, 0)); th = K(t, (.80, 0), (.95, 1), (1.1, 1), (1.5, 0))
    return base(tilt=K(t, (0, 0), (.32, -4), (.62, 3), (.80, -3), (.97, 5), (1.5, 0)), up=K(t, (0, 0), (.32, .15), (.62, -.12), (.9, 0)), open=K(t, (0, 1), (.32, 1.10), (.62, .74), (.95, 1.0), (1.5, 1)), eye=(K(t, (0, 0), (.32, -12), (.62, 58), (.8, 20), (.95, 6), (1.5, 0)),) * 2, brow=((.10 * sigh, -15 * sigh), (.10 * sigh, 15 * sigh)), look=(K(t, (0, 0), (.4, 0), (.62, 10), (.95, 0)), K(t, (0, 0), (.32, 16), (.62, -16), (.95, 0))),
                R=K(t, (0, STAR), (.36, DROP), (.46, DROP), (.62, LIFT), (.79, BACK), (.95, THROW), (1.12, THROW), (1.5, STAR)), L=K(t, (0, PEARLS), (.35, HEART), (.9, HEART), (1.4, PEARLS)), star=.001 if .44 < t < 1.38 else 1, pearls=5 * sigh, hat=-5 * th, drawer=K(t, (.35, 0), (.5, 1), (.75, 1), (1, 0)), wheel=-72 * K(t, (.2, 0), (.7, 1)), stretch=(1 - .12 * sigh,) * 4)


def laugh(t):                                   # 0.9 s loop, for talking too: the upper half claps
    c = sin(pi * t / .45) ** 2; return base(open=.70 + .34 * c, tilt=-1.5 * c, up=.08 * c, eye=(46 + 6 * c,) * 2, brow=((.10 + .06 * c, -6), (.12 + .06 * c, 6)), look=(0, 4), L=blend(PEARLS, HEART, .7 + .15 * c), R=blend(STAR, STAR_UP, c), pearls=S(t, .45, 4), hat=S(t, .45, 5), wave=tuple(S(t, .45, 6, i) for i in range(4)))


SHUT = dict(open=.13, eye=(40, 40), look=(0, -6), L=CAP, R=CAP, tilt=1.5, star=.001, brow=((-.25, 4), (-.25, -4)))


def closed(t):                                  # 4 s loop. After the wave: nearly shut, both hands on the lid
    q = K(t, (2.2, 0), (2.4, 1), (3.2, 1), (3.5, 0)); return base(**{**SHUT, 'open': .13 + S(t, 4, .015) + .05 * q, 'eye': (40 + blink(t, 1.2) * .5 - 14 * q,) * 2, 'look': (K(t, (2.3, 0), (2.5, -26), (2.8, -26), (2.95, 26), (3.2, 26), (3.5, 0)), -6), 'show': ('CL_Glow',), 'tilt': 1.5 + S(t, 4, .5), 'pearls': S(t, 4, 2)})


def mix(a, b, k):
    'from one moment to another'
    out = {}
    for n in a:
        x, y = a[n], b[n]
        if n in ('show', 'hide'): out[n] = y if k > .6 else x
        elif n == 'brow': out[n] = tuple(tuple(u + (v - u) * k for u, v in zip(p, q)) for p, q in zip(x, y))
        elif isinstance(x, tuple): out[n] = blend(x, y, k)
        else: out[n] = x + (y - x) * k
    return out


def arms(t, rest): return K(t, (0, rest), (.35, WIDE), (.5, WIDE), (.8, CAP))    # around the edge of the shell, not through it
def shut(t): q = mix(base(), closed(0), K(t, (.05, 0), (.62, 1))); q.update(L=arms(t, PEARLS), R=arms(t, STAR)); return q      # 0.8 s, into Closed
def reopen(t): q = shut(.8 - t); q['show'] = ('CL_Glow',) if t < .30 else (); return q


def sleep(t):                                   # 4 s loop. For the lullaby singer. The nightcap goes where the hat is
    c = .5 + .5 * sin(tau * t / 4 - pi / 2); return base(open=.42 + .16 * c, tilt=3 - 2 * c, eye=(78, 78), look=(0, -10), brow=((-.02, -8), (-.02, 8)), L=PEARLS, R=blend(LIMP, LIMP2, c), star=.001, pearls=S(t, 4, 2), stretch=(.80 + .03 * c,) * 4, wave=(18, 26, -18, -26), roll=1.5)


def knocked_out(t):                             # 3 s. Shut at 0.75 s, the padlock falls at 1.0 s, the sign at 1.35 s
    hit = K(t, (0, 0), (.14, 1), (.45, 1), (.7, 0)); o = K(t, (0, 1), (.14, 1.18), (.5, 1.10)) if t < .5 else max(0, 1.10 * (1 - ((t - .5) / .25) ** 2)); shake = exp(-(t - .75) * 5) * sin((t - .75) * 34) if t > .75 else 0; lock = 0 if t < .95 else 1 + .18 * exp(-(t - 1.02) * 7) * sin((t - 1.02) * 26) if t > 1.02 else 1.25
    e = K(t, (0, 0), (.14, -34), (.5, -34), (.74, 78)); w = exp(-max(0, t - 1.45) * 1.8) * sin(max(0, t - 1.45) * 7) * 22
    return base(open=o, tilt=K(t, (0, 0), (.14, -7), (.5, -5), (.76, 5), (1.2, 2)) + shake, roll=K(t, (0, 0), (.14, 4), (.5, -3), (.8, 3), (1.3, 2)), up=.10 * shake, twist=0, eye=(e, e), look=(S(t, .16, 10) * hit, 0), brow=((.3 * hit, -16 * hit), (.3 * hit, 16 * hit)), L=K(t, (0, PEARLS), (.16, SHOCK), (.6, SHOCK), (1.15, LIMP), (1.45, LIMP2), (1.8, LIMP)), R=K(t, (0, STAR), (.16, SHOCK), (.6, SHOCK), (1.10, LIMP), (1.40, LIMP2), (1.75, LIMP)),
                star=1 if t < .16 else .001, hat=K(t, (0, 0), (.14, -10), (.76, 8), (1.0, 20), (1.2, 16)), pearls=12 * shake, stretch=(K(t, (0, 1), (.14, 1.15), (.6, 1.1), (1.2, .74)),) * 4, wave=tuple(K(t, (.6, 0), (1.3, v)) for v in (16, 26, -16, -26)), show=(('CL_KO_Padlock',) if t >= .95 else ()) + (('CL_KO_Sign',) if t >= 1.30 else ()) + (('CL_KO_Spill',) if t >= .80 else ()),
                hide=('CL_Pile_1', 'CL_Pile_2', 'CL_Pile_3', 'CL_Pile_4') if t >= .75 else (), lock=lock, sign=w, spill=K(t, (.78, .02), (1.15, 1.06), (1.3, 1)), wheel=K(t, (.7, 0), (1.3, -72)), drawer=K(t, (.7, 0), (.9, 1)))


def revive(t):                                  # 1.4 s. Starts where KnockedOut ends, the padlock bursts at 0.45 s
    k = K(t, (.45, 0), (1.1, 1), (1.4, 1)); q = mix(knocked_out(3), base(), k); rattle = S(t, .11, 1) * (t < .45); q.update(open=.02 * abs(rattle) if t < .45 else K(t, (.45, 0), (.70, 1.14), (1.0, .97), (1.4, 1)), roll=2 * (1 - k) + 1.3 * rattle, eye=(K(t, (.45, 78), (.65, -24), (1.0, 10), (1.4, 0)),) * 2, lock=1 + .12 * rattle, sign=10 * rattle, spill=K(t, (.45, 1), (.9, .02)), star=1 if t > 1.0 else .001,
        show=('CL_KO_Padlock', 'CL_KO_Sign', 'CL_KO_Spill') if t < .45 else ('CL_KO_Spill',) if t < .9 else (), hide=('CL_Pile_1', 'CL_Pile_2', 'CL_Pile_3', 'CL_Pile_4') if t < .8 else ()); return q


CLIPS = {                                       # function, seconds, loop, what happens
    'Idle': (idle, 6., 1, 'Counts the pile, looks over both shoulders, counts again'), 'Collect': (collect, 1., 0, 'A glove brings XP and she drops it in with two fingers, at 0.45 s'), 'Snap': (snap, 1.1, 0, 'Slams shut at 0.22 s, looks through a crack until 0.7 s, opens again'),
    'PayOut': (payout, 1.5, 0, 'A deep sigh, then she throws. The sack leaves her hand at 0.95 s'), 'Laugh': (laugh, .9, 1, 'The upper half claps. For talking too'), 'Shut': (shut, .8, 0, 'After the wave, into Closed'), 'Closed': (closed, 4., 1, 'Nearly shut, light comes out, she peeks'), 'Open': (reopen, .8, 0, 'Out of Closed'),
    'Sleep': (sleep, 4., 1, 'Eyes shut, the shell breathes. For the lullaby singer'), 'KnockedOut': (knocked_out, 3., 0, 'Shut at 0.75 s, padlock at 0.95 s, CLOSED FOR LUNCH at 1.3 s, XP on the steps. Stays shut'), 'Revive': (revive, 1.4, 0, 'Rattles, the padlock is gone at 0.45 s, open at 0.7 s'),
    'Shark_Bite': (None, 1.4, 0, 'The briefcase opens and bites at 0.7 s. For the shark in the window, in the office and on his feet'), 'Shark_Walk': (None, 1., 1, 'Only for X_Shark. Walks on the spot, one loop is 2.0 m')}
R3 = lambda a, axis: Matrix.Rotation(radians(a), 4, axis)


# ───────── the shark. Hands are (place, elbow, fingers, palm) in his own space ─────────
def spot(g, where):
    q = g['SPOTS'][where]; d = dict(lean=0, twist=0, head=(0, 0, 0), jaw=6, lids=28, case=0, hip=(0, 0, 0), swing=0, feet=None); d.update(q); d['hands'] = {s: tuple(V(v) for v in h) for s, h in q.get('hands', {-1: ((-1.22, -.30, 1.78), (-.6, 1, 0), (0, -.1, -1), (1, 0, 0)), 1: ((1.22, -.30, 1.78), (.6, 1, 0), (0, -.1, -1), (-1, 0, 0))}).items()}; return d


def hands(a, b, k): return tuple(x.lerp(y, k) if i == 0 else x.normalized().slerp(y.normalized(), k, y) for i, (x, y) in enumerate(zip(a, b)))


def shark_at(g, where, clip, t):
    d = spot(g, where); q = {s: h for s, h in d['hands'].items()}; n, tn, ti = d['head']
    if clip == 'Shark_Bite':                    # back, forward, SNAP at 0.7 s, chew, home
        k = K(t, (0, 0), (.32, -.35), (.62, 1), (.95, 1), (1.4, 0)); out = (V((.75, -1.62, 2.75 if where != 'office' else 3.45)), V((1, .3, -.3)), V((0, -.75, -.65)), V((-1, 0, 0))); f = max(0, k)
        d.update(lean=d['lean'] + (8 if where != 'office' else 26) * (k if where != 'office' else max(0, k)), twist=-14 * k, head=(n - 4 * f, tn * (1 - f), ti * (1 - f)), jaw=K(t, (0, d['jaw']), (.55, 20), (.72, 2), (.95, 2), (1.15, 14), (1.4, d['jaw'])), lids=K(t, (0, d['lids']), (.4, 8), (.72, 44), (1.0, 44), (1.4, d['lids'])))
        q[1] = hands(q[1], out, f); d['swing'] = d['swing'] * (1 - f) + 82 * f; d['case'] = K(t, (.25, 0), (.60, 74), (.70, 0), (.82, 14), (.92, 0), (1.4, 0))
    elif clip == 'Shark_Walk' and where == 'walk':
        feet = {}
        for s in (-1, 1):
            p = (t + (.5 if s > 0 else 0)) % 1; y, z = (-.5 + 2 * p, 0) if p < .5 else (.5 - 1. * (1 - cos(pi * (2 * p - 1))) / 2, .26 * sin(pi * (2 * p - 1))); feet[s] = (V((s * .30, y, .20 + z)), V((0, -1, .1)))
            h = q[s]; q[s] = (h[0] + V((0, (.34 if s < 0 else .12) * cos(tau * (t + (.5 if s < 0 else 0))) * -1, .04)), *h[1:])
        d.update(feet=feet, hip=(0, 0, -.09 + .035 * cos(tau * 2 * t)), twist=S(t, 1, 7, pi / 2), lean=6, head=(0, -S(t, 1, 5, pi / 2), S(t, 1, 3)), swing=S(t, 1, 8))
    elif clip in ('Idle', 'Closed', 'Sleep', 'KnockedOut', 'Revive'):
        T = CLIPS[clip][1]
        if clip == 'Idle': look = K(t, (0, 0), (1.2, 0), (1.6, -34), (2.6, -34), (3.1, 12), (4.4, 12), (5, 0), (6, 0)); d.update(head=(n + S(t, 3, 1.5), tn + look, ti), lids=d['lids'] + blink(t, 1.4, 4.2) * .6, jaw=d['jaw'] + 6 * max(0, S(t, .5)) * (3.2 < t < 4.2), lean=d['lean'] + S(t, 3, 1.2))
        if clip in ('Closed', 'Sleep'): d.update(lids=(76 if clip == 'Sleep' else d['lids'] + 10), head=(n + (9 if clip == 'Sleep' else 0) + S(t, 4, 1.5), tn, ti), jaw=d['jaw'] + (4 + S(t, 4, 3) if clip == 'Sleep' else 0))
        if clip in ('KnockedOut', 'Revive'):    # hangs over the sill, or over his desk
            k = K(t, (.1, 0), (.8, 1.12), (1.0, 1)) if clip == 'KnockedOut' else K(t, (.35, 1), (1.1, 0)); f = min(1, max(0, k)); d.update(lean=d['lean'] + (26 if where != 'office' else 20) * k, head=(n + 14 * k, tn * (1 - f), ti + 10 * f), lids=d['lids'] + 48 * f, jaw=d['jaw'] + 12 * f)
    d['hands'] = q; return g['shark_pose'](**d)


def pose(g, clip, t, tiers=None):
    f, T, loop, _ = CLIPS[clip]; P = g['P']; t = t % T if loop else max(0, min(t, T)); out = {}; B = lambda n: P[n].matrix_basis; HEAD, HINGE = g['HEAD'], g['HINGE']
    for pre, where in (('L3', 'window'), ('L6', 'office'), ('X', 'walk')):
        if clip.startswith('Shark') and not (clip == 'Shark_Walk' and pre != 'X') or pre != 'X' and not clip.startswith('Shark'):
            M = shark_at(g, where, clip, t)
            for n, up in g['SHARK_PARTS']:
                if f'{pre}_Shark_{n}' in P: out[f'{pre}_Shark_{n}'] = (M[up].inverted() if up else Matrix()) @ M[n]
    if not f: return out, (), ()
    q = f(t); foot = V((0, .5, -.25)); out['CL_Nod'] = Matrix.Translation(foot + Z * q['up']) @ R3(q['roll'], 'Y') @ R3(q['tilt'], 'X') @ R3(q['twist'], 'Z') @ Matrix.Translation(-foot)
    sink = max(0, min(1, (.50 - q['open']) / .42)); sink = sink * sink * (3 - 2 * sink)                 # when the shell shuts, her eyes sink into the cushion
    for jaw, hat, rest in (('CL_Jaw', 'CL_Hat', g['OPEN']), ('S3_Jaw', 'S3_Hat', g['OPEN_GOLD'])):
        a = rest * min(q['open'], 1.12 if rest > -60 else 1.04); out[jaw] = Matrix.Translation(HINGE - HEAD) @ R3(a, 'X'); out[hat] = Matrix.Translation(g['HAT']) @ R3(-a + q['hat'], 'X') @ R3(-8, 'Y')
    for i, (s, n) in enumerate(((-1, 'L'), (1, 'R'))):
        E = g['EYE'][s] - HEAD - Z * .62 * sink; dz, a = q['brow'][i]; out['CL_Eye_' + n] = Matrix.Translation(E) @ R3(q['look'][0], 'Z') @ R3(-q['look'][1], 'X') @ g['LOOK'][s]
        out['CL_Upper_' + n] = Matrix.Translation(E) @ R3(s * 5, 'Z') @ R3(-21 + q['eye'][i] * .72 if q['eye'][i] > 0 else -21 + q['eye'][i], 'X'); out['CL_Brow_' + n] = Matrix.Translation(E + V((s * .10, -.45, 1.36 + dz - .62 * sink))) @ R3(s * 9 + a, 'Y')
        k = q[n]; m = lambda v: V((v.x * s, v.y, v.z)); u, fo, h = g['arm'](s, *(m(v) for v in k)); N = Matrix.Translation(HEAD); out['CL_Arm_' + n] = N.inverted() @ u; out['CL_Fore_' + n] = u.inverted() @ fo; out['CL_Hand_' + n] = fo.inverted() @ h
    r = B('CL_Star'); out['CL_Star'] = r @ Matrix.Scale(q['star'], 4); out['CL_Pearls'] = B('CL_Pearls') @ R3(q['pearls'], 'X')
    for k in (1, 2, 3, 4):
        out[f'CL_Pile_{k}'] = B(f'CL_Pile_{k}') @ Matrix.Diagonal((1 - .06 * sink, 1 - .06 * sink, 1 - .68 * sink, 1)); a, l = B(f'S1_Arm_{k}'), q['stretch'][k - 1]; w = R3(-q['wave'][k - 1], 'Y'); p = a.translation
        arm_ = Matrix.Translation(p) @ w @ Matrix.Translation(-p); out[f'S1_Arm_{k}'] = arm_ @ a @ Matrix.Diagonal((1, 1, l, 1)); gl = B(f'S1_Glove_{k}'); d = gl.translation - p; out[f'S1_Glove_{k}'] = arm_ @ Matrix.Translation(d * (l - 1)) @ gl
    out['S2_Wheel'] = B('S2_Wheel') @ Matrix.Rotation(radians(q['wheel']), 4, g['OUT']); out['S4_Drawer'] = Matrix.Translation(V((0, -.80 * q['drawer'], 0))) @ B('S4_Drawer')
    out['CL_KO_Padlock'] = B('CL_KO_Padlock') @ Matrix.Scale(max(.001, q['lock']), 4); out['CL_KO_Sign'] = B('CL_KO_Sign') @ R3(q['sign'], 'Y'); out['CL_KO_Spill'] = B('CL_KO_Spill') @ Matrix.Scale(max(.001, q['spill']), 4)
    out['CL_Glow'] = B('CL_Glow'); return out, tuple(q['show']), tuple(q['hide'])


def table(g, step=2):
    'moves.json for the game: place, turn (x y z w) and size of each moving part, 15 times a second, in Blender axes and meters'
    d = dict(fps=FPS / step, axes='Blender: Z up, front -Y, meters. rot is x y z w', clips={})
    for c, (f, T, loop, note) in CLIPS.items():
        n = round(T * FPS / step); frames = [pose(g, c, i * step / FPS if not loop or i < n else 0) for i in range(n + 1)]; parts = {}
        for k in frames[0][0]:
            L = [q[0][k].decompose() for q in frames]; turns = []
            for _, q, _ in L: turns.append(-q if turns and q.dot(turns[-1]) < 0 else q)
            e = dict(loc=[[round(v, 3) for v in l] for l, _, _ in L], rot=[[round(v, 4) for v in (q.x, q.y, q.z, q.w)] for q in turns]); size = [[round(v, 3) for v in s] for _, _, s in L]
            for x in ('rot', 'loc'):
                if all(v == e[x][0] for v in e[x]): e[x] = e[x][:1]
            if any(abs(v - 1) > .002 for s in size for v in s): e['size'] = size
            parts[k] = e
        seen = {}
        for kind, j in (('show', 1), ('hide', 2)):                              # from when to when
            for p in sorted({p for q in frames for p in q[j]}): on = [i for i, q in enumerate(frames) if p in q[j]]; seen.setdefault(kind, {})[p] = [round(on[0] * step / FPS, 2), round(min(T, (on[-1] + 1) * step / FPS), 2)]
        d['clips'][c] = dict(seconds=T, loop=bool(loop), about=note, **seen, parts=parts)
    return d
