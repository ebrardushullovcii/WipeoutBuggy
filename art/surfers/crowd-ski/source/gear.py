"""What the six found in the ski hotel and now wear and ride. Head space and helpers come from ../../crowd/source/people.py, the cut-outs and rings from ../../crowd-dam/source/gear.py. d: 0 near, 2 and 3 are the far versions."""
import os, sys, types
import layout
from people import *
import people
from math import atan2, hypot
_t = open(os.path.join(layout.HERE, '../../crowd-dam/source/gear.py'), encoding='utf8').read(); _t = _t[_t.index('def plate('):_t.index('# ------', _t.index('def visible('))]; exec(compile(_t, 'dam gear', 'exec'))


def block(s, at, w, h, key, y0, y1, r=.03, w_=None, hole=None, n=20):
    """A block with soft edges, lying along its depth: at(x, y, z), half width, half height, from y0 (front) to y1. hole: half width and height of a window in front, and how deep it goes."""
    c = at(0, 0, 0); X_, Z_ = at(1, 0, 0) - c, at(0, 0, 1) - c; rows = [(y1, .9), (y1 - r, 1), (y0 + r, 1), (y0, .93)]; L = [(at(0, y, 0), X_ * w * k, Z_ * h * k) for y, k in rows]; vs = [.9, .8, .1, 0]
    if hole: L += [(at(0, y0, hole[3]), X_ * hole[0], Z_ * hole[1]), (at(0, y0 + hole[2], hole[3]), X_ * hole[0] * .94, Z_ * hole[1] * .94)]; vs += [.02, .3]
    s.loft(L, key, n, cap=1 if hole else 3, k=.3, vs=vs, w=[w_] * len(L) if w_ else None)


# ---------------------------------------------------------------- one thing from the hotel per person
def kip(s, d):      # came to ski. Has goggles, so he's ready
    q = frame(p(0, -1.20, .985), rot(-34)); n = (22, 10, 6)[max(0, d - 1)]
    row = lambda y, k: [q(x * k, y + .10 * abs(x / .19) ** 2.2 * .75, z * k) for x, z in ((.19 * pw(sin(tau * i / n), .7), .086 * pw(cos(tau * i / n), .7) * (1 - .22 * (abs(sin(tau * i / n)) < .35) * (cos(tau * i / n) < 0))) for i in range(n))]
    rings_ = [[s.vert(v) for v in row(y, k)] for y, k in (((.05, 1.0), (-.03, 1.06), (-.052, .98), (-.050, .84)) if d == 0 else ((.03, 1.02), (-.052, .92)))]
    for i, (a, b) in enumerate(zip(rings_, rings_[1:])): [s.face((a[(j + 1) % n], a[j], b[j], b[(j + 1) % n]), 'trim' if d or i < 2 else 'trim2', [(.5, .5)] * 4) for j in range(n)]
    f = [s.vert(v) for v in row(-.054, .84)] if d == 0 else rings_[-1]; s.face(f[::-1] if False else f, 'lens', [(.5 + .48 * sin(tau * j / n), .5 + .48 * cos(tau * j / n)) for j in range(n)])
    if d < 3: s.loft([(p(0, .10, .93) + Z * h * .034, X * A * k, Y * A * k * 1.04) for h, k in ((-1, 1.17), (-.9, 1.21), (.9, 1.21), (1, 1.17))], 'flower', (26, 10)[d > 0])
def coco(s, d):     # took all the towels, so nobody can reserve a chair any more
    q = frame(p(0, .16, .86), rot(4, 5)); n = (26, 9, 6)[max(0, d - 1)]
    for i, (z, r, k) in enumerate(((.03, .325, 'cloth'), (.115, .335, 'hat'), (.200, .315, 'cloth'), (.282, .325, 'hat'), (.362, .285, 'cloth'), (.437, .290, 'hat'), (.505, .235, 'cloth')) if d < 3 else ((.12, .33, 'hat'), (.33, .31, 'cloth'), (.48, .25, 'hat'))):
        c = frame(q(.018 * sin(i * 2.3), .016 * cos(i * 1.7), z), rot(4, 5) @ rot(0, 0, i * 23 - 30)); h = .042 if d < 3 else .09
        s.loft([(c(0, 0, y), (c(1, 0, 0) - c(0, 0, 0)) * r * e, (c(0, 1, 0) - c(0, 0, 0)) * r * .92 * e) for y, e in ((-h, .93), (-h * .55, 1), (h * .55, 1), (h, .93))] if d == 0 else [(c(0, 0, y), (c(1, 0, 0) - c(0, 0, 0)) * r, (c(0, 1, 0) - c(0, 0, 0)) * r * .92) for y in (-h, h)], k, n, k=.62)
    if d == 0:      # the one from the bathroom hangs down at the back, with its loop
        s.tube([p(.55, .95, 1.05), p(.72, 1.28, .82), p(.74, 1.34, .52), p(.70, 1.22, .20)], [(.10, .02), (.115, .022), (.115, .02), (.12, .014)], 'cloth', 8, axis=X, sub=1); s.tube([q(.02, 0, .54), q(.05, .01, .60), q(.09, 0, .54)], .010, 'trim', 6, sub=2)
def cocohair(s, d):
    if d: return
    visible(s, people.HAIR['coco'], lambda v: v.z > CZ + H * .84)
def finn(s, d):     # cold ears, warm water
    q = frame(p(0, .06, 1.20), rot(-6, 82, 0)); n = (18, 8, 6)[max(0, d - 1)]
    sag = lambda v, i: V((v.x, v.y, v.z - .20 * max(0, abs(v.x) - .10) ** 1.3 * 2.0))                  # limp at both ends
    prof = [(-.275, .05), (-.262, .17), (-.20, .215), (0, .225), (.17, .215), (.235, .17), (.262, .085), (.285, .062), (.345, .058), (.35, .075), (.372, .078), (.38, .05)]
    if d: prof = [(-.27, .16), (0, .225), (.20, .20), (.27, .07), (.37, .075)]
    s.loft([(q(0, 0, z), (q(0, 1, 0) - q(0, 0, 0)) * r, (q(1, 0, 0) - q(0, 0, 0)) * min(r * .62, .112)) for z, r in prof], 'hat', n, vs=[(z + .275) / .655 for z, r in prof], fn=sag)
    if d < 3:       # tied on with the cord of a bathrobe
        s.tube([p(1.12, .06, 1.12), p(1.17, -.12, .62), p(.98, -.42, .10), p(.4, -.80, -.16), p(-.4, -.80, -.16), p(-.98, -.42, .10), p(-1.17, -.12, .62), p(-1.12, .06, 1.12)][::(1, 1)[d > 0]], .014 if d == 0 else .018, 'trim2', 7 if d == 0 else 4, sub=2 if d == 0 else 0)
def finnhair(s, d):
    if d: n = (9, 5)[d - 2]; s.loft([(p(0, .1, .74), X * A * 1.07, Y * A * 1.02), (p(0, .12, 1.0), X * A * 1.03, Y * A * .96)], 'hair', n, cap=2); s.loft([(p(0, -.74, .09), X * A * .72, Y * A * .24), (p(0, -.86, -.14), X * A * .16, Y * A * .1)], 'hair', (7, 4)[d - 2]); return
    visible(s, people.HAIR['finn'], lambda v: v.z > CZ + H * 1.13)
def luna(s, d):     # a fondue pot is a helmet with lunch in it
    q = frame(p(0, .10, .84), rot(-5, 4)); n = (30, 10, 6)[max(0, d - 1)]
    pr = [(-.03, .318), (-.034, .345), (.0, .352), (.05, .345), (.16, .338), (.235, .315), (.250, .335), (.268, .335), (.272, .295), (.235, .285), (.235, 0)] if d == 0 else [(-.03, .345), (.18, .335), (.26, .33), (.24, .28), (.24, 0)] if d == 2 else [(-.03, .345), (.26, .33), (.25, 0)]
    m = len(pr) - 1; rings(s, q, pr, ['hat'] * (m - (2 if d == 0 else 1)) + ['flower'] * (2 if d == 0 else 1), n, .97, vs=[1 - min(1, max(0, (z + .034) / .31)) for z, r in pr])
    if d < 3: s.tube([q(-.33, .02, .13), q(-.45, .03, .155), q(-.60, .04, .17)], [.030, .034, .040] if d == 0 else [.034, .034, .04], 'strap', 9 if d == 0 else 4, sub=1 if d == 0 else 0)
    if d == 0:      # cheese that ran over, bread on a fork, and the fork
        for t, l, r in ((-1.9, .15, .030), (-1.45, .22, .034), (-1.12, .10, .026), (-.2, .17, .030), (1.1, .12, .028), (2.6, .2, .03)): k = lambda z, e: q(cos(t) * e, sin(t) * e * .97, z); s.tube([k(.250, .27), k(.282, .325), k(.250, .352), k(.250 - l * .6, .352), k(.250 - l, .350), k(.250 - l - .02, .345)], [r * .6, r, r, r * .9, r * 1.15, r * .3], 'flower', 8, sub=1)
        for x, y, a, c in ((.10, .05, 24, 'trim'), (-.09, -.04, -20, 'trim2')): f = frame(q(x, y, .24), rot(-8, a)); s.tube([f(0, 0, 0), f(0, 0, .30)], .0085, 'metal', 6); s.tube([f(0, 0, .27), f(0, 0, .40)], [.016, .019], c, 8)
        f = frame(q(.17, -.16, .285), rot(20, 30, 20)); block(s, f, .052, .045, 'band', -.05, .05, .012, n=12)
def lunahair(s, d): visible(s, people.HAIR['luna'], lambda v: v.z > CZ + H * .97) if d == 0 else people.HAIR['luna'](s, d)
def bo(s, d):       # stood still for a moment
    q = frame(p(0, .10, .52), rot(-3, 4)); w, h = .385, .365; n = (28, 12, 8)[max(0, d - 1)]
    block(s, q, w, h, 'hat', -.335, .345, .035, hole=(.262, .255, .10, -.015), n=n) if d < 3 else block(s, q, w, h, 'hat', -.20, .345, .03, n=n)
    c = frame(V((0, -.03, 1.02)), rot(2, -3)); block(s, c, .245, .200, 'hat', -.215, .215, .03, w_='chest', n=(20, 10, 8)[max(0, d - 1)])
    if d < 3:       # icicles all along the lower edge, and one from his nose
        for x, y, l in ((-.33, -.30, .13), (-.24, -.31, .07), (.22, -.31, .10), (.32, -.30, .16), (.35, .05, .12), (-.35, .10, .09), (.33, .25, .07), (-.30, .28, .13))[:8 if d == 0 else 4]: s.tube([q(x, y, -h + .02), q(x, y, -h - l * .5), q(x, y, -h - l)], [.030, .018, .002], 'trim', 6 if d == 0 else 4)
        if d == 0: s.tube([p(.02, -1.09, .36), p(.02, -1.10, .27), p(.02, -1.10, .16)], [.017, .012, .002], 'trim', 6)
    if d == 0:      # snow on top, and somebody's fish froze in with him
        for x, y, r in ((-.16, .05, .15), (.10, .10, .17), (.24, -.08, .10), (-.05, -.16, .10)): s.ball(q(x, y, h - .01), (r, r * .9, r * .42), 'white', 12, 6)
def bohair(s, d): people_bo_curls(s) if d == 0 else None
def people_bo_curls(s):
    for x in (-.5, -.2, .15): s.tube([p(x, -.8, .86), p(x + .12, -.93, .8), p(x + .02, -.96, .74)], [A * .1, A * .11, A * .01], 'hair', 6)
def june(s, d):     # her room was beside the clock. Now it isn't
    q = frame(p(0, .21, 1.50), rot(-6, 7)); up = lambda f: f
    wall = [(-.135, 0), (.135, 0), (.135, .175), (0, .285), (-.135, .175)]; uv = lambda a, b: (.5 + a / .34 * .9, max(0, 1 - (b + .02) / .32)); plate(s, wall, q, 'hat', .085, lambda a, b: (.5 + a / .30, .03 + b / .30), 'sole')
    for g in (1, -1): f = [q(g * -.02, y, .315 if False else .312) for y in (-.125, .125)] + [q(g * .195, y, .138) for y in (-.125, .125)]; t = [v + (q(0, 0, .030) - q(0, 0, 0)) for v in f]; I = [s.vert(v) for v in f + t]; [s.face([I[i] for i in (F if g > 0 else F[::-1])], 'fin' if j else 'white', [(.5, .5)] * 4) for j, F in enumerate(((4, 5, 7, 6), (0, 2, 3, 1), (0, 4, 6, 2), (2, 6, 7, 3), (3, 7, 5, 1), (1, 5, 4, 0)))]
    if d < 3:       # the bird, out on its spring
        k = [q(0, -.08, .215), q(.004, -.15, .220), q(-.004, -.20, .216), q(0, -.235, .222)]; s.tube(k, .0085 if d == 0 else .012, 'metal', 6 if d == 0 else 4); s.ball(q(0, -.27, .230), (.036, .050, .036), 'flower', *((12, 7) if d == 0 else (6, 4)))
        if d == 0:
            s.ball(q(0, -.305, .262), .027, 'flower', 10, 6); s.tube([q(0, -.325, .264), q(0, -.358, .258)], [.012, .001], 'trim', 6); [s.ball(q(g * .016, -.322, .272), .0065, 'dark', 6, 4) for g in (1, -1)]
            for g in (1, -1): s.tube([q(g * .036, -.262, .232), q(g * .085, -.245, .262), q(g * .115, -.235, .250)], [(.026, .006), (.024, .006), (.004, .003)], 'flower', 6)
            for x, l in ((-.075, .20), (.075, .13)): s.tube([q(x, -.095, .01), q(x, -.10, -l)], .0045, 'metal', 5); s.ball(q(x, -.10, -l - .025), (.016, .016, .036), 'sole', 8, 6)      # fir cones as weights
    if d == 0:      # leaves around the dial
        for i in range(7): t = pi * (i / 6) ; f = frame(q(.150 * cos(t), -.092, .115 + .10 * sin(t)), rot(-6, 7) @ rot(0, 90 - degrees_(t), 0)); s.ball(f(0, 0, 0), (.016, .010, .034), 'strap', 7, 5)
def degrees_(t): return t * 180 / pi
GEAR = dict(kip=kip, coco=coco, finn=finn, luna=luna, bo=bo, june=june)
HAIR = dict(people.HAIR, coco=cocohair, finn=finnhair, luna=lunahair, bo=bohair)


# ---------------------------------------------------------------- "boards": as long as the surfboards and as wide where the hand holds them, so every grip and clip still fits
OUT = {     # height along the board, half width
    'kip': [(-.90, .235), (-.894, .245), (-.86, .250), (-.62, .249), (-.38, .248), (-.12, .240), (.12, .222), (.38, .188), (.62, .146), (.76, .115), (.86, .084), (.910, .060), (.927, .03)],       # a wedge of cheese
    'coco': [(-.90, .160), (-.89, .175), (-.86, .190), (-.62, .205), (-.38, .215), (-.12, .222), (.12, .222), (.38, .218), (.62, .205), (.74, .19), (.80, .185), (.812, .18), (.815, .17)],    # a sledge, wrong way up
    'finn': [(-.90, .235), (-.894, .242), (-.87, .244), (-.62, .245), (-.38, .246), (-.12, .247), (.12, .247), (.38, .246), (.62, .245), (.80, .244), (.897, .242), (.921, .240), (.927, .235)],   # a door mat
    'luna': [(-.90, .10), (-.885, .150), (-.84, .200), (-.72, .240), (-.42, .250), (-.12, .250), (.12, .250), (.42, .250), (.72, .240), (.84, .205), (.90, .150), (.920, .100), (.927, .05)],   # a table for two
    'bo': [(-.90, .175), (-.885, .20), (-.80, .225), (-.62, .238), (-.38, .232), (-.12, .246), (.12, .240), (.38, .247), (.62, .228), (.78, .222), (.87, .19), (.912, .150), (.927, .10)],     # a slab of ice
    'june': [(-.90, .222), (-.893, .232), (-.86, .236), (-.62, .238), (-.38, .238), (-.12, .238), (.12, .238), (.36, .238), (.56, .232), (.72, .200), (.83, .145), (.90, .080), (.927, .02)]}     # the clock's door
people.OUTLINE.update(OUT); THICK = dict(kip=.045, coco=.016, finn=.018, luna=.020, bo=.040, june=.022)
PLAIN = dict(kip='flower', coco='sole', finn='sole', luna='strap', bo='trim', june='sole')      # one colour behind


def board(s, look, d):
    s.bone = 'board'; s.part = 'board'; O = OUT[look]; h = THICK[look]; pt = lambda x, y, z: BC + BR @ V((x, y, z)); flat = lambda q: (min(1, max(0, .5 + q[0] / .57)), min(1, max(0, (q[1] + .905) / 1.84)))
    box = lambda key, x0, x1, y0, y1, z0, z1, r=.006: s.loft([(pt((x0 + x1) / 2, (y0 + y1) / 2, z), BR @ X * ((x1 - x0) / 2 - e), BR @ Y * max(.002, (y1 - y0) / 2 - e)) for z, e in ((z0, r), (z0 + r, 0), (z1 - r, 0), (z1, r))], key, 8, k=.32)
    if d == 0:
        tex = lambda q, u: (lambda l: flat((l.x, l.z)))(BR.transposed() @ (q - BC)); n = len(s.f)
        s.loft([(V((0, 0, z)), X * w, Y * h) for z, w in O], 'deck', 16, k=.42, uv=tex, fn=lambda q, i: pt(*q))
        for i in range(n, len(s.f)):      # the back is plain, so nothing up front shows through
            if sum((BR.transposed() @ (V(s.v[v]) - BC)).y for v in s.f[i]) / len(s.f[i]) > h * .3: s.key[i] = PLAIN[look]; s.uv[i] = [(.5, .5)] * len(s.f[i])
        for g in (1, -1): s.tube([pt(g * w, 0, z) for z, w in O], [.006] + [(.0095, h * .92)] * 11 + [.006], 'rail', 6, axis=BR @ X)
        if look == 'kip':       # real holes at the edge would let the hand through, so they are shallow bowls with a lip
            for x, z, r in ((-.10, -.62, .062), (.13, -.40, .045), (.02, .34, .050), (-.06, .60, .030), (.10, -.72, .034), (-.15, .10, .030)): k = [pt(x + r * cos(t), -h, z + r * sin(t)) for t in (tau * i / 16 for i in range(16))]; s.tube(k + k[:2], .0085, 'flower', 5, axis=BR @ Y, cap=0)
        if look == 'coco':      # runners on the side everybody sees, because it's upside down
            for x in (-.165, .165):
                s.tube([pt(x, -.020, -.86), pt(x, -.085, -.84), pt(x, -.090, 0), pt(x, -.090, .66), pt(x, -.075, .82), pt(x, -.020, .905), pt(x, .03, .927)], [(.016, .013)] * 7, 'trim', 8, axis=BR @ X, sub=2)
                for z in (-.62, 0, .58): s.tube([pt(x, -.012, z), pt(x, -.085, z)], .015, 'metal', 6)
            s.tube([pt(-.165, .03, .915), pt(.165, .03, .915)], .012, 'trim', 6); s.tube([pt(-.12, .02, .85), pt(-.10, .05, .60), pt(.02, .055, .52), pt(.11, .05, .62), pt(.12, .02, .85)], .009, 'white', 6, sub=2)      # and its rope
        if look == 'finn': [box('strap', -.247, .247, -h - .010, h + .006, z - .010, z + .010, .003) for z in (-.885, .905)]; [s.tube([pt(-.23 + .046 * i, 0, g * .90 + .01), pt(-.23 + .046 * i + .006, -.004, g * .945 + (.01 if g > 0 else -.01))], [.010, .005], 'white', 5) for i in range(11) for g in (1, -1)]
        if look == 'luna':      # two plates, a candle and what's left of the wine
            for z in (-.52, .40): ring = lambda r, y: (pt(0, y, z), BR @ X * r, BR @ Z * r); s.loft([ring(.145, -h), ring(.150, -h - .014), ring(.105, -h - .010), ring(0, -h - .010)], 'white', 22, vs=[0, 0, .5, 1])
            s.tube([pt(.02, -h, -.06), pt(.02, -h - .10, -.06)], [.040, .036], 'trim2', 12); s.tube([pt(.02, -h - .10, -.06), pt(.02, -h - .125, -.06), pt(.02, -h - .155, -.055)], [.014, .017, .001], 'flower', 8)
            s.tube([pt(-.14, -h - .035, .10), pt(-.13, -h - .035, -.02), pt(-.125, -h - .035, -.05), pt(-.12, -h - .035, -.13)], [.034, .034, .014, .013], 'fin', 10)
            for z, g in ((-.52, 1), (.40, 1)): s.tube([pt(.185, -h - .006, z - .09), pt(.185, -h - .006, z + .09)], .006, 'metal', 5)
        if look == 'bo':        # a herring that didn't get out in time
            s.loft([(pt(-.02 + .02 * sin(z * 6), -h - .001, z), BR @ X * w, BR @ Y * .020) for z, w in ((-.36, .010), (-.28, .055), (-.12, .085), (.06, .070), (.20, .025))], 'metal', 12); s.loft([(pt(-.01, -h - .001, z), BR @ X * w, BR @ Y * .008) for z, w in ((.19, .022), (.30, .085), (.31, .07))], 'metal', 8); s.ball(pt(-.035, -h - .022, -.25), .014, 'white', 8, 5); s.ball(pt(-.035, -h - .033, -.25), .007, 'dark', 6, 4)
            for x, z, r in ((.16, .52, .05), (-.15, -.62, .06), (.13, -.70, .035)): s.ball(pt(x, -h, z), (r, .02, r), 'white', 8, 5, BR)
        if look == 'june':      # hinges, and the knob
            for z in (-.60, .42): box('metal', -.236, .02, -h - .010, -h + .004, z - .030, z + .030, .004); s.ball(pt(.02, -h - .005, z), (.045, .008, .045), 'metal', 10, 5, BR)
            s.ball(pt(.165, -h - .018, -.08), .028, 'metal', 10, 6); k = [pt(.115 * 1.0 * a, -h - .002, .60 + .23 * b) for a, b in ((.8 * sin(t) ** 3, (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in (tau * i / 28 for i in range(28)))]; s.tube(k + k[:2], (.012, .010), 'white', 6, axis=BR @ Y, cap=0)
    else:
        q = [O[i] for i in ((0, 2, 4, 6, 8, 10, 12) if d < 3 else (0, 3, 6, 9, 12))]; rows = []; t = max(h, .024)
        for z, w in q: rows.append([s.vert(pt(x, y, z)) for x, y in ((-w, -t), (w, -t), (w, t), (-w, t))])
        for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
            for j in range(4): k = (j + 1) % 4; c = [flat((g * q[e][1], q[e][0])) for e, g in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))]; s.face((lo[j], lo[k], hi[k], hi[j]), 'rail' if j % 2 else PLAIN[look] if j else 'deck', c)
        if look == 'coco' and d < 3: [s.tube([pt(x, -.06, -.86), pt(x, -.09, .66), pt(x, -.01, .92)], .02, 'trim', 4) for x in (-.165, .165)]
        s.face(rows[0][::-1], 'rail', [(.5, .5)] * 4); s.face(rows[-1], 'rail', [(.5, .5)] * 4)
    s.bone = 'head'
