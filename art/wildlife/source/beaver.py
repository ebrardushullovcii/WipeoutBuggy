"""The beaver. He inspects the dam, all day, in a hard hat and a safety vest. The log is his lunch, his tool and his kickboard."""
from kit import *

NAME, FLOOR = 'Beaver', 0
LINKS = (('GnawIdle', 'Slap'), ('RunLoop', 'Dive'), ('Dive', 'Swim'))
STANDS = ('GnawIdle', 'Slap', 'RunLoop')
FUR, FUR2, FUR3, BELLY = '5b2f1e', '8f4d29', 'b56a35', 'd79a5c'
DARK, HAT, HAT2, VEST, VEST2, SILVER = '2b1a1c', 'ffc81f', 'e89a12', 'c4f02c', '8fce1d', 'f1f6f4'
BARK, BARK2, WOOD, WOOD2, FOOT = '6b4430', '8f6242', 'f6d9a0', 'dba860', '4a3034'

BONES = {
    'root': ((0, 0, 0), None),
    'body': ((0, .08, .28), 'root'),
    'chest': ((0, .03, .62), 'body'),
    'head': ((0, -.02, .90), 'chest'),
    'jaw': ((0, -.16, .930), 'head'),
    'eye.L': ((.108, -.262, 1.165), 'head'), 'eye.R': ((-.108, -.262, 1.165), 'head'),
    'lid.L': ((.108, -.262, 1.165), 'head'), 'lid.R': ((-.108, -.262, 1.165), 'head'),
    'hat': ((0, .02, 1.285), 'head'),
    'arm.L': ((.265, -.03, .755), 'chest'), 'fore.L': ((.385, -.13, .600), 'arm.L'), 'hand.L': ((.215, -.36, .600), 'fore.L'),
    'arm.R': ((-.265, -.03, .755), 'chest'), 'fore.R': ((-.385, -.13, .600), 'arm.R'), 'hand.R': ((-.215, -.36, .600), 'fore.R'),
    'foot.L': ((.20, .05, .10), 'body'), 'foot.R': ((-.20, .05, .10), 'body'),
    'tail1': ((0, .30, .20), 'body'), 'tail2': ((0, .74, .11), 'tail1'),
    'log': ((0, -.44, .60), 'root'),
}


def make(f):
    gap = .52  # the vest is open this far, to both sides of the middle
    # ---- body, a sack of flour. Around Z, so an angle of -90 degrees is his front
    spine = [(0, .10, .10), (0, .11, .26), (0, .08, .50), (0, .02, .72), (0, -.02, .90)]
    girth = [(.24, .23), (.395, .375), (.385, .365), (.295, .275), (.20, .19)]
    who = lambda u, p: chain(['body', 'chest', 'head'], [0, .62, 1.05], .6)((p.z - .10) / .80)
    def coat(u, a, p):
        c = ramp(FUR, FUR2, FUR2, FUR3)(u)
        return mix(c, paint(BELLY), smooth(.55, .92, -sin(a)) * smooth(.02, .2, u))
    under = lambda u, a: 1 - .10 * smooth(gap + .05, gap + .30, abs((a + pi / 2 + pi) % tau - pi)) * smooth(.24, .34, u) * smooth(1, .92, u)  # slimmer under the vest
    f.tube(spine, girth, coat, who, 18, 10, Y, bump=under)
    # vest: open in front, silver bands
    body = [(*p, *g) for p, g in zip(spine, girth)]
    cut, wide = [], []
    for t in (.36, .48, .60, .72, .84, .95):
        q = spline(body, t)
        cut.append(tuple(q[:3])), wide.append(tuple(k + .042 - .022 * t for k in q[3:]))
    whole = [(*c, *w) for c, w in zip(cut, wide)]
    for t0, t1, rows, dye in ((0, .20, 2, VEST), (.20, .36, 2, SILVER), (.36, .60, 2, VEST), (.60, .74, 2, SILVER), (.74, 1, 2, VEST)):
        q = [spline(whole, mix(t0, t1, i / rows)) for i in range(rows + 1)]
        f.tube([x[:3] for x in q], [tuple(x[3:]) for x in q], dye, who, 18, None, Y, 3, .3 if dye is SILVER else .1, arc=(-pi / 2 + gap, 1.5 * pi - gap), least=6, raw=True, axis=Z)
    if f.lod < 2:
        edge = lambda s, i, grow=0: V(cut[i]) + X * (s * sin(gap) * (wide[i][0] + grow)) - Y * (cos(gap) * (wide[i][1] + grow))
        for s in (-1, 1):
            f.tube([edge(s, i) for i in range(6)], .017, VEST2, who, 5, 8, Y, 1)
        n = 14
        for i, tint in ((0, VEST2), (5, VEST2)):
            f.tube([V(cut[i]) + V((cos(q) * wide[i][0], sin(q) * wide[i][1], 0)) for q in [(-pi / 2 + gap) + (2 * pi - 2 * gap) * j / n for j in range(n + 1)]], .017, tint, who, 5, 14, Z, 1)
    # ---- tail, a paddle with scales
    tail = lambda u, p: chain(['body', 'tail1', 'tail2'], [0, .20, .58], .8)(u)
    before = len(f.f)
    f.tube([(0, .14, .24), (0, .30, .20), (0, .46, .165), (0, .66, .120), (0, .90, .095), (0, 1.12, .085), (0, 1.25, .080)], [(.14, .11), (.125, .085), (.135, .060), (.205, .044), (.235, .036), (.185, .028), (0, 0)], ramp(FUR, FOOT, '5a3b3c', FOOT), tail, 12, 9, Z, caps=(0, 0))
    if f.lod < 2:
        f.skin(before)
        for row, (y, many, w) in enumerate(((.54, 3, .13), (.65, 4, .185), (.76, 4, .205), (.87, 5, .215), (.98, 4, .19), (1.08, 3, .13))):
            for i in range(many):
                k = (i + .5) / many * 2 - 1
                f.tile((k * w, y - .05, 1), (k * w, y - .05, 0), (k * .25, 1, 0), .150, w / many * .98, ramp('4a3034', '7a5350', 'a07468'), tail((y - .14) / 1.11, None), .02, dome=.22)
    # ---- head
    f.ball((0, -.06, 1.065), (.275, .245, .235), lambda u, a, p: mix(paint(FUR2), paint(FUR3), smooth(.1, .6, u) * smooth(.1, -.2, p.y)), 'head', 16, 9)
    for s in (-1, 1):
        f.ball((s * .155, -.190, .985), (.135, .125, .115), FUR3, 'head', 11, 6, upto=2)
        for i in range(3 if f.lod < 2 else 0):  # cheek tufts
            f.leaf((s * .21, -.10, 1.02 - .05 * i), (s * (.37 - .02 * i), -.03, .99 - .085 * i), V((s * .3, -1, .3)), .050, ramp(FUR3, 'c98047'), 'head', 1, .5)
        f.eye((s * .108, -.262, 1.165), .082, 'eye.L' if s > 0 else 'eye.R', 'lid.L' if s > 0 else 'lid.R', ('5a2f14', 'c9782a'), ramp(FUR2, FUR3), V((s * .22, -1, 0)))
        f.tube([(s * .038, -.350, 1.238), (s * .110, -.345, 1.262), (s * .205, -.268, 1.235)], [(.018, .016), (.034, .024), (.012, .010)], FUR, 'head', 8, 7, Z, 2)
        f.ball((s * .262, -.010, 1.185), (.075, .040, .080), FUR2, 'head', 9, 6, upto=2)
        f.ball((s * .270, -.042, 1.180), (.045, .018, .050), 'd98d72', 'head', 8, 4, upto=1)
        for i in range(2 if f.lod == 0 else 0):  # whiskers
            f.tube([(s * .19, -.275, .985 - .035 * i), (s * .30, -.32, .990 - .05 * i), (s * .40, -.30, .965 - .075 * i)], [.006, .005, .002], DARK, 'head', 3, 3, Z, 0)
    # one warm snout, nose on top, teeth below
    f.ball((0, -.275, 1.000), (.150, .125, .108), FUR3, 'head', 13, 8)
    f.ball((0, -.390, 1.068), (.070, .045, .046), DARK, 'head', 10, 6, shine=.75)
    f.tube([(0, -.408, 1.03), (0, -.402, .955)], [.007, .007], FUR, 'head', 4, 2, Y, 0)
    f.ball((0, -.225, .925), (.110, .105, .050), '6a2a2a', 'jaw', 10, 5, upto=2)
    f.ball((0, -.215, .905), (.118, .110, .050), FUR3, 'jaw', 11, 5, upto=2)
    f.ball((0, -.275, .938), (.055, .055, .020), 'e8766a', 'jaw', 7, 4, upto=1, shine=.4)
    for s in (-1, 1):
        f.tube([(s * .038, -.330, .945), (s * .038, -.362, .890), (s * .037, -.362, .815)], [(.035, .017), (.038, .018), (.034, .010)], ramp('ffe9b8', 'fff7e0'), 'head', 8, 3, Y, 2, .55, caps=(0, 1))
    # ---- hard hat with a peak, a ridge and a drop of water on the front
    tip = M.Translation(V((0, .02, 1.285))) @ M.Rotation(radians(-10), 4, 'X') @ M.Translation(V((0, -.02, -1.235)))
    H = lambda x, y, z: tip @ V((x, y, z))
    f.ball(H(0, .00, 1.225), (.262, .285, .215), ramp(HAT2, HAT, 'ffd84f'), 'hat', 18, 6, tip.to_3x3() @ Z, 3, .7, span=(pi * .5, pi))
    # the brim: from under the dome out to the edge, longest in front
    rim = [tau * i / 24 for i in range(25)]
    inner = lambda a: V((cos(a) * .245, sin(a) * .265, 0))
    outer = lambda a: V((cos(a) * .305, sin(a) * (.325 if sin(a) > 0 else .410), 0))
    f.tube([H(*(inner(a) + outer(a)).xy / 2, 1.226 - .006 * max(0, -sin(a))) for a in rim], [((outer(a) - inner(a)).length / 2, .013) for a in rim], HAT, 'hat', 6, 24, tip.to_3x3() @ Z, 3, .6, caps=(0, 0))
    for x in (-.085, 0, .085):
        f.tube([H(x, -.275 + abs(x) * .4, 1.275) if x else H(0, -.225, 1.355), H(x, -.19, 1.385), H(x, .0, 1.445 - abs(x) * .28), H(x, .18, 1.385), H(x, .265 - abs(x) * .4, 1.275)], [(.020, .016)] * 5, 'ffe27a', 'hat', 5, 9, X, 1, .6)
    if f.lod < 2:
        f.tube([H(0, -.292, 1.255), H(0, -.292, 1.275), H(0, -.287, 1.300), H(0, -.268, 1.340), H(0, -.232, 1.385)], [(.018, .010), (.044, .016), (.050, .018), (.024, .014), (0, 0)], ramp('1f86c6', '35a9e0', '7fd2f5'), 'hat', 10, 7, Y, 1, .8)
        # a pencil behind the ear
        a, b = V((-.292, -.235, 1.150)), V((-.300, .155, 1.255))
        f.tube([a, b], [.017, .017], 'ff5b45', 'head', 6, 1, Z, 1, .3, caps=(0, 2))
        f.tube([a, a + (a - b).normalized() * .055], [.017, .002], ramp(WOOD, DARK), 'head', 6, 2, Z, 1)
        f.ball(b, .021, 'f7a8b4', 'head', 6, 4, upto=0)
    # ---- arms, legs
    for s, n in ((1, 'L'), (-1, 'R')):
        P = lambda x, y, z: V((s * x, y, z))
        ar, fo, ha, ft = 'arm.' + n, 'fore.' + n, 'hand.' + n, 'foot.' + n
        limb = lambda u, p: chain(['chest', ar, fo, ha], [0, .10, .52, .93], .5)(u)
        f.tube([P(.22, -.01, .785), P(.305, -.06, .705), P(.385, -.13, .605), P(.32, -.26, .585), P(.225, -.35, .600)], [.095, .098, .085, .070, .052], ramp(FUR2, FUR2, FUR3), limb, 10, 9, Z)
        f.tube([P(.255, -.01, .840), P(.345, -.05, .775), P(.345, -.09, .655), P(.265, -.07, .640)], [.017] * 4, VEST2, ar, 5, 6, Y, 1) if f.lod < 1 else None
        f.ball(P(.205, -.385, .600), (.062, .066, .060), FOOT, ha, 9, 6)
        for i in range(3 if f.lod < 2 else 0):
            x = .165 + .042 * i
            f.tube([P(x, -.405, .655), P(x, -.475, .675), P(x, -.520, .610)], [.024, .023, .013], '6a474a', ha, 6, 3, X, 1)
        f.tube([P(.17, .08, .26), P(.20, .05, .16), P(.20, .04, .08)], [.150, .115, .085], ramp(FUR2, FUR), lambda u, p: chain(['body', ft], [0, .55], .9)(u), 9, 4, Y)
        f.tube([P(.195, .14, .050), P(.205, .00, .058), P(.230, -.18, .042), P(.245, -.30, .032)], [(.060, .045), (.095, .055), (.140, .030), (.150, .018)], ramp(FOOT, '6a474a'), ft, 10, 5, Z, caps=(1, 1))
        for i in range(4 if f.lod < 2 else 0):
            k = i / 3 * 2 - 1
            f.tube([P(.215 + k * .055, -.08, .070), P(.238 + k * .095, -.24, .058), P(.250 + k * .125, -.375, .034)], [.024, .026, .016], '7d5654', ft, 5, 3, Z, 1)
    # ---- the log, with a bite that is getting serious
    end = .40
    def bark(u, a, p):
        near = abs(p.x)
        if near < .125:
            return mix(paint(WOOD2), paint(WOOD), smooth(.12, .02, near))
        return mix(paint(BARK), paint(BARK2), .5 + .5 * sin(a * 5 + p.x * 9))
    f.tube([(x, -.44, .60) for x in (-end, -.30, -.17, -.125, -.03, .03, .125, .17, .30, end)], [.082, .086, .085, .080, .040, .040, .080, .085, .086, .082], bark, 'log', 11, None, Z, caps=(0, 0), raw=True) if f.lod < 2 else f.tube([(x, -.44, .60) for x in (-end, -.14, 0, .14, end)], [.085, .085, .045, .085, .085], lambda u, a, p: paint(BARK2) if abs(p.x) > .1 else paint(WOOD), 'log', 6, None, Z, caps=(0, 0), raw=True)
    for s in (-1, 1):
        for r, col, x in ((.082, WOOD, .400), (.056, WOOD2, .403), (.044, WOOD, .406), (.020, WOOD2, .409)) if f.lod == 0 else ((.082, WOOD, .400),):
            f.tube([(s * (x - .002), -.44, .60), (s * x, -.44, .60)], [r, r], col, 'log', 11, 1, Z, caps=(0, 2), raw=True)
    if f.lod < 2:
        f.tube([(.24, -.47, .665), (.27, -.50, .730), (.29, -.51, .760)], [.026, .022, .020], BARK2, 'log', 6, 2, Y, 1, caps=(0, 2))
        f.feather((.285, -.51, .75), (.355, -.55, .83), .040, ramp('5e9a35', 'a8d84a'), 'log', V((0, -1, .3)), .2, .15, 4, 3, 1, start=.4)


def poses(r):
    def lids(p, deg):
        for n in 'LR':
            p['lid.' + n] = dict(r=(deg, 0, 0))

    def eyes(p, x=0, z=0, s=1.):
        for n in 'LR':
            p['eye.' + n] = dict(r=(x, 0, z), s=s)
            p.setdefault('lid.' + n, {})['s'] = s

    def feet(p, l=(0, 0, 0), rr=(0, 0, 0), tl=(0, 0, 0), tr=(0, 0, 0)):
        for n, s, o, t in (('L', 1, l, tl), ('R', -1, rr, tr)):
            r.pin(p, 'foot.' + n, (s * .20 + o[0], .05 + o[1], .10 + o[2]), (t[0], t[1], s * 10 + t[2]))

    def hold(p, at, turn=(0, 0, 0), size=1.):
        """Both hands on the log, wherever it goes."""
        q = Euler([radians(v) for v in turn], 'XYZ').to_quaternion()
        r.pin(p, 'log', at, turn, size)
        for n, s in (('L', 1), ('R', -1)):
            # The palm is 80 mm behind the middle of the log
            grip = V(at) + q @ V((s * .215, .080, 0))
            r.leg(p, 'arm.' + n, 'fore.' + n, 'hand.' + n, grip, turn, V((s * 1.4, .3, -.8)))

    def gnaw(t, i):
        """Corn on the cob, from left to right. Then he has a look at his work, and at the dam."""
        p = {}
        eat = smooth(.03, .08, t) * smooth(.66, .60, t)
        b = wave(t, 3)
        side = keys(t, (.06, -1), (.30, 1), (.34, -1), (.60, 1), (.66, 0))
        chew = eat * (.5 - .5 * cos(tau * t * 24))
        look = keys(t, (.68, 0), (.73, 30), (.84, 30), (.88, 0))
        p['body'] = dict(r=(-3 + 7 * eat, 0, 0), s=(1 + .010 * b, 1 + .010 * b, 1 - .008 * b))
        p['chest'] = dict(r=(4 * eat, 0, look * .2))
        p['head'] = dict(r=(10 * eat - 5 * chew - 4 * (1 - eat), -5 * side * eat, -7 * side * eat + look))
        p['jaw'] = dict(r=(24 * chew, 0, 0))
        p['hat'] = dict(r=(3 * chew, 0, 0), t=(0, 0, .010 * chew))
        lids(p, mix(-24, 62, max(pulse(t, .75, .775), pulse(t, .92, .945))) + 12 * eat)
        eyes(p, 14 * eat, look * .4 - 6 * side * eat)
        p['tail1'] = dict(r=(4 + 3 * wave(t, 2), 0, 6 * wave(t, 1)))
        p['tail2'] = dict(r=(6 * max(0, wave(t, 4)) * smooth(.7, .74, t) * smooth(.96, .9, t), 0, 4 * wave(t, 1, -.1)))
        feet(p)
        hold(p, (.13 * side * eat, mix(-.46, -.475, eat), mix(.58, .775, eat) + .010 * chew), (0, 4 * side * eat, 0))
        return p

    def slap(t, i):
        """The alarm of every beaver: the flat of the tail, three times. The hat takes a little longer to notice."""
        shock = keys(t, (0, 0), (.05, -.3), (.13, 1.1), (.18, 1))
        p = {}
        hits = (17, 26, 35)
        up = down = 0
        for h in hits:
            up = max(up, pulse(i, h - 8, h) if i < h else 0)
            down = max(down, max(0, 1 - (i - h) / 5) if i >= h else 0)
        turn = smooth(8, 14, i) * smooth(48, 42, i)
        p['body'] = dict(r=(-8 * shock * (1 - turn) + 16 * up + 5 * turn, 0, 0), t=(0, 0, .04 * max(up, turn) + .10 * pulse(i, 4, 11) + .035 * down * abs(sin(i * 1.5))))
        p['chest'] = dict(r=(-4 * shock, 0, 0))
        p['head'] = dict(r=(-8 * shock - 14 * up - 4 * turn, 0, 5 * sin(i * 1.7) * down))
        p['jaw'] = dict(r=(30 * clamp(shock) * smooth(48, 42, i) + 4, 0, 0))
        p['hat'] = dict(t=(0, 0, .26 * pulse(i, 5, 14) + .07 * sum(pulse(i, h, h + 6) for h in hits)), r=(10 * pulse(i, 5, 14), 0, 9 * sin(i * .9) * pulse(i, 5, 14)))
        lids(p, mix(-24, -64, clamp(shock)))
        eyes(p, 0, 0, 1 + .30 * clamp(shock) * smooth(48, 40, i))
        p['tail1'] = dict(r=(4 + 50 * up - 4 * down + 9 * clamp(shock) * (1 - turn), 0, 0))
        p['tail2'] = dict(r=(46 * up + 14 * down * abs(sin(i * 1.8)), 0, 0))
        hop = .10 * pulse(i, 4, 11)
        feet(p, (0, 0, hop), (0, 0, hop))
        hold(p, (0, -.46 + .02 * up, .58 + .06 * shock + .05 * up), (0, 4 * sin(i * 1.7) * down, 0))
        return r.blend(gnaw(0, 0), p, smooth(0, 4, i))

    def run(t, i, k=1.):
        """On his hind legs, one hand on the hat, the log under the other arm. The tail claps along."""
        a = tau * t
        p = {}
        p['body'] = dict(r=(15 + 3 * sin(2 * a), 8 * sin(a), 9 * sin(a)), t=(.05 * sin(a), 0, .055 + .055 * sin(2 * a - .6)))
        p['chest'] = dict(r=(4, -4 * sin(a), -12 * sin(a)))
        p['head'] = dict(r=(-16 - 4 * sin(2 * a - .8), -5 * sin(a), 2 * sin(a)))
        p['jaw'] = dict(r=(14 + 6 * sin(2 * a), 0, 0))
        p['hat'] = dict(t=(0, 0, .012 + .012 * sin(2 * a - 1.6)), r=(-4 + 4 * sin(2 * a - 1.6), 0, 0))
        lids(p, -44)
        eyes(p, -4, 0, 1.12)
        p['tail1'] = dict(r=(20 + 20 * sin(2 * a - .5), 0, -12 * sin(a)))
        p['tail2'] = dict(r=(10 + 26 * sin(2 * a - 1.4), 0, -8 * sin(a - .6)))
        c, s = cos(a), sin(a)
        tl, tr = -26 * c + 20 * max(0, s), 26 * c + 20 * max(0, -s)
        heel = lambda q: .40 * sin(radians(max(0, q)))  # on the toes the heel comes up
        feet(p, (-.03, -.27 * c, .20 * max(0, s) + heel(tl)), (.03, .27 * c, .20 * max(0, -s) + heel(tr)), (tl, 0, 0), (tr, 0, 0))
        D, _ = r.solve(p)
        # left hand holds the hat, right arm holds the log
        r.leg(p, 'arm.L', 'fore.L', 'hand.L', D['hat'] @ V((.275, -.06, 1.20)), (-60, 40, 0), V((1, .1, -.6)))
        C = D['chest']
        at = C @ V((-.40, -.12, .56))
        q = C.to_quaternion() @ Euler((radians(8), 0, radians(84)), 'XYZ').to_quaternion()
        e = [x * 180 / pi for x in q.to_euler('XYZ')]
        r.pin(p, 'log', at, e)
        r.leg(p, 'arm.R', 'fore.R', 'hand.R', C @ V((-.46, -.22, .50)), (0, 0, 60), V((-1, .8, -.3)))
        return p

    def swim(t, i):
        """The origin is the water line. The log is his kickboard, and the hat stays dry."""
        a = tau * t
        p = {}
        p['body'] = dict(r=(74 + 2.5 * sin(a), 3 * sin(a * 1), 0), t=(0, .10, -.40 + .022 * sin(a - .6)))
        p['chest'] = dict(r=(-8, 0, 0))
        p['head'] = dict(r=(-62 - 3 * sin(a - .4), -2 * sin(a), 5 * wave(t, 1, .25)))
        p['jaw'] = dict(r=(6, 0, 0))
        lids(p, -20)
        eyes(p, 2)
        p['tail1'] = dict(r=(-84 + 20 * sin(a), 0, 0))
        p['tail2'] = dict(r=(26 * sin(a - 1.1), 0, 0))
        for k, (n, s) in enumerate((('L', 1), ('R', -1))):
            w = sin(2 * a + pi * k)
            r.pin(p, 'foot.' + n, (s * .20, .55 - .03 * w, -.24 + .10 * w), (128 + 24 * sin(2 * a + pi * k - 1), 0, s * 12))
        hold(p, (0, -.80, .045 + .012 * sin(a - .9)), (0, 3 * sin(a), 0))
        return p

    def dive(t, i):
        """Two steps, a leap, belly first with the log in front. The splash is on frame 27. Origin: the bank until the leap, the water line at the end."""
        a = run(i / 16, i) if i < 13 else run(12 / 16, 12)
        end = swim(((i - 40) / 24) % 1, i)
        k = smooth(9, 22, i)
        if k <= 0:
            return a
        p = r.blend(a, end, k)
        high = .62 * pulse(i, 9, 28)
        sink = -.30 * pulse(i, 26, 40)
        b = p['body']
        p['body'] = dict(t=b['t'] + V((0, 0, high + sink)), r=b['r'], s=b['s'])
        for n in ('foot.L', 'foot.R'):  # they hang on the body already
            pass
        g = p['log']
        p['log'] = dict(t=g['t'] + V((0, 0, high + sink)), r=g['r'], s=g['s'])
        p['hat'] = dict(t=p['hat']['t'] + V((0, -.05, .16)) * pulse(i, 24, 38), r=p['hat']['r'])
        for n in 'LR':
            e = p['eye.' + n]
            p['eye.' + n] = dict(t=e['t'], r=e['r'], s=e['s'] * (1 + .12 * pulse(i, 9, 28)))
        return p

    r.clip('GnawIdle', 240, gnaw, 'Eats the log like corn on the cob, then looks over at the dam', True)
    r.clip('Slap', 50, slap, 'Sees the car and slaps his tail on the ground three times, frames 17, 26 and 35. Starts at GnawIdle', False)
    r.clip('RunLoop', 16, run, 'On two legs, one hand on the hat, the log under the other arm', True, metres=1.1)
    r.clip('Dive', 40, dive, 'Two steps and a leap, belly first. Splash on frame 27. Starts at RunLoop, ends where Swim starts', False)
    r.clip('Swim', 24, swim, 'Kicks along with the log as a kickboard. The origin is the water line', True)


def build(scene, mat):
    rig = Rig(NAME, BONES, scene)
    levels(scene, rig, mat, NAME, make)
    poses(rig)
    return rig
