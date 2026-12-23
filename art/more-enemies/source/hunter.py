"""Car hunter: a sandcastle knight on a furious giant goose. The goose is in charge."""
from kit import *
from kids import *

G = 1.0
# goose spine from the tail to the nose: y, z, half width, half height
SPINE = [(1.42, 1.62, .05, .03), (1.2, 1.5, .27, .13), (.88, 1.32, .5, .35), (.45, 1.17, .65, .53), (.02, 1.12, .67, .57), (-.36, 1.16, .56, .52), (-.64, 1.27, .38, .4), (-.86, 1.37, .25, .27), (-1.1, 1.43, .205, .215), (-1.38, 1.45, .185, .195), (-1.62, 1.47, .2, .21), (-1.78, 1.5, .27, .28), (-1.97, 1.54, .3, .305), (-2.14, 1.53, .255, .255), (-2.25, 1.5, .13, .14)]
HEAD = V((0, -1.7, 1.48))
BONES = {'root': ((0, 0, 0), (0, 0, .3), None), 'body': ((0, .15, 1.1), (0, -.5, 1.2), 'root'), 'tail': ((0, .95, 1.36), (0, 1.4, 1.65), 'body'), 'neck_1': ((0, -.6, 1.27), (0, -1.12, 1.43), 'body'), 'neck_2': ((0, -1.12, 1.43), (0, -1.68, 1.48), 'neck_1'), 'beak': (tuple(HEAD), (0, -2.2, 1.5), 'neck_2'), 'jaw': ((0, -1.98, 1.42), (0, -2.5, 1.3), 'beak'), 'dizzy': ((0, -1.95, 1.6), (0, -2.05, 1.6), 'beak')}
for s, t in ((1, '.L'), (-1, '.R')):
    BONES.update({'wing_1' + t: ((s * .5, -.12, 1.42), (s * 1.1, -.02, 1.78), 'body'), 'wing_2' + t: ((s * 1.1, -.02, 1.78), (s * 1.8, .2, 2.1), 'wing_1' + t), 'thigh' + t: ((s * .34, .22, .8), (s * .38, .02, .46), 'body'), 'shin' + t: ((s * .38, .02, .46), (s * .38, .2, .1), 'thigh' + t), 'foot' + t: ((s * .38, .2, .1), (s * .4, -.2, .04), 'shin' + t)})
SEAT = V((0, .3, 1.62))
BONES.update({'rider': (tuple(SEAT), (0, .28, 2.0), 'body'), 'rider_head': ((0, .27, 2.07), (0, .25, 2.55), 'rider'), 'arm_lance': ((-.17, .26, 1.98), (-.42, .0, 1.86), 'rider'), 'arm_rein': ((.17, .26, 1.98), (.3, -.08, 1.86), 'rider'), 'noodle_1': ((-.44, -.03, 1.87), (-.44, -.75, 2.0), 'arm_lance'), 'noodle_2': ((-.44, -.8, 2.01), (-.42, -1.5, 2.1), 'noodle_1'), 'noodle_3': ((-.42, -1.55, 2.1), (-.4, -2.3, 2.1), 'noodle_2'), 'egg': ((0, .45, 1.02), (0, .45, 1.3), 'root')})
for s, t in ((1, '.L'), (-1, '.R')): BONES['rider_leg' + t] = (tuple(SEAT + V((s * .1, -.02, 0))), tuple(SEAT + V((s * .45, -.25, 0))), 'rider')


def bucket(m, P, p, a, h):
    """Sandcastle bucket worn upside down, so its towers point up like a crown."""
    y = -.03; c = lambda z: p(0, y, 0) + Z * z; b = P['bucket']
    m.loft([(c(z), X * r, Y * r) for z, r in ((h * .7, a * 1.24), (h * .665, a * 1.34), (h * .7, a * 1.42), (h * .77, a * 1.38), (h * .79, a * 1.2), (h * 1.4, a * 1.0), (h * 1.43, a * .94), (h * 1.43, 0))], [b, P['band'], P['band'], P['band'], b, b, b], 16, cap=0, art=lambda q, u, f: (u, (q[2] / h - .77) / .66))
    for i in range(5):
        q = tau * i / 5; d = V((sin(q), -cos(q), 0)); m.box = None; o = c(h * 1.42) + d * a * .74; R = Matrix.Rotation(q, 3, 'Z'); m.loft([(o + Z * z, R @ X * r, R @ Y * r * .75) for z, r in ((-.02, a * .27), (h * .2, a * .24), (h * .24, a * .17))], b, 6, k=.6, cap=2)
    m.lathe(c(h * 1.42), Z, [(0, a * .42), (h * .34, a * .34), (h * .38, a * .24)], b, 8, cap=2)
    m.tube([p(1.3, y, .74), p(1.22, y - .5, .3), p(.75, y - .85, -.02), p(0, y - 1.0, -.12), p(-.75, y - .85, -.02), p(-1.22, y - .5, .3), p(-1.3, y, .74)], a * .075, P['band'], 5, sub=1)   # its handle is the chin strap


def feather(m, base, d, up, L, w, mm, tip, th=.035, n=8, bone=None):
    """Chunky paddle feather."""
    d = V(d).normalized(); u = d.cross(V(up)).normalized(); v = u.cross(d); q = [(0, .55), (.35, .95), (.68, 1), (.88, .72), (1, .12)]
    return m.loft([(V(base) + d * L * t + v * .06 * L * sin(t * 2.2), u * w * k, v * th * (1.15 - .55 * t)) for t, k in q], [mm, mm, tip, tip], n, cap=3, k=.9)


def hunter():
    m = Mesh(); P = skins('a', 'face-teeth-angry', 'eye-angry'); W = Paint('feathers', 'fff3df', .7, wear=0, shade=(.5, 1.5, 'c9b5c9', .6)); tipc = Paint('feather tips', '2b3350', .6, wear=.2); O = Paint('orange', 'ff7a12', .42, wear=.2); mouth = Paint('mouth', '5a1026', .5, wear=0); tongue = Paint('tongue', 'ff6a78', .4, wear=0); tooth = Paint('teeth', 'fff6dc', .35, wear=0)
    wasp = Paint('rash guard', YELLOW, .65, art='wasp', wear=0); navy = Paint('navy', '1d2440', .65, wear=.2); geye = Paint('goose eye', 'fff8e9', .22, art='eye-goose', wear=0, grain=.1, ao=.3); gd = Paint('goose dizzy', 'fff8e9', .4, art='dizzy', wear=0, grain=0, ao=0)
    P.update(bucket=Paint('bucket', YELLOW, .32, art='bucket', wear=.45), band=Paint('bucket rim', 'ff4f2e', .35, wear=.4), sole=Paint('sole', INK, .6, wear=0), strap=Paint('strap', 'ff4f2e', .5, wear=0), noodle=Paint('noodle', '18c9c0', .7, art='noodle', wear=0), hole=Paint('noodle hole', '0c5a63', .9, wear=0))
    # goose
    m.part = 'goose'; q = curve(SPINE, 2); hy = lambda y: 'tail' if y > 1.15 else mixw('body', 'tail', ease((y - .8) / .35)) if y > .8 else 'body' if y > -.42 else mixw('body', 'neck_1', ease((-.42 - y) / .4)) if y > -.82 else 'neck_1' if y > -.98 else mixw('neck_1', 'neck_2', ease((-.98 - y) / .28)) if y > -1.26 else 'neck_2' if y > -1.52 else mixw('neck_2', 'beak', ease((-1.52 - y) / .22)) if y > -1.74 else 'beak'
    m.loft([((0, y, z), X * a, Z * -b) for y, z, a, b in q], W, 18, cap=1, w=[hy(r[0]) for r in q])
    m.bone = 'tail'
    for x, l in ((0, .62), (-.24, .56), (.24, .56), (-.46, .46), (.46, .46)): feather(m, (x * .62, 1.12 - abs(x) * .3, 1.46), (x * 1.15, .72, .62), (0, -1, 1), l, .2, W, tipc)
    # face: beak wide open, saw teeth, tongue out
    m.bone = 'beak'; m.part = 'beak'
    m.loft([((0, y, z), X * a, Z * -b) for y, z, a, b in ((-2.05, 1.53, .19, .13), (-2.2, 1.545, .19, .115), (-2.4, 1.56, .165, .08), (-2.56, 1.56, .13, .06), (-2.63, 1.535, .06, .04))], O, 12, k=.85); m.ball((0, -2.13, 1.655), (.1, .12, .06), O, 8, 5)
    for s in (1, -1): m.ball((s * .06, -2.42, 1.632), (.018, .03, .012), tipc, 5, 3)
    for i in range(4):
        for s in (1, -1): y = -2.2 - .095 * i; m.lathe((s * (.15 - .012 * i), y, 1.47 + .01 * i), (0, 0, -1), [(0, .034), (.075, 0)], tooth, 4, cap=0)
    m.bone = 'jaw'; J = at((0, -1.98, 1.42), rot(24)) @ at((0, 1.98, -1.42)); m.M = J
    m.loft([((0, y, z), X * a, Z * -b) for y, z, a, b in ((-1.98, 1.4, .17, .1), (-2.2, 1.4, .165, .06), (-2.38, 1.41, .14, .045), (-2.52, 1.42, .06, .03))], [O, O, O], 12, k=.85); m.loft([((0, y, z), X * a, Z * -.012) for y, z, a in ((-2.0, 1.462, .14), (-2.2, 1.456, .135), (-2.37, 1.452, .105), (-2.46, 1.45, .04))], mouth, 8, cap=2)
    m.tube([(0, -2.02, 1.47), (0, -2.25, 1.5), (.03, -2.42, 1.53), (.09, -2.56, 1.5)], [(.075, .022), (.08, .022), (.07, .02), (.02, .012)], tongue, 7, axis=X)
    for i in range(3):
        for s in (1, -1): m.lathe((s * (.135 - .014 * i), -2.18 - .1 * i, 1.45), Z, [(0, .03), (.06, 0)], tooth, 4, cap=0)
    m.M = Matrix(); m.bone = 'beak'; m.ball((0, -2.0, 1.47), (.17, .09, .07), mouth, 8, 5)
    for s in (1, -1):
        R = Matrix.Rotation(.75 * s, 3, 'Z') @ rot(-12); c = V((s * .2, -2.02, 1.64)); r = (.14, .075, .155); m.tx = 2; m.ball(c, r, geye, 12, 7, R, art=planar(c, R, r[0], r[2])); m.tx = 1
        m.tube([(s * .05, -2.27, 1.69), (s * .15, -2.24, 1.765), (s * .275, -2.09, 1.79), (s * .3, -1.92, 1.75)], [.036, .062, .058, .01], tipc, 7, sub=1)
        m.bone = 'dizzy'; m.plate([((.135) * cos(tau * i / 10), .15 * sin(tau * i / 10)) for i in range(10)], .004, gd, R, c + R @ V((0, .012, 0)), puff=.03); m.bone = 'beak'
    for d, l in (((0, .5, .9), .26), ((.25, .7, .7), .2), ((-.25, .75, .65), .22)): b = V((0, -1.83, 1.74)); m.tube([b, b + V(d) * l * .6, b + V(d) * l + Y * .07], [.05, .045, .004], W, 5)
    # wings held up and out, like geese do when they mean it
    m.part = 'wings'
    for s, t in ((1, '.L'), (-1, '.R')):
        a, b, c = V(BONES['wing_1' + t][0]), V(BONES['wing_2' + t][0]), V(BONES['wing_2' + t][1]); u, v = 'wing_1' + t, 'wing_2' + t
        m.tube([a + V((-.12 * s, .05, -.04)), a.lerp(b, .5), b, b.lerp(c, .5), c], [(.3, .13), (.33, .13), (.29, .1), (.22, .08), (.08, .04)], W, 10, axis=Y, w=['body', u, mixw(u, v, .5), v, v], sub=1)
        for i in range(4): m.bone = u if i < 1 else mixw(u, v, .5) if i == 1 else v; p0 = a.lerp(b, .45 + .55 * i / 1.0) if i < 2 else b.lerp(c, .35 * (i - 1)); feather(m, p0 + Y * .1, (s * (.32 + .2 * i), .95 - .1 * i, .0 + .12 * i), (0, 0, 1), (.74 - .03 * i), .2, W if i < 2 else tipc, tipc)
        for i in range(5): f_ = i / 4; m.bone = blend([u, mixw(u, v, .5), v], f_ * 2); p0 = a.lerp(b, f_ * 2) if f_ < .5 else b.lerp(c, f_ * 1.5 - .75); feather(m, p0 + Y * .06 + Z * .07, (s * (.2 + .5 * f_), 1, .02 + .2 * f_), (0, 0, 1), .44 - .05 * i, .16 - .012 * i, W, W, .045)
        m.bone = v; feather(m, b.lerp(c, .85), (s * .95, .35, .45), (0, 0, 1), .52, .17, tipc, tipc)
    # legs and paddles
    m.part = 'legs'
    for s, t in ((1, '.L'), (-1, '.R')):
        a, b, c = [V(BONES[n + t][0]) for n in ('thigh', 'shin', 'foot')]; m.tube([a + V((-.04 * s, .05, .1)), a.lerp(b, .55), b], [.25, .19, .085], W, 10, w=['body', 'thigh' + t, 'thigh' + t], cap=0); m.tube([a.lerp(b, .8), b, b.lerp(c, .5), c], [.07, .078, .06, .068], O, 8, w=['thigh' + t, mixw('thigh' + t, 'shin' + t, .5), 'shin' + t, 'shin' + t])
        m.bone = 'foot' + t; R = rot(-90) ; out = [(-.08, -.12), (.08, -.12), (.31, .38), (.25, .44), (.14, .42), (.05, .54), (-.05, .54), (-.14, .42), (-.25, .44), (-.31, .38)]
        m.plate(out, .05, O, rot(90, 0, 8 * s), (c.x, c.y, .04), puff=.03)
        for x in (-.2, 0, .2): m.tube([c + V((0, 0, -.02)), c + V((x * .6, -.28, -.025)), c + V((x * 1.12, -.49 + abs(x) * .25, -.055))], [.055, .045, .035], O, 6)
    # knight
    m.part = 'knight'; m.bone = 'rider'; o = SEAT; m.body([(o.z - .1, .2, .19, o.y), (o.z + .04, .215, .2, o.y), (o.z + .14, .185, .165, o.y)], navy, 12, cap=1); m.body([(o.z + .09, .17, .15, o.y), (o.z + .28, .175, .145, o.y - .01), (o.z + .41, .15, .125, o.y - .02), (o.z + .47, .07, .07, o.y - .02)], wasp, 14, cap=2, vs=[0, .5, .88, 1])
    for s in (1, -1):
        m.bone = 'rider_leg' + ('.L' if s > 0 else '.R'); h = o + V((s * .1, -.02, 0)); m.tube([h, o + V((s * .4, -.24, .0)), o + V((s * .5, -.26, -.12))], [.12, .13, .11], navy, 9); m.tube([o + V((s * .42, -.25, -.02)), o + V((s * .59, -.2, -.3))], [.07, .055], P['skin'], 7, cap=0); m.M = at(o + V((s * .6, -.2, -.42)), rot(-24, 0, 26 * s)); foot(m, P, (0, 0, 0), s, 1.15); m.M = Matrix()
    for s, b, hand in ((-1, 'arm_lance', V((-.44, -.03, 1.87))), (1, 'arm_rein', V((.3, -.12, 1.86)))):
        a = V(BONES[b][0]); m.bone = b; m.tube([a + V((-.05 * s, 0, 0)), a + V((s * .16, .05, -.13)), hand + V((0, .06, 0))], [.075, .072, .052], wasp, 8, w=['rider', b, b], sub=1); m.ball(hand, (.08, .09, .08), P['skin'], 9, 6)
    m.bone = 'arm_rein'; rein = Paint('rope', 'ff4f2e', .6, wear=0); r = [V((.3, -.12, 1.86)), V((.32, -.6, 1.62)), V((.27, -1.06, 1.52)), V((.0, -1.14, 1.67)), V((-.25, -1.14, 1.43)), V((0, -1.12, 1.18)), V((.25, -1.12, 1.42))]; m.tube(r, .026, rein, 5, w=['arm_rein', 'body', 'neck_1', 'neck_1', 'neck_1', 'neck_1', 'neck_1'], sub=2)
    m.part = 'noodle'; pts = [(-.45, .75, 1.72), (-.44, .3, 1.81), (-.44, -.03, 1.87), (-.44, -.75, 1.99), (-.43, -1.5, 2.08), (-.4, -2.1, 2.08), (-.38, -2.55, 1.97), (-.37, -2.72, 1.86)]
    m.tube(pts, .085, P['noodle'], 10, cap=0, sub=1, w=['noodle_1'] * 4 + [mixw('noodle_1', 'noodle_2', .6), mixw('noodle_2', 'noodle_3', .6), 'noodle_3', 'noodle_3'])
    for e, b, d in ((V(pts[0]), 'noodle_1', V((0, 1, -.15))), (V(pts[-1]), 'noodle_3', V((.03, -.17, -.11)))): m.bone = b; m.lathe(e, d, [(0, .085), (.004, .035), (-.06, .03)], [P['noodle'], P['hole']], 10, cap=2)
    m.part = 'knight head'; m.bone = 'rider_head'; head(m, P, .24, .46, M=at((0, .24, 2.03), rot(3)), hair=bucket, n=16, eye_z=.45, brow=((.1, .55), (.42, .66), (.76, .74)), nose=.19, seg=0)
    m.part = 'egg'; m.bone = 'egg'; m.ball((0, .45, 1.02), (.16, .16, .2), Paint('egg', 'ffe9c4', .4, wear=0), 10, 7)
    return m


# ---------------------------------------------------------------- clips
def pose(body=(0, 0, 0), off=(0, 0, 0), neck=(0, 0), look=(0, 0, 0), jaw=0, wings=(0, 0), wide=0, tail=0, feet=None, rider=(0, 0, 0), roff=(0, 0, 0), rhead=(0, 0, 0), lance=(0, 0, 0), rein=0, noodle=(0, 0, 0), dizzy=0, kick=(0, 0), nside=0):
    """neck: up (+) or down per half. wings: up (+) at the shoulder and the wrist. feet: ((x, y, z, pitch), (...)) of the ankles, or None to leave the legs hanging."""
    p = Pose(BONES); p.set('body', *body, off=off); p.set('tail', -tail); p.set('neck_1', -neck[0], 0, nside); p.set('neck_2', -neck[1], 0, nside); p.set('beak', *look); p.set('jaw', jaw); p.set('dizzy', off=(0, -.09 * dizzy, .03 * dizzy)); p.set('rider', *rider, off=roff); p.set('rider_head', *rhead); p.set('arm_lance', lance[0], lance[1], lance[2] - 9); p.set('arm_rein', rein)
    for i, n in enumerate(noodle): p.set('noodle_%d' % (i + 1), n)
    for i, (s, t) in enumerate(((1, '.L'), (-1, '.R'))):
        p.set('wing_1' + t, 0, -s * wings[0], s * wide); p.set('wing_2' + t, 0, -s * wings[1], s * wide * .5); p.set('rider_leg' + t, kick[i], 0, 0)
        if feet: x, y, z, a = feet[i]; p.reach('thigh' + t, 'shin' + t, 'foot' + t, (s * x, y, z), (0, -1, .25), rot(a))
    p.L['egg'] = p.world('body'); return p


def step(t):
    """One paddle foot over a stride: slap, drag back, flick up, swing through."""
    t %= 1
    if t < .34: k = t / .34; return (.3, lerp(-.42, .62, k), .1 + .1 * max(0, k - .6) / .4, track(k, (0, 0), (.6, 0), (1, 38)))
    k = (t - .34) / .66; return (.32, lerp(.62, -.42, ease(k)), .2 + .42 * sin(pi * k) ** .8 - .1 * k, track(k, (0, 38), (.35, 80), (.75, -28), (1, 0)))


def clips(arm):
    def run(f, **k):      # 12 frames, 5.2 m
        t = tau * f / 12; b = sin(2 * t + .6); lag = sin(2 * t - .7); q = dict(body=(5 + 3 * b, 7 * sin(t), 5 * cos(t)), off=(.05 * sin(t), 0, -.1 + .075 * b), neck=(-2 - 5 * b, 5 * b), look=(-3 + 3 * lag, -6 * sin(t), -5 * cos(t)), jaw=-6 + 7 * lag, wings=(4 + 13 * b, 16 * lag), tail=8 * lag, feet=(step(f / 12), step(f / 12 + .5)), rider=(6 - 7 * lag, -4 * sin(t), 0), roff=(0, 0, .05 + .055 * lag), rhead=(-6 + 8 * sin(2 * t - 1.4), 0, 0), lance=(-9 + 4 * lag, 0, 0), rein=-6 * lag, noodle=(3 * lag, -3 + 6 * sin(2 * t - 1.5), -4 + 12 * sin(2 * t - 2.3)), kick=(9 * lag, 9 * lag)); q.update(k); return pose(**q)
    clip(arm, 'Run', 12, True, run)
    def attack(f):        # keeps running for two strides: pulls the neck in, bites on frame 13, noodle pokes with it
        b = sin(2 * tau * f / 12 + .6); w = track(f, (0, 0), (8, 1, 'out'), (12, 0, 'in')); l = track(f, (8, 0), (12, 1, 'in'), (15, .9), (23, 0)); j = track(f, (0, 0), (7, 1), (11, 1.25), (12, -1.2, 'in'), (15, -1.2), (17, .5, 'out'), (23, 0)); sh = (1 if f % 2 else -1) * 9 * bump(f, 12, 17)
        return run(f % 12, body=(5 + 3 * b - 9 * w + 8 * l, 7 * sin(tau * f / 12), 5 * cos(tau * f / 12)), neck=(38 * w - 9 * l, -62 * w + 9 * l + 4 * b), look=(26 * w - 4 * l, sh, sh), jaw=20 * j, nside=sh * .4, wings=(4 + 13 * b + 30 * w - 10 * l, 14 * w), rider=(-14 * w + 20 * l, 0, 0), lance=(9 * w - 29 * l - 9 * (1 - l), 0, 0), noodle=(-4 * w, -10 * w + 4 * l, track(f, (0, 0), (8, -26), (12, 18, 'in'), (15, -16), (18, 9), (23, 0))))
    clip(arm, 'Attack', 24, False, attack, {12: 'HIT'})
    def hit(f):
        k = track(f, (0, 0), (3, 1, 'out'), (12, 0)); return run(f, body=(5 - 14 * k, 12 * k, 8 * k), neck=(34 * k, -10 * k), look=(-18 * k, 22 * k, 0), jaw=20 * k, wings=(4 + 44 * k, 28 * k), rider=(-22 * k, 16 * k, 0), roff=(0, 0, .22 * k), rhead=(16 * k, 0, 20 * k), noodle=(-12 * k, -20 * k, -30 * k), dizzy=1 if 1 < f < 8 else 0)
    clip(arm, 'Hit', 12, False, hit)
    def wipeout(f):       # trips over its own feet and somersaults. The knight plants his bucket in the sand. The goose lays an egg
        x = track(f, (0, 5), (5, 30, 'in'), (20, 352, 'l'), (24, 368, 'out'), (30, 360)); z = track(f, (0, -.1), (4, -.2), (12, .95, 'out'), (21, -.36, 'in'), (25, -.18, 'out'), (30, -.4, 'in'), (60, -.4)); d = 1 if f > 19 else 0; egg = track(f, (44, 0), (47, 1, 'o')); sq = bump(f, 36, 46); up = track(f, (28, 0), (34, .15), (46, .15), (50, 1, 'o'), (66, .9)); sw = sin(f * .32) * (f > 20)
        p = pose(body=(x + 5 * sq, 4 * sw * (1 - egg), 0), off=(0, .1, z + .06 * bump(f, 44, 49)), neck=(track(f, (0, 0), (6, -30), (16, 40), (22, -20), (30, -12)) + 58 * up, track(f, (0, 0), (10, 40), (22, 10)) - 44 * up), nside=26 * egg + 9 * sw * (1 - egg), look=(track(f, (0, 0), (22, 14), (46, 10), (50, 0)), 9 * sw * (1 - egg), 34 * egg), jaw=track(f, (0, 0), (5, 14), (30, 4), (38, -20), (45, -20), (47, 16, 'o')), wings=(track(f, (0, 0), (8, 40), (20, -10), (24, 20), (32, -34)) + 34 * bump(f, 44, 54), track(f, (0, 0), (8, 30), (24, 20), (32, -24)) + 24 * bump(f, 44, 54)), tail=20 * sq + 26 * bump(f, 44, 50), dizzy=d * (f < 47), rein=0)
        for i, (s, t) in enumerate(((1, '.L'), (-1, '.R'))): a = track(f, (0, 0), (8, 60), (20, -20), (28, -92)); p.set('thigh' + t, a * (1 if s > 0 else .8) - 0, s * track(f, (16, 0), (28, -26)), 0); p.set('shin' + t, track(f, (0, 0), (10, 50), (22, 10), (30, 2))); p.set('foot' + t, track(f, (0, 0), (10, 40), (30, -34)) + 9 * sin(f * .9 + s) * (24 < f < 44))
        # knight: thrown over the front, head first into the sand, legs kicking
        k = min(1, max(0, (f - 5) / 17)); h = SEAT; land = V((0, -2.75, .93)); q = h.lerp(land, k) + Z * 2.2 * 4 * k * (1 - k) * .55; r = track(f, (5, 0), (22, 180, 'l'), (24, 190), (27, 176), (30, 180)); wig = 12 * sin(f * 1.1) * (f > 24) * track(f, (24, 1), (66, .45))
        if f >= 5: p.place('rider', Matrix.Translation(q) @ rot(r, wig * .5, 0).to_4x4() @ Matrix.Translation(-h))
        p.set('rider_head', 0, 0, 0); kk = track(f, (8, 0), (20, 1)); p.set('rider_leg.L', -50 * kk + 34 * sin(f * 1.1) * (f > 24), 0, 0); p.set('rider_leg.R', -50 * kk - 34 * sin(f * 1.1) * (f > 24), 0, 0); p.set('arm_rein', 80 * kk + 14 * sin(f * 1.1), 0, 0); p.set('arm_lance', 80 * kk - 14 * sin(f * 1.1), 0, 0)
        # his noodle comes down later and drapes itself over the goose
        n = V(BONES['noodle_1'][0]); m = min(1, max(0, (f - 6) / 26)); e = n.lerp(V((-1.25, .35, .1)), m) + Z * 2.4 * 4 * m * (1 - m) * .7
        if f >= 6: p.place('noodle_1', Matrix.Translation(e) @ rot(track(f, (6, 0), (32, 368, 'l')), 0, track(f, (6, 0), (32, 16))).to_4x4() @ Matrix.Translation(-n)); w = track(f, (30, 0), (33, 1), (44, 0)) * sin(f * 1.5); r_ = track(f, (20, 1), (32, 0)); p.set('noodle_2', 24 * r_ - 10 * abs(w)); p.set('noodle_3', 30 * r_ - 14 - 14 * abs(w))
        o = V(BONES['egg'][0]); g = f - 44
        if g > 0: ez = track(f, (44, .8), (47, 1.25, 'out'), (52, .2, 'in'), (55, .5, 'out'), (58, .2, 'in'), (60, .27, 'out'), (62, .2, 'in')); ey = track(f, (44, 1.0), (52, 1.75, 'l'), (62, 2.15, 'out')); p.L['egg'] = Matrix.Translation((0, ey, ez)) @ rot(track(f, (44, 0), (62, -76, 'out')), 0, 0).to_4x4() @ Matrix.Translation(-o)
        return p
    clip(arm, 'Wipeout', 66, False, wipeout, {21: 'LAND', 45: 'EGG'}, skip=('noodle_1', 'noodle_2', 'noodle_3', 'rider', 'rider_head', 'arm_rein', 'arm_lance', 'rider_leg.L', 'rider_leg.R'))


ENEMY = dict(name='car-hunter', bones=BONES, build=hunter, clips=clips, size=2048, lods=(3600, 1200), opens='Run')
