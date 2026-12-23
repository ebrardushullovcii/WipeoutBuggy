"""Crowd carrier: nine small surfers in one violet trench coat, sure that nobody has noticed."""
from kit import *
from kids import *

PROF = [(.3, 1.14, .99, 0, 0), (.42, 1.2, 1.05, 0, 0), (.75, 1.22, 1.07, .03, 0), (1.1, 1.13, 1.0, .05, 0), (1.4, .97, .86, .01, 0), (1.68, 1.02, .9, -.07, 0), (2.0, 1.01, .88, -.09, 0), (2.3, .83, .73, -.03, 0), (2.52, .86, .74, .05, 0), (2.8, .82, .67, .06, 0), (3.0, .66, .53, .04, 0), (3.12, .42, .38, .03, 0)]
_c = curve(PROF, 8); _z = [r[0] for r in _c]
LUMPS = [((1.0, .55, .95), .42, .13), ((-1.05, .45, 1.75), .36, .12), ((.95, .3, 2.0), .34, .1), ((-.5, .85, 2.2), .4, .1), ((.45, .8, 1.5), .42, .1), ((-1.15, .1, .8), .4, .08)]   # knees and elbows pushing from inside


def section(z): return [float(np.interp(z, _z, [r[i] for r in _c])) for i in range(1, 5)]


def surf(th, z, out=0):
    """Point on the coat. th 0 is the front, positive towards the character's left."""
    rx, ry, cx, cy = section(z); p = V((cx + rx * sin(th), cy - ry * cos(th), z))
    for c, r, k in LUMPS:
        d = (p - V(c)).length / r
        if d < 1: p += V((p.x - cx, p.y - cy, 0)).normalized() * k * (1 - d * d) ** 2
    return p + V((sin(th) / rx, -cos(th) / ry, 0)).normalized() * out


def facing(th, z, out=0, tip=0, roll=0): return at(surf(th, z, out), rot(0, 0, degrees(th)) @ rot(tip) @ rot(0, roll))


def wz(z):
    h = 1 - ease((z - .35) / .5); a = ease((z - 1.05) / .7); b = ease((z - 2.0) / .55); return {k: v for k, v in (('hem', h), ('base', (1 - a) * (1 - h)), ('mid', a * (1 - b)), ('top', a * b)) if v > .001}


BONES = {'root': ((0, 0, 0), (0, 0, .3), None), 'hem': ((0, 0, .35), (0, 0, .7), 'root'), 'base': ((0, 0, .7), (0, 0, 1.4), 'hem'), 'mid': ((0, 0, 1.4), (0, 0, 2.3), 'base'), 'top': ((0, 0, 2.3), (0, 0, 3.08), 'mid'), 'head': ((.03, 0, 3.08), (.03, 0, 3.7), 'top'), 'hat': ((.03, -.05, 3.66), (.03, -.05, 4.05), 'root'), 'mustache': ((.03, -.42, 3.3), (.03, -.6, 3.3), 'root')}
for s, t in ((1, '.L'), (-1, '.R')): BONES.update({'arm' + t: ((s * .66, 0, 2.82), (s * 1.12, -.06, 2.05), 'top'), 'cuff' + t: ((s * 1.12, -.06, 2.05), (s * 1.24, -.42, 1.35), 'arm' + t)})
BONES['hands'] = ((1.24, -.42, 1.35), (1.24, -.6, 1.2), 'cuff.L'); BONES['kid_cuff'] = ((-1.24, -.42, 1.35), (-1.24, -.6, 1.2), 'cuff.R')
FEET = [(-.62, -.62, 'A'), (.02, -.86, 'B'), (.64, -.6, 'A'), (.92, .02, 'B'), (.55, .62, 'A'), (-.05, .78, 'B'), (-.62, .58, 'A'), (-.94, -.0, 'B')]
BONES.update({'feet_A': ((0, 0, .02), (0, -.3, .02), 'root'), 'feet_B': ((.0, 0, .02), (0, -.3, .02), 'root')})
# name: (angle, height of chin, how far out, tip, roll, look, face, eye)
KIDS = {'kid_1': (-.225, .56, -.12, 4, 10, 'b', 'face-grin', 'eye'), 'kid_2': (.225, .74, -.12, 2, -12, 'c', 'face-ooh', 'eye-left'), 'kid_3': (-.03, 1.59, -.1, 3, 8, 'a', 'face-teeth', 'eye'), 'kid_4': (.05, 2.42, -.12, 6, -7, 'b', 'face-shh', 'eye-left'),
        'kid_5': (1.12, .98, -.13, -4, 9, 'a', 'face-grin', 'eye'), 'kid_6': (-1.12, 1.02, -.13, -4, -10, 'c', 'face-grin', 'eye'), 'kid_7': (pi, .74, -.1, 2, 6, 'b', 'face-ooh', 'eye')}
for k, q in KIDS.items(): p = facing(*q[:3]).translation; BONES[k] = (tuple(p), tuple(p + V((sin(q[0]), -cos(q[0]), 0)) * .3), 'base' if p.z < 1.2 else 'mid' if p.z < 2 else 'top')


def under(m_, P_, p, a_, h_):
    m_.ball(p(0, .12, .68), (a_ * 1.05, a_ * .95, h_ * .36), P_['root'], 14, 6, rot(-14)); [m_.tube([p(.9 * s, -.42, .78), p(1.04 * s, -.4, .5), p(.98 * s, -.42, .3)], [a_ * .14, a_ * .16, a_ * .02], P_['hair'], 6) for s in (1, -1)]


def carrier():
    m = Mesh(); P = small_paint('a'); C = {(l, f, e): skins(l, f, e) for l, f, e in {q[5:] for q in KIDS.values()} | {('c', 'face-smug', 'eye'), ('a', 'face-grin', 'eye-left')}}
    for q in C.values(): q['tie'] = P['tie']
    coat = Paint('coat', VIOLET, .72, cloth='coat-cloth', cloth_size=1.15, wear=.25, shade=(.2, 1.6, '4c1a94', .55)); line = Paint('lining', YELLOW, .65, wear=.2); dark = Paint('inside', '1c0a30', .9, wear=0, ao=0, grain=.3); brass = Paint('brass', 'ffb52e', .3, metal=.55, wear=0); hat = Paint('hat', '5a1fa8', .65, wear=.3); stache = Paint('mustache', '2a1420', .45, wear=0); lens = Paint('lens', '1a1030', .1, art='lens', wear=0, ao=.2); frame = Paint('frames', 'ff4f2e', .3, wear=0)
    # the coat
    m.part = 'coat'; zs = [.3, .36, .55, .8, 1.05, 1.25, 1.4, 1.55, 1.75, 2.0, 2.18, 2.3, 2.42, 2.6, 2.8, 2.94, 3.05]
    n = 30; m.loft([((0, 0, z), X, Y) for z in zs], coat, n, cap=0, w=[wz(z) for z in zs], fn=lambda p, i: surf(atan2(p[0], -p[1]), p[2]))
    m.loft([((0, 0, z), X, Y) for z in (.36, .3, .34, .5)], [line, line, dark], n, cap=2, w=['hem'] * 4, fn=lambda p, i: surf(atan2(p[0], -p[1]), p[2], (.025, .03, -.07, -.12)[i]))
    def belt(z, h, mm, o=.03): m.loft([((0, 0, q), X, Y) for q in (z - h, z - h, z + h, z + h)], mm, n, cap=0, w=[wz(z)] * 4, fn=lambda p, i: surf(atan2(p[0], -p[1]), p[2], (0, o, o, 0)[i]))
    belt(2.3, .062, line)
    m.bone = wz(2.3); F = facing(0, 2.3, .05); m.M = F; m.tube([(-.13, 0, -.1), (.13, 0, -.1), (.13, 0, .1), (-.13, 0, .1)], .028, brass, 5, closed=True, axis=Y); m.M = Matrix()
    # stretched gaps with faces in them
    m.part = 'gaps'
    for zc, hz, wd, th0 in ((.9, .43, .47, 0), (1.86, .36, .31, -.03), (2.67, .3, .32, .03), (1.0, .4, .31, pi)):
        ring = lambda k: [(th0 + k * wd * sin(q) * abs(sin(q)) ** .25, zc + k * hz * cos(q)) for q in [tau * i / 16 for i in range(16)]]; m.bone = wz(zc)
        R = [[m.vert(surf(a_, z_, .022), wz(z_)) for a_, z_ in ring(k)] for k in (.45, .98)]; c = m.vert(surf(th0, zc, .022)); out = V((sin(th0), -cos(th0), 0))
        for i in range(16):
            j = (i + 1) % 16
            for q in ((c, R[0][i], R[0][j]), (R[0][i], R[1][i], R[1][j], R[0][j])):
                if (m.v[q[1]] - m.v[q[0]]).cross(m.v[q[2]] - m.v[q[0]]).dot(out) < 0: q = q[::-1]
                m.face(q, dark, [(0, 0), (.08, 0), (.08, .08), (0, .08)][:len(q)], [(.5, .5)] * len(q))
        m.tube([surf(a_, z_, .03) for a_, z_ in ring(1)], .045, line, 5, closed=True, w=[wz(z_) for a_, z_ in ring(1)])
    for z in (.4, 1.42):
        m.bone = wz(z); d = V((0, -1, 0)); m.lathe(surf(0, z, .0), d, [(0, .1), (.07, .1), (.09, .07), (.075, .045)], brass, 10, cap=2)
    m.part = 'pockets'
    for s in (1, -1):
        m.bone = 'base'; M = facing(1.12 * s, 1.0, .03, -4); m.M = M; m.plate([(-.26, -.27), (0, -.33), (.26, -.27), (.31, .1), (-.31, .1)], .13, coat, puff=.05); m.tube([(-.32, -.03, .1), (0, -.1, .09), (.32, -.03, .1)], .04, line, 6); m.M = Matrix()
    # kids
    for k, q in KIDS.items(): m.part = 'peeking kids'; m.bone = k; head(m, C[q[5:]], M=facing(*q[:5]) @ at((0, 0, 0), s=1.12), seg=0, n=14, ears=k in ('kid_5', 'kid_6', 'kid_3'))
    for k in ('kid_5', 'kid_6'):      # hands over the pocket edge
        q = KIDS[k]; m.bone = k; m.M = facing(q[0], 1.1, .1)
        for x in (-.2, .2): m.ball((x, -.02, .03), (.055, .05, .06), C[q[5:]]['skin'], 7, 4)
        m.M = Matrix()
    # lapels, turned-up collar
    m.part = 'collar'; m.bone = 'top'; cx = .035
    for s in (1, -1): m.M = facing(.33 * s, 2.72, .05, -13); m.plate([(-.03 * s, -.3), (.17 * s, .02), (.31 * s, .1), (.2 * s, .17), (.27 * s, .32), (.0, .37), (-.08 * s, .2)], .05, line, inset=.94); m.M = Matrix()
    m.loft([((cx, 0, z), X * r, Y * r * .92) for z, r in ((2.94, .6), (3.08, .51), (3.36, .66), (3.36, .61), (3.1, .45), (3.05, .1))], [coat, coat, line, line, dark], 18, cap=0, fn=lambda p, i: V((p[0], p[1], p[2] - (.3 * max(0, -p[1] / .6) ** 1.6 if p[2] > 3.2 else 0))))
    # sleeves, much too long
    for s, t in ((1, '.L'), (-1, '.R')):
        m.part = 'sleeves'; a, b, c = V(BONES['arm' + t][0]), V(BONES['cuff' + t][0]), V(BONES['cuff' + t][1]); u, v = 'arm' + t, 'cuff' + t; d = (c - b).normalized()
        m.tube([a + V((-.16 * s, 0, .1)), a + V((.02 * s, 0, .02)), a.lerp(b, .5) + V((s * .05, 0, 0)), b, b.lerp(c, .55), c], [.2, .31, .3, .29, .32, .37], coat, 14, cap=0, w=['top', mixw('top', u, .7), u, mixw(u, v, .5), v, v], axis=Y)
        m.bone = v; m.lathe(c, d, [(-.13, .37), (-.13, .41), (.02, .43), (.03, .37), (-.12, .3), (-.13, 0)], [line, line, line, dark, dark], 14, cap=0)
        ep = a + V((s * .02, 0, .27)); m.bone = 'top'; m.tube([ep + V((-.3 * s, 0, .07)), ep, ep + V((.22 * s, 0, -.14))], (.13, .035), line, 6, axis=Y); m.lathe(ep + V((-.18 * s, 0, .06)), Z, [(0, .05), (.05, .05), (.06, .02)], brass, 7)
        if s < 0: m.part = 'peeking kids'; m.bone = 'kid_cuff'; R = frame3(-d, V((0, -1, 0))); head(m, C['a', 'face-grin', 'eye-left'], M=at(c + d * .02 + V((-.03, 0, 0)), rot(30, 0, -8)) @ at((0, -.02, -.2), s=.86), seg=0, n=14, ears=False)
        else:
            for x, y in ((-.1, -.1), (.13, .02)):
                m.bone = 'hands'; h = c + V((x, y, 0)); m.tube([h - d * .1, h + d * .17], .05, C['b', 'face-grin', 'eye']['skin'], 6, cap=0); m.ball(h + d * .2, (.075, .07, .085), C['b', 'face-grin', 'eye']['skin'], 8, 5)
    # many feet
    m.part = 'feet'
    for i, (x, y, g) in enumerate(FEET):
        m.bone = 'feet_' + g; Q = C[[('b', 'face-grin', 'eye'), ('a', 'face-grin', 'eye'), ('c', 'face-grin', 'eye')][i % 3]]; s = 1 if x > 0 else -1; m.tube([(x, y, .06), (x * .97, y * .97, .5)], .085, Q['skin'], 6, cap=0); foot(m, {**P, 'skin': Q['skin']}, (x, y, 0), s * .8, 1.5, 9)
    # the "adult"
    m.part = 'disguise'; m.bone = 'head'; Q = C['c', 'face-smug', 'eye']; T = at((cx, -.07, 3.13), rot(-2, 4, 0)); m.tube([(cx, 0, 2.95), (cx, -.04, 3.28)], .15, Q['skin'], 8, cap=0); a, h = .31, .6
    head(m, Q, a, h, M=T, hair=under, n=18, brow=((.1, .78), (.42, .86), (.74, .78)), nose=.2)
    m.M = T
    for s in (1, -1):          # sunglasses sliding down the nose, eyes looking over them
        c = V((s * .125, -.325, .245)); R = rot(-14, 0, 16 * s); m.plate([(.115 * cos(q) * (1 + .12 * s * cos(q)), .075 * sin(q)) for q in [tau * i / 12 for i in range(12)]], .02, lens, R, c, puff=.012); m.tube([c + R @ V((.118 * cos(q), -.004, .08 * sin(q))) for q in [tau * i / 12 for i in range(12)]], .014, frame, 5, closed=True); m.tube([c + R @ V((s * .11, .0, .03)), (s * .3, -.17, .28), (s * .325, .02, .3)], .013, frame, 4)
    m.tube([(-.03, -.35, .255), (.03, -.35, .255)], .013, frame, 5); m.M = Matrix()
    m.bone = 'mustache'; m.M = T @ at((.012, -.36, .172), rot(0, -11, 0))
    for s in (1, -1): m.tube([(0, .01, 0), (.075 * s, -.022, .016), (.165 * s, -.005, -.02), (.245 * s, .055, .035), (.265 * s, .075, .09)], [.03, .058, .05, .026, .005], stache, 7, sub=2)
    m.M = Matrix()
    m.bone = 'hat'; m.M = T @ at((0, .05, h * .885), rot(-7, 9, 0))
    m.loft([((0, 0, z), X * r, Y * r * 1.04) for z, r in ((.0, .3), (-.015, .57), (.012, .585), (.035, .56), (.035, .33), (.12, .325), (.13, .312), (.3, .29), (.36, .22), (.33, .1), (.31, 0))], [hat, hat, hat, hat, line, line, hat, hat, hat, hat], 18, cap=1, fn=lambda p, i: V((p[0], p[1], p[2] + (.05 * (abs(p[0]) / .58) ** 2 - .05 * max(0, -p[1] / .58) ** 2 if p[2] < .1 and V((p[0], p[1])).length > .4 else 0))))
    m.tube([(.29, -.12, .06), (.36, -.1, .2), (.42, -.02, .36)], [(.02, .05), (.02, .07), (.004, .004)], frame, 6); m.M = Matrix(); return m


# ---------------------------------------------------------------- clips
OUT = {k: V((sin(q[0]), -cos(q[0]), 0)) for k, q in KIDS.items()}; OUT['kid_cuff'] = V((-.1, -.3, -.6))


def stack(base=(0, 0, 0), off=(0, 0, 0), mid=(0, 0, 0), top=(0, 0, 0), head_=(0, 0, 0), arms=((0, 0, 0), (0, 0, 0)), cuffs=((0, 0, 0), (0, 0, 0)), feet=((0, 0, 0), (0, 0, 0)), pop=0, wob=None, hat=(0, 0, 0, 0), sc=(1, 1, 1), gone=False, boff=(0, 0, 0), moff=(0, 0, 0), toff=(0, 0, 0), stache=(0, 0)):
    """pop pushes the hidden kids out of their gaps, wob = phase of their nodding, gone hides everybody but the coat."""
    p = Pose(BONES); p.set('hem', *base, off=off); p.set('base', off=boff, sc=sc[0]); p.set('hands', sc=.01 if gone else 1, off=V((0, -.2, -.6)) * pop); p.set('mid', *mid, off=moff, sc=sc[1] / sc[0]); p.set('top', *top, off=toff, sc=sc[2] / sc[1]); k = .01 if gone else 1; p.set('head', *head_, sc=k)
    for i, t in enumerate(('.L', '.R')): p.set('arm' + t, *arms[i]); p.set('cuff' + t, *cuffs[i])
    for i, t in enumerate('AB'): p.set('feet_' + t, 0, 0, 0, off=feet[i], sc=k)
    for i, b in enumerate(OUT): w = 0 if wob is None else sin(wob + i * 2.1); p.set(b, 0, 0, 7 * w, off=OUT[b] * (pop + .02 * w) + Z * .025 * (0 if wob is None else sin(2 * wob + i)), sc=k)
    H = Matrix(p.world('head')) if not gone else Matrix(); h = V(BONES['hat'][0]); p.L['hat'] = H @ Matrix.Translation(h + Z * hat[0]) @ rot(*hat[1:]).to_4x4() @ Matrix.Translation(-h); h = V(BONES['mustache'][0]); p.L['mustache'] = H @ Matrix.Translation(h - Z * stache[0]) @ rot(0, stache[1], 0).to_4x4() @ Matrix.Translation(-h); return p


def clips(arm):
    def step(t):     # one foot group: on the ground for half the loop, then lifted forward
        t %= 1; return (0, lerp(-.4, .4, t * 2), 0) if t < .5 else (0, .4 * cos((t - .5) * tau), .17 * sin((t - .5) * tau))
    def shuffle(f):  # 16 frames, 1.6 m
        t = tau * f / 16; s = sin(t); c = cos(t)
        return stack((4 + 1.5 * sin(2 * t), 4.5 * s, 3 * c), (.05 * s, 0, .02 + .035 * abs(c)), (-3 - 2 * sin(2 * t - .7), -6.5 * sin(t - .5), 3 * cos(t - .5)), (2 + 2 * sin(2 * t - 1.3), 7.5 * sin(t - 1.1), -4 * cos(t - 1)), (-3 + 3 * sin(2 * t - 1.8), -7 * sin(t - 1.5), 0),
                     ((9 * c, -5 * s, 0), (-9 * c, -5 * s, 0)), ((14 * cos(t - .8) - 6, 4 * s, 0), (-14 * cos(t - .8) - 6, 4 * s, 0)), (step(f / 16), step(f / 16 + .5)), wob=t, hat=(.012 + .012 * sin(2 * t - 2.2), 0, 3 * sin(t - 2), 0))
    clip(arm, 'Shuffle', 16, True, shuffle)
    def attack(f):   # the whole stack rears up and slams both sleeves down on frame 21
        a = track(f, (0, 0), (14, -165, 'out'), (17, -172), (20, -62, 'in'), (24, -70), (28, -64), (42, 0)); c = track(f, (0, 0), (14, -14), (20, -4, 'in'), (24, 10), (42, 0)); b = track(f, (0, 4), (14, -9, 'out'), (17, -10), (20, 17, 'in'), (24, 13), (28, 16), (42, 4)); m = track(f, (0, 0), (14, -9), (17, -10), (21, 22, 'in'), (26, 17), (42, 0)); t = track(f, (0, 0), (14, -10), (17, -12), (22, 27, 'in'), (27, 20), (42, 0))
        hop = track(f, (0, 0), (14, .16, 'out'), (17, .18), (20, 0, 'in')); hz = track(f, (0, 0), (17, 0), (22, .42, 'out'), (29, 0, 'in'), (31, .05), (33, 0)); q = track(f, (0, 0), (10, .03), (20, .02), (22, .13, 'out'), (30, 0)); foot_ = (0, 0, hop * .7)
        return stack((b, 0, 0), (0, track(f, (0, 0), (14, .15), (20, -.2, 'in'), (42, 0)), hop), (m, 0, 0), (t, 0, 0), (track(f, (0, 0), (14, 8), (21, -22, 'in'), (42, 0)), 0, 0), ((a, 6, 0), (a, -6, 0)), ((c, 0, 0), (c, 0, 0)), (foot_, foot_), q, f * .5 * 0, (hz, track(f, (17, 0), (22, -22), (29, 0)), 0, 0))
    clip(arm, 'Attack', 42, False, attack, {20: 'HIT'})
    def hit(f):
        k = math.exp(-f / 4) * (f > 0); w = k * sin(f * 1.25); return stack((4 - 9 * k, 5 * w, 0), (0, .1 * k, 0), (-3 - 9 * w, -11 * w, 0), (2 - 12 * w, 14 * w, 0), (-14 * w, -16 * w, 0), ((-24 * k, -16 * k, 0), (-24 * k, 16 * k, 0)), ((-20 * w, 0, 0),) * 2, pop=.17 * track(f, (0, 0), (3, 1, 'out'), (13, 0)), hat=(track(f, (0, 0), (5, .24, 'out'), (11, 0, 'in')), 0, 14 * w, 0))
    clip(arm, 'Hit', 14, False, hit)
    def burst(f):    # swells, pops on frame 15, the empty coat sails up and flops on its face, hat and mustache follow
        POP = 14; j = (1 if f % 2 else -1) * track(f, (2, 0), (12, 3.2), (14, 4)) * (f < POP); s = track(f, (0, 1), (6, 1.05), (13, 1.2, 'in'), (15, 1.12), (24, 1), (60, 1)); g = f >= POP
        z = track(f, (12, 0), (14, .06), (20, .62, 'out'), (31, -.28, 'in')); o = track(f, (14, 0), (20, .06, 'out'), (32, -.46, 'in'), (35, -.4), (38, -.46)); m = track(f, (14, 0), (20, .1, 'out'), (33, -.36, 'in'), (36, -.3), (39, -.36)); t = track(f, (14, 0), (21, .14, 'out'), (34, -.78, 'in'), (37, -.7), (40, -.78)); tx = track(f, (14, 0), (20, -14, 'out'), (27, 6), (37, 84, 'in'), (40, 76), (43, 82)); up = track(f, (12, 0), (19, 1, 'out'), (27, .8), (38, 0, 'in')); sw = sin(f * .33) * track(f, (20, 0), (26, 1), (50, 0))
        hz = track(f, (13, 0), (24, 1.7, 'out'), (56, -2.5, 's'), (59, -2.44), (62, -2.5)); hy = track(f, (20, 0), (56, -.55)); mz = track(f, (13, 0), (20, .5, 'out'), (35, -3.0, 'in'), (38, -2.86, 'out'), (41, -3.02, 'in'))
        p = stack((track(f, (0, 4), (14, 0), (33, 5)), j, 0), (0, 0, z), (j, -j, 0), (tx + j, j, 0), (-j * 2, j * 2, 0), ((-150 * up - 12 * (f > 37), 26 * up, 0), (-150 * up - 12 * (f > 37), -26 * up, 0)), ((-20 * up + 14 * track(f, (36, 0), (42, 1)), 0, 0),) * 2, pop=track(f, (0, 0), (13, .16, 'in')), wob=f * 1.7 if f < POP else None, sc=(1 + (s - 1) * .7, s, 1 + (s - 1) * .5), gone=g, boff=(0, 0, o), moff=(0, 0, m), toff=(0, 0, t), hat=(hz, 0, 0, 0))
        if g:
            H = V(BONES['hat'][0]); p.L['hat'] = Matrix.Translation(H + V((.55 * sw, hy, hz))) @ rot(track(f, (14, 0), (56, 11)), 30 * sw, f * 9).to_4x4() @ Matrix.Translation(-H); H = V(BONES['mustache'][0]); p.L['mustache'] = Matrix.Translation(H + V((0, track(f, (14, 0), (35, -1.25)), mz))) @ rot(track(f, (20, 0), (36, -78)), track(f, (14, 0), (36, 700)), 0).to_4x4() @ Matrix.Translation(-H)
        return p
    clip(arm, 'Burst', 62, False, burst, {14: 'SPAWN_9'})


ENEMY = dict(name='crowd-carrier', bones=BONES, build=carrier, clips=clips, size=2048, lods=(5000, 1500), opens='Shuffle')
