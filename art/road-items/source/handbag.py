"""Nana's Handbag: a big handbag, a smaller handbag, a purse and her false teeth. Each one bursts and lets the next one out.

All three bags come from bag(), so they burst the same way: four sides that fold open like a flower, with the lining on the inside.
"""

SPLIT = 4                             # the cross-section is |x/a|^4 + |y/b|^4 = 1, a box with round corners
CORNER = .5 ** (1 / SPLIT)            # where the front meets the side, as a share of a and b


class Shape:
    """One bag. a and b are half the width and half the depth over the height, both tables run from 0 (hem) to 1 (frame)."""
    def __init__(s, name, size, z0, height, arch, a, b, art, side, piping, bones):
        s.name, s.k, s.z0, s.h, s.arch, s.A, s.B = name, size, z0, height, arch, a, b
        s.art, s.side, s.piping, s.prefix = art, side, piping, bones

    def front(s, u, v, sy=-1, inset=0.):
        """u from left to right, v from hem to frame. sy = -1 is the front, 1 the back."""
        a, b = interp(s.A, v) - inset, interp(s.B, v) - inset * (1 if v < .8 else .3)
        x = (2 * u - 1) * CORNER
        return V((x * a, sy * b * (1 - abs(x) ** SPLIT) ** (1 / SPLIT), s.z0 + s.h * v + s.arch * v * v * (1 - (x / 1.) ** 2)))

    def flank(s, u, v, sx, inset=0.):
        a, b = interp(s.A, v) - inset, interp(s.B, v) - inset * (1 if v < .8 else .3)
        y = (2 * u - 1) * CORNER
        dent = .10 * sin(pi * v) * (1 - (y / CORNER) ** 2)        # the fold down the middle of the side
        return V((sx * (a * (1 - abs(y) ** SPLIT) ** (1 / SPLIT) - dent), y * b, s.z0 + s.h * v + s.arch * v * v * (1 - CORNER ** 2)))

    def lohi(s, side, v):
        return blend(v, [(side + '_lo', .34), (side + '_hi', .66)])


BIG = Shape('HandbagBig', 1., .20, 1.90, .26, [(0, 1.42), (.10, 1.56), (.35, 1.62), (.60, 1.54), (.85, 1.32), (1, 1.20)], [(0, .70), (.10, .82), (.35, .90), (.60, .78), (.85, .42), (1, .12)],
            'leather', 'teal', 'coral', 'B')
SMALL = Shape('HandbagSmall', .66, .20, 1.70, .40, [(0, 1.20), (.10, 1.36), (.35, 1.46), (.60, 1.42), (.85, 1.18), (1, 1.02)], [(0, .66), (.10, .80), (.35, .90), (.60, .80), (.85, .44), (1, .12)],
              'dots', 'red', 'navy', 'S')
PURSE = Shape('Purse', .46, .10, 1.72, .36, [(0, .62), (.08, .95), (.25, 1.32), (.50, 1.48), (.75, 1.36), (1, 1.10)], [(0, .45), (.08, .62), (.25, .86), (.50, .94), (.75, .62), (1, .13)],
              'purse', 'yellow', 'coral', 'P')
SIDES = {'front': (-Y, V((1, 0, 0)), -1), 'back': (Y, V((-1, 0, 0)), -1), 'left': (X, V((0, 1, 0)), 1), 'right': (-X, V((0, -1, 0)), 1)}


def shell(b, s, nu=12, nv=9):
    """Four sides with leather outside and lining inside, piping on the seams, a base with feet."""
    for side, (out, _, _) in SIDES.items():
        long = side in ('front', 'back')
        n = nu if long else 6
        sg = -1 if side in ('front', 'right') else 1
        at = (lambda u, v, d=0.: s.front(u, v, sg, d)) if long else (lambda u, v, d=0.: s.flank(u, v, sg, d))
        W = [[s.lohi(side, j / nv)] * (n + 1) for j in range(nv + 1)]
        flip = side in ('back', 'right')
        sheet(b, [[at(i / n, j / nv) for i in range(n + 1)] for j in range(nv + 1)], s.art if long else s.side, out, W=W,
              uv=(lambda u, v: ((1 - u) if flip else u, v)) if long else (lambda u, v: (.1 + .8 * u, .06 + .88 * v)))
        sheet(b, [[at(i / n, j / nv, .055) for i in range(n + 1)] for j in range(nv + 1)], 'lining', -out, W=W)
        if long:
            for u in (0, 1):
                b.tube([at(u, j / nv) for j in range(nv + 1)], .062, s.piping, 6, ws=[s.lohi(side, j / nv) for j in range(nv + 1)], ends=True)
    b.bone = 'base'
    a, d = interp(s.A, 0), interp(s.B, 0)
    ring = [V((a * copysign(abs(sin(t)) ** .5, sin(t)), -d * copysign(abs(cos(t)) ** .5, cos(t)), 0)) for t in [tau * i / 28 for i in range(28)]]
    b.prism([(p.x * .985, p.y * .985) for p in ring], .10, 'lining', s.piping, .0, T((0, 0, s.z0)))
    b.tube([p + Z * s.z0 for p in ring], .075, s.piping, 6, closed=True, up=Z)
    if s is not PURSE:
        for x in (-1, 1):
            for y in (-1, 1): b.ball((x * a * .72, y * d * .62, s.z0 * .5), (.15, .15, s.z0 * .5), 'gold', 10, 6)


def frame_half(b, s, side, r=.092):
    """Half of the metal frame that snaps shut."""
    sg = -1 if side == 'front' else 1
    b.bone = side + '_hi'
    n = 14
    arc = [s.front(i / n, 1, sg) + V((0, sg * .02, .03)) for i in range(n + 1)]
    b.tube(arc, (r, r * 1.25), 'gold', 8, ends=True, up=Z)
    for u in (0, 1): b.ball(s.front(u, 1, sg) + V((0, 0, .02)), .15, 'gold', 10, 6)


def clasp(b, s, r=.17):
    b.bone = 'clasp'
    top = s.z0 + s.h + s.arch
    for x in (-1, 1):
        b.tube([(x * .16, x * .06, top + .02), (x * .13, x * .05, top + .16), (x * .02, x * .02, top + .26)], [.075, .065, .06], 'golddk', 7, sm=2)
        b.ball((-x * .13, x * .05, top + .34), r, 'gold', 14, 9)
    return top


def pearls(b, s, side, x0, rise, r=.125, n=13):
    """A handle of pearls. Hangs on the frame and falls over when the bag opens."""
    sg = -1 if side == 'front' else 1
    b.bone = 'handle_' + side
    base = s.front(.5 + x0 / (2 * CORNER * interp(s.A, 1)), 1, sg)
    z, y = base.z + .10, base.y + sg * .07
    path = [V((x0 * cos(t) * (1 + .10 * sin(t)), y + sg * .22 * sin(t), z + rise * sin(t) ** .85)) for t in [pi * i / 40 for i in range(41)]]
    b.tube(path[::3] + [path[-1]] if 40 % 3 else path[::3], .032, 'gold', 5)
    length = [0]
    for p, q in zip(path, path[1:]): length.append(length[-1] + (q - p).length)
    for i in range(n):
        want = length[-1] * (i + .5) / n
        k = next(k for k, l in enumerate(length) if l >= want)
        b.ball(path[k], r * (1 + .22 * sin(pi * (i + .5) / n)), 'pearl', 10, 7)
    for x in (-1, 1):
        b.bone = side + '_hi'
        b.ring((0, 0, 0), .115, .042, 'golddk', 12, 5, frame(X, Z, -Y, (x * x0, y, z - .04)))


def badge(b, s, v, kind):
    """The big round emblem on the front."""
    b.bone = 'front_hi'
    p = s.front(.5, v); q = (s.front(.5, v + .24) - s.front(.5, v - .20)).normalized(); n = q.cross(-X).normalized()
    n = n if n.y < 0 else -n
    M = aim(p + n * .02, n, Z)
    b.lathe([(.60, -.06), (.60, .06), (.55, .12), (.47, .12), (.45, .07)], ['gold', 'gold', 'gold', 'golddk'], 28, M, cap=False)
    if kind == 'bolt':
        b.lathe([(.47, .06), (.25, .085), (0, .095)], 'navy', 28, M, cap=False)
        b.mat = 'glow'; b.prism([(x * .37, y * .37) for x, y in BOLT], .10, 'glowgold', 'orange', .0, M @ T((.0, 0, .12))); b.mat = 'paint'
    else:
        b.disc(M @ V((0, 0, .075)), M.to_3x3() @ Z, .47, kind, 28, bulge=.03)


def scarf(b, s, x, art='hanky', tails=True):
    """A knotted silk scarf on the handle, like the ribbon in Nana's hair."""
    top = s.front(.5 + x / (2 * CORNER * interp(s.A, 1)), 1)
    c = top + V((-.10, -.24, .36)); b.bone = 'front_hi'
    b.ball(c, (.19, .16, .19), art, 12, 8)
    for q, (dx, dz) in enumerate(((-1, .55), (1, .75))):
        d = V((dx, -.15, dz)).normalized()
        b.tube([c + d * .08, c + d * .30, c + d * .52, c + d * .62], [(.07, .06), (.19, .13), (.24, .13), (.10, .08)], art, 10, sm=2, ends=True, up=-Y)
    if tails:
        for q, (dx, l) in enumerate(((-.30, 1.02), (.16, .84))):
            path = [c + V((dx * t * .9 + .05 * sin(5 * t + q), -.10 - .26 * t + .10 * t * t, -l * t)) for t in (0, .2, .42, .64, .86, 1)]
            b.tube(path, [(.06, .05), (.14, .05), (.19, .045), (.22, .045), (.24, .045), (.20, .03)], art, 8, ws=['front_hi', {'front_hi': .5, 'scarf': .5}, 'scarf', 'scarf', 'scarf', 'scarf'], up=-Y, k=.8)


TAG_X = .93


def tag(b, s, x):
    """HANDS OFF! Nobody reads it."""
    p = s.front(.5 + x / (2 * CORNER * interp(s.A, 1)), 1) + V((0, -.16, -.02))
    b.bone = 'tag'
    w, h = 1.06, .53
    o = [(-w / 2 + .12, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2 + .12, h / 2), (-w / 2, h / 2 - .14), (-w / 2, -h / 2 + .14)]
    M = FRONT(p + V((.17, -.68, -.66))) @ rot('Z', -8) @ rot('X', 20); eye = M @ V((-.44, .18, .05))
    b.tube([p, p.lerp(eye, .45) + V((0, -.10, .03)), eye + V((0, -.03, .05)), eye], .026, 'rope', 5, sm=2)
    b.prism(o, .055, 'tag', 'coral', .0, M, art=('tag', -w / 2, -h / 2, w / 2, h / 2))
    b.ring((0, 0, 0), .055, .022, 'gold', 10, 4, M @ T((-.44, .18, .03)))


def bag_bones(s):
    z0, top = s.z0, s.z0 + s.h + s.arch
    J = {'root': ((0, 0, 0), None), 'base': ((0, 0, z0), 'root')}
    for side, (out, _, _) in SIDES.items():
        d = interp(s.B, 0) if side in ('front', 'back') else interp(s.A, 0)
        J[side + '_lo'] = (out * d + Z * z0, 'base')
        p = s.front(.5, .5, -1 if side == 'front' else 1) if side in ('front', 'back') else s.flank(.5, .5, 1 if side == 'left' else -1)
        J[side + '_hi'] = (p, side + '_lo')
    J['clasp'] = ((0, 0, top), 'base')
    if s is not PURSE:
        for side, sg in (('front', -1), ('back', 1)): J['handle_' + side] = (V((0, sg * .2, top)), side + '_hi')
    if s is BIG:
        J['scarf'] = (s.front(.2, 1) + V((-.1, -.24, .30)), 'front_hi')
        J['tag'] = (s.front(.5 + TAG_X / (2 * CORNER * interp(s.A, 1)), 1) + V((0, -.16, -.02)), 'front_hi')
    return J


# ------------------------------------------------------------------ what flies out
def tin(b):
    """The cookie tin with the sewing kit in it, like in every family."""
    b.bone = 'stuff_1'
    b.loft([((0, 0, z), X * r, Y * r) for z, r in ((-.20, .42), (.20, .42))], 'tin', 24, uv=lambda u, v: (u, v), cap=False)
    b.lathe([(.42, -.20), (0, -.20)], 'gold', 24, cap=False); b.lathe([(.43, .20), (.39, .21), (.38, -.10), (0, -.12)], ['gold', 'navy', 'navy'], 24, cap=False)
    for i, c in enumerate(('hotpink', 'yellow', 'mint', 'coral')):
        t = tau * i / 4 + .4
        b.lathe([(.13, .02), (.13, .06), (.10, .07), (.11, .16), (.10, .25), (.13, .26), (.13, .31), (0, .31)], ['woodlt', 'woodlt', c, c, 'woodlt', 'woodlt', 'woodlt'], 10, T((.20 * cos(t), .20 * sin(t), 0)), cap=False)
    b.bone = 'stuff_2'
    with b.at(STUFF[1]): b.lathe([(.45, -.09), (.45, .03), (.42, .06)], 'gold', 24, cap=False); b.disc((0, 0, .06), Z, .42, 'tinlid', 24, bulge=.03); b.disc((0, 0, .02), -Z, .44, 'blue', 24)


def yarn(b, c='hotpink'):
    b.bone = 'stuff_3'
    with b.at(STUFF[2]):
        b.ball((0, 0, 0), .30, c, 14, 9)
        for i in range(7):
            a = V((sin(i * 1.7), cos(i * 2.3), sin(i * .9 + 1))).normalized(); b.ring((0, 0, 0), .285, .034, c if i % 2 else 'pink', 18, 4, aim((0, 0, 0), a))
        for s_ in (-1, 1):
            d = V((s_ * .55, .15, 1)).normalized(); b.tube([-d * .45, d * .72], .026, 'chrome', 6); b.ball(d * .74, .06, 'teal', 8, 5)


def spark_plug(b):
    """She never leaves the house without one."""
    b.bone = 'stuff_4'
    with b.at(STUFF[3], (0, 80, 30)):
        b.lathe([(.0, -.42), (.07, -.42), (.09, -.36), (.09, -.12), (.17, -.12), (.17, .02), (.10, .04), (.12, .08), (.09, .12), (.12, .16), (.08, .20), (.08, .36), (.05, .38), (.05, .46), (0, .46)],
                ['chrome', 'chrome', 'chrome', 'gold', 'gold', 'gold', 'white', 'white', 'white', 'white', 'white', 'chrome', 'chrome', 'chrome'], 12, cap=False)
        b.tube([(.08, 0, -.40), (.09, 0, -.52), (0, 0, -.53)], .026, 'chrome', 5)


def bingo(b):
    b.bone = 'stuff_5'
    with b.at(STUFF[4]): b.prism(rounded(.60, .80, .05, 2), .03, 'cream', 'cream', 0, art=('bingo', -.30, -.40, .30, .40))


def candy(b, i, c, bone):
    b.bone = bone
    with b.at(STUFF[int(bone.split('_')[1]) - 1]):
        b.ball((0, 0, 0), (.15, .13, .13), c, 10, 7)
        for s_ in (-1, 1): b.lathe([(.03, .12), (.11, .24), (.12, .27), (.04, .20)], ['white' if i % 2 else 'cream', c, c], 8, aim((0, 0, 0), X * s_), cap=False)


def lipstick(b):
    b.bone = 'stuff_1'
    b.lathe([(0, -.36), (.13, -.36), (.13, .0), (.10, .01), (.10, .14), (.075, .15)], ['navy', 'navy', 'gold', 'gold', 'gold'], 14, cap=False)
    b.loft([((0, 0, .14), X * .075, Y * .075), ((0, 0, .30), X * .075, Y * .075), ((.02, 0, .37), X * .05, Y * .065), ((.035, 0, .40), X * .015, Y * .03)], 'hotpink', 12)


def curler(b, bone, c):
    b.bone = bone
    with b.at(STUFF[int(bone.split('_')[1]) - 1]):
        for i in range(5): b.ring((0, 0, -.24 + .12 * i), .14, .032, c, 12, 5)
        for i in range(6): t = tau * i / 6; b.tube([(.14 * cos(t), .14 * sin(t), -.24), (.14 * cos(t), .14 * sin(t), .24)], .024, c, 4)


def nitro(b):
    """For when the light turns green."""
    b.bone = 'stuff_4'
    with b.at(STUFF[3]):
        b.lathe([(0, -.40), (.15, -.40), (.18, -.35), (.18, .10), (.15, .20), (.07, .25), (.07, .33), (0, .33)], ['blue', 'blue', 'blue', 'blue', 'blue', 'chrome', 'chrome'], 14, cap=False)
        b.lathe([(.184, -.25), (.184, -.17)], 'yellow', 14, cap=False); b.lathe([(.184, -.12), (.184, -.04)], 'coral', 14, cap=False)
        b.ring((0, 0, .36), .09, .028, 'red', 10, 5)


def button(b, bone, c):
    b.bone = bone
    with b.at(STUFF[int(bone.split('_')[1]) - 1]):
        b.lathe([(0, -.03), (.17, -.03), (.20, 0), (.17, .04), (.13, .02), (0, .02)], c, 16, cap=False)
        for i in range(4): t = pi / 4 + pi / 2 * i; b.disc((.055 * cos(t), .055 * sin(t), .024), Z, .024, 'ink', 6)


def coin(b, bone):
    b.bone = bone
    with b.at(STUFF[int(bone.split('_')[1]) - 1]):
        b.lathe([(0, -.03), (.20, -.03), (.22, 0), (.20, .03), (.165, .03), (.155, .015), (0, .015)], 'gold', 18, cap=False); b.prism([(x * .10, y * .10) for x, y in BOLT], .07, 'golddk')


def moth(b):
    """An empty purse has a moth in it."""
    b.bone = 'stuff_1'
    b.ball((0, 0, 0), (.09, .20, .09), 'woodlt', 10, 6); b.ball((0, -.20, .03), .10, 'cream', 10, 7)
    for s_ in (-1, 1):
        b.eye((s_ * .055, -.275, .06), .05, (s_ * .3, -1, .15), n=10, rim=None); b.tube([(s_ * .04, -.24, .11), (s_ * .10, -.30, .22), (s_ * .17, -.33, .24)], [.014, .012, .02], 'brown', 4, sm=2)
    for s_, bone in ((-1, 'wing_R'), (1, 'wing_L')):
        b.bone = bone
        for (x, y, rx, ry, c) in ((.27, -.06, .25, .17, 'woodlt'), (.21, .17, .17, .14, 'rope')):
            b.ball((s_ * x, y, .04), (rx, ry, .022), c, 12, 5); b.ball((s_ * x * 1.12, y, .05), (rx * .38, ry * .42, .026), 'coral', 10, 4); b.ball((s_ * x * 1.12, y, .055), (rx * .17, ry * .2, .030), 'navy', 8, 4)


STUFF = [V((.0, 0, 0)), V((0, 0, .9)), V((1.2, 0, 0)), V((2.2, 0, 0)), V((3.2, 0, 0))] + [V((4.2 + .6 * i, 0, 0)) for i in range(8)]   # rest places in a row; the clip puts every piece where it belongs
# name: how it leaves the bag. speed (x, y, z) in metres per second, spin in turns per second, height of its middle when it lies on the ground
FLY = {
    'HandbagBig': [((-2.6, -2.9, 8.6), (.5, .2, 0), .21), ((.7, -1.4, 11.5), (1.6, .3, .2), .08), ((3.4, -1.9, 8.2), (.8, .5, .1), .29), ((-3.8, .4, 9.2), (1.5, .4, .9), .16), ((2.3, 1.5, 9.8), (1.1, .2, .5), .04),
                   ((1.4, -3.9, 7.4), (1.2, .8, .3), .13), ((-1.1, -4.4, 8.4), (.9, 1.2, .5), .13), ((4.7, -.4, 7.0), (1.4, .4, .6), .13), ((-4.6, -1.5, 7.6), (.7, 1.1, .6), .13), ((-2.6, 3.2, 8.6), (1.3, .5, .4), .13), ((2.9, 3.4, 8.0), (.8, .9, .7), .13)],
    'HandbagSmall': [((-2.2, -2.4, 7.8), (1.2, .3, .3), .13), ((2.7, -2.1, 7.2), (.9, .7, .2), .15), ((-3.0, .8, 8.0), (1.4, .3, .4), .15), ((2.0, 1.4, 8.8), (1.0, .5, .3), .18), ((3.4, -.2, 6.6), (1.2, .9, .3), .04),
                     ((.7, -3.4, 6.8), (1.2, .8, .3), .13), ((-.9, -3.0, 9.0), (.9, 1.2, .5), .13), ((-3.7, -1.2, 6.8), (1.4, .4, .6), .13), ((.4, 3.4, 7.8), (.7, 1.1, .6), .13)],
    'Purse': [None, ((-1.7, -2.0, 6.4), (1.9, .3, 0), .03), ((1.9, -1.6, 5.8), (1.6, .5, 0), .03), ((.4, -2.7, 7.0), (2.1, .2, 0), .03), ((-1.9, 1.0, 6.2), (1.2, .7, 0), .03)],
}


def stuff(b, s):
    if s is BIG:
        tin(b); yarn(b); spark_plug(b); bingo(b)
        for i, c in enumerate(('hotpink', 'yellow', 'teal', 'coral', 'blue', 'orange')): candy(b, i, c, 'stuff_%d' % (6 + i))
    elif s is SMALL:
        lipstick(b); curler(b, 'stuff_2', 'hotpink'); curler(b, 'stuff_3', 'teal'); nitro(b); button(b, 'stuff_5', 'mint')
        for i, c in enumerate(('yellow', 'coral', 'teal', 'hotpink')): candy(b, i, c, 'stuff_%d' % (6 + i))
    else:
        moth(b)
        for i in range(2, 4): coin(b, 'stuff_%d' % i)
        button(b, 'stuff_4', 'coral'); button(b, 'stuff_5', 'teal')


# ------------------------------------------------------------------ building one bag
def bag(s):
    root = empty(s.name)
    J = bag_bones(s)
    J = {n: (V(h) * s.k, p) for n, (h, p) in J.items()}
    n = len(FLY[s.name])
    for i in range(n): J['stuff_%d' % (i + 1)] = (STUFF[i], 'root')
    if s is PURSE: J['wing_R'] = ((-.03, 0, .03), 'stuff_1'); J['wing_L'] = ((.03, 0, .03), 'stuff_1')
    rig = armature(s.name + '_Rig', bone_table(J), root)
    b = B()
    with b.at(k=s.k):
        shell(b, s); frame_half(b, s, 'front'); frame_half(b, s, 'back'); clasp(b, s)
        if s is BIG:
            for side in ('front', 'back'): pearls(b, s, side, .62, .98)
            badge(b, s, .56, 'bolt'); scarf(b, s, -.78); tag(b, s, TAG_X)
        elif s is SMALL:
            for side in ('front', 'back'): b.bone = 'handle_' + side; handle_loop(b, s, side)
            badge(b, s, .56, 'five')
    b.make(s.name + '_Mesh', rig=rig, sharp=50)
    b = B(); stuff(b, s); b.make(s.name + '_Stuff', rig=rig, sharp=50)
    animate_bag(rig, s)
    return root


def handle_loop(b, s, side, x0=.52, rise=.86):
    sg = -1 if side == 'front' else 1
    p = s.front(.5, 1, sg); y, z = p.y + sg * .07, p.z
    path = [V((x0 * cos(t) * (1 + .14 * sin(t)), y + sg * .20 * sin(t), z + rise * sin(t) ** .8)) for t in [pi * i / 12 for i in range(13)]]
    b.tube(path, [.075] + [.095] * 11 + [.075], ['gold'] + ['navy'] * 10 + ['gold'], 8, ends=True)
    b.tube([path[5], path[6], path[7]], .115, 'coral', 8, ends=True)


# ------------------------------------------------------------------ moves
def posed(s, low, high, clasp_=None, opened=None, handles=0., tag_=0., scarf_=0., flat=1.):
    """low and high carry the lower and upper half. opened: side -> (angle at the hem, extra angle half way up).
    flat takes the belly out of the sides, so they lie on the road and not in it."""
    k = s.k; J = bag_bones(s); at = lambda n: V(J[n][0]) * k
    D = {'root': I4, 'base': low}
    for side, (out, axis, _) in SIDES.items():
        a, c = (opened or {}).get(side, (0, 0))
        turn_ = lambda deg: Matrix.Rotation(radians(deg), 4, axis)
        press = about(at(side + '_lo'), scl(1, flat, 1) if side in ('front', 'back') else scl(flat, 1, 1)); mid = press @ at(side + '_hi')
        D[side + '_lo'] = low @ about(at(side + '_lo'), turn_(a)) @ press
        D[side + '_hi'] = high @ about(at(side + '_lo'), turn_(a)) @ about(mid, turn_(c)) @ press
    D['clasp'] = high if clasp_ is None else clasp_
    for side, sg in (('front', 1), ('back', -1)):
        if 'handle_' + side in J: D['handle_' + side] = D[side + '_hi'] @ about(at('handle_' + side), rot('X', sg * handles))
    if 'tag' in J: D['tag'] = D['front_hi'] @ about(at('tag'), rot('Y', tag_) @ rot('X', -abs(tag_) * .5))
    if 'scarf' in J: D['scarf'] = D['front_hi'] @ about(at('scarf'), rot('Y', scarf_) @ rot('X', -abs(scarf_) * .4))
    return D


def hide_stuff(D, s):
    for i in range(len(FLY[s.name])): D['stuff_%d' % (i + 1)] = Matrix.Translation(Z * .5 * s.k) @ scl(HIDDEN, HIDDEN, HIDDEN) @ Matrix.Translation(-STUFF[i])
    return D


def squash(s, k, lean=0., twist=0., bend=0., side=0.):
    """Both halves for a bag that is k times as tall. lean tips it to the side, bend tips only the upper half further."""
    w = 1 / sqrt(k)
    low = rot('Y', lean) @ rot('X', side) @ rot('Z', twist) @ scl(w, w, k)
    mid = (0, 0, (s.z0 + s.h * .45) * s.k)
    return low, low @ about(mid, rot('Y', bend) @ rot('Z', twist * .6))


def idle(s, f, N=48):
    a = tau * (f - 1) / N
    low, high = squash(s, 1 + .018 * sin(2 * a), 0, 0, 1.2 * sin(a))
    return hide_stuff(posed(s, low, high, tag_=5 * sin(a), scarf_=5 * sin(a + 1), handles=2 * sin(2 * a)), s)


def tug(s, f, N=24, strain=0.):
    """Pulled to and fro. With strain the seams are about to go."""
    a = tau * (f - 1) / N; q = 1 + .5 * strain
    pull = sin(a) + .28 * sin(3 * a)
    low, high = squash(s, 1 + .05 * sin(2 * a + .6) + strain * .05 * sin(4 * a), 7.5 * q * pull, 5 * sin(a + .7), 9 * q * sin(a - .5), 3.5 * sin(2 * a))
    hop = Z * .16 * s.k * max(0, sin(2 * a)) * q
    low, high = Matrix.Translation(hop) @ low, Matrix.Translation(hop) @ high
    puff = strain * (3.2 + 2.6 * sin(4 * a))         # degrees the sides bulge out at the hem and back in at the top
    return hide_stuff(posed(s, low, high, opened={n: (puff, -2.1 * puff) for n in SIDES} if strain else None, tag_=26 * sin(a + 1), scarf_=22 * sin(a + .4), handles=9 * sin(2 * a)), s)


def held(s, f, N=48):
    """Hangs from Big Phony's fingers by the handles, which come together. The purse stands on his palm. The game or his move swings the whole bag."""
    a = tau * (f - 1) / N
    hangs = s is not PURSE
    low, high = squash(s, (1.03 if hangs else 1) + .014 * sin(2 * a), 0, 0, (.8 if hangs else 2) * sin(a))
    D = posed(s, low, high, tag_=9 * sin(a), scarf_=8 * sin(a + 1), handles=-14)
    if s is SMALL:                          # its handle is narrower than his hand, so it gives a little
        for side, sg in (('front', -1), ('back', 1)):
            at = V(bag_bones(s)['handle_' + side][0]) * s.k; D['handle_' + side] = D['handle_' + side] @ about(at, scl(1.9, 1, 1.25))
    return hide_stuff(D, s)


def grip(s):
    """Where his fingers go through the handles, in _Held and measured from the root. For the purse it's the bottom."""
    return Z * {'HandbagBig': 3.13, 'HandbagSmall': 2.02, 'Purse': 0.}[s.name]


def fly(s, f, N=24):
    """Tumbles through the air, once per loop, bottom first, the way it leaves his hand. The game moves it. Frame 1 is upright."""
    a = tau * (f - 1) / N; k = s.k
    low, high = squash(s, 1.05 + .05 * sin(2 * a), 0, 7 * sin(a), 6 * sin(a + .6))
    M = about((0, 0, (s.z0 + s.h * .5) * k), rot('Y', 6 * sin(a)) @ rot('X', -360 * (f - 1) / N))
    return hide_stuff(posed(s, M @ low, M @ high, tag_=48 * sin(2 * a + .5), scarf_=50 * sin(2 * a + 1.3), handles=24 + 22 * sin(a * 2)), s)


def land(s, f):
    """Hits the road, squashes flat, hops twice and stands. Frame 1 touches the ground, frame 28 is frame 1 of the idle."""
    t = f - 1; k = s.k
    z = keys(t, [(0, 0), (3, 0), (7, .95 * k), (11, 0), (13, 0), (16, .22 * k), (19, 0)])
    q = keys(t, [(0, 1.12), (3, .56), (7, 1.17), (11, .98), (13, .80), (16, 1.07), (19, .92), (23, 1.02), (27, 1)])
    low, high = squash(s, q, keys(t, [(0, 0), (3, 0), (8, -9), (14, 5), (20, 0)]), 0, keys(t, [(0, 0), (3, 0), (8, 10), (14, -6), (21, 0)]), keys(t, [(0, 10), (3, 5), (8, -10), (14, 4), (20, 0)]))
    up = Matrix.Translation(Z * z)
    return hide_stuff(posed(s, up @ low, up @ high, tag_=keys(t, [(0, 50), (3, 30), (7, -50), (13, 28), (20, -12), (27, 0)]), scarf_=keys(t, [(0, 60), (3, 40), (7, -40), (13, 22), (20, -8), (27, 5 * sin(1))]),
                            handles=keys(t, [(0, 10), (4, 42), (9, -10), (13, 24), (19, -5), (27, 0)])), s)


POP = 9                               # the frame on which a bag bursts, and on which the next one starts its _PopOut clip


def burst(s, f):
    """Swells up, the clasp shoots off, the sides fall open like a flower and everything flies out. Gone on frame 60."""
    t = f - 1; k = s.k; T0 = POP - 1; air = max(0., (t - T0) / 30)
    shake = sin(t * 2.6) * (t < T0)
    q = keys(t, [(0, 1), (3, .80), (T0, 1.16), (T0 + 3, .95), (T0 + 6, 1)])
    low, high = squash(s, q, 5 * shake, 0, 3 * shake)
    puff = keys(t, [(0, 0), (3, 2), (T0, 10)])
    away = keys(t, [(0, 1), (44, 1), (58, .02)])                 # the empty skin shrivels up at the end
    if t <= T0:
        opened = {n: (puff, -2.0 * puff) for n in SIDES}; swell = 1
    else:
        opened = {}
        for i, n in enumerate(SIDES):
            late = (0, 1, 1.5, .5)[i]
            hem = keys(t - T0 - late, [(0, 14), (4, 104), (7, 84), (10, 92), (13, 89)])
            top = keys(t - T0 - late, [(0, -10), (3, -42), (7, 24), (11, -8), (15, 3)])
            opened[n] = (hem, top)
        low = high = scl(away, away, max(.02, away))
    D = posed(s, low, high, opened=opened, handles=keys(t, [(0, 0), (T0, 8), (T0 + 5, -20), (T0 + 10, 52), (T0 + 14, 40)]), tag_=keys(t, [(0, 0), (T0, 20), (T0 + 5, 60), (T0 + 12, 0)]), scarf_=keys(t, [(0, 0), (T0, 20), (T0 + 5, -50), (T0 + 12, 0)]), flat=keys(t, [(T0, 1), (T0 + 6, .22)]))
    hide_stuff(D, s)
    top = (s.z0 + s.h + s.arch) * k
    if t > T0:
        gone = keys(t, [(40, 1), (52, .0)])
        p = fall(air, (0, 0, top), (-1.6 * k - .6, -2.2 * k - .6, 12.5), .18 * k, 20)
        D['clasp'] = Matrix.Translation(p) @ rot('X', 760 * min(air, 1.2)) @ rot('Y', 420 * min(air, 1.2)) @ scl(*[max(HIDDEN, gone)] * 3) @ Matrix.Translation(-Z * (top + .2 * k))
        for i, way in enumerate(FLY[s.name]):
            n = 'stuff_%d' % (i + 1); grow = BIGGER * keys(t, [(T0, .3), (T0 + 4, 1)]) * keys(t, [(40 + i % 4 * 2, 1), (51 + i % 4 * 2, 0)])
            if way is None: continue
            v, spin, ground = way
            p = fall(air, (v[0] * .05, v[1] * .05, top * .55), V(v) * 1.12, ground * BIGGER, 20)
            # it stops turning when it lies still
            r = 1 - exp(-1.9 * air); turn_ = rot('X', 360 * spin[0] * r) @ rot('Y', 360 * spin[1] * r) @ rot('Z', 360 * spin[2] * r)
            rest_ = LIE.get((s.name, n), I4); settle = smoothstep(.75, 1.15, air)
            Q = turn_.to_quaternion().slerp(rest_.to_quaternion(), settle).to_matrix().to_4x4()
            D[n] = Matrix.Translation(p) @ Q @ scl(*[max(HIDDEN, grow)] * 3) @ Matrix.Translation(-STUFF[i])
        if s is PURSE:                       # the moth is in no hurry
            g = keys(t, [(T0, .2), (T0 + 5, 1.25)]) * keys(t, [(48, 1), (58, 0)]); w = air * 4.2
            p = V((.75 * sin(w) + .4 * air, -.55 * air - .3 * sin(2 * w), top * .6 + 2.0 * air ** .7 + .14 * sin(3 * w)))
            D['stuff_1'] = Matrix.Translation(p) @ rot('Z', 38 * cos(w)) @ rot('X', -28) @ scl(*[max(HIDDEN, g)] * 3)
            for n, sg in (('wing_R', 1), ('wing_L', -1)): D[n] = D['stuff_1'] @ about((-sg * .03, 0, .03), rot('Y', sg * (18 + 52 * sin(t * 1.9))))
    return D


BIGGER = 1.35                         # everything in a bag is larger than life, or nobody would see it from the car
LIE = {('HandbagBig', 'stuff_1'): rot('Z', 25), ('HandbagBig', 'stuff_2'): rot('Z', 60), ('HandbagBig', 'stuff_3'): rot('X', 40), ('HandbagBig', 'stuff_4'): rot('Z', 70), ('HandbagBig', 'stuff_5'): rot('Z', -28),
       ('HandbagSmall', 'stuff_1'): rot('X', 90) @ rot('Z', 20), ('HandbagSmall', 'stuff_2'): rot('Y', 90), ('HandbagSmall', 'stuff_3'): rot('X', 90) @ rot('Y', 40), ('HandbagSmall', 'stuff_4'): rot('Z', 35) @ rot('Y', 90)}


def pop_out(s, f):
    """The next bag jumps out of the one that has just burst. Frame 25 is frame 1 of the idle."""
    t = f - 1; k = s.k
    size = keys(t, [(0, .45), (4, 1.12), (8, 1)])
    z = keys(t, [(0, .15), (6, 2.3)]) if t < 6 else 2.3 * (1 - ((t - 6) / 6) ** 2) if t < 12 else keys(t, [(12, 0), (14, 0), (17, .22), (20, 0)])
    q = keys(t, [(0, .7), (4, 1.28), (8, 1.05), (12, 1.12), (14, .66), (18, 1.14), (21, .95), (24, 1)])
    low, high = squash(s, q, keys(t, [(0, 0), (5, 12), (12, -4), (18, 0)]), keys(t, [(0, 30), (12, 0)]))
    M = Matrix.Translation(Z * z) @ rot('Z', keys(t, [(0, 200), (12, 0)])) @ scl(size, size, size)
    return hide_stuff(posed(s, M @ low, M @ high, tag_=keys(t, [(0, 0), (12, 40), (16, -20), (24, 0)]), handles=keys(t, [(0, 0), (10, -14), (14, 30), (19, -8), (24, 0)])), s)


def animate_bag(rig, s):
    go = lambda fn: (lambda f: move(rig, fn(f)))
    clip(rig, s.name + '_Held', 49, go(lambda f: held(s, f)), 1)
    clip(rig, s.name + '_Fly', 25, go(lambda f: fly(s, f)), 1)
    clip(rig, s.name + '_Land', 28, go(lambda f: land(s, f)), 1)
    if s is not BIG: clip(rig, s.name + '_PopOut', 25, go(lambda f: pop_out(s, f)), 1)
    clip(rig, s.name + '_Idle', 49, go(lambda f: idle(s, f)), 1)
    clip(rig, s.name + '_Tug', 25, go(lambda f: tug(s, f)), 1)
    clip(rig, s.name + '_Strain', 25, go(lambda f: tug(s, f, 24, 1.)), 1)
    clip(rig, s.name + '_Burst', 60, go(lambda f: burst(s, f)), 1)
    rest(rig)


# ------------------------------------------------------------------ the teeth
GUM = [(-.48, .26), (-.47, .02), (-.40, -.20), (-.24, -.37), (0, -.43), (.24, -.37), (.40, -.20), (.47, .02), (.48, .26)]     # the horseshoe, seen from above
HINGE = V((0, .28, .52))


def jaw(b, up):
    """Half a set of teeth. up = 1 for the top, -1 for the bottom."""
    z = .52 + up * .23
    b.tube([(x, y, z) for x, y in GUM], [(.10, .13)] * len(GUM), 'gum', 9, sm=2, ends=True, up=Z)
    b.loft([((0, -.05, z + up * (.02 + .10 * t)), X * .40 * sqrt(max(0, 1 - t * t)), Y * .32 * sqrt(max(0, 1 - t * t))) for t in (0, .35, .65, .88, 1)], 'gum', 18, cap=False)
    path = catmull([V((x, y, 0)) for x, y in GUM], 40); length = [0]
    for p, q in zip(path, path[1:]): length.append(length[-1] + (q - p).length)
    n = 9
    for i in range(n):
        want = length[-1] * (i + .5) / n; k = next(k for k, l in enumerate(length) if l >= want)
        p, d = path[k], (path[min(len(path) - 1, k + 6)] - path[max(0, k - 6)]).normalized(); o = V((d.y, -d.x, 0))
        w = length[-1] / n * .92; h = .235 if i in (3, 4, 5) else .205
        gold = up > 0 and i == 5
        b.box((w, .16, h), 'gold' if gold else 'tooth', .045, frame(d, -o, Z, p + o * .045 + Z * (z - up * (.05 + h / 2))), seg=2)


def shoe(b, c):
    """One of Nana's own trainers, very small."""
    with b.at(c):
        b.tube([(0, .02, .22), (0, .02, .10)], [.055, .06], 'gum', 8)
        b.loft([((0, y, .075), X * w, Z * h) for y, w, h in ((.15, .02, .03), (.13, .09, .065), (.02, .10, .085), (-.10, .115, .075), (-.20, .11, .06), (-.27, .07, .04), (-.29, .02, .02))], ['teal', 'teal', 'teal', 'cream', 'cream', 'cream'], 12)
        b.prism([(.115 * sin(t) * (1.08 if cos(t) > 0 else .95), .22 * cos(t)) for t in [tau * i / 18 for i in range(18)]], .05, 'cream', 'cream', .012, frame(X, -Y, -Z, (0, -.07, .025)))
        for i in range(2): b.tube([(-.07, -.05 - .06 * i, .145 - .012 * i), (0, -.05 - .06 * i, .165 - .012 * i), (.07, -.05 - .06 * i, .145 - .012 * i)], .013, 'white', 4)
        b.lathe([(.070, .17), (.078, .19), (.070, .21)], 'coral', 12, T((0, .02, 0)), cap=False)


def teeth():
    root = empty('Teeth')
    J = {'root': ((0, 0, 0), None), 'body': ((0, 0, .30), 'root'), 'upper': (HINGE, 'body'), 'lower': (HINGE, 'body'), 'key': ((0, .36, .52), 'body'), 'foot_R': ((-.20, -.02, .22), 'root'), 'foot_L': ((.20, -.02, .22), 'root')}
    rig = armature('Teeth_Rig', bone_table(J), root)
    b = B()
    b.bone = 'upper'; jaw(b, 1)
    b.bone = 'lower'; jaw(b, -1)
    b.bone = 'body'; b.tube([(-.36, .28, .52), (.36, .28, .52)], .085, 'golddk', 10, ends=True); b.ball((0, .28, .52), (.15, .11, .15), 'gold', 12, 7)
    b.bone = 'key'                      # the key that winds them up
    b.tube([(0, .34, .52), (0, .60, .52)], .035, 'brass', 8)
    for s in (-1, 1): b.ring((0, 0, 0), (.13, .115), .038, 'brass', 14, 6, frame(X, Z, -Y, (s * .14, .62, .52)))
    b.ball((0, .62, .52), .055, 'brass', 8, 6)
    for s, n in ((-1, 'foot_R'), (1, 'foot_L')): b.bone = n; b.tube([(s * .20, .03, .12), (s * .20, .03, .31)], .062, 'cream', 10); shoe(b, (s * .20, -.02, 0))
    b.make('Teeth_Mesh', rig=rig, sharp=50)
    clip(rig, 'Teeth_PopOut', 25, lambda f: move(rig, teeth_out(f)), 1)
    clip(rig, 'Teeth_Chatter', 13, lambda f: move(rig, chatter(f)), 1)
    clip(rig, 'Teeth_Gone', 31, lambda f: move(rig, teeth_gone(f)), 1)
    rest(rig)
    return root


STRIDE = .34                          # half a step, so the teeth cover 4 x STRIDE in one loop
LEGS = .20                            # how high the gums ride above their trainers


def chatter(f, N=12, legs=1.):
    """Three bites and two steps per loop. In place: the game moves them along -Y."""
    p = (f - 1) / N; a = tau * p
    bite = (.5 - .5 * cos(3 * a)) ** .7
    up = .055 * abs(sin(a)) * legs
    body = Matrix.Translation(Z * (LEGS + up + .02 * bite)) @ about((0, 0, .1), rot('Y', 7 * sin(a) * legs) @ rot('Z', 6 * cos(a) * legs) @ rot('X', 5))
    D = {'root': I4, 'body': body, 'upper': body @ about(HINGE, rot('X', -34 * bite)), 'lower': body @ about(HINGE, rot('X', 13 * bite)), 'key': body @ about((0, .36, .52), rot('Y', 360 * p))}
    for n, s in (('foot_R', 0), ('foot_L', .5)):
        q = (p + s) % 1; hip = V((-.20 if n == 'foot_R' else .20, -.02, .22))
        if q < .5: y, z, pitch = -STRIDE + 4 * STRIDE * q, 0, keys(q, [(0, -18), (.12, 0), (.36, 0), (.5, 32)])
        else: u = (q - .5) * 2; y, z, pitch = STRIDE - 2 * STRIDE * smoothstep(0, 1, u), .15 * sin(pi * u), 32 - 50 * u
        z += .01 + max(.26 * sin(radians(pitch)), .11 * sin(radians(-pitch)))      # on tiptoe and on the heel, nothing sinks into the road
        D[n] = Matrix.Translation(V((0, y * legs, z * legs))) @ about(hip - Z * .2, rot('X', pitch * legs))
    return D


def teeth_out(f):
    """Shoots out of the purse, bites the air, lands and starts running. Frame 25 is frame 1 of the chatter."""
    t = f - 1
    z = 2.0 * (1 - ((t - 7) / 7) ** 2) if t < 14 else keys(t, [(14, 0), (17, .18), (20, 0)])
    size = keys(t, [(0, .3), (5, 1.15), (9, 1)]); q = keys(t, [(0, 1), (13, 1.08), (15, .68), (18, 1.12), (22, 1)])
    D = chatter(1 + (t - 24) % 12, legs=keys(t, [(0, 0), (16, 0), (24, 1)]))
    M = Matrix.Translation(Z * max(0, z)) @ about((0, 0, .5), rot('X', keys(t, [(0, 0), (13, -360)]))) @ scl(size / sqrt(q), size / sqrt(q), size * q)
    return {n: M @ m for n, m in D.items()} | {'root': I4}


def teeth_gone(f):
    """One last bite, one last jump. Frame 1 is frame 1 of the chatter."""
    t = f - 1; D = chatter(1 + t % 12, legs=keys(t, [(0, 1), (8, 0)]))
    z = 0 if t < 14 else 2.6 * sin(pi / 2 * min(1, (t - 14) / 12)); k = keys(t, [(0, 1), (8, 1), (13, .62), (17, 1.25), (22, 1)]); size = keys(t, [(20, 1), (30, 0)])
    M = Matrix.Translation(Z * z) @ about((0, 0, .5), rot('X', keys(t, [(14, 0), (29, -540)])) @ scl(*[max(HIDDEN, size)] * 3)) @ scl(1 / sqrt(k), 1 / sqrt(k), k)
    return {n: M @ m for n, m in D.items()} | {'root': I4}
