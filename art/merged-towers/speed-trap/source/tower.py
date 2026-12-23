"""Every piece of the Speed Trap. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Glare stands on the square at -X, Whistler's side is at +X,
and the road goes through between them along Y.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())

GLARE = Matrix.Translation((-9, 0, 0)) @ Matrix.Scale(1.12, 4)          # from the axes of the lighthouse to this tower
WHISTLER = Matrix.Translation((4.6, 0, -.42)) @ Matrix.Scale(1.15, 4)   # from the axes of the lifeguard post to this tower
SLIDE = Matrix.Translation((7.35, 1.0, .38))
E = V((0, 0, 14.2))                                                     # middle of the big eye, in Glare's axes
HEAD = V((0, -.35, 14.05))                                              # middle of his head, in Whistler's axes
DECK = 7.0                                                              # top of the planks
WALL = V((-2.5, 1.75, 10.75))                                           # middle of the wall of shame
SPOTS = [WALL + V((x * 1.56, -.17, z)) for z in (.52, -1.30) for x in (-1, 0, 1)]
VACANT = 3                                                              # the space next to her is still free
PHOTO = 1.46

GLARE_PARTS = dict(
    GL_House='root', GL_Counter='glare_days', GL_KO_Counter='glare_zero', GL_Shaft='glare_sway', GL_Gallery='glare_neck', GL_Hood='glare_head', GL_Roof='glare_head', GL_Vane='glare_vane',
    GL_LidTop='glare_lid_top', GL_LidBottom='glare_lid_bottom', GL_Brow_L='glare_brow_L', GL_Brow_R='glare_brow_R',
    GL_Eye='glare_eye', GL_Iris='glare_eye', GL_Pupil='glare_pupil')
WHISTLER_PARTS = dict(
    LP_Torso='whistler_body', LP_Body='whistler_body', LP_Head='whistler_head', LP_Tusks='whistler_head',
    LP_Tail_L='whistler_tail_L', LP_Tail_R='whistler_tail_R', LP_Roof='root', LP_Whistle='whistler_whistle', LP_Cord='whistler_body',
    LP_Cord_L='whistler_cord_L', LP_Cord_R='whistler_cord_R',
    **{'LP_%s_%s' % (a, s): 'whistler_%s_%s' % (b, s) for s in 'LR' for a, b in (
        ('Eye', 'eye'), ('Lid', 'lid'), ('Brow', 'brow'), ('Pad', 'pad'), ('UpArm', 'arm'), ('Flipper', 'flipper'))})


def surface(names):
    """The skin of finished parts, to lay clothes on."""
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for n in names:
        o = PARTS[n][0]
        b = len(vs)
        vs += [o.matrix_world @ v.co for v in o.data.vertices]
        fs += [[b + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)


# ---------------------------------------------------------------- the checkpoint both of them sit on

def deck():
    x0, x1 = -7.15, 10.9
    n = 23
    w = (x1 - x0) / n
    for i in range(n):
        box((x0 + w * (i + .5), .15, DECK - .1), (w - .07, 6.5, .2), timber if i % 4 else red, .03)
    for y in (-2.75, 3.05):
        box(((x0 + x1) / 2, y, DECK - .47), (x1 - x0, .42, .5), navy, .05)
    for x in (-5.6, -1.6, 2.4, 6.2, 10.2):
        box((x, .15, DECK - .42), (.4, 5.4, .4), wood, .04)
    # a collar around the lighthouse
    lat((-9, 0, 0), Z, [(DECK - .85, 1.45), (DECK - .8, 1.9), (DECK - .62, 2.12), (DECK - .02, 2.12), (DECK + .06, 2.0), (DECK + .1, 1.36)], navy, 36, False)
    ring((-9, 0, DECK - .3), Z, 2.1, .1, orange, 36, 6)
    for a in range(12):
        d = polar(tau * (a + .5) / 12)
        bolt(V((-9, 0, DECK - .52)) + d * 2.1, d, .1, brass)
    for s in (-1, 1):                                                   # knee braces, all of them outside the road
        beam((-7.75, s * .75, 4.35), (-5.55, s * 2.5, DECK - .75), (.36, .36), red)
        beam((6.25, s * 2.95, 5.35), (5.3, s * 2.85, DECK - .75), (.26, .26), red)
    # his cushion
    box(WHISTLER @ V((0, .35, 6.72)), (5.0, 4.2, .62), navy, .12, radius=.6)
    box(WHISTLER @ V((0, .35, 6.98)), (4.8, 4.0, .2), red, .06, radius=.6)
    part('ST_Deck', 'root')


def legs():
    for x, foot in ((6.55, 6.35), (10.35, 11.0)):
        for s in (-1, 1):
            a, b = V((foot, s * 3.05, 0)), V((x, s * 2.85, DECK - .6))
            beam(a + Z * .05, b, (.52, .52), timber)
            d = (b - a).normalized()
            for t, h in ((.36, .55), (.72, .32)):
                box(a.lerp(b, t), (.59, .59, h), red, .03, frame(d))
            lat(a - Z * .1, Z, [(0, .64), (.05, .7), (.72, .86), (.8, .92), (.94, .92), (.94, .8), (.82, .74)], teal if s * (x - 8) > 0 else yellow, 20)
            ball(a + Z * .76, (.76, .76, .1), sand, 14, 4)
    for x, foot in ((6.55, 6.35), (10.35, 11.0)):
        for s in (-1, 1):
            beam((foot + .04, -s * 2.95, 1.7), (x, s * 2.8, 5.3), (.14, .34), timber)
    for s in (-1, 1):
        beam((6.45, s * 3.0, 5.2), (10.5, s * 2.95, 5.2), (.34, .18), red)
    part('ST_Legs', 'root')


def signs():
    """NO RUNNING! for the ones who arrive, SMILE! for the ones who have already been caught."""
    x0, x1, y = -6.35, 7.95, -3.42
    c, w = (x0 + x1) / 2, x1 - x0
    box((c, y + .02, 6.12), (w, .26, 2.3), cream, .06)
    box((c, y - .06, 6.12), (w - .28, .26, 2.02), navy, .04)
    box((c, y - .11, 6.12), (w - .44, .26, 1.86), red, .04)
    letters('NO RUNNING!', (c, y - .36, 6.12), 1.42, .30, (cream, navy), -1, w - 1.0)
    for x in (x0 + .24, x1 - .24):
        for z in (5.3, 6.94):
            bolt((x, y - .19, z), F, .12, steel)
    back = 3.72
    box((c, back, 6.12), (w, .24, 2.1), cream, .06)
    box((c, back + .08, 6.12), (w - .28, .24, 1.82), navy, .04)
    letters('SMILE!', (c, back + .33, 6.12), 1.3, .28, (yellow, red), 1, 8.6)
    for s in (-1, 1):                                                   # hazard stripes left and right of it
        picture((c + s * 5.7, back + .21, 6.12), -X, Z, 2.0, 1.5, hazard)
    # how fast you are, on a sign that disapproves
    box((9.5, -3.4, 6.1), (3.0, .5, 3.0), rub, .1, radius=.25)
    box((9.5, -3.55, 6.1), (2.84, .4, 2.84), steel, .04, radius=.2)
    picture((9.5, -3.765, 6.1), X, Z, 2.62, 2.62, speed)
    for x in (8.35, 10.65):
        lat((x, -3.4, 7.55), Z, [(0, .17), (.06, .2), (.12, .2)], navy, 12)
        lat((x, -3.4, 7.67), Z, [(0, .16), (.16, .15), (.27, .08), (.3, .01)], amber, 12, False)
    part('ST_Signs', 'root')


def railing():
    """Swimming lane ropes instead of a railing."""
    def rope(a, b, posts):
        a, b = V(a), V(b)
        for i in range(posts):
            p = a.lerp(b, i / (posts - 1))
            rod(p, p + Z * 1.0, .07, navy, 8)
            ball(p + Z * 1.05, .12, brass, 10, 6)
        for i in range(posts - 1):
            p, q = a.lerp(b, i / (posts - 1)) + Z * .9, a.lerp(b, (i + 1) / (posts - 1)) + Z * .9
            line = [p.lerp(q, t / 8) - Z * .28 * sin(pi * t / 8) for t in range(9)]
            pipe(line, .035, cream, 4)
            for k in range(1, 8):
                d = (line[k + 1] - line[k - 1]).normalized()
                lat(line[k] - d * .13, d, [(0, .07), (.04, .15), (.22, .15), (.26, .07)], red if k % 4 < 2 else cream, 6)
    rope((-6.9, -3.0, DECK), (.1, -3.0, DECK), 4)
    rope((-6.9, 3.3, DECK), (10.6, 3.3, DECK), 8)
    part('ST_Railing', 'root')


def wall():
    """The wall of shame. Everybody blinked, except her."""
    w, h = 4.95, 4.75
    for s in (-1, 1):
        beam(WALL + V((s * 2.1, .22, -3.75)), WALL + V((s * 2.1, .22, 2.3)), (.3, .26), timber)
        beam(WALL + V((s * 2.1, .3, -1.2)), V((WALL.x + s * 2.1, 3.0, DECK)), (.2, .2), red)
    box(WALL, (w, .24, h), wood, .05)
    box(WALL + F * .05, (w - .3, .22, h - .3), sand, .03)               # cork
    box(WALL + V((0, -.12, 1.86)), (w + .3, .26, .98), navy, .05, radius=.12)
    picture(WALL + V((0, -.257, 1.86)), X, Z, w + .06, .8, shame, (0, .52, 1, .98))
    box(WALL + V((0, .20, .2)), (w - .5, .1, 1.7), navy, .03)
    picture(WALL + V((0, .257, .2)), -X, Z, 3.7, 1.25, shame, (0, .02, 1, .48))
    faces = [mug_kip, mug_june, mug_coco, vacant, mug_finn, mug_luna]
    for i, (p, m) in enumerate(zip(SPOTS, faces)):
        a = 0 if m == vacant else (4, -5, 3, 0, 6, -4)[i]
        u = X * cos(radians(a)) + Z * sin(radians(a))
        v = Z * cos(radians(a)) - X * sin(radians(a))
        if m != vacant:
            box(p, (PHOTO, PHOTO, .035), cream, 0, (u, v, F))
        picture(p + F * .022, u, v, PHOTO, PHOTO, m)
        if m != vacant:
            ball(p + v * PHOTO * .44 + F * .06, (.085, .07, .085), (red, yellow, teal)[i % 3], 10, 6)
    part('ST_Wall', 'root')


def cones():
    """Traffic cones: somebody ran, and dropped an ice cream."""
    for i, (x, y, flavour, a) in enumerate(((-5.75, -3.55, pinkpaper, 5), (-5.7, 3.5, cream, -4), (5.55, -3.7, cream, -5), (12.55, 3.5, pinkpaper, 4), (-12.3, -3.45, teal, 4))):
        p = V((x, y, 0))
        up = V((sin(radians(a)), sin(radians(a * .7)), 1)).normalized()
        rows = []
        for z, r in ((0, .62), (.05, .70), (.16, .66), (.30, .56), (.42, .47), (.5, .40)):
            rows.append([p + up * z + polar(tau * k / 20) * r * (1 + .11 * sin(k * 2.51 + i) * (z < .2)) for k in range(20)])
        join(rows, orange if flavour == pinkpaper else flavour, 20, True, True)
        q = p + up * .44
        lat(q, up, [(0, .44), (.05, .47), (.14, .47), (.17, .42)], waffle, 18)
        lat(q + up * .15, up, [(0, .41), (1.28, .05), (1.33, .01)], waffle, 18, False, rep=2)
        lat(q + up * .15, up, [(.42, .305), (.42, .30), (.74, .21), (.74, .2)], white, 18, False)
    part('ST_Cones', 'root')


def impound():
    """Two surfboards that were parked where they shouldn't, with a wheel clamp."""
    for k, (x, a, m) in enumerate(((7.5, -7, board2), (8.7, 5, yellow))):
        rows = []
        for t in [i / 14 for i in range(15)]:
            z = 2.7 * t + .12
            w = .36 * (sin(pi * min(1, t * .92 + .05)) ** .62)
            u = X * cos(radians(a)) + Z * sin(radians(a))
            v = Z * cos(radians(a)) - X * sin(radians(a))
            c = V((x, 1.55 + .12 * (t - .4) ** 2 * 4, 0)) + v * z
            rows.append([c + u * w * q[0] + Y * .07 * q[1] for q in ((-1, 0), (-.7, -.8), (0, -1), (.7, -.8), (1, 0), (.7, .8), (0, 1), (-.7, .8))])
        base = len(G.fs)
        join(rows, m, 8, True, True)
        # the picture runs along the board
        start_uv = sum(len(f) for f in G.fs[:base])
        for f in G.fs[base:]:
            tile = m
            for i in f:
                d = G.vs[i] - V((x, 1.55, 0))
                r = max(0, min(1, .5 + (d.x * cos(radians(a)) + d.z * sin(radians(a))) / .8))
                G.uvs[start_uv] = ((tile % GRID + .012 + .976 * r) / GRID, (GRID - 1 - tile // GRID + .012 + .976 * max(0, min(1, d.z / 2.9))) / GRID)
                start_uv += 1
    box((8.1, 1.6, .12), (2.6, .8, .24), wood, .04)
    for s in (-1, 1):
        beam((8.1 + s * 1.2, 1.95, .1), (8.1 + s * 1.2, 1.75, 1.9), (.16, .16), timber)
    beam((6.8, 1.78, 1.75), (9.4, 1.78, 1.75), (.14, .2), timber)
    # the clamp
    c = V((7.38, 1.4, 1.0))
    rod(c + F * .06, c + F * .2, .5, yellow, 20, .03)
    rod(c + F * .2, c + F * .27, .3, red, 18, .03)
    for a in (35, 145):
        d = X * cos(radians(a)) - Z * sin(radians(a))
        beam(c + F * .1 + d * .2, c + F * .1 + d * .72, (.2, .2), yellow)
        box(c + d * .74 + Y * .05, (.24, .5, .24), yellow, .03)
    beam(c + F * .1 + Z * .3, c + F * .1 + Z * .8, (.2, .2), yellow)
    box(c + V((.42, -.16, -.32)), (.3, .16, .26), brass, .03)
    ring(c + V((.42, -.16, -.17)), F, .1, .035, steel, 12, 5)
    part('ST_Impound', 'root')


def limit_sign():
    """The speed limit is 3."""
    c = V((-9, -2.02, 4.72))
    rod(c + Y * .06, c + F * .06, 1.24, rub, 40, .04)
    sticker(c + F * .07, F, 2.4, 2.4, limit, True)
    for s in (-1, 1):
        beam((-9 + s * .7, -1.2, 4.72), (-9 + s * .7, -1.98, 4.72), (.2, .2), navy)
    part('ST_Limit', 'glare_sway')


# ---------------------------------------------------------------- Glare is a camera now

def camera():
    space(GLARE)
    c = E + V((0, 1.18, 0))
    w, d, h = 7.0, 2.7, 4.3
    outline = lambda a, b, r: rect(a, b, r, 5)
    slab(c, X, Y, Z, outline(w, d, .62), h, leather, .06, True)
    for z, t, m in ((h / 2 + .32, .7, cream), (-h / 2 - .24, .56, cream)):            # top and bottom plates
        slab(c + Z * z, X, Y, Z, outline(w + .16, d + .16, .7), t, m, .1, True)
    for z in (h / 2 - .06, -h / 2 + .06):
        slab(c + Z * z, X, Y, Z, outline(w + .2, d + .2, .72), .12, orange, .03, True)
    front = c.y - d / 2
    # the barrel of the lens, with numbers nobody understands
    lat(E + Y * front, F, [(-.05, 3.0), (.12, 3.0), (.2, 2.92), (.42, 2.92), (.5, 2.84), (.5, 2.5)], navy, 56, False)
    ring(E + Y * (front - .14), F, 3.0, .07, brass, 56, 6)
    for i in range(40):
        a = tau * i / 40
        v = X * cos(a) + Z * sin(a)
        if i % 4: box(E + Y * (front - .31) + v * 2.93, (.05, .2, .06), cream, 0, (X * -sin(a) + Z * cos(a), F, v))
        else: box(E + Y * (front - .31) + v * 2.94, (.16, .2, .08), orange, 0, (X * -sin(a) + Z * cos(a), F, v))
    # viewfinder, self-timer, model number
    p = V((2.72, front - .08, E.z + h / 2 + .34))
    box(p, (1.1, .2, .52), brass, .05, radius=.12)
    picture(p + F * .106, X, Z, .9, .36, mirror)
    p = V((-2.65, front - .08, E.z + h / 2 + .34))
    rod(p + Y * .05, p + F * .08, .24, brass, 18, .03)
    ball(p + F * .08, (.17, .13, .17), redlamp, 14, 8)
    sticker(V((2.98, front - .01, E.z - 1.72)), F, .82, .82, badge, True)
    # two lugs and a winder on the outside
    for s in (-1, 1):
        q = V((s * (w / 2 + .05), c.y - .3, E.z + h / 2 - .55))
        rod(q - X * s * .1, q + X * s * .12, .2, brass, 14, .03)
        ring(q + X * s * .2, Y, .2, .05, steel, 14, 6)
    q = V((-2.45, c.y + .1, E.z + h / 2 + .66))
    lat(q, Z, [(0, .62), (.05, .66), (.3, .66), (.36, .58)], steel, 24)
    lat(q + Z * .34, Z, [(0, .3), (.16, .28), (.18, .1)], brass, 16)
    for i in range(12):
        v = polar(tau * i / 12)
        box(q + v * .66 + Z * .18, (.07, .1, .2), navy, 0, (v, Z.cross(v), Z))
    part('ST_Camera', 'glare_head', E)

    # a neck for a head that heavy. It turns with her, but doesn't nod
    lat(O, Z, [(10.28, 1.15), (10.4, 1.3), (10.62, 1.3), (10.8, 1.05), (11.35, 1.05)], brass, 32)
    part('ST_Neck', 'glare_turn', Z * 10.3)

    # the back of the camera: a door with a window, like on an instant camera
    b = c.y + d / 2
    slab(V((0, b + .03, E.z)), -X, Z, Y, rect(5.4, 3.5, .5, 4), .14, navy, .04, True)
    slab(V((0, b + .1, E.z + .35)), -X, Z, Y, rect(3.7, 1.9, .2, 3), .08, cream, .02, True)
    picture((0, b + .145, E.z + .35), -X, Z, 3.4, 1.65, patrol)
    rod((2.35, b + .1, E.z), (2.35, b + .26, E.z), .22, brass, 14, .03)
    part('ST_CameraBack', 'glare_head', E)

    # the chin, with the slot the photo comes out of
    z = E.z - 2.98
    slab((0, -.55, z), X, Y, Z, rect(3.5, 2.5, .4, 4), .82, cream, .1, True)
    slab((0, -.55, z + .34), X, Y, Z, rect(3.56, 2.56, .42, 4), .1, orange, .03, True)
    box((0, -1.8, z - .05), (2.5, .1, .36), brass, .04, radius=.1)
    box((0, -1.83, z - .05), (2.26, .1, .17), dark, .02)
    part('ST_Chin', 'glare_head', E)

    # the shutter goes down by itself
    q = V((2.35, c.y - .15, E.z + h / 2 + .66))
    lat(q, Z, [(0, .56), (.06, .6), (.16, .6), (.2, .5)], brass, 24)
    part('ST_ShutterBase', 'glare_head', E)
    lat(q + Z * .12, Z, [(0, .4), (.34, .4), (.42, .34), (.46, .12), (.46, .01)], red, 22)
    part('ST_Shutter', 'glare_shutter', q + Z * .12)
    space()


DISH = V((-4.75, -1.0, 17.55))                                              # middle of the flash, in Glare's axes


def flashgun():
    """The good old kind: a battery tube, a silver dish and one enormous bulb."""
    space(GLARE)
    x = DISH.x
    rod((x, .1, 12.9), (x, .1, 16.6), .42, steel, 22, .06)
    for z in (13.0, 14.6, 16.4):
        ring((x, .1, z), Z, .43, .07, navy if z != 14.6 else orange, 22, 6)
    for i in range(14):                                                    # grip
        a = tau * i / 14
        rod(V((x, .1, 13.25)) + polar(a) * .42, V((x, .1, 14.35)) + polar(a) * .42, .045, rub, 5)
    box((x, -.35, 15.4), (.34, .2, .5), red, .05)
    for z in (13.9, 15.6):
        beam((x + .3, .3, z), (-3.3, .9, z), (.36, .22), navy)
    beam((x, .1, 16.5), DISH + V((0, .75, -.1)), (.3, .3), navy)
    lat(DISH + Y * .55, F, [(-.35, .3), (-.3, .46), (0, .46), (.05, .4)], navy, 20)
    # the dish, inside and out
    n = 40
    shape = [(0, .30), (.05, .72), (.16, 1.10), (.34, 1.44), (.58, 1.72), (.66, 1.78)]
    u, v, d = frame(F)
    round_ = lambda h, r: [DISH + Y * .55 + d * h + r * (u * cos(tau * i / n) + v * sin(tau * i / n)) for i in range(n)]
    join([round_(h - .06, r + .05) for h, r in shape], navy, n, True, False)
    base = len(G.fs)
    corner = len(G.uvs)
    join([round_(h, r) for h, r in shape[::-1]], dish, n, True, False)
    for f in G.fs[base:]:                                                  # the rays of the picture run outwards
        for i in f:
            p = G.vs[i] - DISH
            G.uvs[corner] = ((dish % GRID + .5 + .48 * p.x / 1.8) / GRID, (GRID - 1 - dish // GRID + .5 + .48 * p.z / 1.8) / GRID)
            corner += 1
    ring(DISH + Y * .55 + F * .66, F, 1.79, .085, brass, n, 8)
    part('ST_Flashgun', 'glare_head', E)
    q = DISH + Y * .5
    lat(q, F, [(0, .3), (.2, .3), (.26, .24)], brass, 18)
    lat(q + F * .22, F, [(0, .2), (.14, .3), (.34, .5), (.6, .6), (.84, .52), (1.02, .3), (1.08, .02)], bulb, 22, False)
    part('ST_Bulb', 'glare_bulb', q + F * .2)

    # the flash itself, only there for a moment
    p = DISH + F * 1.1
    rnd = random.Random(12)
    for k in range(2):
        n = 18 - 4 * k
        out = []
        for i in range(2 * n):
            a = pi * i / n + .1 * k
            r = (rnd.uniform(4.2, 6.6) if i % 4 == 0 else rnd.uniform(3.0, 4.0)) if i % 2 == 0 else 1.7
            out.append(p + F * (.2 + .35 * k) + (X * cos(a) + Z * sin(a)) * r * (1 - .42 * k))
        i0 = len(G.vs)
        G.vs.append(p + F * (.9 + .5 * k))
        G.vs.extend(out)
        for i in range(2 * n): face([i0, i0 + 1 + i, i0 + 1 + (i + 1) % (2 * n)], bulb)
    o = part('ST_Flash', 'glare_flash', p)
    o.data.materials.clear()
    o.data.materials.append(FLASH[0])
    space()


def photo():
    """The picture she just took. It comes out like a tongue, sails over and lands in the free space on the wall."""
    p = SPOTS[VACANT] + F * .05
    box(p, (PHOTO, PHOTO, .04), cream, 0, (X, Z, F))
    picture(p + F * .024, X, Z, PHOTO, PHOTO, mug_bo)
    part('ST_Photo', 'photo', p)


# ---------------------------------------------------------------- Whistler is on duty

def vest():
    """High visibility, two sizes too small, open at the front."""
    skin_ = surface(['LP_Body', 'LP_Torso'])
    inside = WHISTLER.inverted()

    def at(z, a, off):
        """A point on his fur at a height and an angle, 0 is his front."""
        d = V((sin(a), -cos(a), 0))
        c = V((0, -.2, z))
        hit = skin_.ray_cast(WHISTLER @ (c + d * 6), -d)[0]
        return (inside @ hit) + d * off if hit else c + d * 2
    space(WHISTLER)
    n, k = 46, 15
    rows = []
    for j in range(k + 1):
        t = j / k
        z = 8.75 + 3.75 * t
        gap = .62 + .24 * (1 - t) ** 2 + .16 * t                          # it no longer closes
        row = [at(z, gap + (tau - 2 * gap) * i / n, .17) for i in range(n + 1)]
        rows.append(row)
    for _ in range(3):                                                     # cloth spans the folds instead of following them
        rows = [rows[0]] + [[rows[j][i] * .4 + (rows[j - 1][i] + rows[j + 1][i]) * .3 for i in range(n + 1)] for j in range(1, k)] + [rows[-1]]
    for j, row in enumerate(rows):
        for i, p in enumerate(row):
            a = atan2(p.x, -(p.y + .2)) % tau
            q = at(p.z, a, .14)
            if (q - V((0, -.2, p.z))).length > (p - V((0, -.2, p.z))).length: rows[j][i] = q
    base = len(G.vs)
    G.vs.extend(sum(rows, []))
    for j in range(k):
        for i in range(n):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            uv = [(tw(c * 5 / n), r / k) for r, c in q]
            if uv[0][0] == uv[1][0]: uv = [(.5, y) for _, y in uv]
            face([base + r * (n + 1) + c for r, c in q], hivis, uv)
    edge = [rows[j][0] for j in range(k + 1)] + rows[-1][1:] + [rows[j][-1] for j in range(k - 1, -1, -1)] + rows[0][-2:0:-1]
    pipe(edge, .075, orange, 6, True)
    # back print, badge and a strap that tries its best
    for z, a, size in ((11.25, .92, .92),):
        p = at(z, a, .26)
        d = V((sin(a), -cos(a), .22)).normalized()
        rod(p - d * .12, p + d * .02, size * .52, gold, 22, .02)
        sticker(p + d * .035, d, size, size, badge, True)
    a = [at(9.75, s * .80, .20) for s in (-1, 1)]
    mid = [at(9.75, .8 * t, .17) for t in (-.66, -.33, 0, .33, .66)]
    pipe([a[0]] + mid + [a[1]], .085, rub, 6)
    box(at(9.75, 0, .24), (.42, .16, .34), yellow, .04)
    part('ST_Vest', 'whistler_body', (0, .25, 7.13), 60)
    space()


def cap():
    """A traffic policeman's cap: checked band, white top, the badge of the beach."""
    space(WHISTLER)
    c = HEAD + V((0, .20, .90))
    first = len(G.vs)
    lat(c, Z, [(-.04, 1.24), (.06, 1.30), (.48, 1.36), (.50, 1.33)], check, 36, False, rep=2)
    lat(c, Z, [(-.06, 1.25), (-.02, 1.33), (.07, 1.33), (.10, 1.29)], navy, 36, False)
    lat(c, Z, [(.46, 1.36), (.50, 1.42), (.57, 1.42), (.60, 1.38)], navy, 36, False)
    rows = []
    for h, r in ((.58, 1.38), (.72, 1.58), (.92, 1.82), (1.02, 1.90), (1.10, 1.88), (1.17, 1.70), (1.20, 1.2), (1.20, .6), (1.19, .02)):
        rows.append([c + V((r * sin(tau * i / 36), -r * cos(tau * i / 36), h + .20 * (r / 1.9) * cos(tau * i / 36) * (h > .7))) for i in range(36)])
    join(rows, white, 36, True, False)
    pipe([rows[3][i] + Z * .02 for i in range(36)], .055, navy, 6, True)
    v = []
    for r, z in ((1.24, .10), (1.75, .0), (2.14, -.20), (2.16, -.29), (1.75, -.10), (1.24, .0)):
        v.append([c + V((r * sin(a) * (.92 if r > 1.3 else 1), -r * cos(a), z - .12 * sin(a) ** 2 * (r > 1.3))) for a in [radians(60 - 120 * i / 18) for i in range(19)]])
    join(v, rub, 19, True, False, False, wrap=False)
    pipe([c + V((1.37 * sin(a), -1.37 * cos(a), .16 - .05 * cos(a * 1.5))) for a in [radians(-62 + 124 * i / 14) for i in range(15)]], .05, gold, 6)
    for s in (-1, 1): ball(c + V((s * 1.22, -.66, .16)), .1, gold, 10, 6)
    d = V((0, -1, .22)).normalized()
    p = c + V((0, -1.68, .72))
    rod(p + d * -.16, p + d * .07, .52, gold, 24, .03)
    sticker(p + d * .08, d, .98, .98, badge, True)
    tilt = Matrix.Translation(c) @ Matrix.Rotation(radians(-8), 4, 'X') @ Matrix.Scale(.90, 4) @ Matrix.Translation(-c)
    G.vs[first:] = [tilt @ p for p in G.vs[first:]]
    part('ST_Cap', 'whistler_cap', (0, .1, 12.6))
    space()


def tickets():
    """He files the finished ones on his tusk."""
    space(WHISTLER)
    tusk_ = [HEAD + V((.62, -1.72, -.72)), HEAD + V((.72, -1.96, -1.67)), HEAD + V((.78, -1.98, -2.67)), HEAD + V((.74, -1.74, -3.77))]
    line = catmull(tusk_, 12)
    rnd = random.Random(3)
    for k, (i, a, m) in enumerate(((12, 10, paper), (16, -14, pinkpaper), (20, 8, ticket))):
        p = line[i]
        d = ((line[i + 1] - line[i - 1]).normalized() * .62 + V((0, .75, 0))).normalized()       # the writing looks down at the culprit
        u = X
        v = u.cross(d).normalized()
        v = v if v.z > 0 else -v
        c_, s_ = cos(radians(a)), sin(radians(a))
        u, v = u * c_ + v * s_, v * c_ - u * s_
        n = 5
        grid = []
        for y in range(n + 1):
            row = []
            for x in range(n + 1):
                fx, fy = x / n - .5, y / n - .42
                bend = -(.55 + .2 * rnd.random()) * (fx * fx + fy * fy) - .10 * sin(fx * 5 + k)
                row.append(p + u * fx * 1.25 + v * (fy + .1) * 1.5 - d * bend * .5)
            grid.append(row)
        for side, off in ((1, .006), (-1, -.006)):
            b0 = len(G.vs)
            G.vs.extend([q + d * off for r in grid for q in r])
            for y in range(n):
                for x in range(n):
                    q = [(y, x), (y, x + 1), (y + 1, x + 1), (y + 1, x)]
                    face([b0 + r * (n + 1) + c for r, c in (q if side > 0 else q[::-1])], m, [(c / n, r / n) for r, c in (q if side > 0 else q[::-1])])
    part('ST_Receipts', 'whistler_receipts', line[13], 60)
    space()


CLIP = V((3.75, -3.15, 9.30))                                              # where he keeps his clipboard, in Whistler's axes
PEN = V((-4.15, -2.62, 13.55))                                              # and his pencil


def clipboard():
    """Built upright in front of him, with the ticket on the side at -Y. moves.py turns it."""
    space(WHISTLER)
    p = CLIP
    box(p + Y * .06, (2.35, .12, 3.0), wood, .04, radius=.16)
    picture(p + Y * .125, -X, Z, 2.05, 2.62, pad)
    for k in range(4):
        box(p + V((.015 * k, -.02 - .025 * k, -.12 - .02 * k)), (2.06, .02, 2.55), paper, 0)
    picture(p + V((.045, -.12, -.18)), X, Z, 2.06, 2.55, ticket)
    box(p + V((0, -.10, 1.36)), (1.25, .26, .34), steel, .05, radius=.08)
    rod(p + V((-.5, -.2, 1.5)), p + V((.5, -.2, 1.5)), .09, steel, 12)
    part('ST_Clipboard', 'clipboard', p)


def pencil_():
    """As long as a car, with a life ring in case somebody falls into the small print. It points up at rest."""
    space(WHISTLER)
    p = PEN
    d = V((.16, 0, 1)).normalized()
    lat(p - d * 1.35, d, [(0, .235), (2.35, .235)], pencil, 6, True, phase=.3)
    lat(p + d * 1.0, d, [(0, .235), (.62, .085)], timber, 6, False, phase=.3)
    lat(p + d * 1.6, d, [(0, .092), (.24, .01)], graphite, 6, False, phase=.3)
    lat(p - d * 1.62, d, [(0, .25), (.05, .27), (.10, .25), (.15, .27), (.20, .25), (.28, .27), (.30, .24)], steel, 16)
    lat(p - d * 2.0, d, [(0, .10), (.05, .2), (.14, .24), (.4, .24)], rubber, 16)
    ring(p - d * 1.42, d, .36, .15, red, 24, 8, lambda i, j: cream if (i * 8 // 24) % 2 else red)
    part('ST_Pencil', 'pencil', p)
    space()


def lights():
    """A police light on his sunshade. Two lamps, each with a mirror that runs around it."""
    space(WHISTLER)
    c = V((0, 1.55, 16.60))
    box(c + Z * .10, (3.5, .72, .22), rub, .05, radius=.2)
    box(c + Z * .27, (.7, .6, .3), white, .05)
    for s in (-1, 1): box(c + V((s * 1.62, 0, -.05)), (.2, .5, .3), steel, .03)
    part('ST_LightBar', 'root')
    for s, m, n in ((-1, redlamp, 'red'), (1, bluelamp, 'blue')):
        p = c + V((s * 1.0, 0, .2))
        lat(p, Z, [(0, .42), (.5, .40), (.62, .30), (.66, .02)], m, 18, False)
        part('ST_Lamp_' + n, 'root')
        rows = [[p + V((r * sin(a), -r * cos(a), h)) for a in [radians(118 + 124 * i / 8) for i in range(9)]] for h, r in ((.02, .47), (.54, .45))]
        join(rows[::-1], steel, 9, True, False, False, wrap=False)
        join([[V((q.x, q.y, q.z)) + (V((p.x, p.y, q.z)) - q) * .04 for q in r] for r in rows], dark, 9, True, False, False, wrap=False)
        part('ST_Mirror_' + n, 'light_' + n, p)
    space()


def surfer_ticket():
    """The small ticket the game can put on a surfer's forehead. Its own object, not part of the tower."""
    n = 4
    rows = [[V(((x / n - .5) * .30, -.004 - .03 * (y / n - 1) ** 2, (y / n - 1) * .40)) for x in range(n + 1)] for y in range(n + 1)]
    for side in (1, -1):
        b0 = len(G.vs)
        G.vs.extend([p - Y * .002 * side for r in rows for p in r])
        for y in range(n):
            for x in range(n):
                q = [(y, x), (y, x + 1), (y + 1, x + 1), (y + 1, x)]
                q = q if side > 0 else q[::-1]
                face([b0 + r * (n + 1) + c for r, c in q], ticket if side > 0 else paper, [(c / n, r / n) for r, c in q])
    part('SurferTicket', None)


def neck():
    """He leans his head forward here, so the open top of his neck is rounded off and ends inside his head."""
    o = PARTS['LP_Torso'][0]
    centre = o.matrix_world.inverted() @ V((4.6, -.45, 0))
    low = (o.matrix_world.inverted() @ V((0, 0, 14.1))).z
    for v in o.data.vertices:
        t = (v.co.z - low) / 1.12
        if t > 0:
            k = 1 - .62 * min(1, t) ** 1.6
            v.co = centre.x + (v.co.x - centre.x) * k, centre.y + (v.co.y - centre.y) * k, low + (v.co.z - low) * .72
    o.data.update()


def build():
    materials()
    start()
    borrow('lighthouse-tower', GLARE_PARTS, GLARE)
    borrow('lifeguard-tower', WHISTLER_PARTS, WHISTLER)
    borrow('lifeguard-tower', {'LP_Slide': 'root'}, SLIDE)
    for make in (neck, deck, legs, signs, railing, wall, cones, impound, limit_sign, camera, flashgun, photo, vest, cap, tickets, clipboard, pencil_, lights, surfer_ticket):
        make()
    return PARTS
