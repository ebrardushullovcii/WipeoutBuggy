"""The things that stand along the race and nowhere else: start, lap line and finish, hay drops, signs, jump decks, the sunken barn, the butter silo.

Every piece is built around its own origin. -Y looks at the car that comes along, +Y is the way on, as in source/build.py. The corn field's
own pieces (scarecrow, race gate, UFO, farms) come from ../map-corn/look/county.py, the airport's from ../map-airport/airport-kit.blend."""
from kit import *
import county
MINT_, SKY, SUN, ROSE = 'a9dccb', '2f6f9c', 'ffc95a', 'ef6a4c'                # the airport's colours


def cob_lying(b, w, z, r=1.9, n=14):
    """A corn cob as wide as the road, buttered, with a holder at both ends."""
    M = at(0, 0, z) @ rot('Y', 90); k = int(w / 1.15); prof = lambda t: r * (1 - .42 * max(0, abs(t) - .72) / .28)
    for i in range(k):
        for j in range(n):
            a, c = -w / 2 + w * i / k + .05, -w / 2 + w * (i + 1) / k - .05; t, u = tau * (j + .06 + .5 * (i % 2)) / n, tau * (j + .94 + .5 * (i % 2)) / n; ra, rc = prof(2 * a / w), prof(2 * c / w); m = (t + u) / 2; top = ((ra + rc) / 2 + .24)
            hue = mix(GOLD, ['ffdc6e', 'f7a928', 'ffd04a'][(i * 5 + j * 3) % 3], .8); q = [(ra * cos(t), ra * sin(t), a), (ra * cos(u), ra * sin(u), a), (rc * cos(u), rc * sin(u), c), (rc * cos(t), rc * sin(t), c), (top * cos(m), top * sin(m), (a + c) / 2)]
            b.add(q, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], [hue, mix(hue, 'fff0b0', .3), hue, mix(hue, 'b8741a', .35)], False, M, .02, (0, 0, (a + c) / 2))
    b.lathe([(r * .56, -w / 2), (r * .97, -w * .36), (r * .97, w * .36), (r * .56, w / 2)], n, 'b86a14', M, True, (True, True))
    for s in (-1, 1): b.lathe([(.16, 0), (.16, 1.5)], 6, STEEL, M @ at(0, 0, s * w / 2) @ rot('X', 0 if s > 0 else 180), False); b.lathe([(.5, 1.3), (.95, 1.7), (1.05, 3.), (.7, 4.2)], 12, [CREAM, RED, RED], M @ at(0, 0, s * w / 2) @ rot('X', 0 if s > 0 else 180), True)
    b.box((1.2, -.1, z + r + .55), (3.4, 3., 1.1), 'fff0a0', rot('Z', 0), .16)                                                    # the butter
    for x, l in ((-.2, 2.4), (1., 3.3), (2.4, 1.9)): b.tube([(x, -1.4, z + r + .5), (x + .1, -r - .32, z + .5), (x + .05, -r - .3, z + .5 - l * .7)], [.34, .3, .36], 6, 'ffe88a')


def hay_post(b, x, h, seed=0):
    """Round bales on top of each other, taller than a truck."""
    k = int(round(h / 2.3)); d = h / k
    for i in range(k): M = at(x + (-.12, .14, -.05, .1, -.1)[(i + seed) % 5], 0, d * i) @ rot('Z', 37 * i + 60 * seed); b.lathe([(1.42, 0), (1.6, .2), (1.6, d - .2), (1.42, d)], 14, ['c99a3e', STRAW if i % 2 else 'dfba58', 'c99a3e'], M, True, (False, True)); [b.lathe([(1.625, z), (1.625, z + .12)], 14, 'b5472f', M, False, (False, False)) for z in (.6, d - .7)]


def start():
    b = Piece(1)
    for x in (-17.5, 17.5): b.lathe([(1.5, -4), (1.5, .1)], 12, WOOD, at(x, 0), True, (False, False)); hay_post(b, x, 13.4, x > 0)
    cob_lying(b, 30., 15.4); b.board(0, 10.9, 19, 4.2, TEAL, None, .5, CREAM); b.write('SHORT CUT', 3., 'ffe07a', at(0, -.36, 11.6), .1, wide=17.4); b.write('TWO LAPS, NO REFUNDS', 1.05, CREAM, at(0, -.36, 9.6), 0, wide=17)
    for x in (-8, 8): b.tube([(x, 0, 13), (x, 0, 14.4)], .14, 5, INK)
    b.bulbs([(x, -.45, 13.15) for x in np.linspace(-9, 9, 11)], .2); return b


def fork_post(b, x, h):
    """A pitchfork stuck into the ground by its handle."""
    b.lathe([(.62, -4), (.55, h - 3)], 10, ['9a6238'], at(x, 0), True, (False, False)); b.lathe([(.72, h - 3.4), (.72, h - 2.4)], 10, RED, at(x, 0), False); b.beam((x - 1.9, 0, h - 2.2), (x + 1.9, 0, h - 2.2), .5, STEEL)
    for k in (-1.8, 0, 1.8): b.lathe([(.26, h - 2.3), (.24, h + 1.2), (.03, h + 2.8)], 7, 'c5d2d6', at(x + k, 0), True, (False, False))


def lap_line():
    """You pass it in both laps, so it says what both are like."""
    b = Piece(2)
    for x in (-17.5, 17.5): fork_post(b, x, 14.6)
    b.beam((-18.6, 0, 12.2), (18.6, 0, 12.2), (.8, .8), WOOD, None, .08)
    for x, t, small, c, ink in ((-7.6, 'LAP 1: CORN', 'SOMEBODY HAS TO', 'e0a92e', INK), (7.6, 'LAP 2: ROAD', 'SOMEBODY DID', VIOLET, 'ffe07a')):
        b.board(x, 10.2, 14.2, 3.4, c, None, .4, CREAM); b.write(t, 1.9, ink, at(x, -.3, 10.75), .08, wide=13); b.write(small, .95, ink, at(x, -.3, 9.15), 0, wide=12)
    for x, t in ((-13, 30), (-1.2, 200), (.6, 340), (14.4, 150)): county.crow(b, at(x, 0, 12.6) @ rot('Z', t) @ Matrix.Scale(1.7, 4))
    return b


def face(b, M, y, z, s=1.):
    """Somebody who doesn't want to be a bale of hay."""
    for k in (-1, 1): b.ball((k * .42 * s, y, z + .24 * s), .27 * s, CREAM, 8, 5, 1., M); b.ball((k * .37 * s, y - .19 * s, z + .2 * s), .13 * s, INK, 6, 4, 1., M); b.beam((k * .7 * s, y - .12, z + (.62 - .1 * (k > 0)) * s), (k * .16 * s, y - .12, z + (.7 - .1 * (k < 0)) * s), .1 * s, '7a4a22', M)
    b.tube([(-.36 * s, y - .06, z - .44 * s), (-.12 * s, y - .1, z - .3 * s), (.12 * s, y - .1, z - .3 * s), (.36 * s, y - .06, z - .44 * s)], .065 * s, 5, '7a4a22', M)


def stand(b, wood, stripe):
    """The four posts and two trays of the layout's hay stand, dressed all the way round. Braces only where nobody can drive."""
    for k in (-1, 1):
        for x in (16.5, 23.): m = 6; b.lathe([(.54, -4 + 13.2 * i / m) for i in range(m + 1)], 9, [wood, wood, stripe, wood, stripe, wood], at(k * x, 0), False, (False, True)); b.lathe([(.95, -.6), (.95, .25), (.6, .5)], 9, INK, at(k * x, 0), False, (False, True))
        b.box((k * 15.5, 0, 9.3), (17.14, 1.54, .84), mix(wood, 'ffffff', .12), None, .08); b.beam((k * 16.9, 0, 6.2), (k * 19.6, 0, 8.9), .32, wood); b.beam((k * 22.6, 0, 6.2), (k * 19.9, 0, 8.9), .32, wood)


def hay_stand():
    b = Piece(3); stand(b, WOOD, CREAM)
    for k in (-1, 1): [b.bale((k * 19.7 + x, 0, 9.66), (2., 2.46, 1.06)) for x in (-2.04, 0, 2.04)]; [b.bale((k * 19.7 + x, 0, 10.72), (2.02, 2.46, 1.08), 0) for x in (-1.02, 1.02)]
    b.bulbs([(x, -.85, 8.75) for x in (-22, -19.5, -17, -13, -10, 10, 13, 17, 19.5, 22)], .19); return b


def hay_load():
    """Five round bales on a rope. They hang over the road until somebody drives over the plate."""
    b = Piece(4)
    for i in range(5):
        x = -6 + 3 * i; M = at(x, 0, 1.5) @ rot('X', 90); b.lathe([(1.2, -1.5), (1.42, -1.25), (1.42, 1.25), (1.2, 1.5)], 14, ['c99a3e', STRAW if i % 2 else 'dfba58', 'c99a3e'], M, True, (True, True)); b.lathe([(.9, -1.53), (.62, -1.55)], 14, 'c08a2e', M, False, (False, False)); face(b, at(x, 0, 1.5), -1.56, 0, 1.15)
        b.tube([(x, -.2, 2.8), (x, 0, 3.2)], .1, 5, INK); [b.lathe([(1.45, q), (1.45, q + .16)], 14, 'b5472f', M, False, (False, False)) for q in (-.8, .7)]
    b.box((0, 0, 3.12), (14.4, .56, .46), WOOD, None, .06); return b


def bag_stand():
    """The last one belongs to the airport."""
    b = Piece(5); stand(b, 'e9f0ea', ROSE)
    for k in (-1, 1):
        for x, w, h, c, d in ((-1.8, 2.2, 2.1, 'c8503c', SUN), (.55, 2.3, 1.7, '3f86b0', CREAM), (2.25, .9, 2.05, 'e0a02e', '7a4a22')): suitcase(b, at(k * 19.7 + x, 0, 9.7), w, 2.3, h, c, d)
    b.bulbs([(x, -.85, 8.75) for x in (-22, -19.5, -17, -13, -10, 10, 13, 17, 19.5, 22)], .19); return b


def suitcase(b, M, w, d, h, c, trim, tag=None):
    b.box((0, 0, h / 2), (w, d, h), c, M, .16)
    for x in (-w * .3, w * .3): b.box((x, 0, h / 2), (.16, d + .07, h + .07), trim, M, .03)
    for y in (-d / 2, d / 2): b.box((0, y, h * .62), (w + .03, .06, .08), INK, M, .01)
    b.tube([(-.3, 0, h), (-.26, 0, h + .26), (.26, 0, h + .26), (.3, 0, h)], .07, 5, INK, M)
    if tag: b.box((0, -d / 2 - .05, h * .4), (w * .62, .06, h * .34), CREAM, M, .02); b.write(tag, h * .17, INK, M @ at(0, -d / 2 - .1, h * .4), 0, wide=w * .56)


def bag_load():
    b = Piece(6)
    for i, (w, h, c, t, tag) in enumerate(((2.5, 2.3, 'c8503c', SUN, 'NOT\nYOURS'), (2.7, 2.7, '2f8f8c', CREAM, 'COAST'), (2.6, 2.1, 'e0a02e', '7a4a22', 'TANK'), (2.7, 2.8, '8a5bb0', 'ffd1e0', 'OOPS'), (2.5, 2.3, '3f86b0', ROSE, 'LOST'))): x = -5.75 + 2.87 * i; suitcase(b, at(x, 0, 2.88 - h), w, 2.4, h, c, t, tag); b.tube([(x, 0, 2.95), (x, 0, 3.2)], .1, 5, INK)
    b.box((0, 0, 3.2), (14.4, .56, .46), 'e9f0ea', None, .06); return b


def finish():
    """The airport's own board says who has arrived."""
    b = Piece(7)
    for x in (-17.5, 17.5): b.lathe([(1.45, -4 + 16.6 * i / 6) for i in range(7)], 14, ['f4f1e6', 'f4f1e6', MINT_, 'f4f1e6', MINT_, 'f4f1e6'], at(x, 0), True, (False, True)); b.lathe([(1.9, -.6), (1.9, .4), (1.55, .8)], 14, INK, at(x, 0), False, (False, True)); b.ball((x, 0, 13.), 1.2, ROSE, 12, 7)
    b.box((0, 0, 12.5), (37.4, 2.2, .8), ROSE, None, .12); b.board(0, 10.1, 27, 4.2, '26304a', None, .8, 'f4f1e6')
    b.write('FINISH', 3., SUN, at(-7.1, -.5, 10.35), .1, wide=11); b.box((-.9, -.46, 10.1), (.12, .1, 3.6), 'f4f1e6', None, .02)
    for i, (t, c) in enumerate((('YOU          ARRIVED', '8ff0c0'), ('THE OTHERS   DELAYED', 'ffb38a'), ('YOUR LUGGAGE   LOST', 'ffd0dc'))): b.write(t, 1., c, at(6.2, -.5, 11.3 - 1.22 * i), 0, wide=12.4)
    b.bulbs([(x, -1.15, 12.5) for x in np.linspace(-15, 15, 16)], .24)
    b.lathe([(1.9, -.3), (1.9, .3)], 24, 'f4f1e6', at(0, 0, 15) @ rot('X', 90), False); b.lathe([(1.6, .3), (1.6, .36)], 24, '26304a', at(0, 0, 15) @ rot('X', 90), False)       # a clock that says now
    b.write('NOW', 1.05, SUN, at(0, -.42, 15), 0, wide=2.6); return b


HOLE = lambda x: 5.6 if abs(x) < 1.6 else 4.4 if abs(x) < 3.2 else 3.4 if abs(x) < 6 else 0


def fence():
    """The airport's fence, with a hole in the shape of you and your car. The hole is the layout's."""
    b = Piece(8); r = b.r
    for i, x in enumerate(np.arange(-30, 30, .8)):
        x = float(x) + .4; h = HOLE(x); top = 7.5; low = h if h else -.4; b.box((x, 0, (low + top) / 2), (.77, .22, top - low), mix('f4f1e6' if int(abs(x) // 2.4) % 2 else MINT_, 'ffffff', r.uniform(0, .25)), None, .04)
    edge = [(-6.05, 0), (-6.05, 3.4), (-3.25, 3.4), (-3.25, 4.4), (-1.65, 4.4), (-1.65, 5.6), (1.65, 5.6), (1.65, 4.4), (3.25, 4.4), (3.25, 3.4), (6.05, 3.4), (6.05, 0)]
    for k, (p, q) in enumerate(zip(edge, edge[1:])):                         # splinters all round, bent the way you went
        p, q = V((p[0], 0, p[1])), V((q[0], 0, q[1])); n = max(1, int((q - p).length / .42)); d = (q - p) / n; out = V((-d.z, 0, d.x)).normalized()
        for i in range(n): a = p + d * i; b.add([a - out * .02 - Y * .16, a + d - out * .02 - Y * .16, a + d * .5 - out * r.uniform(.18, .5) + Y * r.uniform(.1, .5)], [[0, 1, 2], [2, 1, 0]], ROSE if i % 2 else SUN, False, None, .03)
    for z in (1.4, 6.6): [b.box((s * 18, .22, z), (24, .2, .3), '26304a', None, .04) for s in (-1, 1)]
    b.box((0, 0, 7.6), (60.4, .5, .3), ROSE, None, .05)
    for x in (-29.8, -20, -10, 10, 20, 29.8): b.box((x, .3, 3.6), (.42, .42, 8.4), '26304a', None, .05)
    for x, t, w, c in ((-17, 'STAFF ONLY', 9, SUN), (17, 'DOOR: OTHER SIDE', 11, ROSE)): b.board(x, 4.3, w, 2., c, None, .16, INK, -.2); b.write(t, 1.2, INK, at(x, -.32, 4.3), 0, wide=w * .88)
    return b


def barrier():
    b = Piece(9); b.box((0, 0, 0), (20, .5, .5), 'f4f1e6', None, .04)
    for i in range(10): b.box((-9 + 2 * i, 0, 0), (1., .53, .53), ROSE, None, .03)
    b.lathe([(.55, -.32), (.55, .32)], 12, SUN, at(0, 0, 0) @ rot('X', 90), False); return b


def lane_gate(w):
    """Two bare cobs and a string of lights: here a lane goes into the corn. High enough to see from the road, and nothing to bump into."""
    b = Piece(10); c = county
    for s in (-1, 1):
        b.lathe([(.34, -1), (.3, 5.8)], 8, 'a8722e', at(s * w, 0), True, (False, False)); n = 9
        for k in range(7):
            for i in range(n): t, u = tau * (i + .5 * (k % 2)) / n, tau * (i + 1 + .5 * (k % 2)) / n; r0 = .78 * (1 - .5 * max(0, k - 4) / 3); z = 3.6 + k * .5; m = (t + u) / 2; b.add([(s * w + r0 * cos(t), r0 * sin(t), z), (s * w + r0 * cos(u), r0 * sin(u), z), (s * w + r0 * .93 * cos(u), r0 * .93 * sin(u), z + .46), (s * w + r0 * .93 * cos(t), r0 * .93 * sin(t), z + .46)], [[0, 1, 2, 3]], [GOLD, 'ffdc6e', 'f7a928'][(i + k * 2) % 3], False, None, .02, (s * w, 0, z))
        b.ball((s * w, 0, 7.05), .36, 'ffdc6e', 7, 4)
        for i in range(4): t = tau * i / 4 + .4; P = lambda a, d, z: (s * w + d * cos(t + a), d * sin(t + a), z); b.add([P(-.6, .5, 3.1), P(.6, .5, 3.1), P(.45, 1.1, 4.3), P(0, 1.75, 5.2), P(-.45, 1.1, 4.3)], [[0, 1, 2, 3, 4], [4, 3, 2, 1, 0]], ['4f8c34', '6faa42'][i % 2], False, None, .03)
    q = c.rope(b, (-w, 0, 6.6), (w, 0, 6.6), 1.1, 17); b.tube(q, .05, 3, INK); p = c.rope(b, (-w, 0, 6.6), (w, 0, 6.6), 1.1, 13); b.bulbs([o + Z * .18 for o in p[1:-1]], .19)
    for i in range(16):                                                      # pennants with some thickness, so both sides catch the light
        d = q[i + 1] - q[i]; m = (q[i] + q[i + 1]) / 2; [b.add([q[i] + d * .1 + Y * y, q[i] + d * .9 + Y * y, m - Z * 1.2 + Y * y], [[0, 1, 2]], [ORANGE, CREAM, TEAL, GOLD][i % 4], False, None, .02, m - Y * y * 9) for y in (-.03, .03)]
    return b


def signpost(word, wide, col, ink, small=None, turn=None, up=5., seed=0):
    """A board beside the road, high enough to look out of the corn. turn: an arrow at that end, -1 left and 1 right."""
    b = Piece(20 + seed)
    for k in (-1, 1): b.lathe([(.26, -2), (.22, up + 1.6)], 7, WOOD, at(k * wide * .36, .34), True, (False, True))
    if turn: h = 1.35; x0, x1 = -wide / 2, wide / 2; tip = x0 - 1.5 if turn < 0 else x1 + 1.5; b.board(0, up, wide, 2.7, col, None, .3); b.add([(x0 if turn < 0 else x1, y, up + z) for y in (-.15, .15) for z in (-h, h)] + [(tip, y, up) for y in (-.15, .15)], [[0, 1, 4], [2, 5, 3], [1, 3, 5, 4], [0, 4, 5, 2]], [col, col, CREAM, CREAM], False, None, .02, (0, 0, up))
    else: b.board(0, up, wide, 2.7, col, None, .3, CREAM)
    b.write(word, 1.5 if not small else 1.25, ink, at(0, -.24, up + (.42 if small else 0)), .06, wide=wide * .88); small and b.write(small, .82, ink, at(0, -.24, up - .8), 0, wide=wide * .88); return b


def not_yet():
    """Closes the way out in the first lap. The game takes it away in the second."""
    b = Piece(30)
    for x in np.arange(-13.5, 14, 3.): b.bale((float(x), 0, -.1), (2.94, 1.4, 1.3)); b.bale((float(x), 0, 1.2), (2.94, 1.4, 1.3))
    for x in (-10.5, -4.5, 4.5, 10.5): face(b, at(x, 0, 0), -.74, 1.7, 1.25)
    b.board(0, 3.6, 7.4, 1.7, RED, None, .3, CREAM); b.write('EAT MORE CORN FIRST', .95, CREAM, at(0, -.26, 3.6), .04, wide=6.6); b.box((-2.6, .1, 2.6), (.2, .2, 1.), WOOD); b.box((2.6, .1, 2.6), (.2, .2, 1.), WOOD)
    for x in (-7.5, 7.5):                                                    # arrows to the left, where the first lap goes
        for k in (0, 1): z = 1.3; o = x + k * 1.2 - .6; b.add([(o + .55, -.76, z + .8), (o + .95, -.76, z + .8), (o, -.76, z), (o + .95, -.76, z - .8), (o + .55, -.76, z - .8), (o - .4, -.76, z)], [[0, 5, 2, 1], [5, 4, 3, 2]], RED, False, None, .02, (o, 5, z))
    return b


def deck(P, col=('ff9a3c', 'ffc05c'), rail=(RED, CREAM), planks=('a86c40', '7d4e30', '8a5836')):
    """Planks from the foot of a kick to its lip, with chevrons that point the way. P(l, u) gives a point: l metres before the lip, u to the right."""
    b = Piece(40); r = b.r; n = 26; L = 20.
    for i in range(n):
        l0, l1 = -L + L * i / n + .025, -L + L * (i + 1) / n - .025; lm = (l0 + l1) / 2; hue = [mix(planks[0], r.choice(planks), r.uniform(.2, .8)) for _ in range(5)]; hot = mix(*col, r.random() * .6)
        for j in range(30):
            u0, u1 = -15 + j, -14 + j; um = abs(u0 + u1) / 2; e = .03 if j % 6 == 5 else 0.; c = rail[j // 2 % 2] if lm > -1.5 else hot if (lm + um * .62) % 6.4 < 2.5 and lm < -1.9 else hue[j // 6]; b.add([P(l0, u0), P(l0, u1 - e), P(l1, u1 - e), P(l1, u0)], [[0, 1, 2, 3]], c, False, None, .02)
        for k in (-1, 1):                                                    # the sides: straw down to the field
            for j in range(4): u0, u1 = k * (15.05 + 3 * j), k * (17.95 + 3 * j); q = [P(l0, u0), P(l0, u1), P(l1, u1), P(l1, u0)]; b.add(q if k > 0 else q[::-1], [[0, 1, 2, 3]], mix(STRAW, r.choice(['c99a3e', 'f3da86']), r.uniform(.1, .8)), False, None, .04)
    q = [P(0, u) for u in np.linspace(-27, 27, 28)]; low = [V((p.x, p.y, p.z - .5)) for p in map(V, q)]; b.ribbon(q, low, INK); b.ribbon(low, q, INK); return b


def tower_shaft():
    """What holds the airport's control tower up. On its own map that part is a solid shape and not in the kit."""
    b = Piece(97); b.lathe([(3.9 - .9 * i / 7, 28.4 * i / 7) for i in range(8)], 16, ['f4f1e6', MINT_], None, True, (False, False)); return b


def barn(P, d, half, w):
    """The sunken barn: shingles on all four sides, a cream ridge, and a barn door painted down the middle where you drive. P(l, u) is a point on
    the roof, d the middle along the way, half its length and w its width to one side."""
    b = Piece(50); r = b.r; nl, nu = 24, 34; L0, L1 = d - half + .15, d + half - .15; ls = np.linspace(L0, L1, nl + 1); us = np.linspace(-w + .2, w - .2, nu + 1)
    for i in range(nl):
        for j in range(nu):
            l0, l1, u0, u1 = ls[i], ls[i + 1], us[j], us[j + 1]; lm, um = (l0 + l1) / 2, (u0 + u1) / 2; e = .035; q = [P(l0 + e, u0 + e), P(l0 + e, u1 - e), P(l1 - e, u1 - e), P(l1 - e, u0 + e)]; up = abs(lm - d) / half; side = (abs(um) - 9) / 13
            if up < .1 and side < .1: hue = CREAM if j % 2 else 'f0d9ac'
            elif abs(um) < 5.2: x, y = um / 5.2, (up - .55) / .45; hue = CREAM if abs(x) > .84 or abs(abs(x) - abs(y)) < .17 else mix('8c2430', '6d1c2a', .5 * (j % 2))
            else: hue = CREAM if max(up, side) > .9 else mix(BARN, r.choice(['d8503a', '8c2430', 'c8372d', 'b8322c']), r.uniform(.2, .9))
            b.add(q, [[0, 1, 2, 3]], hue, False, None, .05)
    return b


def butter():
    """The popcorn silo's better half: 37 m of butter."""
    b = Piece(60); n = 24; R = 8.
    for i in range(n):
        for k in range(8): t, u = tau * i / n, tau * (i + 1) / n; z0, z1 = -3 + 28. * k / 8, -3 + 28. * (k + 1) / 8; c = ('fff3cf' if i % 6 < 3 else 'ffd24d') if k not in (0, 7) else '2f6fc0'; b.add([(R * cos(t), R * sin(t), z0), (R * cos(u), R * sin(u), z0), (R * cos(u), R * sin(u), z1), (R * cos(t), R * sin(t), z1)], [[0, 1, 2, 3]], c, True, None, .02)
    b.lathe([(R + .5, 24.6), (R + .5, 25.6)], n, CREAM, None, False, (True, True)); b.box((0, 0, 29.), (11., 7.4, 6.4), 'ffe57a', rot('Z', 25), .5, 1.08); b.box((0, 0, 32.5), (6., 7.5, .6), 'fff3b8', rot('Z', 25), .2)
    for i in range(9): t = i * tau / 9 + .2; l = (3.2, 5.6, 2.2, 4.4)[i % 4]; b.tube([(5.6 * cos(t), 5.6 * sin(t), 25.9), ((R + .7) * cos(t), (R + .7) * sin(t), 25.5), ((R + .62) * cos(t), (R + .62) * sin(t), 25.3 - l)], [.8, .85, .62], 7, 'ffe57a')
    for s in (0, 180):
        M = rot('Z', s) @ at(0, -R - .55, 14.5); b.board(0, 0, 14.5, 5.4, '2f6fc0', M, .5, CREAM); b.write('BUTTER', 3.1, 'fff0a0', M @ at(0, -.36, .75), .1, wide=12.6); b.write('FOR POPCORN AND AXLES', .8, CREAM, M @ at(0, -.36, -1.65), 0, wide=11.6)
    return b


def cows(kind):
    """Three spectators on a trailer. They came for the corn."""
    b = Piece(70 + kind); c = county; b.box((0, 0, 1.25), (10, 3.4, .5), WOOD, None, .06); b.box((0, -1.72, .8), (10, .12, .8), [TEAL, RED, VIOLET][kind], None, .04); b.write(['MOO ZONE', 'COWS FOR CORN', 'WE ATE THE MAP'][kind], .7, CREAM, at(0, -1.8, .8), 0, wide=8.6)
    for x in (-3.6, 3.6):
        for k in (-1, 1): b.lathe([(.7, -.2), (.7, .2)], 12, INK, at(x, k * 1.5, .55) @ rot('X', 90), False)
    for i, x in enumerate((-3.2, 0, 3.2)):
        M = at(x, .2, 1.5) @ rot('Z', -90 + (-22, 0, 18)[(i + kind) % 3]) @ Matrix.Scale(1.15, 4); c.cow(b, M)
        if i != 1: t = [('GO', '9'), ('10', 'MOO'), ('HAY', 'OH')][kind][i // 2]; b.box((x + 1.2, -.9, 3.8), (.12, .12, 2.6), WOOD); b.box((x + 1.2, -1., 5.3), (1.7, .12, 1.2), [CREAM, GOLD, 'ffd0dc'][(i + kind) % 3], None, .04); b.write(t, .85, INK, at(x + 1.2, -1.09, 5.3), 0, wide=1.4)
    return b


def post():
    b = Piece(80); b.lathe([(.17, -.5), (.16, .75)], 7, CREAM, None, False, (False, False)); b.lathe([(.18, .75), (.17, 1.1)], 7, RED, None, False, (False, False)); b.lathe([(.16, 1.1), (.13, 1.35)], 7, CREAM, None, False, (False, True)); return b


def flag():
    b = Piece(81); b.lathe([(.11, -.4), (.08, 6.)], 6, CREAM, None, True, (False, False)); b.ball((0, 0, 6.05), .17, GOLD, 6, 4)
    for s in (-1, 1): y = .012 * s; q = [(0, y, 5.9), (1.25, y + .12, 5.55), (2.5, y, 4.75), (1.25, y + .12, 3.75), (0, y, 3.4)]; f = [[0, 1, 3, 4], [1, 2, 3]]; b.add(q, f if s < 0 else [g[::-1] for g in f], [ORANGE, 'ffb347'], False, None, .02)
    return b


def hay_heap():
    """Fills the hay ditch, well below anybody who flies over it."""
    b = Piece(90); r = b.r
    for i in range(34): x = -19 + 38 * ((i * .618) % 1); y = r.uniform(-3.4, 3.4); b.bale((x, y, r.choice([-.15, -.1, .75])), (1.9, 1.15, 1.), r.uniform(0, 180))
    for i in range(5): x = (-16, -8.4, .5, 7.7, 15)[i]; M = at(x, r.uniform(-2.5, 1), .9) @ rot('Z', r.uniform(-25, 25)); b.lathe([(1.2, -.7), (1.3, -.5), (1.3, .5), (1.2, .7)], 14, ['c99a3e', STRAW, 'c99a3e'], M @ rot('X', 90), True); face(b, M, -.78, .1, 1.)
    return b


def ground_word(word, size, col, wide):
    """Paint on the road, read by whoever comes along."""
    b = Piece(95); b.write(word, size, col, rot('X', -90), 0, wide=wide); b.v = [V((v[0], v[1], 0.)) for v in b.v]; return b


def arrow(col, turn=0):
    """A painted arrow 9 m long: straight on, or into a turn to the left."""
    b = Piece(96); w = .55
    if turn: pts = [(0, -4.5), (0, -.5), (-.5, 1.2), (-1.7, 2.3), (-3.2, 2.7)]; tip = [(-3.2, 4.3), (-3.2, 1.1), (-5.6, 2.7)]
    else: pts = [(0, -4.5), (0, 2.)]; tip = [(-1.6, 2.), (1.6, 2.), (0, 4.8)]
    side = []
    for i, p in enumerate(pts): a, c = V((*pts[max(i - 1, 0)], 0)), V((*pts[min(i + 1, len(pts) - 1)], 0)); d = (c - a).normalized(); side.append((V((*p, 0)) + V((-d.y, d.x, 0)) * w, V((*p, 0)) - V((-d.y, d.x, 0)) * w))
    b.ribbon([s[1] for s in side], [s[0] for s in side], col); b.add([(*p, 0) for p in tip], [[0, 1, 2]], col); b.f = [f if (V(b.v[f[1]]) - V(b.v[f[0]])).cross(V(b.v[f[2]]) - V(b.v[f[1]])).z > 0 else f[::-1] for f in b.f]; return b
