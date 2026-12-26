"""What the six found in the drowned town and now wear and ride. Head space and helpers come from ../../crowd/source/people.py. d: 0 near, 2 and 3 are the far versions."""
import layout
from people import *
import people
from math import atan2, hypot


def plate(s, pts, at, key, half, uv=None, edge=None):
    """A flat cut-out: outline pts as (across, up), at(across, depth, up) places it, half is half the thickness."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0: pts = pts[::-1]
    n = len(pts); uv = uv or (lambda a, b: (.5, .5)); F, B = [[s.vert(at(a, g * half, b)) for a, b in pts] for g in (-1, 1)]; C = [uv(*q) for q in pts]; e = edge or key
    s.face(F, key, C); s.face(B[::-1], key, C[::-1])
    for i in range(n): k = (i + 1) % n; s.face((F[i], B[i], B[k], F[k]), e, [(.5, .5)] * 4)
def frame(o, T): return lambda x, y, z: o + T @ V((x, y, z))
def rings(s, q, prof, key, n, y=1, vs=None, cap=1, fn=None):
    """Turned shape around the up axis of the frame q. prof: (height, radius)."""
    c = q(0, 0, 0); s.loft([(q(0, 0, z), (q(1, 0, 0) - c) * r, (q(0, 1, 0) - c) * r * y) for z, r in prof], key, n, cap=cap, vs=vs, fn=fn)


def visible(s, hair, hidden, move=lambda v: v):
    """Near version of somebody's hair, without the faces that nobody sees under the new hat."""
    q = Shape(); q.part = s.part; hair(q, 0); gone = [hidden(V(v)) for v in q.v]; ids = {}
    for f, u, k in zip(q.f, q.uv, q.key):
        if all(gone[v] for v in f): continue
        for v in f:
            if v not in ids: ids[v] = s.vert(move(V(q.v[v])), q.w[v])
        s.face([ids[v] for v in f], k, u)


# ---------------------------------------------------------------- one thing from the drowned town per person
def kip(s, d):      # wanted to fix the plughole himself
    q = frame(p(-.12, .16, 1.22), rot(-9, -17)); n = (20, 8, 5)[max(0, d - 1)]
    cup = [(-.035, .128), (-.030, .142), (-.008, .143), (.004, .131), (.030, .128), (.075, .108), (.105, .070), (.118, .040), (.150, .036), (.156, .024)] if d == 0 else [(-.03, .142), (.03, .130), (.105, .070), (.150, .036)] if d == 2 else [(-.03, .142), (.12, .05)]
    rings(s, q, cup, 'flower', n, cap=3)
    s.tube([q(0, 0, .12), q(0, 0, .43)] if d else [q(0, 0, .14), q(0, 0, .30), q(0, 0, .425), q(0, 0, .445)], [.021] * 2 if d else [.018, .018, .020, .012], 'strap', (10, 5, 4)[max(0, d - 1)])
    if d == 0: rings(s, q, [(.30, .0195), (.302, .0215), (.335, .0215), (.337, .0195)], 'trim', 10)
    if d < 3:       # and it smells of lake, so: a clothes peg on the nose
        w = frame(V((0, -.384, 1.452)), rot(24)); m = 8 if d == 0 else 4      # short and pointing down, so both eyes stay free
        for g in (1, -1): s.tube([w(g * .046, .016, 0), w(g * .046, -.012, 0), w(g * .014, -.040, 0), w(g * .025, -.086, 0)], [(.009, .015), (.011, .017), (.010, .017), (.010, .015)], 'trim2', m, axis=X, k=.45)
        if d == 0: s.tube([w(-.029, -.042, 0), w(.029, -.042, 0)], .010, 'metal', 8, axis=Z)
def coco(s, d):     # the standard lamp from somebody's living room
    q = frame(p(.02, .22, 1.52), rot(9, 11)); n = (22, 9, 6)[max(0, d - 1)]
    pr = [(-.012, .262), (-.010, .276), (.012, .272), (.09, .232), (.17, .196), (.232, .172), (.250, .172), (.252, .160), (.240, .150), (.240, 0)] if d == 0 else [(0, .276), (.245, .172), (.245, 0)]
    rings(s, q, pr, 'hat', n, vs=[1 - min(1, max(0, (.250 - z) / .262)) if r > .165 else 1 for z, r in pr])
    if d == 0:
        for i in range(16): t = tau * i / 16; x, y = cos(t) * .268, sin(t) * .268; s.tube([q(x, y, -.004), q(x * 1.01, y * 1.01, -.036), q(x * 1.01, y * 1.01, -.058)], [.007, .014, .002], 'trim', 4, cap=0)
        rings(s, q, [(.235, .03), (.262, .026), (.272, .010)], 'metal', 10); s.ball(q(0, 0, .285), .020, 'metal', 9, 6)
        k = [q(.215, -.175, -.02), q(.222, -.184, -.075), q(.226, -.186, -.135)]; s.tube(k, .0045, 'metal', 5); s.ball(k[-1], (.017, .017, .022), 'flower', 8, 6)      # the pull switch
def cocohair(s, d):
    if d: return people.HAIR['coco'](s, d)
    o, T = p(.02, .22, 1.52), rot(9, 11).transposed(); inside = lambda v: (lambda l: l.z > 0 and hypot(l.x, l.y) < .262 - .40 * l.z)(T @ (v - o)); visible(s, people.HAIR['coco'], inside)
def finn(s, d):     # somebody told him it is the biggest bathtub in the world
    n = (32, 10, 6)[max(0, d - 1)]; tip = lambda q: V((q.x, q.y, q.z - .11 * (q.y - CY)))      # higher in front, so his brows stay free
    rows = [(.845, 1.25, 1.33, .06), (.90, 1.16, 1.21, .07), (.935, 1.15, 1.19, .07), (.99, 1.22, 1.24, .09), (1.12, 1.29, 1.34, .12), (1.30, 1.26, 1.31, .17), (1.47, 1.09, 1.11, .22), (1.60, .72, .74, .25), (1.67, .32, .33, .26), (1.68, 0, 0, .26)]
    if d == 2: rows = [rows[i] for i in (0, 1, 3, 5, 6, 7, 9)]
    if d == 3: rows = [rows[i] for i in (0, 4, 6, 9)]
    amp = (.045, .012, 0, .022, .020, .012, .006, 0, 0, 0)
    def pleat(q, i):
        if d or not amp[i]: return tip(q)
        c = p(0, rows[i][3], rows[i][0]); t = atan2((q.y - c.y) / rows[i][2], (q.x - c.x) / rows[i][1]); f = 1 + amp[i] * cos(t * 16); return tip(V((c.x + (q.x - c.x) * f, c.y + (q.y - c.y) * f, q.z)))
    s.loft([(p(0, y, v), X * A * a, Y * A * b) for v, a, b, y in rows], 'hat', n, vs=[min(1, max(0, (v - .845) / .82)) for v, *_ in rows], fn=pleat)
    if d == 0:      # still full of shampoo
        for x, y, v, r in ((1.02, .55, .80, .042), (.86, .82, .74, .052), (.60, 1.02, .76, .044), (1.10, .30, .72, .026), (-.98, .62, .80, .046), (-.76, .90, .73, .050), (-.40, 1.08, .77, .040), (0, 1.14, .73, .046), (.30, 1.12, .66, .030), (-1.10, .36, .74, .028)): s.ball(p(x, y, v), r, 'trim2', 7, 5)
    towel(s, d)
def pressed(v):      # the elastic pulls his hair in
    k = 1 - .11 * min(1, max(0, ((v.z - CZ) / H - .56) / .2)); return V((v.x * k, CY + (v.y - CY) * k, v.z)) if v.y > CY - .6 * A else v
def finnhair(s, d):     # his hair without the top knot and its band, which are squashed under the cap
    if d: n = (9, 5)[d - 2]; s.loft([(p(0, .1, .74), X * A * 1.07, Y * A * 1.02), (p(0, .12, 1.0), X * A * 1.03, Y * A * .96)], 'hair', n, cap=2); s.loft([(p(0, -.74, .09), X * A * .72, Y * A * .24), (p(0, -.86, -.14), X * A * .16, Y * A * .1)], 'hair', (7, 4)[d - 2]); return
    visible(s, people.HAIR['finn'], lambda v: v.z > CZ + H * .93 - .11 * (v.y - CY), pressed)
    for g in (1, -1): s.tube([p(g * 1.02, -.16, .90), p(g * 1.05, -.19, .76), p(g * 1.0, -.24, .55)], [(A * .16, A * .07), (A * .14, A * .07), (A * .07, A * .05)], 'hair', 7, axis=Y, sub=1)      # sideburns down to the beard
def towel(s, d):    # round his neck, both ends in front
    w, half = ['chest'] * 5, {'chest': .5, 'spine': .5}; m = (20, 7, 4)[max(0, d - 1)]
    s.loft([(V((0, y, z)), X * r, Y * q) for z, r, q, y in ((1.185, .135, .125, -.045), (1.20, .172, .158, -.05), (1.25, .176, .160, -.058), (1.280, .140, .128, -.062))], 'trim2', m, w=['chest'] * 4)
    if d < 3:
        for g, z in ((1, .90), (-1, .965)): s.tube([(g * .098, -.178, 1.235), (g * .118, -.203, 1.13), (g * .115, -.196, (1.03 + z) / 2), (g * .110, -.188, z)], [(.056, .018), (.060, .015), (.060, .013), (.061, .012)], 'cloth', 8 if d == 0 else 4, axis=X, w=['chest', 'chest', half, half])
def luna(s, d):     # the kitchen: every helmet should have drainage
    n = (32, 9, 6)[max(0, d - 1)]; q = frame(p(0, .10, .93), rot(-5, 4)); R = lambda *r: [(z * H, A * k) for z, k in r]
    pr = R((-.030, 1.20), (-.034, 1.34), (-.008, 1.37), (.016, 1.33), (.020, 1.245), (.12, 1.21), (.25, 1.08), (.36, .84), (.43, .58), (.438, .50), (.50, .49), (.505, .42), (.455, .40), (.45, 0)) if d == 0 else R((-.02, 1.34), (.12, 1.21), (.32, .92), (.44, .52), (.50, 0)) if d == 2 else R((-.02, 1.34), (.28, 1.02), (.48, 0))
    rings(s, q, pr, 'hat', n, .96, vs=[1 - min(1, max(0, .985 - z / H / .50)) for z, r in pr])
    if d < 3:
        for g in (1, -1): s.tube([q(g * A * x, A * y, .012) for x, y in ((1.24, -.30), (1.38, -.26), (1.43, 0), (1.38, .26), (1.24, .30))], .0135 if d == 0 else .018, 'fin', 8 if d == 0 else 4, axis=Z, sub=2 if d == 0 else 0)
    if d == 0:      # yesterday's spaghetti
        for t, a, b, c in ((-1.95, .50, .10, 0), (-1.72, .62, -.10, .03), (-1.52, .34, .12, -.02), (-1.30, .55, -.06, .02), (-1.12, .24, .08, 0), (2.05, .36, -.08, 0), (2.25, .55, .1, 0)):
            k = lambda r, v, w=0: p(sin(t + w) * r, .08 - cos(t + w) * r * .96, v); s.tube([k(1.18, .95), k(1.33, .895), k(1.36, .84, b * .3), k(1.35 + c, (.74 + a) / 2, b), k(1.34, a - .1, -b * .4), k(1.36, a - .16, b * .3)], [.0085, .0105, .0105, .0105, .0105, .006], 'band', 5, sub=1)
def lunahair(s, d): visible(s, people.HAIR['luna'], lambda v: v.z > CZ + H * 1.0 and (v - p(0, .10, 1.0)).length < A * 1.15) if d == 0 else people.HAIR['luna'](s, d)
def bo(s, d):       # people kept telling him to wear a bucket hat
    q = frame(p(0, .1, .86), rot(-9)); n = (28, 10, 6)[max(0, d - 1)]; k = A
    pr = [(-.13, 1.22), (-.17, 1.33), (-.12, 1.39), (-.05, 1.35), (-.03, 1.285), (.10, 1.262), (.56, 1.185), (.575, 1.225), (.64, 1.215), (.655, 1.165), (1.12, 1.08), (1.14, 1.115), (1.21, 1.105), (1.22, 1.0), (1.13, .97), (1.13, 0)]
    if d == 2: pr = [pr[i] for i in (1, 3, 4, 12, 15)]
    if d == 3: pr = [(-.15, 1.36), (1.19, 1.10), (1.17, 0)]
    rings(s, q, [(z * k, r * k) for z, r in pr], 'hat', n, .97, vs=[min(1, max(0, (z + .17) / 1.39)) for z, r in pr])
    if d < 3:       # the handle makes a fine chin strap
        P = [q(1.36 * k, 0, .02), p(1.33, -.10, .52), p(1.12, -.42, .10), p(.62, -.84, -.105), p(0, -1.02, -.135), p(-.62, -.84, -.105), p(-1.12, -.42, .10), p(-1.33, -.10, .52), q(-1.36 * k, 0, .02)]
        s.tube(P if d == 0 else P[::2], .0095 if d == 0 else .014, 'metal', 7 if d == 0 else 4, sub=2 if d == 0 else 0)
    if d == 0:
        s.tube([p(x, -1.02 + .30 * x * x, -.135 + .06 * x * x) for x in (-.44, -.40, 0, .40, .44)], [.016, .0235, .0255, .0235, .016], 'flower', 10, sub=1)
        for g in (1, -1): s.ball(q(g * 1.30 * k, 0, .02), (.020, .042, .042), 'trim2', 10, 6); s.ball(q(g * 1.38 * k, 0, .02), .017, 'metal', 8, 5)
def bohair(s, d):   # his curls from ../../crowd/source/people.py, without the old hat
    if d == 0:
        cap(s, 'root', 1.04, .9, .6, 16, 7); random.seed(4)
        for i in range(15): t = -2.35 + 4.7 * i / 14; u, w = sin(t), cos(t); s.ball(p(u * .96, .1 + w * .9, .56 - .12 * (i % 2) - .06 * w), A * (.2 if i % 2 else .23), 'hair', 8, 5)
        for x in (-.5, -.2): s.tube([p(x, -.8, .86), p(x + .12, -.93, .8), p(x + .02, -.96, .74)], [A * .1, A * .11, A * .01], 'hair', 6)
    elif d == 2: s.loft([(p(0, .22, .34), X * A * .95, Y * A * .9), (p(0, .2, .62), X * A * 1.12, Y * A * 1.0)], 'hair', 8, cap=1)
ROOSTER = [(-.150, .118), (-.118, .100), (-.084, .062), (-.030, .040), (.020, .040), (.062, .064), (.084, .104), (.098, .150), (.134, .160), (.104, .180), (.092, .204), (.060, .206), (.044, .180), (.030, .136), (-.006, .112), (-.046, .118), (-.070, .160), (-.096, .200), (-.138, .212), (-.166, .186), (-.128, .182), (-.170, .150), (-.132, .148)]
def june(s, d):     # the weather vane was the only thing still above the water
    q = frame(p(0, .21, 1.56), rot(-5, 7)); T = rot(0, 0, 24); v = lambda x, y, z: q(*(T @ V((x, y, z))))
    s.tube([q(0, 0, -.02), q(0, 0, .16 if d else .15)], .0095 if d == 0 else .013, 'fin', 7 if d == 0 else 4)
    if d == 0:
        s.ball(q(0, 0, .040), .024, 'metal', 10, 6)
        for a in range(4): c = frame(q(0, 0, .072), rot(-5, 7) @ rot(0, 0, 24 + 45 + 90 * a)); s.tube([c(.004, 0, 0), c(.092, 0, 0)], .0065, 'fin', 6); s.ball(c(.100, 0, 0), .0145, 'metal', 8, 5)
    up = .118; g = lambda x, y, z: v(x, y, z + up)
    if d < 3:       # the arrow and the rooster
        s.tube([g(-.17, 0, .012), g(.165, 0, .012)], .008 if d == 0 else .012, 'metal', 7 if d == 0 else 4); plate(s, [(.150, -.024), (.215, .012), (.150, .048)], g, 'metal', .008); plate(s, [(-.215, -.026), (-.160, -.026), (-.130, .012), (-.160, .050), (-.215, .050), (-.190, .012)], g, 'metal', .008)
    R_ = ROOSTER if d == 0 else [ROOSTER[i] for i in ((0, 3, 5, 8, 10, 11, 13, 15, 18, 21) if d == 2 else (0, 4, 8, 11, 14, 18))]; plate(s, R_, g, 'fin', .012 if d == 0 else .016)
    if d == 0:
        for x, z, r in ((.056, .210, .014), (.074, .218, .016), (.092, .212, .013)): s.ball(g(x, 0, z), (r, r * .9, r * 1.2), 'flower', 8, 5)
        s.ball(g(.104, 0, .142), (.010, .011, .018), 'flower', 8, 5); s.tube([g(.122, 0, .170), g(.150, 0, .158)], [.011, .002], 'metal', 6); s.tube([g(.02, 0, .012), g(.012, 0, .045)], .007, 'fin', 5)
        for k in (1, -1): s.ball(g(.082, k * .013, .182), (.007, .004, .007), 'white', 7, 4); s.ball(g(-.004, k * .011, .082), (.042, .008, .024), 'dark', 10, 5)
    if d < 3:       # and a doily from the sideboard
        n = (32, 8)[d > 0]; c = lambda z, y=0: V((0, y, z)); wave = lambda q: 1 + .05 * cos(16 * atan2((q.y + .055) / .18, q.x / .21)); lace = lambda q, i: V((q.x * wave(q), -.055 + (q.y + .055) * wave(q), q.z)) if d == 0 and i < 2 else q
        s.loft([(c(z, y), X * r, Y * k) for z, r, k, y in ((1.166, .208, .176, -.055), (1.176, .212, .180, -.055), (1.232, .142, .138, -.058), (1.268, .118, .118, -.064))], 'cloth', n, w=['chest'] * 4, vs=[0, .06, .7, 1], fn=lace)
GEAR = dict(kip=kip, coco=coco, finn=finn, luna=luna, bo=bo, june=june)
HAIR = dict(people.HAIR, coco=cocohair, finn=finnhair, luna=lunahair, bo=bohair)


# ---------------------------------------------------------------- "boards": as long as the surfboards and as wide where the hand holds them, so every grip and clip still fits
OUT = {     # height along the board, half width. Wider than .25 brushes his leg while running, or the hat
    'kip': [(-.90, .190), (-.892, .214), (-.86, .230), (-.62, .238), (-.38, .245), (-.12, .248), (.12, .248), (.38, .248), (.62, .248), (.80, .248), (.888, .246), (.918, .228), (.927, .200)],        # the sign on the dam
    'coco': [(-.90, .205), (-.894, .222), (-.87, .230), (-.62, .238), (-.38, .245), (-.12, .248), (.12, .248), (.38, .248), (.62, .248), (.80, .248), (.897, .245), (.921, .236), (.927, .215)],     # a piano
    'finn': [(-.90, .210), (-.894, .224), (-.87, .230), (-.62, .237), (-.38, .243), (-.12, .246), (.12, .246), (.38, .246), (.62, .246), (.80, .246), (.897, .244), (.921, .238), (.927, .222)],     # an outhouse door
    'luna': [(-.90, .12), (-.885, .18), (-.84, .218), (-.64, .240), (-.38, .254), (-.12, .254), (.10, .252), (.32, .240), (.46, .215), (.56, .155), (.63, .098), (.86, .088), (.927, .035)],         # a chopping board
    'bo': [(-.90, .208), (-.892, .222), (-.86, .230), (-.62, .238), (-.38, .245), (-.12, .247), (.12, .242), (.38, .235), (.62, .228), (.78, .222), (.87, .205), (.912, .168), (.927, .11)],         # the wet floor sign
    'june': [(-.90, .226), (-.885, .238), (-.70, .240), (-.665, .226), (-.38, .232), (-.12, .238), (.12, .238), (.385, .238), (.425, .256), (.80, .256), (.835, .205), (.905, .105), (.927, .04)]}  # a grandfather clock
people.OUTLINE.update(OUT)
THICK = dict(kip=.018, coco=.030, finn=.022, luna=.030, bo=.016, june=.032)
# The backs. The door has no sign there and the chopping board no breakfast, so both borrow a clean stretch of their own picture: (height on the board, height in the picture)
BACK = {'finn': [(-.90, .16), (-.87, .14), (-.62, .40), (-.38, .14), (-.12, .38), (.12, .14), (.38, .38), (.62, .15), (.80, .33), (.897, .24), (.927, .21)],
        'luna': [(-.90, .57), (-.84, .55), (-.64, .42), (-.38, .57), (-.12, .42), (.10, .57), (.32, .42), (.46, .46), (.927, .927)]}
def behind(look, z):
    for (a, p), (b, q) in zip(BACK.get(look, ()), BACK.get(look, ())[1:]):
        if a <= z <= b: return p + (q - p) * (z - a) / (b - a)
    return z
PLAIN = dict(kip='trim', coco='rail', bo='rail', june='sole')      # one colour behind, from far away
FAR = dict(kip=[('strap', [(-.042, -.66), (.042, -.66), (.042, .84), (-.042, .84)])], bo=[('fin', [(-.13, .775), (.13, .775), (.13, .825), (-.13, .825)])],      # and what stands out on it
           coco=[('trim', [(-.228, z), (.228, z), (.228, z + .144), (-.228, z + .144)]) for z in (-.881, .763)],
           finn=[('sole', [(-.214, z), (.214, z), (.214, z + .12), (-.214, z + .12)]) for z in (-.66, .54)] + [('sole', [(-.225, -.54), (-.135, -.54), (.225, .54), (.135, .54)])])
HEART = [(.4 * sin(t) ** 3, .5 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 16) for t in (tau * i / 28 for i in range(28))]
def board(s, look, d):
    s.bone = 'board'; s.part = 'board'; O = OUT[look]; h = THICK[look]; pt = lambda x, y, z: BC + BR @ V((x, y, z)); flat = lambda q: (min(1, max(0, .5 + q[0] / .57)), min(1, max(0, (q[1] + .905) / 1.84)))
    box = lambda key, x0, x1, y0, y1, z0, z1, r=.006: s.loft([(pt((x0 + x1) / 2, (y0 + y1) / 2, z), BR @ X * ((x1 - x0) / 2 - e), BR @ Y * max(.002, (y1 - y0) / 2 - e)) for z, e in ((z0, r), (z0 + r, 0), (z1 - r, 0), (z1, r))], key, 8, k=.32)
    if d == 0:
        def tex(q, u): l = BR.transposed() @ (q - BC); x = min(1, max(0, .5 + l.x / .57)); front = .25 < u < .75; return (x if front else 1 - x, min(1, max(0, ((l.z if front else behind(look, l.z)) + .905) / 1.84)))
        n = len(s.f); s.loft([(V((0, 0, z)), X * w, Y * h) for z, w in O], 'deck', 16, k=.42, uv=tex, fn=lambda q, i: pt(*q))
        if look in PLAIN:      # so that no front picture shines through the back panel in the version with 4,000 triangles
            for i in range(n, len(s.f)):
                if sum((BR.transposed() @ (V(s.v[v]) - BC)).y for v in s.f[i]) / len(s.f[i]) > h * .3: s.key[i] = PLAIN[look]; s.uv[i] = [(.5, .5)] * len(s.f[i])
        for g in (1, -1): s.tube([pt(g * w, 0, z) for z, w in O], [.006] + [(.0095, h * .92)] * 11 + [.006], 'rail', 6, axis=BR @ X)
        if look == 'kip':       # its post came along, as far as it broke off
            box('trim', -.222, .222, h - .006, h + .003, -.862, .888, .002); box('strap', -.040, .040, h - .004, h + .058, -.66, .84); s.tube([pt(x, h + .027, z) for x, z in ((0, -.62), (.004, -.70), (-.012, -.775))], [(.040, .030), (.026, .022), (.003, .003)], 'strap', 6, axis=BR @ X)
            for z in (-.76, .86):
                for x in (-.185, .185): s.ball(pt(x, -h, z), (.017, .010, .017), 'metal', 8, 4)
        if look == 'coco':      # black keys on the side away from her hand
            box('rail', -.240, .240, h - .008, h + .004, -.71, .74, .002)
            for i in range(14):
                if i % 7 in (0, 1, 3, 4, 5): z = -.742 + .112 * (i + 1); box('fin', -.055, .238, -h - .016, -h + .006, z - .031, z + .031, .005)
            for g in (1, -1): w = .228 if g < 0 else .241; box('trim', -w, w, -h - .012, h + .012, g * .822 + .013 - .072, g * .822 + .013 + .072, .010)
        if look == 'finn':      # the handle, the bolt and the two boards that hold it together
            for z in (-.60, .60): box('sole', -.214, .214, h - .004, h + .024, z - .060, z + .060)
            s.tube([pt(-.180, h + .012, -.53), pt(.180, h + .012, .53)], [(.048, .013)] * 2, 'sole', 6, axis=BR @ X)
            box('metal', .145, .210, -h - .010, -h + .004, -.10, .10, .004); s.tube([pt(.182, -h, -.055), pt(.182, -h - .040, -.040), pt(.182, -h - .040, .040), pt(.182, -h, .055)], .010, 'metal', 7, sub=2)
            at = lambda a, y, b: pt(.30 * a, y, .66 + .30 * b); k = [at(a, -h - .002, b) for a, b in HEART]; s.tube(k + k[:2], (.013, .011), 'trim2', 6, axis=BR @ Y, cap=0)
            s.face([s.vert(pt(.30 * a, h + .003, .66 + .30 * b)) for a, b in HEART][::-1], 'dark', [(.5, .5)] * len(HEART))      # it goes right through the door
        if look == 'luna':      # breakfast is still on it
            n = 22; e = [(.105 + .017 * sin(3 * t + 1) + .010 * sin(5 * t)) for t in (tau * i / n for i in range(n))]; ring = lambda f, y: [s.vert(pt(.055 + f * e[i] * cos(tau * i / n), y, .03 + f * e[i] * 1.12 * sin(tau * i / n))) for i in range(n)]
            A_, B_, C_ = ring(1, -h + .004), ring(.97, -h - .011), ring(.72, -h - .015); c = s.vert(pt(.055, -h - .015, .03))
            for a, b in ((A_, B_), (B_, C_)): [s.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), 'white', [(.5, .5)] * 4) for i in range(n)]
            [s.face((C_[i], C_[(i + 1) % n], c), 'white', [(.5, .5)] * 3) for i in range(n)]; s.ball(pt(.065, -h - .012, .035), (.047, .030, .047), 'flower', 14, 8, BR)
            k = [pt(.040 * cos(t), 0, .775 + .040 * sin(t)) for t in (tau * i / 14 for i in range(14))]; s.tube(k + k[:2], (.011, h + .004), 'rail', 6, axis=BR @ X, cap=0)
        if look == 'bo':        # the back leg, folded in, and the hinge
            s.loft([(pt(0, h + .017, z), BR @ X * w * .93, BR @ Y * .012) for z, w in O[1:10]], 'rail', 14, k=.42)
            s.tube([pt(-.195, h + .008, .800), pt(.195, h + .008, .800)], .018, 'fin', 8, axis=BR @ Z)
        if look == 'june':
            k = [pt(.198 * cos(t), -h, .615 + .198 * sin(t)) for t in (tau * i / 26 for i in range(26))]; s.tube(k + k[:2], (.020, .017), 'metal', 6, axis=BR @ Y, cap=0)      # ring round the face, and its hands at ten past ten
            for t, l, w in ((-.93, .105, .013), (.98, .150, .010)): a = pt(0, -h - .008, .615); b = pt(l * sin(t), -h - .008, .615 + l * cos(t)); s.tube([a, a.lerp(b, .8), b], [(w * .8, .005), (w, .005), (.002, .003)], 'fin', 6, axis=BR @ V((cos(t), 0, -sin(t))))
            s.ball(pt(0, -h - .010, .615), (.017, .009, .017), 'metal', 8, 5); s.ball(pt(0, 0, .918), .034, 'metal', 10, 6)
            box('sole', -.215, .215, h - .006, h + .004, -.67, .39, .002); box('sole', -.236, .236, h - .006, h + .004, .42, .80, .002); box('sole', -.150, .150, h - .006, h + .003, .78, .835, .002)
            for z in (-.683, .405): w = .245 if z < 0 else .262; box('sole', -w, w, -h - .010, h + .010, z - .020, z + .020, .007)
    else:
        q = [O[i] for i in ((0, 2, 4, 6, 8, 10, 12) if d < 3 else (0, 3, 6, 9, 12))]; rows = []; t = max(h, .024)
        for z, w in q: rows.append([s.vert(pt(x, y, z)) for x, y in ((-w, -t), (w, -t), (w, t), (-w, t))])
        for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
            for j in range(4): k = (j + 1) % 4; c = [flat((g * q[e][1], q[e][0])) for e, g in ((i, -1), (i, 1), (i + 1, 1), (i + 1, -1))]; c = [(1 - q_[0], flat((0, z if z > .6 else behind(look, z)))[1]) for q_, z in zip(c, (q[i][0], q[i][0], q[i + 1][0], q[i + 1][0]))] if j == 2 else c; s.face((lo[j], lo[k], hi[k], hi[j]), 'rail' if j % 2 else PLAIN.get(look, 'deck') if j else 'deck', c)
        for key, P in FAR.get(look, ()): s.face([s.vert(pt(x, t + .006, z)) for x, z in P][::-1], key, [(.5, .5)] * 4)
        s.face(rows[0][::-1], 'rail', [(.5, .5)] * 4); s.face(rows[-1], 'rail', [(.5, .5)] * 4)
    s.bone = 'head'
