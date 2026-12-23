"""All clips of Big Brenda. Frame numbers in here are the ones from the README: the first frame is 1."""
from pose import *
import anim
import judge
from anim import Track, ease, bump
SPEED = 4.5 / 40; CLIPS = {}


def move(name, last, loop=False):
    """last: number of the last frame. Loops end on a copy of frame 1."""
    def deco(fn): CLIPS[name] = (last, loop, fn); return fn
    return deco


def tr(f, *k): return Track(q=list(k))('q', f)
wave = lambda f, period, ph=0.: sin(tau * f / period + ph)
def crow(f, a, b):
    """Keith: takes a breath, then lets everybody know."""
    k = tr(f, (a - 8, 0), (a, 1, 'o'), (b, 1), (b + 7, 0)); i = tr(f, (a - 14, 0), (a - 6, 1), (a, 0)); j = 1 if f % 2 else -1; on = 1 if a <= f <= b else 0
    return dict(khp=-34 * k + 16 * i, kb=34 * k + 3 * on * j, kw=70 * k + 9 * on * j, kp=-10 * k + 12 * i, kz=.1 * k - .04 * i, kt=-25 * k, khr=2.5 * on * j)


def step(t):
    """One foot. t in frames from the middle of its time on the ground, 24 frames down and 16 in the air."""
    t = (t + 12) % 40 - 12
    if t <= 12: return dict(y=SPEED * t, z=.0 + .22 * max(0, (t - 7) / 5) ** 2, p=18 * max(0, (t - 7) / 5) ** 2 - 10 * max(0, (-8 - t) / 4))
    u = (t - 12) / 16; e = ease(u); return dict(y=SPEED * 12 * (1 - 2 * e), z=.22 * (1 - u) ** 2 + 1.0 * sin(pi * u) ** 1.2, p=18 * (1 - u) + 26 * sin(pi * min(1, u * 1.3)) * (1 - u) - 10 * u)


def walk(f):
    f = (f - 1) % 40; h = f % 20; L, R = step(f), step(f + 20); w = tau * f / 40
    y = -.7875 + SPEED * h if h <= 14 else -.7875 + SPEED * 14 - SPEED * 14 * ease((h - 14) / 6); snap = bump(h, 13, 21) if h > 13 else 0; after = (math.exp(-h / 3.2) * cos(h * 1.05)) if h < 14 else 0
    s = dict(ly=L['y'], lz=L['z'], lp=L['p'], ry=R['y'], rz=R['z'], rp=R['p'], lt=5, rt=5, hy=y, hz=-.12 * snap, hp=9 * snap, bz=-.2 + .17 * cos(2 * w), bx=.24 * cos(w), roll=-4.5 * cos(w), yaw=4 * sin(w), pitch=1.8 * sin(2 * w + .6), tr=7 * sin(w - .5), tp=5 * sin(2 * w - .6),
             cp=13 * snap - 11 * after, wp=26 * snap - 24 * after, wr_=3 * sin(w), sp=7 * sin(2 * w - .5), sr=9 * sin(w - .7), ro=5 * sin(w - .5), wo=3 + 3 * sin(2 * w - .8), ex=9 * sin(w), lidl=.03, lidr=.03,
             kz=.05 + .05 * cos(2 * w - 1.2), kp=5 * sin(2 * w - 1.4), kr=5 * cos(w - .6), khp=-5 * sin(2 * w - 2.0), khy=10 * sin(w), kw=10 + 10 * cos(2 * w - 1.6), kt=8 * sin(2 * w - 2.2), kb=6 + 6 * sin(2 * w))
    return s


W0 = walk(1)
def settle(f, last, s, a=7, b=9):
    """Every clip that isn't a loop of its own starts and ends on the first frame of the walk."""
    k = ease((f - 1) / a) * ease((last - f) / b); lift = .28 * (bump(f, 1, 1 + a) + bump(f, last - b, last)); out = mix(W0, s, k); out['lz'] += lift * (abs(s.get('ly', 0)) > .15) if 'lz' in out else 0; return out


move('Walk', 41, True)(walk)
STAND = dict(lt=6, rt=6, lidl=.03, lidr=.03, kb=4)


@move('Entrance', 110)
def entrance(f):
    up = tr(f, (1, -10.2), (12, -5.6, 'o'), (58, -5.6), (64, -6.6), (76, 1.15, 'o'), (84, -.25), (92, .1), (100, 0)); body = tr(f, (1, -11.2), (58, -10.9), (64, -11), (75, .75, 'out'), (81, -.7), (88, .18), (96, 0)); look_ = tr(f, (14, 0), (20, 62, 'o'), (30, 62), (37, -62, 'o'), (47, -62), (53, 0, 'o'))
    legs_ = min(0, tr(f, (1, -11), (62, -11), (74, 0, 'out'))); q = bump(f, 64, 82)
    s = dict(STAND, bz=body, lz=legs_, rz=legs_, pitch=tr(f, (62, 14), (74, -13), (84, 5), (92, 0)), hz=up, hy=tr(f, (1, 1.2), (60, 1.2), (76, -.5), (92, 0)), hyaw=look_, hp=tr(f, (12, -10), (20, 6), (53, 6), (57, 16), (64, 10), (76, -16, 'o'), (88, 3), (96, 0)), hr=4 * wave(f, 9) * bump(f, 53, 60), ex=tr(f, (14, 0), (18, 24), (30, 24), (34, -24), (47, -24), (51, 0)),
             lidl=tr(f, (1, .3), (10, -.6), (53, -.4), (57, .55), (66, .55), (74, -.8), (92, .05)), lidr=tr(f, (1, .3), (10, -.6), (53, -.4), (57, .3), (66, .3), (74, -.8), (92, .05)), cp=16 * sin((f - 12) * .7) * math.exp(-max(0, f - 12) / 9) * (f > 12) + 26 * sin((f - 75) * .75) * math.exp(-max(0, f - 75) / 8) * (f > 75), wp=30 * sin((f - 75) * .6) * math.exp(-max(0, f - 75) / 10) * (f > 75), beak=tr(f, (64, 0), (74, 26, 'o'), (88, 22), (95, 0)),
             wl=tr(f, (64, 0), (75, .95, 'o'), (90, .9), (102, 0)), wr=tr(f, (64, 0), (75, .95, 'o'), (90, .9), (102, 0)), fl=tr(f, (64, -30), (76, 34, 'o'), (83, 4), (89, 26), (102, 0)), fr=tr(f, (64, -30), (76, 34, 'o'), (83, 4), (89, 26), (102, 0)), tp=-22 * q, sp=24 * sin((f - 72) * .5) * math.exp(-max(0, f - 72) / 11) * (f > 72), sr=12 * sin((f - 72) * .4) * math.exp(-max(0, f - 72) / 11) * (f > 72))
    s.update(crow(f, 80, 97)); k = ease((110 - f) / 9); return mix(W0, s, k)


@move('Lay', 75)
def lay(f):
    sit = tr(f, (1, 0), (6, .25), (18, -2.75, 'in'), (22, -2.45, 'out'), (26, -2.62), (43, -2.62), (46, -1.2, 'out'), (52, -2.0), (57, -2.0), (68, 0)); w = 1 if 24 <= f <= 43 else 0; wg = sin((f - 24) / 19 * tau * 4) * bump(f, 23, 44) ** .4 if w else 0; pop = bump(f, 43, 56)
    return settle(f, 75, dict(STAND, bz=sit, by=.2 * bump(f, 6, 60), roll=9 * wg, yaw=7 * wg, bx=.3 * wg, pitch=tr(f, (6, 0), (18, -7), (43, -9), (46, 15, 'out'), (54, 6), (66, 0)), ly=-.8 * bump(f, 6, 68) ** .5, ry=-.8 * bump(f, 6, 68) ** .5, lx=.35 * bump(f, 6, 68) ** .5, rx=-.35 * bump(f, 6, 68) ** .5, lt=6 + 14 * bump(f, 6, 68), rt=6 + 14 * bump(f, 6, 68),
        hz=tr(f, (6, 0), (19, -1.9), (24, -1.5), (41, -1.75), (44, .45, 'o'), (50, .3), (60, .15), (68, 0)), hy=tr(f, (6, 0), (20, .7), (42, .8), (44, -.2), (60, 0)), hp=tr(f, (20, 0), (41, 9), (44, -12, 'o'), (52, -6), (56, 12), (66, 0)), hyaw=tr(f, (50, 0), (55, -70, 'o'), (62, -70), (67, 0)), hr=-3 * wg,
        lidl=tr(f, (8, 0), (20, .5), (41, .85), (44, -1, 'o'), (54, -.8), (62, 0)), lidr=tr(f, (8, 0), (20, .5), (41, .85), (44, -1, 'o'), (54, -.8), (62, 0)), cross=tr(f, (41, 0), (44, 9), (52, 9), (56, 0)), beak=tr(f, (41, 0), (44, 30, 'o'), (53, 26), (58, 4), (66, 0)), wo=tr(f, (8, 0), (20, 9), (43, 9), (46, 24, 'o'), (56, 6), (66, 0)) + 3 * wg, tp=tr(f, (8, 0), (22, 14), (43, 10), (46, -38, 'o'), (56, -10), (66, 0)), tr=16 * wg,
        cp=20 * pop * sin(f), wp=24 * pop * cos(f * .9) + 6 * wg, kz=.05 + .7 * bump(f, 45, 54), kw=tr(f, (43, 8), (46, 80, 'o'), (56, 10)), khp=tr(f, (43, 0), (46, -20), (56, 0)), khy=tr(f, (55, 0), (58, 150), (66, 150), (70, 0)), kb=tr(f, (43, 4), (46, 34), (54, 4)), kr=-7 * wg, sp=8 * wg, sr=12 * wg))


@move('Peck', 72)
def peck(f):
    hit = ((32, -7.), (44, -9.), (56, -11.)); hy, hz, hp = [(8, .2), (22, 1.0), (28, 1.15)], [(8, .1), (20, 1.45, 'o'), (28, 1.5)], [(8, 0), (20, -14), (28, -16)]; by, bz, pt = [(8, 0), (24, .65), (28, .7)], [(8, 0), (24, .1), (28, .1)], [(8, 0), (24, -9), (28, -10)]
    for i, (h, y) in enumerate(hit):
        hy += [(h, y + 5.02, 'in')]; hz += [(h, -7.98, 'in')]; hp += [(h, 58, 'in')]; b = -.9 - .85 * i; by += [(h, b, 'in')]; bz += [(h, -.75 - .1 * i, 'in')]; pt += [(h, 21 + 5 * i, 'in')]
        if i < 2: hy += [(h + 6, y + 5.6, 'out')]; hz += [(h + 6, -4.6, 'out')]; hp += [(h + 6, 22, 'out')]; by += [(h + 6, b - .1)]; bz += [(h + 6, -.4)]; pt += [(h + 6, 12 + 4 * i)]
    for q, v in ((hy, 0), (hz, 0), (hp, 0), (by, 0), (bz, 0), (pt, 0)): q += [(59, q[-1][1]), (69, v)]
    j = .06 * (1 if f % 2 else -1) * (14 < f < 29); hitk = sum(math.exp(-(f - h) / 2.5) * cos((f - h) * 1.4) for h, _ in hit if f >= h); st_ = tr(f, (28, 0), (36, 1), (59, 1), (68, 0)); st2 = tr(f, (38, 0), (46, 1), (59, 1), (68, 0))
    s = dict(STAND, hy=tr(f, *hy), hz=tr(f, *hz) + j, hp=tr(f, *hp), by=tr(f, *by), bz=tr(f, *bz), pitch=tr(f, *pt), hr=tr(f, (10, 0), (20, 13), (28, 13), (32, 0)), hyaw=tr(f, (10, 0), (20, 16), (28, 16), (32, 0)), lidr=tr(f, (8, 0), (18, .85, 'o'), (30, .85), (33, .4), (60, .4), (68, 0)), lidl=tr(f, (8, 0), (18, -.7), (30, -.7), (33, .35), (60, .35), (68, 0)),
             ly=-1.7 * st_, lz=.7 * bump(f, 28, 36) + .6 * bump(f, 59, 68), ry=-.9 * st2 + .5 * st_ * (1 - st2), rz=.7 * bump(f, 38, 46) + .5 * bump(f, 61, 69), lt=9, rt=12, wl=tr(f, (10, 0), (26, .3), (32, .55), (59, .55), (68, 0)), wr=tr(f, (10, 0), (26, .3), (32, .55), (59, .55), (68, 0)), fl=tr(f, (10, 0), (26, 24), (32, -6), (59, 0)) - 14 * hitk, fr=tr(f, (10, 0), (26, 24), (32, -6), (59, 0)) - 14 * hitk, tp=tr(f, (10, 0), (28, 12), (33, -26), (60, -20), (68, 0)) + 14 * hitk,
             beak=tr(f, (28, 0), (30, 22), (32, 0), (38, 16), (44, 0), (50, 16), (56, 0)), cp=26 * hitk + tr(f, (20, 0), (28, -8), (30, 10), (34, 0)), wp=34 * hitk, sp=18 * hitk, kz=.05 + .3 * abs(hitk) * (f > 32), kp=-16 * tr(f, (28, 0), (33, 1), (60, 1), (68, 0)), kw=tr(f, (28, 8), (33, 60), (60, 60), (68, 8)) + 20 * hitk, khp=8 * hitk, kb=tr(f, (28, 4), (33, 28), (60, 28), (68, 4)))
    return settle(f, 72, s, 7, 6)


@move('Flap', 100)
def flap(f):
    o = tr(f, (18, 0), (33, 1, 'o'), (91, 1), (99, 0)); a = 1 if f >= 37 else 0; k = tr(f, (30, 0), (37, 1), (90, 1), (97, 0)); w = tau * (f - 37) / 10; fl = tr(f, (18, 0), (33, 46), (37, 40), (41, 0)) + (44 * cos(w) * k if a else 0); drop = -sin(w) * k if a else 0
    s = dict(STAND, wl=o, wr=o, fl=fl, fr=fl, el=(-16 * sin(w) * k if a else 0) + tr(f, (18, 0), (33, 10), (40, 0)), fwd=tr(f, (30, 0), (38, 24), (90, 24), (98, 0)) - 14 * drop, bz=tr(f, (16, 0), (32, -.55), (38, .1), (90, .1), (98, 0)) + .32 * drop, by=tr(f, (16, 0), (33, .5), (39, .15), (98, 0)), pitch=tr(f, (16, 0), (33, -10), (39, -4), (90, -4), (98, 0)) + 4 * drop, lx=.3 * o, rx=-.3 * o, lt=12, rt=12, ly=.35 * o, ry=-.35 * o,
             hy=tr(f, (16, 0), (33, .9), (40, -.8), (90, -.8), (98, 0)) , hz=tr(f, (16, 0), (33, .3), (40, -1.0), (90, -1.0), (98, 0)), hp=tr(f, (16, 0), (33, -10), (40, 12), (90, 12), (98, 0)), hr=2 * wave(f, 5) * k, lidl=tr(f, (4, 0), (20, .1), (34, -.5), (39, .55), (90, .55), (97, 0)), lidr=tr(f, (4, 0), (20, .1), (34, -.5), (39, .55), (90, .55), (97, 0)), hyaw=tr(f, (3, 0), (9, -100, 'o'), (20, -100), (28, 0)), beak=tr(f, (28, 0), (34, 14), (40, 24), (90, 24), (97, 0)),
             cp=(-20 + 9 * wave(f, 4)) * k, wp=(28 + 14 * wave(f, 5)) * k, tp=-18 * k + 8 * drop, sp=(20 + 14 * wave(f, 6)) * k, sr=12 * wave(f, 7) * k, ro=12 * wave(f, 5) * k)
    s.update(crow(f, 12, 32))
    if f > 39: s.update(kw=60 * k + 14 * wave(f, 4) * k + 8, kp=22 * k, khp=-20 * k, kb=26 * k, kt=-30 * k, kz=.05 + .06 * drop)
    return settle(f, 100, s, 7, 6)


def stare(f):
    """f 1 to 61: one long breath in front of a line."""
    w = tau * (f - 1) / 60; t = (f - 1) % 60; d = min(1, t / 34); fall = max(0, (t - 40) / 9); shout = 1 if (f - 1) % 20 < 12 else 0
    return dict(STAND, bz=.12 + .1 * sin(w), by=-.2, pitch=33 + 1.6 * sin(w), roll=3.2 * sin(w), bx=.18 * sin(w), hy=-2.5, hz=-7.86, hp=62, cross=36 + 2 * sin(2 * w), ez=14, lidl=-1.25, lidr=-1.25, beak=5 + 3 * sin(w), lt=9, rt=9, ly=.35, ry=.35, lx=.15, rx=-.15, tp=-16 + 7 * sin(w - .6), tr=9 * sin(w - .4), cp=26 + 3 * sin(w), wp=-66 + 3 * sin(w), sp=-30 + 4 * sin(w), sr=5 * sin(w), wo=8 + 4 * sin(w), rz=.0, rp=0,
                drop=TINY + (.2 + .8 * d) * (1 if t < 48 else 0) * (1 if t > 0 else 0), dropz=0, kp=-28 + 5 * shout, kyaw=26 * sin(w), kz=.06 + .16 * abs(sin(3 * w)), ky=-.15, kx=.1 * sin(w), khp=-6 + 12 * shout * (1 if f % 2 else .4), khy=10 * sin(w), kb=30 * shout, kw=30 + 46 * abs(sin(3 * w)), kt=-14 * sin(3 * w))


move('Stare_Loop', 61, True)(stare)
@move('Stare_In', 14)
def stare_in(f): s = stare(1); k = tr(f, (1, 0), (12, 1.05, 'out'), (14, 1)); q = mix(W0, s, k); e = ease((f - 1) / 6); q['cross'] = tr(f, (3, 0), (13, 36)); q['lidl'] = q['lidr'] = tr(f, (1, .03), (5, -1, 'o'), (14, -1.25)); q['rz'] = W0['rz'] * (1 - e); q['rp'] = W0['rp'] * (1 - e); q['drop'] = TINY; return q
@move('Stare_Out', 20)
def stare_out(f):
    s = dict(stare(1), drop=TINY); q = mix(s, W0, tr(f, (1, 0), (8, .92, 'o'), (15, 1))); q['rz'], q['rp'], q['lp'] = [W0[n] * ease((f - 13) / 7) for n in ('rz', 'rp', 'lp')]; sh = bump(f, 1, 11); q['hyaw'] = 30 * sin((f - 1) * 1.7) * sh + tr(f, (10, 0), (13, 52, 'o'), (15, 52), (18, -30), (20, 0)); q['hr'] = 9 * sin((f - 1) * 1.7 + 1) * sh; q['cr'] = 30 * sin((f - 1) * 1.7 - 1) * sh; q['wr_'] = 36 * sin((f - 1) * 1.7 - 1) * sh; q['cross'] = tr(f, (1, 36), (8, 0)); q['ex'] = tr(f, (9, 0), (12, 24), (15, 24), (18, -20), (20, W0['ex'])); q['lidl'] = q['lidr'] = tr(f, (1, -1.25), (4, 1), (9, -.5), (17, -.5), (20, .03)); q['beak'] = W0.get('beak', 0) * 1.; return q


@move('Attack', 60)
def attack(f):
    k = math.exp(-(f - 32) / 4) * cos((f - 32) * 1.1) if f >= 32 else 0; j = .05 * (1 if f % 2 else -1) * (16 < f < 29)
    return settle(f, 60, dict(STAND, by=tr(f, (4, 0), (24, 1.1), (28, 1.2), (32, -1.7, 'in'), (38, -1.6), (52, 0)), bz=tr(f, (4, 0), (24, .15), (28, .15), (32, -.6, 'in'), (40, -.4), (52, 0)), pitch=tr(f, (4, 0), (24, -14), (28, -15), (32, 17, 'in'), (38, 12), (52, 0)), hy=tr(f, (4, 0), (22, 1.9), (28, 2.1), (32, -3.4, 'in'), (36, -2.9), (52, 0)) + .5 * max(0, k) * (f > 32), hz=tr(f, (4, 0), (22, .9), (28, 1.0), (32, -4.9, 'in'), (37, -4.0), (52, 0)) + j, hp=tr(f, (4, 0), (22, -20), (28, -22), (32, 20, 'in'), (38, 10), (52, 0)) + 9 * k * (f > 32),
        beak=tr(f, (22, 0), (27, 24), (31, 20), (32, 0), (36, 0), (40, 18), (50, 0)), lidl=tr(f, (4, 0), (20, .45), (34, .5), (38, -.6), (50, 0)), lidr=tr(f, (4, 0), (20, .45), (34, .5), (38, -.6), (50, 0)), wl=tr(f, (8, 0), (26, .75), (33, .4), (52, 0)), wr=tr(f, (8, 0), (26, .75), (33, .4), (52, 0)), fl=tr(f, (8, 0), (26, 34), (32, -20, 'in'), (52, 0)), fr=tr(f, (8, 0), (26, 34), (32, -20, 'in'), (52, 0)), ly=tr(f, (8, 0), (18, .3), (27, .3), (32, -1.5), (44, -1.5), (52, 0)), lz=.9 * bump(f, 26, 33) + .5 * bump(f, 44, 52), ry=tr(f, (12, 0), (20, .6), (44, .6), (52, 0)), rz=.4 * bump(f, 12, 20) + .4 * bump(f, 46, 54), rp=tr(f, (28, 0), (32, 16), (44, 0)),
        tp=tr(f, (8, 0), (28, 16), (33, -30), (52, 0)), cp=tr(f, (20, 0), (28, 14), (31, -18), (33, 0)) + 34 * k, wp=tr(f, (20, 0), (28, 12), (31, 40), (33, 0)) - 40 * k, sp=26 * k, kz=.05 + .35 * bump(f, 32, 42), kp=tr(f, (10, 0), (26, 14), (32, -24), (46, 0)), kb=tr(f, (14, 4), (24, 30), (40, 30), (50, 4)), kw=tr(f, (14, 8), (24, 50), (40, 60), (50, 8)), khp=-10 * bump(f, 14, 48)))


@move('Stunned', 61, True)
def stunned(f):
    w = tau * (f - 1) / 60; c, s_ = cos(2 * w), sin(2 * w)
    return dict(STAND, hx=1.0 * s_, hy=.25 + .75 * c, hz=-1.0 + .15 * sin(4 * w), hr=15 * s_, hp=8 + 12 * c, hyaw=10 * s_, bx=-.35 * s_, by=.1 - .2 * c, bz=-.65 + .08 * c, roll=5 * s_, pitch=2 + 3 * c, lx=.35, rx=-.35, lt=-14, rt=-14, ly=-.1, ry=.2, cross=16 + 4 * s_, ex=14 * sin(4 * w), ez=14 * cos(4 * w), lidl=.42 + .2 * s_, lidr=-.25 + .2 * s_, beak=20 + 5 * c, cr=-22 * sin(2 * w - .7), cp=14 * cos(2 * w - .7), wr_=-24 * sin(2 * w - .8), wp=16 * cos(2 * w - .8), wl=.3, wr=.3, fl=-26 + 7 * sin(2 * w), fr=-26 - 7 * sin(2 * w), tp=26 + 4 * c, tr=9 * sin(2 * w - .6), sr=12 * sin(2 * w - .6), sp=6 * c,
                chicks=1, chickr=-360 * (f - 1) / 60, kz=.03, kp=8, kr=-9 * s_, khy=26 * sin(2 * w - .5), khp=12, kb=14, kw=14 + 8 * c, kt=-14)


@move('Lifted', 90)
def lifted(f):
    up = tr(f, (8, 0), (17, -.35), (20, .02), (32, .55, 'out'), (46, .5), (57, .6), (60, .5), (64, 0, 'in')); air = tr(f, (18, 0), (22, 1), (60, 1), (64, 0)); sq = tr(f, (64, 0), (67, -1.25, 'out'), (73, -.3), (80, 0)); r = tau * (f - 20) / 9; j = .06 * wave(f, 3) * air; run = air
    foot = lambda p: (-1.15 * cos(p) * run, .75 * max(0, sin(p)) * run, 26 * sin(p + .5) * run); L, R = foot(r), foot(r + pi)
    return settle(f, 90, dict(STAND, bz=max(up, 0) * 1.0 + min(up, 0) + sq + j, roll=6 * wave(f, 22) * air, yaw=9 * wave(f, 31) * air, pitch=5 * wave(f, 17) * air + tr(f, (62, 0), (66, 8), (74, 0)), ly=L[0], lz=max(0, up) + L[1], lp=L[2], ry=R[0], rz=max(0, up) + R[1], rp=R[2], hz=tr(f, (6, 0), (16, .4), (24, 1.0), (58, 1.1), (62, 1.9), (67, -2.2), (74, .3), (80, 0)) + j, hy=tr(f, (6, 0), (16, .6), (58, .7), (67, -.5), (80, 0)), hp=tr(f, (4, 0), (14, -34, 'o'), (26, -30), (32, 28), (44, 24), (50, -26), (58, -20), (62, 6), (67, 16), (78, 0)), hyaw=tr(f, (24, 0), (30, 40), (40, -40), (48, 0)) + tr(f, (70, 0), (74, -45), (78, 45), (82, 0)), lidl=tr(f, (4, 0), (12, -1), (66, -1), (69, .9), (74, .2), (80, 0)), lidr=tr(f, (4, 0), (12, -1), (66, -1), (69, .9), (74, .2), (80, 0)), beak=tr(f, (14, 0), (22, 28), (60, 30), (67, 0)) + 6 * wave(f, 4) * air,
        wl=tr(f, (15, 0), (22, .9, 'o'), (60, .9), (68, .3), (78, 0)), wr=tr(f, (15, 0), (22, .9, 'o'), (60, .9), (68, .3), (78, 0)), fl=(18 + 40 * wave(f, 9)) * air, fr=(18 + 40 * wave(f, 9, 1.2)) * air, tp=-20 * air + 8 * wave(f, 6) * air, cp=-14 * air + 20 * bump(f, 64, 76), wp=20 * wave(f, 9) * air, sp=16 * wave(f, 10) * air, sr=14 * wave(f, 13) * air, kz=.05 + .45 * air * bump(f, 20, 60) + .4 * bump(f, 64, 74), kw=40 + 40 * wave(f, 5) * air if f > 18 else 10, khp=tr(f, (8, 0), (16, -36), (60, -30), (68, 0)), kb=30 * air + 4, kp=8 * wave(f, 14) * air), 7, 9)


@move('Wipeout', 190)
def wipeout(f):
    """Switch to step 3 on frame 60. On her back on 96. The egg opens on 150."""
    down = tr(f, (66, 0), (74, .06), (96, 1, 'in'), (102, .955, 'out'), (107, 1, 'in')); g = bump(f, 40, 62); sh = .07 * (1 if f % 2 else -1) * (46 < f < 66); rest_ = tr(f, (96, 0), (112, 1))
    egg_y = tr(f, (108, .6), (134, -8.9, 'out'), (138, -8.7), (142, -8.8)); shown = tr(f, (107, TINY), (111, 1, 'o')); wob = sin((f - 138) * 1.5) * bump(f, 136, 151) * 9; top = tr(f, (149, 0), (156, 1, 'out')); kk = tr(f, (149, TINY), (150, .6), (156, 1, 'o')); jump = tr(f, (150, -.35), (156, .75, 'out'), (161, .12, 'in'), (164, .3), (168, .12)); tw = bump(f, 112, 128)
    s = dict(STAND, by=3.4 * down, bz=-.75 * down + sh + tr(f, (44, 0), (52, .35), (64, .1)) * (1 - down) , pitch=-140 * down + tr(f, (44, 0), (54, -8), (66, -4), (74, 4), (80, 0)), roll=5 * sin((f - 96) * .5) * math.exp(-max(0, f - 96) / 7) * (f > 96), hy=tr(f, (6, 0), (22, -.3), (34, -.7), (50, .5, 'o'), (68, .3), (80, 2.4), (98, 7.6, 'in')), hz=tr(f, (6, 0), (22, -.9), (34, -1.9), (50, 1.4, 'o'), (68, .9), (80, 1.6), (98, -9.0, 'in'), (103, -8.4, 'out'), (108, -9.0, 'in')) + sh, hx=tr(f, (74, 0), (98, 4.7)), hp=tr(f, (6, 0), (20, 18), (34, 34), (40, 34), (49, -16, 'o'), (68, -12), (98, -24, 'in')), hr=tr(f, (78, 0), (98, 72)), hyaw=tr(f, (3, 0), (10, -36), (24, 6), (34, 14), (40, 30), (46, 0, 'o'), (98, 0)) + 7 * wave(f, 3) * (50 < f < 62),
             ex=tr(f, (3, 0), (10, -20), (26, 6), (38, 16), (46, 0)), ez=tr(f, (10, 0), (30, -14), (46, 0), (98, 0)), cross=tr(f, (52, 0), (62, 30), (190, 30)), lidl=tr(f, (4, 0), (20, .2), (40, -.3), (48, -1, 'o'), (74, -1), (84, .5), (98, .25)), lidr=tr(f, (4, 0), (20, .2), (40, -.3), (48, -1, 'o'), (74, -1), (84, .5), (98, -.3)), beak=tr(f, (38, 0), (48, 38, 'o'), (70, 34), (98, 20)), cp=12 * g + 20 * down, wp=-70 * down,
             wl=tr(f, (42, 0), (50, .55, 'o'), (68, .5), (84, 1), (190, 1)), wr=tr(f, (42, 0), (50, .55, 'o'), (68, .5), (84, 1), (190, 1)), fl=tr(f, (42, 0), (50, -20), (68, 20), (84, 60), (96, 8, 'in'), (100, 20), (106, 4)), fr=tr(f, (42, 0), (50, -20), (68, 20), (84, 60), (96, 8, 'in'), (100, 20), (106, 4)), fwd=tr(f, (42, 0), (50, 88), (66, 80), (78, 0)), tp=88 * down,
             ly=tr(f, (72, 0), (96, -1.1)), ry=tr(f, (72, 0), (90, -1.0)), lz=tr(f, (72, 0), (90, 5.5), (98, 4.9), (104, 5.3)) + .35 * tw * sin(f * 1.3), rz=tr(f, (76, 0), (96, 5.0), (102, 4.5), (108, 4.8)) - .3 * tw * sin(f * 1.3), lx=.5 * down, rx=-.5 * down, lp=-62 * down, rp=-48 * down, lt=6 + 10 * down, rt=6 + 14 * down, sp=-60 * down, sr=20 * down,
             ros=tuple(judge.tip(f)), rosw=tr(f, (32, 0), (34, 1)), rosr=16 * math.exp(-max(0, f - 33) / 14) * sin((f - 33) * .45) * (f > 33))
    if f < 58: s.update(kp=-8 * g, khy=tr(f, (4, 0), (12, -40), (30, 12), (44, 34)), khp=20 * bump(f, 10, 44) - 22 * bump(f, 44, 66), kb=26 * g + 4, kw=70 * g + 8, ks=1)
    else: s.update(ks=kk, kworld=(0, B.EGG.y + egg_y, .62 + jump), kp=0, kyaw=0); s.update(crow(f, 163, 182)); s['kz'] = 0; s['ks'] = kk
    s.update(egg=shown, eggp=(0, egg_y, -.1), eggr=(egg_y - .6) / .72 * 57.3 * (1 if f < 134 else 1), top=top, eggy=0)
    turns = (-9.4 / .72 * 57.3); near = round(turns / 360) * 360; s['eggr'] = (egg_y - .6) / -9.4 * near if f < 134 else near + wob      # it always ends upright
    if f <= 8: return mix(W0, s, ease((f - 1) / 7)) if f < 8 else s
    return s


# ------------------------------------------------------------------ at the towers
@move('Souvenir', 121, True)
def souvenir(f):
    """Somebody has to hatch it."""
    t = f - 1; w = tau * t / 120; look_ = tr(f, (1, 0), (52, 0), (62, 1), (84, 1), (94, 0), (121, 0)); wg = sin(6 * w) * (1 - look_); k = tr(f, (1, 1), (10, .0), (110, .0), (121, 1)) * 0
    s = dict(STAND, bz=-1.55 + .06 * abs(wg) + .75 * look_, roll=6 * wg, yaw=4 * wg, bx=.16 * wg, pitch=-3 + 15 * look_, lx=.45, rx=-.45, lt=18, rt=18, ly=-.55, ry=-.55, hz=-1.5 + .2 * sin(2 * w) - 4.6 * look_, hy=.5 - 1.5 * look_, hx=3.5 * look_, hp=-6 + 62 * look_, hyaw=-14 * sin(2 * w) * (1 - look_) - 62 * look_, hr=-10 * look_, lidl=.55 * (1 - look_) - .7 * look_, lidr=.55 * (1 - look_) - .7 * look_, wo=13 + 3 * wg, tp=10 - 24 * look_, tr=10 * wg, cp=4 * wg + 14 * look_, wp=5 * wg - 40 * look_, sr=9 * wg, kz=.05 + .04 * abs(wg), khp=26 * look_, khy=50 * look_ - 12 * sin(2 * w), kr=-5 * wg, kw=8 + 10 * abs(wg), kb=5 + 16 * look_ * (1 if (t // 4) % 2 else 0), beak=8 * look_)
    return mix(W0, s, tr(f, (1, 0), (12, 1), (109, 1), (121, 0)))


@move('Wash', 65, True)
def wash(f):
    """A perfect ball. Keith doesn't do water."""
    w = tau * (f - 1) / 64; sh = tr(f, (1, 0), (34, 0), (38, 1), (50, 1), (56, 0), (65, 0)); q = sin((f - 1) * 1.9) * sh; p = tr(f, (1, 0), (12, 1, 'o'), (34, 1), (52, .8), (65, 0))
    s = dict(STAND, puff=1 + .16 * p + .015 * sin(4 * w), bz=-.3 + .08 * sin(2 * w), yaw=9 * q, roll=5 * q, hz=-1.45, hy=.75, hp=-10, hr=6 * sin(2 * w), hyaw=-11 * q, stick=0, lidl=.95, lidr=.95, wo=26 + 7 * sin(4 * w) + 8 * q, tp=14 + 8 * sin(4 * w), tr=16 * q, cp=10 * sin(4 * w), cr=22 * q, wr_=30 * q, sr=14 * q, beak=6 + 6 * sin(4 * w), umb=1, kw=62, kwu=0, khp=6, khr=0, kr=-4 * q, kyaw=-8 * q, kz=.03, kb=4 + 10 * sh, lt=8, rt=8, lx=.15, rx=-.15)
    k = tr(f, (1, 0), (9, 1), (56, 1), (65, 0)); return mix(W0, s, k)


@move('Refuse', 90)
def refuse(f):
    return settle(f, 90, dict(STAND, hyaw=tr(f, (6, 0), (20, 112, 'o'), (44, 112), (60, 338), (74, 338), (82, 360)), hp=tr(f, (6, 0), (20, -20, 'o'), (44, -20), (54, 0), (62, 8), (74, 8), (82, 0)), hz=tr(f, (6, 0), (20, .7), (46, .7), (60, -.3), (74, -.3), (82, 0)), hr=tr(f, (58, 0), (64, 9), (74, 9), (80, 0)), ex=tr(f, (48, 0), (60, 14), (68, -6), (74, 0)), lidl=tr(f, (6, 0), (18, .95), (46, .95), (54, .3), (61, -.6, 'o'), (74, -.6), (82, 0)), lidr=tr(f, (6, 0), (18, .95), (46, .95), (54, .4), (61, .1), (74, .1), (82, 0)), pitch=tr(f, (6, 0), (20, -9), (46, -9), (62, 3), (82, 0)), bz=.08 * wave(f, 30), wo=tr(f, (6, 0), (20, 12), (46, 12), (60, 0)), tp=tr(f, (6, 0), (20, -12), (46, -10), (62, 6), (82, 0)), cp=tr(f, (12, 0), (20, 16), (26, 0)), wr_=tr(f, (12, 0), (19, 34), (27, -14), (34, 0), (48, 0), (54, 30), (63, -26), (70, 0)), lp=-22 * max(0, wave(f, 10)) * bump(f, 24, 48),
        khy=tr(f, (10, 0), (20, 60), (44, 60), (52, -30), (74, -30), (82, 0)), khp=tr(f, (10, 0), (20, 14), (44, 14), (56, 0)), kw=tr(f, (14, 8), (22, 40), (40, 40), (50, 8)), kb=22 * bump(f, 16, 44) * (1 if (f // 4) % 2 else 0) + 4, kr=tr(f, (10, 0), (20, 9), (46, 9), (58, 0))))


@move('Wrestled', 150)
def wrestled(f):
    """The hold runs from 18 to 108 and can repeat. Everything shakes except her head."""
    t = f - 18; w = tau * t / 45; go = 1 if f <= 108 else 0; e = w if go else tau * 2; push = tr(f, (4, 0), (18, 1), (112, 1), (116, 1), (122, 0)); sl = lambda p: (.55 * ((p / tau) % 1) ** 1.6 - .15, .35 * max(0, (1 - ((p / tau) % 1) * 5)) * 1.0)
    L, R = sl(2 * e), sl(2 * e + pi); back = tr(f, (114, 0), (121, 1, 'out'), (132, 1), (143, 0)); shake = .05 * sin(tau * t / 3) * push
    s = dict(STAND, by=-.75 * push + .22 * sin(2 * e) * push + 1.9 * back, bz=-.55 * push + .1 * sin(4 * e) * push + shake, pitch=13 * push + 2 * sin(2 * e) * push - 13 * bump(f, 114, 132), roll=3.5 * sin(e) * push, yaw=4 * sin(e) * push, hy=-.25 * push + tr(f, (116, 0), (124, 0), (129, 2.4, 'o'), (134, 1.7), (143, 0)), hz=.15 * push - .3 * bump(f, 124, 134), hp=0, wl=.92 * push + .5 * bump(f, 114, 134), wr=.92 * push + .5 * bump(f, 114, 134), fwd=(76 + 3 * sin(2 * e)) * push, fl=-8 * push + 4 * sin(2 * e) * push + 40 * bump(f, 115, 136), fr=-8 * push - 4 * sin(2 * e) * push + 40 * bump(f, 115, 136), el=0,
             ly=(.7 + L[0]) * push + 1.5 * back, lz=L[1] * push + .8 * bump(f, 115, 123) + .5 * bump(f, 134, 144), lp=16 * push, ry=(.7 + R[0]) * push + 1.9 * back, rz=R[1] * push + .8 * bump(f, 118, 126) + .5 * bump(f, 137, 147), rp=16 * push, lidl=tr(f, (4, 0), (18, .35), (112, .35), (118, -1, 'o'), (132, -.4), (142, 0)), lidr=tr(f, (4, 0), (18, .35), (112, .35), (118, -1, 'o'), (132, -.4), (142, 0)), tp=(-14 + 6 * sin(4 * e)) * push, tr=9 * sin(2 * e) * push, sp=(8 + 9 * sin(4 * e)) * push, sr=10 * sin(2 * e) * push, wp=30 * bump(f, 126, 138), cp=-24 * bump(f, 126, 136), beak=20 * bump(f, 115, 134),
             kz=.05 + .1 * abs(sin(4 * e)) * push, kp=10 * push, kb=(20 + 14 * sin(8 * e)) * push + 4, kw=(46 + 34 * sin(4 * e)) * push + 8, khp=-8 * push, kr=-4 * sin(e) * push)
    return settle(f, 150, s, 9, 9)


def clips(arm, only=None):
    for n, (last, loop, fn) in CLIPS.items():
        if only and n not in only: continue
        world_clip(arm, BN, n, last - 1, loop, lambda i, fn=fn: world(fn(i + 1)), PUFF if n == 'Wash' else SMALL)
