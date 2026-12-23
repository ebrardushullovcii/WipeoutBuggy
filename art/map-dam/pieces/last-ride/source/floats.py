"""The six lifts: what the dam's six surfers float on while they wait for a ride, with a cardboard sign and a giant foam thumb.

Everybody already carries something flat from one room of the drowned town. The float is the rest of that room.
Fronts face -Y, towards the car. Origins: in the middle, on the water. The surfer stands on the bone `seat`."""
from kit import *

TOWN = '5f86a0'                                         # the slates of the sunken town


# ------------------------------------------------------------------ what all six share
def bones(seat, sign, extra=(0, 0, .8), rise=2.):
    """The same names everywhere, so one set of clips moves all six."""
    return {'root': ((0, 0, 0), None), 'float': ((0, 0, 0), 'root'), 'seat': (seat, 'float'), 'sign': (sign, 'float'), 'hand': (V(sign) + V((0, 0, rise + 1.5)), 'sign'), 'extra': (extra, 'float'), 'foam': ((0, 0, 0), 'root')}


def beacon(b, foot, text, lean=4., wide=2.5, tone='d9a765', flip=1, rise=2.):
    """Pole, cardboard sign and foam hand. foot: where the pole stands. The hand is what you see from 150 m away."""
    foot = V(foot); K = Matrix.Translation(foot) @ rot('Y', lean); b.bone = 'sign'; b.m = PAINT
    lines = text.split('\n'); h = .26 + .55 * len(lines); mid = rise + h / 2
    b.tube([(0, 0, -.25), (.04, 0, rise * .4), (-.02, 0, rise * .8), (0, 0, rise + h + .5)], [.085, .08, .075, .065], 8, WOOD, K); w = wide / 2; r = brush.Random(len(text)); m = 9
    # cardboard: wavy sheet with a torn edge, the corrugation shows at the rim
    P = [(w * (2 * i / m - 1) + (r.uniform(-.03, .03) if i in (0, m) else 0), y + .035 * sin(i * 1.3) * s, mid + s * h / 2 * (1 + r.uniform(-.05, .05))) for y in (-.11, -.045) for s in (-1, 1) for i in range(m + 1)]; q = m + 1; F = []; C = []
    for i in range(m): F += [[i, i + 1, q + i + 1, q + i], [2 * q + i + 1, 2 * q + i, 3 * q + i, 3 * q + i + 1], [i, 2 * q + i, 2 * q + i + 1, i + 1], [q + i, q + i + 1, 3 * q + i + 1, 3 * q + i]]; C += [mix(tone, 'f6d9a4', .25 + .25 * (i % 2)), mix(tone, '7a5024', .2), 'f3d8a2', 'f3d8a2']
    F += [[0, q, 3 * q, 2 * q], [m, 2 * q + m, 3 * q + m, q + m]]; C += ['f3d8a2'] * 2; b.add(P, F, C, False, K)
    for i, l in enumerate(lines): b.letters(l, .5, INK if i % 2 == 0 else 'd4231c', K @ rot('Y', (-1.5, 1.2)[i % 2]) @ at(0, -.17, mid + .55 * ((len(lines) - 1) / 2 - i)) @ FRONT, .06, (), 1.04, 2, fit=(wide - .34, .43))
    b.d = 1
    for x, z, a in ((-w + .1, mid + h / 2 - .06, 40), (w - .1, mid + h / 2 - .06, -40)): b.box((0, 0, 0), (.42, .03, .16), 'cfe6ea', K @ at(x, -.12, z) @ rot('Y', a), .01)
    b.tube([(-.13, -.02, mid + .1), (.0, .11, mid + .16), (.13, -.02, mid + .1)], .035, 5, 'b8502f', K); b.d = 0
    # the hand
    b.bone = 'hand'; b.m = RUBBER; H = K @ at(0, 0, mid + h / 2 + .20) @ rot('Z', 6 * flip) @ scale(1.12 * flip, 1.12, 1.12)
    S = [((.03, .02, .62), (.50, .33, .47)), ((0, .02, .2), (.33, .27, .25)), ((-.30, .0, .72), (-.40, -.04, 1.10), .27, .25), ((-.40, -.04, 1.10), (-.50, -.05, 1.44), .245, .25)] + [((-.20, -.33, z), (.44, -.30, z + .02), .145, .15) for z in (.98, .73, .48, .25)] + [((.48, -.22, z + .02), (.50, .1, z + .02), .15, .15) for z in (.98, .73, .48, .25)]
    t = Batch(); t.bone = 'hand'; t.sculpt(S, lambda p: mix('ffb716', 'ffd94a', clamp((p.z - .3) / 1.2)), .036, 3, 1300)
    t.m = RUBBER; t.mat = [RUBBER] * len(t.f); b.merge(t, H)
    b.lathe([(.27, -.12), (.40, -.10), (.44, 0), (.40, .1), (.27, .12)], 18, [PINK, PINK, 'ff86ab', PINK], H, True, (True, False)); b.d = 1
    b.ball((0, 0, 0), (.13, .05, .16), 'fff0b8', 12, 7, H @ at(-.515, -.27, 1.47) @ rot('Y', -16)); b.d = 0; b.m = PAINT; b.bone = 'float'


def foam(b, outline, seed=1, big=.34, gap=.42):
    """Chunky foam along the waterline. outline: points in the XY plane."""
    b.bone = 'foam'; b.m = PAINT; r = brush.Random(seed); n = len(outline)
    for i in range(n):
        p, q = V((*outline[i], 0)), V((*outline[(i + 1) % n], 0)); k = max(1, round((q - p).length / gap))
        for j in range(k): c = p.lerp(q, (j + .5) / k); s = big * r.uniform(.62, 1.12); b.ball((c.x + r.uniform(-.07, .07), c.y + r.uniform(-.07, .07), .02 + .12 * s), (s, s, s * .66), mix(FOAM, 'b9e3e2', r.uniform(0, .55)), 9, 6)
    b.bone = 'float'


def oval(x, y, n=16, k=1.): return [(copysign(abs(cos(tau * i / n)) ** k, cos(tau * i / n)) * x, copysign(abs(sin(tau * i / n)) ** k, sin(tau * i / n)) * y) for i in range(n)]


def loaf(b, rows, n, col, M=None, k=.45, cap=(True, True), smooth=True):
    """A soft box: rounded rectangles on top of each other. rows: (half width, half depth, height, x, y)."""
    P = [(x + p, y + q, z) for hx, hy, z, x, y in rows for p, q in oval(hx, hy, n, k)]; m = len(rows); F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(m - 1) for i in range(n)]; C = [(col[j] if isinstance(col, list) else col) for j in range(m - 1) for i in range(n)]
    if cap[0]: F.append(list(range(n))[::-1]); C.append(col[0] if isinstance(col, list) else col)
    if cap[1]: F.append(list(range((m - 1) * n, m * n))); C.append(col[-1] if isinstance(col, list) else col)
    b.add(P, F, C, smooth, M)


def pillow(b, p, half, col, M=None, n=20, puff=.5, trim=None):
    """A cushion, fat in the middle. half: half sizes, with the thin side along its own Z."""
    x, y, z = half; K = (M or Matrix()) @ Matrix.Translation(V(p)); rows = [(x * a, y * a, z * h, 0, 0) for a, h in ((.62, -1), (.86, -.86), (.98, -.45), (1., 0), (.98, .45), (.86, .86), (.62, 1))]
    loaf(b, rows, n, col if not trim else [col, col, trim, trim, col, col], K, puff)


# ------------------------------------------------------------------ Kip, the dam: a loose piece of jetty full of spare plungers
def jetty(b):
    b.bone = 'float'; r = brush.Random(4)
    for y, c in ((-.72, '2f7f9a'), (.78, 'e2574c')):      # two drums along X
        K = at(0, y, -.12) @ rot('Y', 90); b.m = RUBBER; b.lathe([(.30, -1.62), (.46, -1.60), (.50, -1.5), (.46, -1.42), (.46, -.55), (.51, -.5), (.46, -.45), (.46, .45), (.51, .5), (.46, .55), (.46, 1.42), (.50, 1.5), (.46, 1.60), (.30, 1.62)], 20, [c, mix(c, 'ffffff', .3), c, c, mix(c, 'ffffff', .3), c, CREAM, c, mix(c, 'ffffff', .3), c, c, c, c], K); b.m = PAINT
    for y in (-.62, .72): b.box((0, y, .42), (3.5, .24, .16), '8a5a34', None, .03)
    for i in range(8):                                  # planks with gaps, one broken
        x = -1.66 + .474 * i + r.uniform(-.02, .02); l = (2.5, 2.35, 2.6, 2.45, 2.55, 2.4, 1.75, 2.5)[i]; y = .05 + (.36 if i == 6 else r.uniform(-.06, .06)); c = mix('d3a066', '9f6e42', r.uniform(0, .8)); b.box((0, 0, 0), (.43, l, .12), c, at(x, y, .56) @ rot('Z', r.uniform(-1.6, 1.6)) @ rot('X', r.uniform(-.8, .8)), .025); b.d = 1
        for q in (-.62, .72): b.ball((x + .1, q, .625), (.035, .035, .025), '55606a', 6, 4); b.ball((x - .1, q, .625), (.035, .035, .025), '55606a', 6, 4)
        b.d = 0
    def plunger(M, c='e2362f'): b.m = RUBBER; b.lathe([(.30, 0), (.32, .05), (.30, .12), (.24, .24), (.13, .33), (.10, .42)], 16, [mix(c, '000000', .2), c, c, c, mix(c, '000000', .12)], M); b.m = PAINT; b.tube([(0, 0, .4), (0, 0, 1.25)], .05, 8, 'e8c48c', M); b.ball((0, 0, 1.25), .07, 'c42a26', 8, 5, M)
    plunger(at(-1.35, -.72, .62) @ rot('Y', -8) @ rot('X', 7)); plunger(at(-1.55, .02, .62) @ rot('Y', -14) @ scale(.8), '2f7f9a'); plunger(at(1.62, .35, .62) @ rot('Y', 13) @ scale(.92), PINK)
    b.lathe([(.38, 0), (.38, .07), (.36, .08)], 4, ORANGE, at(1.45, -.8, .62) @ rot('Z', 38), False); b.lathe([(.25, .07), (.20, .24), (.155, .40), (.11, .56), (.07, .72), (.05, .78)], 16, [ORANGE, WHITE, ORANGE, WHITE, ORANGE], at(1.45, -.8, .62))                 # a traffic cone
    b.m = RUBBER; K = at(-.55, -1.34, .28) @ rot('X', 90) @ rot('X', 8); b.torus(.42, .15, lambda a, w: RED if int((a + 22) // 45) % 2 else WHITE, K, 24, 10); b.m = PAINT; b.d = 1
    b.tube([(-.55, -1.2, .72), (-.6, -1.4, .74), (-.55, -1.5, .62)], .035, 5, 'e8d6a8'); b.d = 0
    beacon(b, (-.35, .92, .5), 'DAM\nOR BUST', 3, 2.3, rise=b.rise)
    foam(b, [(-1.75, -1.25), (1.75, -1.25), (1.8, 1.3), (-1.8, 1.3)], 3)


# ------------------------------------------------------------------ Coco, the living room: the sofa, the lamp without its shade, and a cat who didn't ask for this
def sofa(b):
    A, D, L = 'f0607a', 'c23a5c', 'ff94a4'; b.bone = 'float'; b.m = PAINT
    soft = lambda z: lambda p: mix(D, A, clamp((p.z + .2) / z)); loaf(b, [(1.75, .92, -.45, 0, .1), (1.82, .98, -.3, 0, .1), (1.84, 1.0, .18, 0, .1), (1.78, .95, .30, 0, .1)], 32, soft(.6), None, .25)
    for x in (-.68, .68): pillow(b, (x, -.12, .44), (.67, .76, .19), L, None, 24, .4, 'ffc2c8')                           # seat cushions
    rows = [(1.62, .24, .3, 0, .82), (1.66, .27, .7, 0, .84), (1.66, .28, 1.15, 0, .90), (1.62, .31, 1.38, 0, .95), (1.55, .27, 1.52, 0, .97), (1.4, .14, 1.58, 0, .97)]; loaf(b, rows, 32, lambda p: mix(D, A, clamp((p.z - .1) / .9)), None, .4)
    b.d = 1
    for i in range(7):
        for j in range(2): b.ball((-1.2 + .4 * i + (.2 if j else 0), .575 + .055 * j, .88 + .28 * j), (.055, .035, .055), D, 8, 5)
    b.d = 0
    for k in (-1, 1):                                    # rolled arms with a spiral at the front
        x = k * 1.72; K = at(x, .05, .86) @ rot('X', 90); b.lathe([(.30, -.86), (.36, -.8), (.36, .82), (.30, .90)], 20, [A, A, L], K); loaf(b, [(.24, .84, .05, x, .05), (.24, .84, .8, x, .05)], 20, D, None, .3, (False, False))
        P = [K @ V(((.29 - .24 * t) * cos(9.5 * t * k), (.29 - .24 * t) * sin(9.5 * t * k), .91)) for t in [i / 26 for i in range(27)]]; b.d = 1; b.tube(P, .03, 5, D); b.d = 0
        for y in (-.68, .85): b.lathe([(.13, .0), (.1, .1), (.14, .22)], 10, '7a4a26', at(k * 1.5, y, -.62))
    pillow(b, (0, 0, 0), (.36, .36, .13), 'ffd45a', at(-1.18, .38, .88) @ rot('Y', 12) @ rot('X', 68), 20, .4, WHITE); pillow(b, (0, 0, 0), (.31, .31, .12), '2fa79f', at(1.22, .40, .86) @ rot('Y', -16) @ rot('X', 66), 20, .4, CREAM)
    b.d = 1
    for i in range(18): b.tube([(-1.62 + .19 * i, -.89 - .0 * i, .16), (-1.62 + .19 * i, -.91, -.02)], [.035, .05], 5, 'ffd45a')                                    # fringe
    b.d = 0
    # the lamp she took the shade from
    K = at(1.62, .92, 0); b.tube([K @ V((0, .32, z)) for z in (-.3, 1.2, 2.5)], .05, 8, GOLD); b.lathe([(.09, 2.45), (.16, 2.5), (.16, 2.62), (.1, 2.72)], 12, [GOLD, GOLD, 'b9862a'], K @ at(0, .32, 0)); b.m = LAMP; b.ball(K @ V((0, .32, 2.92)), (.2, .2, .25), 'ffe9a6', 14, 9); b.m = PAINT; b.d = 1; b.torus(.27, .02, GOLD, K @ at(0, .32, 2.75), 16, 4); b.d = 0
    # the cat
    b.bone = 'extra'; c = V((-1.72, .02, 1.22)); G, W = '7f8fa3', 'f4f1ea'; fur = lambda p: mix(mix(G, '56657a', .8 * (sin((p.y - c.y) * 15) > .35) * (p.z > c.z + .1)), W, clamp((c.z + .03 - p.z) / .06) if p.y < c.y - .28 else 0)
    b.sculpt([(c + V((0, .12, .20)), (.30, .46, .27)), (c + V((0, -.36, .42)), (.29, .25, .25)), (c + V((-.13, -.50, .03)), (.09, .16, .08)), (c + V((.13, -.50, .03)), (.09, .16, .08)), (c + V((.0, .52, .16)), c + V((.18, .72, .5)), .09, .08), (c + V((.18, .72, .5)), c + V((.05, .74, .85)), .08, .07)], fur, .04, 3, 900)
    for k in (-1, 1): b.lathe([(.12, 0), (.0, .22)], 4, G, Matrix.Translation(c + V((k * .17, -.36, .60))) @ rot('Y', k * 16), False); b.eye(c + V((k * .115, -.545, .455)), .105, (k * .05, -1, .10), 'e8b423', 14, '6b7b90', k * -16, 12)
    b.ball(c + V((0, -.62, .36)), (.045, .03, .03), 'ef8f98', 8, 5); b.d = 1
    b.tube([c + V((-.09, -.598, .255)), c + V((-.045, -.612, .29)), c + V((0, -.617, .30)), c + V((.045, -.612, .29)), c + V((.09, -.598, .255))], .014, 5, '2b3340')
    b.d = 0; b.bone = 'float'
    beacon(b, (-.1, 1.36, .35), 'TO THE\nBEACH', -4, 2.3, flip=-1, rise=b.rise)
    foam(b, [(-2.05, -.95), (2.05, -.95), (2.0, 1.25), (-2.0, 1.25)], 8)


# ------------------------------------------------------------------ Finn, the bathroom: the tub, with the bath still in it
def tub(b):
    b.bone = 'float'; b.m = RUBBER; n = 36; k = .82; out = lambda p: mix('dfe9ea', 'ffffff', clamp((p.z + .2) / .9)) if p.z > .16 else mix('4aa79c', 'dfe9ea', clamp((p.z + .1) / .26))
    rows = [(.9, .45, -.52, 0, 0), (1.25, .68, -.40, 0, 0), (1.45, .84, -.1, 0, 0), (1.58, .94, .35, 0, 0), (1.68, 1.0, .82, 0, 0), (1.80, 1.12, .90, 0, 0), (1.84, 1.16, .97, 0, 0), (1.80, 1.12, 1.04, 0, 0), (1.70, 1.02, 1.04, 0, 0), (1.62, .95, .96, 0, 0), (1.52, .88, .5, 0, 0), (1.45, .82, .3, 0, 0)]
    loaf(b, rows, n, [out] * 5 + ['ffffff'] * 3 + ['eaf1f2'] * 3, None, k, (True, False)); b.m = PAINT
    for x in (-1, 1):                                    # lion's feet, on tiptoe above the water
        for y in (-1, 1): K = at(x * 1.42, y * .92, .1) @ rot('Z', degrees(atan2(y * .75, x))); b.tube([K @ V(p) for p in ((-.1, 0, .28), (.14, 0, .2), (.2, 0, -.05), (.32, 0, -.22))], [.13, .15, .10, .11], 8, GOLD); [b.ball(K @ V((.42, t * .1, -.24)), (.10, .065, .08), 'ffd65a', 8, 5) for t in (-1, 0, 1)]
    r = brush.Random(12); loaf(b, [(1.5, .86, .62, 0, 0), (1.3, .7, .70, 0, 0)], n, 'd9f3f2', None, k)                   # the water is foam, all of it
    for i in range(64):
        a = r.uniform(0, tau); q = sqrt(r.uniform(.05, 1)); x, y = 1.24 * q * cos(a), .60 * q * sin(a)
        if (abs(x - .05) < .42 and abs(y) < .34) or (abs(x - .72) < .4 and -.75 < y < .2): continue                     # room for his legs and the door
        s = r.uniform(.16, .33); b.ball((x, y, .72 + .10 * s + .14 * (1 - q)), (s, s, s * .9), mix(FOAM, ('cfe9f7', 'f6d9ea', 'dff5ea')[i % 3], r.uniform(.1, .8)), 9, 6)
    for x, y, z, s in ((-1.5, -.98, .92, .27), (-1.2, -1.14, .78, .24), (-1.36, -1.12, .52, .19), (1.62, -.82, .95, .22), (1.2, 1.05, 1.05, .28), (-.5, -1.12, .98, .2)): b.ball((x, y, z), s, mix(FOAM, 'cfe9f7', .3), 9, 6)
    # shower rail: a bent pipe that carries the head, taps at its foot
    b.m = RUBBER; K = at(-1.55, .55, 0); b.tube([K @ V(p) for p in ((0, 0, .9), (0, 0, 2.55), (.06, -.02, 2.85), (.28, -.1, 3.02), (.52, -.18, 2.98), (.66, -.23, 2.8))], .06, 8, GOLD); Q = K @ at(.68, -.24, 2.74) @ rot('Y', 24) @ rot('X', 10); b.lathe([(.27, -.1), (.27, -.04), (.12, .06), (.06, .16)], 16, [GOLD, 'ffd65a', GOLD], Q); b.d = 1
    for i in range(6): b.ball(Q @ V((.15 * cos(tau * i / 6), .15 * sin(tau * i / 6), -.11 - .05)), (.028, .028, .05), 'a9e2ef', 6, 4)
    b.d = 0
    for y, c in ((-.18, 'e2362f'), (.18, '2f86d8')): T = K @ at(.0, y - .45, 1.02); b.lathe([(.07, 0), (.06, .16), (.1, .2), (.08, .28)], 10, [GOLD, GOLD, c], T); [b.tube([T @ rot('Z', a) @ V((-.16, 0, .22)), T @ rot('Z', a) @ V((.16, 0, .22))], .035, 6, 'ffe9c0') for a in (20, 110)]
    b.tube([K @ V(p) for p in ((-.0, -.45, 1.0), (.0, -.45, 1.35), (.14, -.42, 1.46), (.34, -.38, 1.42), (.38, -.37, 1.26))], .07, 8, GOLD)
    # the duck stands on the rim and looks at the traffic
    b.bone = 'extra'; d = V((-.62, -1.05, 1.04))
    b.ball(d + V((0, .05, .20)), (.23, .29, .20), 'ffd23c', 16, 10); b.ball(d + V((0, .30, .30)), (.10, .14, .08), 'ffc21c', 10, 6, None); b.ball(d + V((0, -.12, .50)), .19, 'ffd23c', 16, 10); b.ball(d + V((0, -.32, .465)), (.115, .13, .04), ORANGE, 12, 6)
    for k in (-1, 1): (b.ball(d + V((k * .085, -.265, .56)), (.05, .035, .06), WHITE, 10, 6), b.ball(d + V((k * .083, -.296, .557)), (.026, .016, .034), INK, 8, 5)); b.ball(d + V((k * .22, .07, .24)), (.05, .17, .11), 'ffbf1a', 10, 6)
    b.bone = 'float'; b.m = PAINT
    beacon(b, (.25, 1.12, .75), 'OUT OF\nSOAP', 4, 2.3, rise=b.rise)
    foam(b, oval(1.62, 1.0, 14, k), 5, .3)


# ------------------------------------------------------------------ Luna, the kitchen: the fridge on its back, the open door is the sail
def fridge(b):
    M_, D, I = '6fd0bd', '3f9f90', 'eef6f6'; b.bone = 'float'; b.m = RUBBER; n = 32; k = .22; body = lambda p: mix(D, M_, clamp((p.z + .3) / .8))
    loaf(b, [(1.62, .84, -.56, 0, 0), (1.76, .96, -.46, 0, 0), (1.80, 1.0, -.2, 0, 0), (1.80, 1.0, .52, 0, 0), (1.76, .96, .60, 0, 0), (1.62, .82, .60, 0, 0), (1.58, .78, .55, 0, 0), (1.56, .76, .1, 0, 0)], n, [body, body, body, CREAM, CREAM, I, I], None, k, (True, False)); loaf(b, [(1.565, .765, .09, 0, 0), (1.565, .765, .1, 0, 0)], n, 'dcebec', None, k, (False, True))
    b.d = 1
    for i in range(3): b.tube([(-1.5, -.30 + .32 * i, .13), (1.5, -.30 + .32 * i, .13)], .022, 5, 'a9bcc4')
    b.d = 0; b.m = LAMP; b.ball((-1.44, .35, .34), (.09, .13, .13), 'ffeeb4', 10, 7); b.m = RUBBER
    # the door stands up behind her, shelves to the front
    K = at(0, .98, .56) @ rot('X', -9); W, H = 1.74, 1.98; T = K @ at(0, .13, H / 2) @ FRONT
    loaf(b, [(W - .1, H / 2 - .1, -.14, 0, 0), (W, H / 2, -.05, 0, 0), (W, H / 2, .06, 0, 0), (W - .06, H / 2 - .06, .12, 0, 0), (W - .22, H / 2 - .2, .12, 0, 0), (W - .26, H / 2 - .24, .03, 0, 0)], n, [M_, M_, CREAM, CREAM, I], T, .2)
    b.m = PAINT
    for z in (.36, 1.12):
        b.box((0, -.17, z - .16), (2.9, .32, .06), 'cfe2e6', K, .02); b.box((0, -.32, z + .02), (2.9, .04, .16), 'a9d6e4', K, .015)
    def bottle(x, z, r, h, c, cap): b.lathe([(r, 0), (r, h * .6), (r * .45, h * .78), (r * .45, h * .95)], 12, [c, c, c], K @ at(x, -.17, z - .13)); b.lathe([(r * .55, h * .93), (r * .55, h * 1.04)], 10, cap, K @ at(x, -.17, z - .13))
    bottle(-1.25, .36, .11, .62, 'f7f7f0', '2f86d8'); bottle(-.98, .36, .10, .52, 'e2362f', WHITE); bottle(1.22, .36, .12, .58, '4d8f3a', GOLD); bottle(1.24, 1.12, .10, .5, 'ffcf3a', 'e2362f')
    for i in range(4): b.ball(K @ V((-1.28 + .2 * i, -.17, 1.12 - .02)), (.09, .09, .12), ('fff1dc', 'f0c79c')[i % 2], 10, 7)
    P = [(0, 0), (.52, .12), (.52, -.02)]; Q = K @ at(.72, -.02, 1.0); f = [(0, -.28, 0), (.5, -.3, 0), (.5, -.0, 0), (0, -.28, .3), (.5, -.3, .3), (.5, -.0, .3)]; b.add([(x, y, z) for x, y, z in f], [[0, 2, 1], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]], ['ffd34e', 'ffc42c', 'ffdc6a', 'ffd34e', 'ffc42c'], False, Q)     # cheese
    b.d = 1; [b.ball(Q @ V((x, -.292, z)), (.05, .03, .05), 'e09a10', 8, 5) for x, z in ((.15, .16), (.33, .22), (.36, .08))]; b.d = 0
    b.m = RUBBER; b.box((1.86, -.0, .22), (.10, .9, .10), 'c9d6da', None, .04); b.box((1.82, -.4, .22), (.1, .1, .12), 'c9d6da', None, .02); b.box((1.82, .4, .22), (.1, .1, .12), 'c9d6da', None, .02); b.m = PAINT
    # magnets on the front: a fish, a heart, a banana-yellow star, and a shopping list
    b.box((-.95, -1.01, .20), (.52, .03, .52), WHITE, rot('Y', 4), .008); b.d = 1; [b.box((-.95 + .02 * j, -1.03, .34 - .10 * j), (.34 - .08 * (j % 2), .012, .03), ('2f86d8', 'e2362f', INK)[j % 3], rot('Y', 4), .004) for j in range(4)]; b.d = 0
    b.ball((-.95, -1.03, .43), (.06, .04, .06), 'e2362f', 10, 6); b.letters('BRRR', .42, CREAM, at(.42, -1.02, .24) @ FRONT @ rot('Z', 4), .05, (), 1.05, 1)
    # a fish who has been in there since 1911, sitting up at the end of the box
    b.bone = 'extra'; c = V((-1.12, -.18, .62)); b.m = RUBBER; skin = lambda p: mix('cfe6ee', '4f86b8', clamp((p.y - c.y + .06) / .22)); b.sculpt([(c + V((0, 0, .16)), (.24, .26, .42)), (c + V((0, -.03, .48)), (.21, .22, .22)), (c + V((0, .02, -.28)), (.16, .15, .3))], skin, .045, 3, 420)
    for k in (-1, 1): b.eye(c + V((k * .125, -.185, .56)), .115, (k * .12, -1, -.02), '3b8fd0', 14, '6c9cc4', k * 12, 24); b.ball(c + V((k * .26, -.02, .14)), (.12, .05, .08), '3f74a4', 10, 6, None)
    b.ball(c + V((0, -.235, .36)), (.10, .05, .045), 'e88a96', 12, 6); b.ball(c + V((0, -.262, .362)), (.055, .035, .016), '4a1526', 10, 5)
    b.m = PAINT; b.torus(.255, .075, lambda a, w: ('e2362f', WHITE)[int(a // 30) % 2], Matrix.Translation(c + V((0, 0, .28))), 24, 8); b.box(c + V((.12, -.30, .10)), (.13, .07, .34), 'e2362f', None, .03)                   # a scarf, it's cold in there
    b.bone = 'float'
    beacon(b, (.15, 1.60, .9), 'WILL PAY IN\nSPAGHETTI', -3, 3.1, flip=-1, rise=b.rise)
    foam(b, [(-1.95, -1.12), (1.95, -1.12), (1.95, 1.2), (-1.95, 1.2)], 21, .32)


# ------------------------------------------------------------------ Bo, the broom cupboard: the washing machine. It is not a boat
def washer(b):
    W, G = 'f3f6f7', 'cfd9de'; b.bone = 'float'; b.m = RUBBER; n = 32; k = .2; H = 1.42; body = lambda p: mix('bfd0d6', W, clamp((p.z + .1) / .9))
    loaf(b, [(1.12, .86, -.5, 0, .05), (1.2, .94, -.42, 0, .05), (1.2, .94, H - .1, 0, .05), (1.26, 1.0, H - .06, 0, .05), (1.26, 1.0, H + .04, 0, .05), (1.2, .94, H + .10, 0, .05)], n, [body, body, G, '2f7fc4', '2f7fc4'], None, k)
    b.torus(1.46, .40, lambda a, w: ('2f7fc4', WHITE)[int((a + 15) // 30) % 2], at(0, .05, .02) @ scale(1.0, .86, .9), 48, 14, wob=lambda a, w: 1 - .05 * abs(((a + 15) % 30) / 15 - 1) ** 6)          # an old swim ring keeps it upright
    y = -.89                                             # porthole
    K = at(.02, y, .78) @ FRONT; b.torus(.47, .085, 'c4d0d6', K @ at(0, 0, .03), 32, 10); b.torus(.40, .05, '7d8f99', K @ at(0, 0, .05), 32, 8); b.add([(.40 * cos(tau * i / 32), .40 * sin(tau * i / 32), .035) for i in range(32)] + [(0, 0, .035)], [[i, (i + 1) % 32, 32] for i in range(32)], lambda p: mix('1b6fa8', '6fd0ea', clamp((p.y + .4) / .8)), True, K); b.box((.50, 0, .1), (.1, .26, .1), '7d8f99', K, .03)
    b.d = 1; [b.ball(K @ V((x, z, .07)), r, 'd8f6ff', 8, 5) for x, z, r in ((.24, .2, .035), (.28, .05, .025), (.2, -.2, .03), (-.29, .18, .028))]; b.d = 0
    b.bone = 'extra'; c = K @ V((-.03, -.03, .12))       # the goldfish, nose to the glass
    F_ = lambda p: mix('ff7a1e', 'ffb03a', clamp((p.z - c.z + .15) / .3)); b.ball(c, (.21, .12, .17), F_, 18, 12); b.eye(c + V((-.10, -.095, .055)), .075, (-.15, -1, 0), '223344', 14); b.eye(c + V((.075, -.095, .06)), .075, (.1, -1, 0), '223344', 14); b.torus(.036, .018, 'd84a20', Matrix.Translation(c + V((-.015, -.125, -.055))) @ FRONT, 12, 6)
    for a, l in ((22, .2), (-14, .17)): b.ball((0, 0, 0), (l * .7, .03, .065), 'ff9a34', 10, 6, Matrix.Translation(c + V((.26, .0, .0))) @ rot('Y', -a) @ at(.05, 0, 0))
    b.ball(c + V((0, 0, .18)), (.10, .025, .06), 'ff9a34', 10, 6); b.bone = 'float'
    b.box((-.72, y - .01, 1.27), (.58, .07, .20), G, None, .025); b.box((-.72, y - .05, 1.21), (.3, .04, .05), '7d8f99', None, .01); Q = at(.76, y - .02, 1.27) @ FRONT; b.lathe([(.115, 0), (.115, .05), (.085, .09)], 18, ['7d8f99', WHITE], Q); b.box((0, .04, .1), (.025, .09, .03), 'e2362f', Q, .005); b.m = LAMP
    for x, c in ((.24, '6dff8a'), (.40, 'ff5a4a')): b.ball((x, y - .03, 1.27), .035, c, 8, 5)
    b.m = PAINT
    # one sock got away, the others hang out of the soap drawer
    def sock(M, c, d):
        P = [(0, 0, .02), (0, 0, -.07), (0, 0, -.13), (0, 0, -.19), (0, 0, -.25), (0, 0, -.31), (.02, 0, -.39), (.08, 0, -.445), (.16, 0, -.46), (.225, 0, -.455), (.255, 0, -.45)]; b.tube(P, [.085, .09, .078, .078, .08, .083, .098, .092, .085, .065, .025], 10, [d, d, c, d, c, d, c, d, c, c], M)
    sock(at(-.90, y - .10, 1.17), 'e2362f', WHITE); sock(at(-.58, y - .10, 1.15) @ rot('Z', 180) @ scale(.9), YELLOW, '2f7fc4')
    # mop as an oar, and the bucket's little brother
    K = at(1.42, .35, .0) @ rot('Y', 14) @ rot('X', -6); b.tube([(0, 0, -.5), (0, 0, 2.35)], .05, 8, 'ffcf3a', K); b.d = 0; r = brush.Random(9); T = K @ at(0, 0, 2.3); b.lathe([(.12, 0), (.16, .1), (.10, .22)], 12, 'e2362f', T)
    for i in range(16): a = tau * i / 16; q = (.10, .24, .33 + .05 * (i % 2), .30); b.tube([T @ V((q[j] * cos(a), q[j] * sin(a), (.2, .34, .16, -.16 - .1 * (i % 3))[j])) for j in range(4)], [.055, .07, .07, .05], 6, ('fbf5e6', 'e9dfc6')[i % 2])
    beacon(b, (-.7, .9, 1.3), 'NOT A\nBOAT', -3, 2.1, rise=b.rise)
    foam(b, oval(1.92, 1.62, 16), 14, .32, .5)


# ------------------------------------------------------------------ June, the hall and the roof: the top of a house, with somebody still at home
def roof(b):
    b.bone = 'float'; r = brush.Random(6); RZ = 1.22; W = 1.72; slope = 42.; EY = 1.55; EZ = RZ - (EY - .34) * tan(radians(slope))
    P = [(x, y, z) for x in (-W, W) for y, z in ((-EY, EZ), (-.30, RZ - .14), (.30, RZ - .14), (EY, EZ))]; b.add(P, [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [0, 3, 7, 4]], ['d9c6a0', 'd9c6a0', '5a7d93', 'd9c6a0', '5a7d93', 'd9c6a0'], False, None, .02, (0, 0, .3))
    for k in (-1, 1):                                    # slates, row over row, with a few replaced by whatever was there
        a = radians(slope); up = V((0, k * cos(a), sin(a))); L = (EY - .34) / cos(a); rows = 5; w = .43; foot = V((0, -k * EY, EZ)); nrm = V((0, -k * sin(a), cos(a)))
        for j in range(rows):
            for i in range(9):
                x = -W + .02 + w * (i + (.5 if j % 2 else 0)); x0, x1 = max(-W - .04, x - w / 2 + .012), min(W + .04, x + w / 2 - .012)
                if x1 - x0 < .08: continue
                c = mix(TOWN, ('7fa3b6', '46677f', '6e93a8')[r.randrange(3)], .7); c = 'ff7d6a' if r.random() < .07 else mix(c, '4f9a6a', .55 * r.random() * (j < 2)); h = L / rows; s0 = j * h - .05; s1 = min(L + .02, s0 + h * 1.32); lift = r.uniform(0, .012); cx = (x0 + x1) / 2; hw = (x1 - x0) / 2
                o = [(-hw, s1), (-hw, s0 + .10), (-hw * .55, s0 + .015), (0, s0 - .01), (hw * .55, s0 + .015), (hw, s0 + .10), (hw, s1)]; T = lambda u, v, z: foot + V((cx + u, 0, 0)) + up * v + nrm * z
                top = [T(u, v, (.105 if v < s0 + .2 else .03) + lift) for u, v in o]; bot = [T(u, v, .0) for u, v in o]; m = len(o); F = [list(range(m))] + [[q, q + m, q + m + 1, q + 1] for q in range(m - 1)]; b.add(top + bot, F, [c] + [mix(c, '101c2c', .35)] * (m - 1), False, None, .03, foot + V((cx, 0, 0)) + up * (s0 + s1) / 2 - nrm * .5)
    for i in range(7): x = -W + .25 + i * (2 * W - .5) / 6; b.lathe([(.36, -.29), (.38, -.27), (.38, .25), (.355, .27)], 12, mix('e2574c', 'ff9a80', r.uniform(0, .5)), at(x, 0, RZ - .11) @ rot('Y', 90) @ scale(.55, 1, 1))                         # ridge tiles, flat enough to stand on
    for k in (-1, 1):                                    # white boards along the gables
        x = k * (W + .05)
        for s in (-1, 1): A, B_ = V((x, s * (EY + .08), EZ - .02)), V((x, 0, RZ + .22)); t = (B_ - A).normalized(); b.box((0, 0, 0), ((B_ - A).length, .12, .2), CREAM, Matrix.Translation((A + B_) / 2) @ t.to_track_quat('X', 'Z').to_matrix().to_4x4(), .02)
        b.lathe([(.27, -.05), (.27, .05)], 20, '9fd8e6', at(x - k * .02, 0, .58) @ rot('Y', 90)); b.torus(.27, .05, CREAM, at(x + k * .03, 0, .58) @ rot('Y', 90), 20, 6)
    # dormer with a light on
    D = at(-.98, -1.02, .10); b.box((0, .2, .36), (.86, .9, .92), CREAM, D, .03); b.m = LAMP; b.box((0, -.255, .40), (.56, .03, .56), 'ffd98a', D, .005); b.m = PAINT
    b.add([(-.44, -.25, .80), (.44, -.25, .80), (0, -.25, 1.16)], [[0, 1, 2]], CREAM, False, D); b.ball((0, -.25, .93), (.09, .04, .09), 'ffd98a', 12, 6, D)
    for s in (-1, 1): b.box((0, 0, 0), (.66, 1.06, .09), '46677f', D @ at(s * .235, .16, 1.0) @ rot('Y', s * 38), .03); b.box((s * .17, -.285, .42), (.20, .035, .5), 'ff94a4', D @ at(0, 0, 0) @ rot('Y', 0), .015); b.box((s * .33, -.29, .40), (.07, .07, .66), 'e2574c', D, .015)
    b.box((0, -.29, .73), (.72, .07, .08), 'e2574c', D, .015); b.box((0, -.32, .07), (.80, .16, .08), 'e2574c', D, .015)
    # who lives there: a duck in a night cap
    b.bone = 'extra'; d = D @ V((0, -.38, .40)); b.ball(d, (.17, .10, .16), 'ffd23c', 14, 9); b.ball(d + V((0, -.12, -.01)), (.085, .09, .03), ORANGE, 10, 6); b.lathe([(.165, 0), (.17, .04), (.12, .14), (.05, .26), (.02, .30)], 12, [WHITE, '2f86d8', WHITE, '2f86d8'], Matrix.Translation(d + V((0, 0, .09))) @ rot('Y', 20) @ scale(1, .72, 1)); b.ball(d + V((.14, 0, .36)), .05, WHITE, 8, 5)
    for k in (-1, 1): (b.ball(d + V((k * .068, -.088, .05)), (.045, .03, .05), WHITE, 10, 6), b.ball(d + V((k * .066, -.114, .045)), (.022, .014, .026), INK, 8, 5), b.ball(d + V((k * .068, -.086, .072)), (.05, .037, .036), 'f0b41a', 10, 6))
    b.bone = 'float'
    # chimney, with a crooked pot and brick courses
    K = at(-1.18, .55, .35)
    for j in range(7): b.box((0, 0, .1 + .2 * j), (.70 - .02 * (j % 2), .62 - .02 * (j % 2), .19), mix('c9604a', 'e58a6a', r.uniform(0, 1)), K, .025)
    b.box((0, 0, 1.52), (.86, .78, .16), CREAM, K, .03); b.lathe([(.22, 1.58), (.19, 1.7), (.20, 2.0), (.25, 2.04), (.25, 2.12), (.17, 2.12), (.16, 1.9)], 16, ['d9704a', 'd9704a', 'e58a6a', 'e58a6a', 'e58a6a', '3a2a2a'], K @ rot('Y', -5)); b.d = 1
    for x, z, s in ((-.05, 2.34, .15), (-.22, 2.60, .20), (-.12, 2.92, .25)): b.ball(K @ V((x, 0, z)), s, mix(FOAM, 'cfd8e2', .5), 10, 7)
    b.d = 0; b.tube([(1.38, .0, RZ - .1), (1.38, 0, RZ + .34), (1.44, 0, RZ + .40)], .045, 8, '3a4a5a'); b.ball((1.38, 0, RZ + .12), .09, GOLD, 10, 6)                                 # here stood the weather vane
    beacon(b, (.35, .62, .8), 'LATE SINCE\n1911', 3, 2.7, rise=b.rise)
    foam(b, [(-W - .15, -EY - .1), (W + .15, -EY - .1), (W + .15, EY + .1), (-W - .15, EY + .1)], 30, .33)




FLOATS = {'Lift Jetty': (jetty, 'kip', (0, -.12, .625), (-.35, .92, .5), (0, 0, .6)), 'Lift Sofa': (sofa, 'coco', (.0, -.15, .60), (-.1, 1.36, .35), (-1.72, .1, 1.2)), 'Lift Bathtub': (tub, 'finn', (.0, .08, .40), (.25, 1.12, .75), (-.62, -1.05, 1.04)),
          'Lift Fridge': (fridge, 'luna', (.05, .0, .15), (.15, 1.60, .9), (-1.12, -.18, .2)), 'Lift Washer': (washer, 'bo', (.05, -.05, 1.52), (-.7, .9, 1.3), (-.01, -.98, .75)), 'Lift Roof': (roof, 'june', (.3, .0, 1.30), (.35, .62, .8), (-.98, -1.36, .3))}


def clips(rig):
    w = lambda f, n, k=1, p=0.: sin(tau * k * (f - 1) / (n - 1) + p)
    def bob(f):
        n = 49; move(rig, 'float', turn=(('Y', 4 * w(f, n)), ('X', 2.6 * w(f, n, 1, 1.4))), shift=(0, 0, .09 * w(f, n, 2, .5))); move(rig, 'sign', turn=(('Y', 4.5 * w(f, n, 1, -.8)), ('X', 2 * w(f, n, 2))))
        move(rig, 'hand', turn=(('Y', 15 * w(f, n, 2, -.5)), ('Z', 8 * w(f, n, 1)))); move(rig, 'extra', turn=(('Z', 13 * w(f, n, 1, 2)), ('Y', 4 * w(f, n, 2))), shift=(0, 0, .015 + .015 * w(f, n, 2, 1))); move(rig, 'foam', size=(1 + .03 * w(f, n, 2, .5), 1 + .03 * w(f, n, 2, .5), 1 + .10 * w(f, n, 2, 2)))
    clip(rig, 'Lift_Bob', 49, bob)
    def left(f):
        """The surfer jumps off on frame 9 of his own clip. The float kicks back, rocks, and gives a proud thumbs up."""
        d = exp(-max(0, f - 9) / 11); a = max(0, f - 9) * .55; go = ease((f - 5) / 4) if f < 9 else 1
        move(rig, 'float', turn=(('X', -13 * go * d * cos(a)), ('Y', 6 * go * d * sin(a * .8))), shift=(0, 0, -.30 * go * d * cos(a * 1.2))); move(rig, 'sign', turn=(('X', 12 * go * d * cos(a - .8)), ('Y', 7 * go * d * sin(a)))); move(rig, 'hand', size=1 + .28 * exp(-((f - 26) / 5) ** 2), turn=(('Y', 16 * go * d * sin(a * 1.3)), ('Z', keys(f, ((14, 0), (30, 360))))))
        move(rig, 'extra', turn=(('Z', keys(f, ((8, 0), (14, 24), (30, -16), (43, 0)))),), shift=(0, 0, .10 * exp(-((f - 12) / 2.5) ** 2))); move(rig, 'foam', size=1 + .22 * exp(-((f - 12) / 4) ** 2))
    clip(rig, 'Lift_Left', 43, left, 1)


LIFTED = {'Lift Fridge': .22, 'Lift Washer': .06}          # how much higher these two swim, so the foam doesn't hide what is written on them


def _spec(name):
    fn, who, seat, sign, extra = FLOATS[name]; up = V((0, 0, LIFTED.get(name, 0))); seat, sign, extra = (V(p) + up for p in (seat, sign, extra))
    rise = seat.z + 2.52 - sign.z                       # the sign hangs just above the surfer's hat
    def build(b):
        b.bone = 'float'; b.rise = rise; fn(b); b.d = 0; b.v = [p if 'foam' in w else p + up for p, w in zip(b.v, b.w)]; b.soften()
    return dict(name=name, build=build, bones=bones(seat, sign, extra, rise), clips=clips, lods=(.5, .2, .09 if name == 'Lift Jetty' else .05), view=((0, .1, seat.z + 2.35), 8.2 + seat.z * .4), who=who, seat=seat)


SPECS = {n: _spec(n) for n in FLOATS}
