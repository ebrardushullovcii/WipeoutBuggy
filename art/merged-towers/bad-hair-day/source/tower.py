"""Every piece of Bad Hair Day. build() fills PARTS with name: (object, bone).

The tower stands on a pair of linked squares: 8 x 8 m each, middles 18 m apart along X. Gusto, now a hair dryer, stands on the square at -X, Livewire's chair is at +X,
and the way through between them runs along Y, under the sign.
"""
import os

exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())

GUSTO = Matrix.Translation((-9, 0, 0)) @ Matrix.Scale(1.15, 4)                                                       # from the axes of the fan to this tower
FAN = V((0, 0, 9.68))                                                                                               # middle of the fan on its own tower
DRYER = Matrix.Translation((-9, 0, 14.6)) @ Matrix.Scale(1.2, 4) @ Matrix.Translation((0, -2.1, 0))                  # from the middle of the ring to this tower
UP = 1.50                                                                                                           # his eyes sit this much higher than on the fan
FACE = DRYER @ Matrix.Translation(V((0, 0, UP)) - FAN)
LIVE = Matrix.Translation((9, 0, 2.6)) @ Matrix.Scale(1.1, 4)                                                       # Livewire, up on the chair
NECK = V((0, 0, 8.75))                                                                                              # where its head turns, on its own tower
LIVE_HEAD = LIVE @ Matrix.Translation(NECK) @ Matrix.Scale(1.2, 4) @ Matrix.Translation(-NECK)                        # all that shampoo went to its head
CHAIR = V((9, 0, 0))
HANDLE = V((0, 2.1, -8.0))                                                                                          # foot of the handle, in the axes of the dryer
MOUTH = V((-4.6, -1.0, 14.6))                                                                                       # where the air comes out while he points at Livewire
CROWN = V((9, .55, 15.75))                                                                                          # the hair stands out from here
BURST = V((9, .5, 20.0))

GUSTO_PARTS = {'GF_Base': 'root', 'GF_Pedestal': 'root', 'GF_Scarf': 'gusto_yaw', 'GF_ScarfTail': 'gusto_scarf'}
DRYER_PARTS = {'GF_Shroud': 'gusto_head', 'GF_Cage': 'gusto_head', 'GF_Rotor': 'gusto_rotor'}
FACE_PARTS = {'GF_Face': 'gusto_face', 'GF_Moustache': 'gusto_moustache', 'GF_Brows': 'gusto_face'}
LIVE_PARTS = {'LW_Body': 'chair', 'LW_Lever': 'live_lever'}
LIVE_HEAD_PARTS = {'LW_Head': 'live_head', 'LW_Jaw': 'live_jaw', 'LW_Ears': 'live_head', 'LW_FX_Mouth': 'live_head',
              'LW_Brow_L': 'live_brow_L', 'LW_Brow_R': 'live_brow_R', 'LW_Eye_L': 'live_eye_L', 'LW_Eye_R': 'live_eye_R'}


def toward(az, el):
    """A direction: 0 is the front, 90 is +X."""
    a, e = radians(az), radians(el)
    return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


# the hair: azimuth, height and length of every tuft when it stands on end
TUFTS = [(0, 80, 11.6), (125, 70, 11.8), (235, 72, 11.2),
         (40, 52, 10.6), (92, 44, 10.8), (150, 42, 9.6), (210, 42, 9.6), (268, 44, 10.6), (320, 52, 10.4),
         (74, 16, 9.0), (108, 8, 9.2), (152, 10, 8.0), (208, 10, 8.0), (252, 8, 9.0), (286, 16, 8.8)]
JOINTS = (0, .34, .67)                                                       # where the three bones of a tuft begin


def tuft(i):
    """Root, direction and length of a tuft."""
    az, el, length = TUFTS[i]
    d = toward(az, el)
    return CROWN + V((d.x * 2.75, d.y * 2.75 + .55 * max(0, -d.y), d.z * 1.8)), d, length


# ---------------------------------------------------------------- Gusto is a hair dryer now

def split_face():
    """The goggles lose their strap, and the two lids and the two brows become parts of their own."""
    o = PARTS['GF_Face'][0]
    top = (DRYER @ V((0, 0, 2.95 + UP))).z
    keep_only(o, [v for g in pieces(o) if sum((o.matrix_world @ o.data.vertices[v].co).z for v in g) / len(g) > top for v in g])
    o, _ = PARTS.pop('GF_Brows')
    middle = DRYER @ V((0, -.98, 3.98 + UP))
    groups = {}
    for g in pieces(o):
        p = [o.matrix_world @ o.data.vertices[v].co for v in g]
        c = sum(p, V()) / len(p)
        groups.setdefault(('Lid' if len(g) > 170 else 'Brow', 'L' if c.x < middle.x else 'R'), []).extend(g)
    print('OUT brows', {k: len(v) for k, v in groups.items()})
    for (kind, s), g in groups.items():
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        keep_only(c, g)
        c.name = c.data.name = 'GF_%s_%s' % (kind, s)
        eye = DRYER @ V((-1.08 if s == 'L' else 1.08, -.98, 3.98 + UP))
        move_pivot(c, eye)
        PARTS[c.name] = (c, 'gusto_%s_%s' % (kind.lower(), s))
    bpy.data.objects.remove(o)


def dryer():
    space(DRYER)
    n = 48
    shape = [(.95, 3.46), (1.2, 3.62), (1.5, 3.62), (1.56, 3.52), (2.1, 3.56), (3.4, 3.52), (4.7, 3.28), (4.76, 3.38), (5.02, 3.32), (5.08, 3.18), (5.9, 2.82), (6.6, 2.30), (6.95, 1.86)]
    paint_ = lambda i, j: cream if j < 3 else teal if j < 6 else orange if j < 9 else teal
    lat(O, Y, shape, teal, n, False, paint_)
    for y, r in ((1.5, 3.6), (4.72, 3.36)): ring((0, y, 0), Y, r, .075, brass, n, 6)
    # the back: this is where he breathes in
    ring((0, 6.95, 0), Y, 1.86, .2, steel, 36, 8)
    rod((0, 6.5, 0), (0, 6.75, 0), 1.8, dark, 30)
    for r in (.55, 1.05, 1.5): ring((0, 7.0, 0), Y, r, .06, steel, 28, 5)
    for k in range(8):
        d = X * cos(tau * k / 8) + Z * sin(tau * k / 8)
        rod(V((0, 7.02, 0)) + d * .3, V((0, 6.98, 0)) + d * 1.8, .055, steel, 6)
    lat((0, 6.95, 0), Y, [(0, .42), (.14, .42), (.26, .3), (.3, .02)], red, 20)
    # slots that glow
    for k in range(18):
        a = tau * (k + .5) / 18
        d = X * cos(a) + Z * sin(a)
        t = Y.cross(d)
        lean = (Y * .92 - d * .42).normalized()
        q = V((0, 5.6, 0)) + d * 2.99
        box(q, (.3, .95, .16), dark, .02, (t, lean, lean.cross(t) * -1), .12)
        box(q + d * .045, (.15, .76, .14), heat, 0, (t, lean, lean.cross(t) * -1), .06)
    # a tail fin, for speed
    fin = [(3.0, 3.35), (6.1, 2.6), (7.5, 3.6), (7.75, 5.0), (7.1, 5.05), (5.0, 4.0)]
    slab(O, Y, Z, X, fin, .34, red, .08)
    slab(O, Y, Z, X, [(6.55, 4.28), (7.52, 4.42), (7.75, 5.02), (7.1, 5.07)], .40, cream, .05)
    # what he is full of
    for s in (-1, 1): decal((s * 3.4, 3.12, .35), X * s, 3.05, 2.5, hotair, 10, 8, .035)
    part('BH_Barrel', 'gusto_head', HANDLE)

    # the wire behind the blades is red hot
    rod((0, .98, 0), (0, 1.12, 0), 3.4, dark, 40)
    pipe([V((0, .84 + .06 * (k % 2), 0)) + (X * cos(a) + Z * sin(a)) * (.85 + .335 * a / tau) for k, a in enumerate([tau * k / 22 for k in range(22 * 6 + 1)])], .12, heat, 6)
    for k in range(3):
        d = X * cos(tau * k / 3 + .5) + Z * sin(tau * k / 3 + .5)
        box(V((0, .92, 0)) + d * 1.9, (2.6, .12, .16), cream, 0, (d, Y, d.cross(Y)))
    part('BH_Coil', 'gusto_head', HANDLE)

    # the handle
    rows = []
    for z, c, w, deep in ((-2.9, 1.7, 2.7, 3.5), (-3.5, 1.7, 2.42, 3.0), (-4.2, 1.72, 2.16, 2.62), (-5.6, 1.86, 2.02, 2.4), (-6.8, 2.0, 2.02, 2.36), (-7.3, 2.06, 2.16, 2.42), (-7.75, 2.1, 2.1, 2.3)):
        rows.append([V((x, c + y, z)) for x, y in rect(w, deep, .72, 5)])
    join(rows, orange, len(rows[0]), True, True)
    for k in range(6):                                                       # grip
        z = -4.45 - .42 * k
        c = 1.74 + (z + 4.2) * -.1
        box((0, c - 1.22, z), (1.5, .3, .2), navy, .06, radius=.09)
    lat(HANDLE - Z * .22, Z, [(0, 1.45), (.1, 1.55), (.42, 1.5), (.5, 1.3)], navy, 32)
    ring(HANDLE + Z * .24, Z, 1.46, .09, brass, 32, 6)
    for s in (-1, 1):                                                        # the switch, on the side that looks at the road
        box((s * 1.06, 1.86, -5.55), (.2, 2.2, 2.5), rub, .05, radius=.2)
        picture((s * 1.175, 1.86, -5.55), Y * s, Z, 2.04, 2.34, dial)
        box((s * 1.18, 1.86 - s * .52, -5.55), (.05, .22, 1.8), dark, 0)
    part('BH_Handle', 'gusto_head', HANDLE)
    for s, name in ((-1, 'L'), (1, 'R')):
        box((s * 1.24, 1.86 - s * .52, -4.88), (.34, .58, .42), red, .07, radius=.1)
        box((s * 1.42, 1.86 - s * .52, -4.88), (.06, .42, .08), cream, .01)
    part('BH_Switch', 'gusto_switch', (0, 1.86, -4.88))

    # his eyes got a turntable of their own, so he can look at the road while he blows the other way
    lat((0, -.45, 3.45), Z, [(0, 1.02), (.3, 1.02), (.36, .92), (.5, .92)], navy, 28)
    ring((0, -.45, 3.82), Z, .98, .08, brass, 28, 6)
    part('BH_FaceBase', 'gusto_head', HANDLE)
    lat((0, -.45, 3.95), Z, [(0, .8), (.14, .8), (.2, .5), (.96, .46), (1.02, .62), (1.2, .62)], steel, 24)
    beam((0, -.5, 4.9), (0, -.72, 5.62), (1.5, .55), orange, .08)
    part('BH_FaceNeck', 'gusto_face', (0, -.45, 3.95))

    # closed lids, for when it was a bit much
    for s, name in ((-1, 'L'), (1, 'R')):
        p = V((s * 1.08, -.98, 3.98 + UP))
        w = (F + X * s * .1 + Z * .2).normalized()
        u = Z.cross(w).normalized()
        v = w.cross(u)
        p += w * .08
        rows = []
        for j in range(8):
            t = radians(4 + 84 * j / 7)
            rows.append([p + (u * cos(tau * i / 26) + v * sin(tau * i / 26)) * .935 * cos(t) + w * .69 * sin(t) for i in range(26)])
        join(rows, lidred, 26, True, True)
        pipe([p + u * x + v * (-.30 + .32 * x * x) + w * (.70 * sqrt(max(.02, 1 - (x * x + .09) / .90)) + .02) for x in [-.74 + 1.48 * k / 12 for k in range(13)]], .05, navy, 6)
        part('BH_Closed_' + name, 'gusto_closed', p)
    space()


# ---------------------------------------------------------------- Livewire is having its hair done

def chair():
    c = CHAIR
    lat(c, Z, [(-.3, 3.75), (.16, 3.8), (.3, 3.7), (.36, 3.5), (.5, 2.5), (.72, 1.75), (.9, 1.55)], steel, 44, True, lambda i, j: rub if j < 2 else steel)
    ring(c + Z * .33, Z, 3.6, .08, brass, 44, 6)
    lat(c, Z, [(.8, 1.3), (2.3, 1.3)], steel, 28, False)
    for z in (.95, 1.35, 1.75): ring(c + Z * z, Z, 1.34, .16, navy, 28, 8)
    part('BH_ChairFoot', 'root')
    # seat
    lat(c, Z, [(1.95, 1.6), (2.05, 3.3), (2.2, 3.72), (2.52, 3.86), (2.72, 3.8), (2.76, 3.0)], leather, 44, True, lambda i, j: steel if j < 2 else leather)
    ring(c + Z * 2.36, Z, 3.86, .09, cream, 44, 6)
    # back rest
    back = c + V((0, 3.72, 7.9))
    slab(back, X, Z, Y, rect(6.5, 9.0, 1.3, 6), .75, leather, .22, True)
    for a in range(4):                                                       # buttons
        for b in range(5):
            if (a + b) % 2: continue
            for s in (-1, 1): ball(back + V(((a - 1.5) * 1.55, s * .38, (b - 2) * 1.75)), (.17, .09, .17), gold, 9, 5)
    pipe([back + V((x, 0, z)) for x, z in rect(6.75, 9.25, 1.42, 7)], .17, steel, 8, True)
    for s in (-1, 1): beam(c + V((s * 2.0, 2.9, 2.3)), back + V((s * 2.0, .45, -3.2)), (.45, .3), steel)
    sticker(back + V((0, .392, 1.2)), Y, 3.0, 3.0, badge, True)
    # arm rests
    for s in (-1, 1):
        x = s * 4.02
        slab(c + V((x, .25, 6.88)), X, Y, Z, rect(.98, 6.1, .42, 4), .5, leather, .14, True)
        slab(c + V((x, .25, 6.56)), X, Y, Z, rect(1.04, 6.2, .42, 4), .16, steel, .04, True)
        pipe(catmull([c + V((s * 3.6, 1.6, 2.5)), c + V((s * 4.0, 1.7, 3.6)), c + V((s * 4.05, 1.5, 5.2)), c + V((x, 1.4, 6.5))], 4), .2, steel, 9)
    # foot rest
    for s in (-1, 1): pipe([c + V((s * .95, -3.3, 2.3)), c + V((s * .95, -4.2, 1.9)), c + V((s * .95, -4.6, 1.2))], .13, steel, 8)
    n = V((0, -.45, 1)).normalized()
    box(c + V((0, -4.62, 1.08)), (3.1, 1.15, .22), steel, .05, (X, n.cross(X), n), .25)
    for k in range(4): box(c + V((0, -4.62, 1.08)) + n * .14 + n.cross(X) * (k - 1.5) * .24, (2.6, .12, .1), rub, .02, (X, n.cross(X), n))
    part('BH_Chair', 'chair', c)
    # the pump, for the last few centimetres
    a = c + V((-1.2, -.6, 1.15))
    pipe([a, a + V((-1.6, -.9, .1)), a + V((-3.0, -1.7, .35))], .12, steel, 8)
    box(a + V((-3.15, -1.8, .38)), (.8, .5, .2), red, .06, radius=.12)
    part('BH_Pump', 'chair_pump', a)


HEMS = 6
CAPE_TOP = 10.7


def cape_ring(z, r, fold):
    out = []
    for i in range(96):
        a = tau * i / 96
        q = r * (1 + fold * (.62 * sin(11 * a + .4) + .38 * sin(5 * a + 2)))
        x, y = q * sin(a), -q * cos(a)
        if y > 0: y *= .74
        out.append(CHAIR + V((x, y, z + fold * 2.4 * cos(5 * a + 1))))
    return out


def cape_weights(p):
    q = p - CHAIR
    t = max(0, min(1, (CAPE_TOP - p.z) / 3.0))
    t = t * t * (3 - 2 * t)
    a = (atan2(q.x, -q.y) % tau) / tau * HEMS
    k = int(a) % HEMS
    f = a - int(a)
    return {'chair': 1 - t, 'cape_%d' % k: t * (1 - f), 'cape_%d' % ((k + 1) % HEMS): t * f}


def cape():
    """Striped, waterproof, and no protection at all."""
    shape = [(7.72, 4.42, .055), (8.0, 4.34, .052), (8.7, 4.12, .045), (9.5, 3.82, .034), (10.3, 3.42, .022), (11.0, 2.86, .012), (11.6, 2.16, .005), (12.0, 1.7, 0), (12.3, 1.62, 0)]
    rows = [cape_ring(*s) for s in shape]
    inside = [cape_ring(z + .03, r - .09, f) for z, r, f in shape[:6]]
    join(rows, cape_, 96, True, False, False, None, True, 3)
    join(inside[::-1], navy, 96, True, False)
    join([inside[0], rows[0]], orange, 96, True, False)
    part('BH_Cape', 'chair', CHAIR + Z * 10, 60, cape_weights)
    ring(CHAIR + Z * 12.28, Z, 1.62, .27, towel, 30, 8)
    d = V((0, -.80, .60)).normalized()
    p = CHAIR + V((0, -3.52, 10.30))
    rod(p - d * .3, p + d * .06, .80, navy, 28, .03)
    sticker(p + d * .066, d, 1.5, 1.5, badge, True)
    for s in (-1, 1):                                                        # a bow under the chin
        ball(CHAIR + V((s * .5, -1.98, 12.02)), (.46, .17, .27), orange, 12, 7)
    ball(CHAIR + V((0, -2.08, 12.02)), .2, orange, 10, 6)
    part('BH_CapeTop', 'chair', CHAIR + Z * 10)


def hands():
    """Rubber gloves. It isn't stupid."""
    for s, side in ((-1, 'L'), (1, 'R')):
        c = CHAIR + V((s * 4.02, -2.35, 7.34))
        g = lambda x, y, z: c + V((s * x, y, z))
        shapes = [(g(0, .05, .05), (.56, .55, .34))]
        for k in range(4):                                                   # fingers over the front edge
            x = (k - 1.5) * .29
            shapes += [(g(x, -.35, .10), g(x * 1.08, -.72, -.02), .19, .18), (g(x * 1.08, -.72, -.02), g(x * 1.08, -.80, -.42), .18, .16)]
        shapes += [(g(-.42, .02, .02), g(-.70, -.32, -.16), .2, .17)]
        soft(shapes, glove, .085, 5)
        d = (V((s * -.10, .80, .62))).normalized()
        p = c + d * .42 + Z * .1
        lat(p, d, [(0, .40), (.1, .47), (.62, .56), (.70, .62), (.80, .58), (.82, .40)], glove, 20)
        part('BH_Hand_' + side, 'live_hand_' + side, c)
        pts = [p + d * .6, p + d * 1.2 + Z * .1, CHAIR + V((s * 3.0, .1, 9.6))]
        pipe(catmull(pts, 6), .24, copper, 10, mod=lambda i, j: 1 + .16 * (i % 2))
        part('BH_Arm_' + side, 'chair', CHAIR + Z * 10)


def lock(p0, d, length, r, tile, bend, spin, flat=.72, n=8, k=11, curl=0.):
    """One thick strand, pointed, with an S in it."""
    u, v, w = frame(d)
    a, b = u * cos(spin) + v * sin(spin), v * cos(spin) - u * sin(spin)
    rows = []
    for j in range(k):
        t = j / (k - 1)
        q = float(interp(t, (0, .1, .28, .5, .72, .88, .96, 1), (.72, .92, 1, .86, .56, .28, .12, .012)))
        c = p0 + w * length * t + a * bend * sin(t * 4.6) * (.35 + .65 * t) + b * curl * t * t
        rows.append([c + (a * cos(tau * i / n) + b * flat * sin(tau * i / n)) * r * q for i in range(n)])
    join(rows, tile, n, True, True)
    return [p0 + w * length * t + a * bend * sin(t * 4.6) * (.35 + .65 * t) + b * curl * t * t for t in [j / 20 for j in range(21)]]


def interp(t, xs, ys):
    for (a, p), (b, q) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if t <= b: return p + (q - p) * (t - a) / (b - a)
    return ys[-1]


def hair_weights(i):
    root, d, length = tuft(i)

    def weights(p):
        t = (p - root).dot(d) / length
        names = ['hair_%d_%d' % (i, k) for k in (1, 2, 3)]
        soft_ = .13
        b = max(0, min(1, (t - JOINTS[1] + soft_) / (2 * soft_)))
        c = max(0, min(1, (t - JOINTS[2] + soft_) / (2 * soft_)))
        return {names[0]: 1 - b, names[1]: b * (1 - c), names[2]: b * c}
    return weights


def hair():
    """9000 volts and a lot of shampoo."""
    rnd = random.Random(17)
    for i in range(len(TUFTS)):
        root, d, length = tuft(i)
        u, v, w = frame(d)
        low = TUFTS[i][1] < 20
        main = lock(root - d * .5, d, length + .5, 1.36 if not low else 1.18, hair_ if i % 2 else hair2, .55, rnd.uniform(0, tau), k=13)
        ends = [main[-1]]
        many = 6
        for k in range(many):
            a = tau * (k + rnd.uniform(-.2, .2)) / many
            side = u * cos(a) + v * sin(a)
            lean = rnd.uniform(13, 25)
            e = (d * cos(radians(lean)) + side * sin(radians(lean))).normalized()
            if low and e.z < -.12: e = V((e.x, e.y, -.12)).normalized()
            if i in (3, 8) and e.z < .74: e = V((e.x, e.y * .45, max(e.z, .74))).normalized()          # nothing hangs in its eyes
            tile = (hair_, hair2, hair_)[(k + i) % 3]
            ends.append(lock(root + side * .75 - d * .4, e, length * rnd.uniform(.52, .86), rnd.uniform(.74, 1.0), tile, rnd.uniform(.25, .5), rnd.uniform(0, tau))[-1])
        if i % 2 == 0:                                                       # hair that has already turned into lightning
            a = rnd.uniform(0, tau)
            e = (d + (u * cos(a) + v * sin(a)) * .22).normalized()
            p, across = root + e * .6, (u * sin(a) - v * cos(a))
            bends = 6
            pts = [p + e * length * .98 * t + across * (0 if t in (0, 1) else (.62 if k % 2 else -.62) * (1 - .45 * t)) for k, t in enumerate([j / bends for j in range(bends + 1)])]
            pipe(pts, [.40, .42, .38, .33, .27, .19, .02], zap, 6)
        if i in (0, 3, 5, 6, 8, 10, 13):                                     # its own copper hair, somewhere in there
            a = rnd.uniform(0, tau)
            e = (d - (u * cos(a) + v * sin(a)) * .30).normalized()
            across = e.cross(d).normalized()
            pts = [root + e * length * .9 * t + across * q for t, q in ((.05, 0), (.4, 0), (.52, .5), (.64, -.42), (.78, .36), (1, 0))]
            pipe(pts, [.22, .21, .2, .18, .16, .13], copper, 7)
            ball(pts[-1], .50, plasma, 14, 9)
            ends.append(pts[-1])
        ends.sort(key=lambda p: rnd.random())
        for a, b in zip(ends[:3], ends[1:3]): zigzag(a - d * .4, b - d * .4, .055, arc, 6, .42, rnd, 4, .8)
        part('BH_Hair_%d' % i, 'hair_%d_1' % i, root, 60, hair_weights(i))
    for k in range(26):                                                      # short tufts hide where the big ones begin
        az = 360 * k * .381966 % 360
        el = 78 - 74 * (k / 25) ** .8
        if (az < 66 or az > 294) and el < 60: el = 60 + (k % 3) * 5
        d = toward(az, el)
        lock(CROWN + V((d.x * 2.6, d.y * 2.6, d.z * 1.65)), (d + Z * .25).normalized(), rnd.uniform(2.1, 3.3), rnd.uniform(.84, 1.08), hair_ if k % 3 else hair2, .2, rnd.uniform(0, tau), k=8)
    part('BH_HairRoots', 'live_head', CROWN, 60)


def stuck():
    """Everything that wasn't nailed down sticks to it."""
    def at(i, t, side, off):
        """A spot on a tuft: how far along it, and pushed out towards a direction."""
        root, d, length = tuft(i)
        s = V(side)
        s = (s - d * s.dot(d)).normalized()
        return root + d * length * t + s * off, d, s

    def follow(name, i, joint, p):
        part(name, 'hair_%d_%d' % (i, joint), p)

    # a comb that gave up. Three teeth are missing
    p, d, s = at(3, .56, F, 1.35)
    u = (d * .55 + X * .8).normalized()
    v = s.cross(u).normalized()
    slab(p, u, v, s, rect(4.4, .8, .3, 4), .34, comb, .08, True)
    for k in range(17):
        if k in (5, 6, 11): continue
        q = p + u * (k - 8) * .245 - v * .3
        L = .55 if k == 10 else 1.45
        beam(q, q - v * L, (.13, .22), comb, .03)
    follow('BH_Comb', 3, 2, p)
    # a sock. Nobody knows whose
    p, d, s = at(8, .62, F, 1.15)
    pts = catmull([p + V((-.15, 0, 1.25)), p + V((-.1, -.1, .4)), p + V((0, -.12, -.45)), p + V((.45, -.12, -1.0)), p + V((1.15, -.05, -1.15))], 4)
    pipe(pts, [.50, .50, .50, .48, .47, .46, .46, .47, .50, .54, .56, .55, .52, .50, .47, .40, .16], sock, 14, flat=.62, up=F)
    follow('BH_Sock', 8, 2, p)
    # a beach ball
    p, d, s = at(4, .60, F, 1.95)
    ball(p, 1.25, ball_, 24, 12, (X, V((0, .8, .6)), V((0, -.6, .8))))
    follow('BH_BeachBall', 4, 2, p)
    # curlers
    for i, t, side in ((7, .40, F), (9, .46, F), (2, .55, F), (14, .5, F + Z), (0, .42, F)):
        p, d, s = at(i, t, side, 1.0)
        w = d.cross(s).normalized()
        lat(p - w * .8, w, [(0, .30), (0, .44), (.1, .5), (1.5, .5), (1.6, .44), (1.6, .30)], pink, 16)
        for k in range(8):
            q = s * cos(tau * k / 8) + w.cross(s) * sin(tau * k / 8)
            box(p + q * .52, (.08, 1.3, .1), towel, .02, (q.cross(w), w, q))
        follow('BH_Curler_%d' % i, i, 2, p)
    # a seagull who only wanted to sit down for a moment
    p, d, s = at(0, .70, F, 1.5)
    g = lambda x, y, z: p + V((x, y, z)) * 1.12
    ball(p, (.80, 1.0, .74), feather, 18, 10)
    ball(g(0, -.72, .78), (.52, .52, .54), feather, 16, 10)
    lat(g(0, -1.12, .72), V((0, -1, -.18)), [(0, .19), (.2, .2), (.55, .1), (.68, .02)], orange, 10)
    for k in (-1, 1):
        ball(g(k * .24, -1.08, .98), (.22, .13, .24), white, 12, 8)
        ball(g(k * .22, -1.19, .98), (.07, .05, .07), rub, 8, 5)
        e = V((k, .1, .55)).normalized()                                    # wings out
        for q in range(4): lock(g(k * .6, .05 - .18 * q, .1), (e + V((0, .35 * q, -.28 * q))).normalized(), 1.7 - .2 * q, .24, feather, .05, 0, .45, 6, 6)
        rod(g(k * .22, -.1, -.6), g(k * .26, -.25, -1.05), .055, orange, 6)
    rnd = random.Random(5)
    for k in range(20):
        e = toward(360 * k * .381966, 74 - 62 * (k / 19) ** .9)
        if e.y < -.55 and e.z < .8: continue
        lock(g(0, -.70, .82) + e * .42, e, rnd.uniform(.55, .85), .13, feather, .03, 0, .8, 5, 5)
    follow('BH_Seagull', 0, 3, p)


def lids():
    """Closed lids, only there when it is knocked out."""
    space(LIVE_HEAD)
    for name, c, nr, r in (('L', V((-1.06, -1.86, 11.77)), V((-.20, -1, .20)).normalized(), .74), ('R', V((.92, -1.80, 11.97)), V((.16, -1, .24)).normalized(), .97)):
        u = Z.cross(nr).normalized()
        v = nr.cross(u)
        rows = []
        for j in range(8):
            t = radians(4 + 85 * j / 7)
            rows.append([c + (u * cos(tau * i / 28) + v * sin(tau * i / 28)) * r * 1.07 * cos(t) + nr * r * 1.16 * sin(t) for i in range(28)])
        join(rows, lidgold, 28, True, True)
        s = r / .8
        pipe([c + u * x * s + v * (-.24 + .28 * x * x) * s + nr * (r * 1.17 * sqrt(max(.02, 1 - ((x * s) ** 2 + .04 * s * s) / (r * 1.07) ** 2)) + .015) for x in [-.60 + 1.2 * k / 12 for k in range(13)]], .06, navy, 6)
        part('BH_LiveClosed_' + name, 'live_closed', c)
    space()


# ---------------------------------------------------------------- between them

SIGN = V((0, 2.75, 7.45))
POLES = (-3.95, 3.95)


def sign():
    """It used to say GOOD."""
    w, h = 8.7, 4.35
    slab(SIGN, X, Z, Y, rect(w, h, .5, 4), .5, navy, .08, True)
    slab(SIGN + F * .22, X, Z, Y, rect(w - .3, h - .3, .4, 4), .14, cream, .03, True)
    slab(SIGN + F * .27, X, Z, Y, rect(w - .85, h - .85, .3, 4), .14, violet, .03, True)
    y = SIGN.y - .35
    letters('HAIR DAY', (0, y - .16, SIGN.z - .95), 1.42, .34, (yellow, red), -1, 7.0)
    # the old word, crossed out
    letters('GOOD', (-1.98, y - .08, SIGN.z + .98), .98, .16, (steel, navy), -1, 2.7, 0)
    for a, b in (((-3.55, .46), (-.42, 1.52)), ((-3.5, 1.56), (-.48, .42))):
        pipe([V((a[0] + (b[0] - a[0]) * t, y - .24, SIGN.z + a[1] + (b[1] - a[1]) * t + .05 * sin(t * 9))) for t in [k / 8 for k in range(9)]], [.05, .11, .13, .13, .12, .13, .12, .1, .04], red, 6, flat=.6, up=F)
    # and the right one, on a plank
    a = radians(5)
    u, v = X * cos(a) + Z * sin(a), Z * cos(a) - X * sin(a)
    p = V((1.95, y - .22, SIGN.z + 1.05))
    slab(p, u, v, F, rect(4.0, 1.95, .1, 2), .2, wood, .04)
    letters('BAD', p + F * .24, 1.55, .3, (cream, red), -1, 3.45, 5)
    for s in (-1, 1):
        for t in (-1, 1): bolt(p + u * s * 1.86 + v * t * .82 + F * .1, F, .1, steel)
    # bulbs
    for k in range(38):
        t = k / 38
        edge = [V((x, 0, z)) for x, z in rect(w - .42, h - .42, .42, 5)]
        total = [0]
        for i in range(len(edge)): total.append(total[-1] + (edge[(i + 1) % len(edge)] - edge[i]).length)
        q = t * total[-1]
        i = max(j for j in range(len(edge)) if total[j] <= q)
        at = edge[i].lerp(edge[(i + 1) % len(edge)], (q - total[i]) / (total[i + 1] - total[i]))
        ball(V((at.x, SIGN.y - .36, SIGN.z + at.z)), .13, bulb if k % 2 else pinkbulb, 8, 4)
    slab(SIGN + Y * .27, X, Z, Y, rect(w - .5, h - .5, .3, 4), .06, cream, .02, True)
    picture(SIGN + Y * .315, -X, Z, w - .75, h - .75, refunds)
    # scissors on top would have been too sharp. A lamp for each end instead
    for x in POLES:
        lat((x, SIGN.y, SIGN.z + h / 2 - .05), Z, [(0, .42), (.12, .46), (.2, .3)], brass, 18)
        ball((x, SIGN.y, SIGN.z + h / 2 + .46), .36, pinkbulb, 16, 10)
    part('BH_Sign', 'root')


def poles():
    """Barber poles hold the sign."""
    top = SIGN.z - 4.35 / 2
    for x, side in zip(POLES, 'LR'):
        c = V((x, SIGN.y, 0))
        lat(c, Z, [(-.6, .8), (.12, .8), (.2, .74), (.55, .7), (.66, .58), (.78, .58)], navy, 24, True, lambda i, j: brass if j > 2 else navy)
        lat(c, Z, [(top - .62, .56), (top - .5, .62), (top - .2, .62), (top + .02, .5)], brass, 24)
        part('BH_Pole_' + side, 'root')
        n, k = 24, 26
        z0, z1 = .76, top - .6
        rows = [[c + polar(tau * i / n + j * tau * 1.25 / k) * .46 + Z * (z0 + (z1 - z0) * j / k) for i in range(n)] for j in range(k + 1)]
        join(rows, white, n, True, False, False, lambda i, j: (red, red, white, white, blue, blue, white, white)[i % 8])
        part('BH_Stripes_' + side, 'pole_' + side, c)


PLUG = LIVE_HEAD @ V((-3.0, .15, 11.37))                                       # on the ear that looks at the hair dryer


def cable_weights(p):
    """The last bit follows its head."""
    t = max(0, min(1, (p.z - 10.2) / 3.6)) if p.x > 1 else 0
    return {'root': 1 - t, 'live_head': t}


def cable_():
    """He is plugged into the one whose hair he is drying. It powers him, he charges it."""
    a = V((-9, 0, 0)) + V((1.9, 1.7, 4.75))
    top = SIGN.z + 4.35 / 2 + .1
    pts = [a, a + V((.7, .8, -.15)), V((-5.6, 3.3, 5.2)), V((-4.9, 3.5, 7.6)), V((-4.45, 3.1, top + .15)), V((-3.95, 2.75, top + .28)), V((-2.4, 2.72, top + .05)), V((-.6, 2.72, top + .20)),
           V((1.4, 2.72, top + .04)), V((3.3, 2.72, top + .2)), V((3.95, 2.7, top + .4)), V((4.3, 2.3, top + .2)), V((4.35, 1.5, top + .1)), V((4.0, .9, 11.4)), V((3.0, .5, 13.2)), V((2.75, .28, 14.8)), PLUG + V((-1.75, 0, 0))]
    pipe(catmull(pts, 6), .17, cable, 8)
    part('BH_Cable', 'root', (0, 0, 0), 60, cable_weights)
    # the plug
    p = PLUG
    lat(p + X * .5, -X, [(0, .92), (.18, .98), (.5, .98), (.56, .84)], cream, 28)
    lat(p + X * -.02, -X, [(0, .78), (.12, .82), (.9, .74), (1.15, .5), (1.3, .34), (1.7, .28), (1.75, .16)], cable, 24, True, lambda i, j: navy if j > 2 else orange)
    ring(p - X * .3, X, .80, .06, navy, 24, 6)
    part('BH_Plug', 'live_head', p)
    rod(a - V((.5, .5, 0)), a + V((.1, .1, 0)), .3, navy, 14, .05)
    part('BH_Socket', 'root', a)


def label(c, r, z0, z1, tile, n=32):
    """A printed sleeve. The picture goes around once."""
    base = len(G.vs)
    G.vs.extend([c + V((r * sin(tau * i / n), -r * cos(tau * i / n), z)) for z in (z0, z1) for i in range(n)])
    for i in range(n):
        q = (i + 1) % n
        face([base + i, base + q, base + n + q, base + n + i], tile, [((i / n + .28125) % 1, 0), ((i / n + .28125) % 1 + 1 / n, 0), ((i / n + .28125) % 1 + 1 / n, 1), ((i / n + .28125) % 1, 1)])


def ground():
    """What a salon needs."""
    # shampoo and hair spray, for customers of this size
    c = V((14.15, -2.6, 0))
    lat(c, Z, [(-.2, .92), (.06, .98), (.2, 1.0), (2.5, 1.0), (2.85, .84), (3.0, .5), (3.05, .5)], violet, 32)
    label(c, 1.015, .25, 2.45, voltume)
    lat(c, Z, [(3.02, .56), (3.4, .56), (3.46, .48)], yellow, 20)
    lat(c, Z, [(3.42, .2), (3.85, .2)], yellow, 12)
    box(c + V((-.32, -.1, 3.95)), (1.15, .42, .3), yellow, .08, radius=.14)
    c = V((13.75, -.2, 0))
    lat(c, Z, [(-.2, .66), (.05, .72), (.2, .72), (3.3, .72), (3.42, .62), (3.62, .5)], steel, 28)
    label(c, .735, .25, 3.2, hold)
    lat(c, Z, [(3.55, .52), (4.1, .5), (4.3, .34), (4.36, .05)], red, 20)
    # comb jar, in blue stuff nobody should drink
    c = V((-13.7, 2.9, 0))
    lat(c, Z, [(-.2, .9), (.1, .95), (.3, .95), (.36, .8), (1.9, .8), (2.0, .9), (2.12, .9)], blue, 28, True, lambda i, j: steel if j < 3 or j > 3 else blue)
    for k, (m, x, a) in enumerate(((pink, -.3, -9), (comb, .12, 5), (yellow, .42, 13))):
        u = V((sin(radians(a)), 0, cos(radians(a))))
        p = c + V((x, .1 * k - .1, 1.9))
        slab(p + u * .75, X * u.z - Z * u.x, F, u, rect(.42, .12, .05, 2), 1.7, m, .03)
        for q in range(8): box(p + u * (.15 + .18 * q) + (X * u.z - Z * u.x) * .34, (.36, .1, .08), m, 0, (X * u.z - Z * u.x, F, u))
    part('BH_Bottles', 'root')
    # the price list, with proof
    c = V((-13.6, -3.7, 0))
    lean = radians(12)
    for s in (-1, 1):
        n = V((0, s * cos(lean), sin(lean)))
        v = V((0, -s * sin(lean), cos(lean)))
        u = v.cross(n).normalized()
        p = c + V((0, s * .62, 1.72))
        slab(p, u, v, n, rect(3.0, 3.5, .1, 2), .16, wood, .03)
        if s < 0: picture(p + n * .09, u, v, 2.85, 3.35, prices)
        else:
            picture(p + n * .09 + u * -.73, u, v, 1.38, 1.9, before)
            picture(p + n * .09 + u * .73, u, v, 1.38, 1.9, after)
    part('BH_Board', 'root')
    # and what you get for it
    c = V((-14.2, -.9, 0))
    lat(c, Z, [(-.3, .55), (.12, .55), (.2, .3)], navy, 18)
    rod(c, c + Z * 8.0, .13, steel, 10)
    ball(c + Z * 8.1, .24, pinkbulb, 12, 8)
    for k, m in enumerate((after, before)):
        p = c + V((0, -.2, 4.65 + 2.2 * k))
        box(p, (2.1, .14, 2.05), navy, .04, radius=.1)
        picture(p + F * .076, X, Z, 1.98, 1.93, m)
    part('BH_Poster', 'root')


# ---------------------------------------------------------------- what comes and goes

def wind():
    """The hot air on its way to the customer. It turns around the line from him to it."""
    L = 9.0
    for k in range(5):
        r0, spin = (1.0, 1.9, 2.7, 1.5, 2.4)[k], tau * k / 5
        t0, t1 = ((0, .55), (.12, .8), (.05, .62), (.42, 1), (.5, .96))[k]
        pts, rad = [], []
        for j in range(25):
            t = t0 + (t1 - t0) * j / 24
            a = spin + 3.6 * t
            pts.append(MOUTH + X * L * t + (Y * cos(a) + Z * sin(a)) * r0 * (1 - .12 * t))
            rad.append(.02 + .30 * sin(pi * j / 24) ** .8)
        pipe(pts, rad, white, 6, flat=.28)
    o = part('BH_Wind', 'fx_wind', MOUTH, 60)
    o.data.materials.clear()
    o.data.materials.append(AIR[0])


def bolts():
    """The moment it all comes out."""
    rnd = random.Random(8)
    ways = [(-44, -44, 19), (50, -46, 18), (62, -24, 17), (-66, -20, 18), (95, -14, 15), (-95, -8, 15), (0, 8, 13), (-38, 22, 14), (40, 26, 14), (130, 10, 13), (-130, 12, 13), (75, 42, 13), (-72, 46, 13), (180, 30, 12)]
    for k, (az, el, L) in enumerate(ways):
        d = toward(az, el)
        a = BURST + V((d.x * 4.2, d.y * 2 + 1.2, d.z * 1.5 - .5))
        end = a + d * L
        if end.z < .3: end = a + d * L * (a.z - .3) / (a.z - end.z)
        pts = zigzag(a, end, .34, spark if k % 3 else arc, 9, 1.35, rnd, 6, .3)
        for q in (3, 5, 7):
            w = (d + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.4, .8)))).normalized()
            zigzag(pts[q], pts[q] + w * rnd.uniform(2, 4), .15, arc if k % 3 else spark, 4, .6, rnd, 5, .2)
    part('BH_Bolts', 'fx_bolts', BURST, 60)


def build():
    materials()
    start()
    borrow('giant-fan', GUSTO_PARTS, GUSTO)
    borrow('giant-fan', DRYER_PARTS, DRYER @ Matrix.Translation(-FAN))
    borrow('giant-fan', FACE_PARTS, FACE)
    borrow('lightning-tower', LIVE_PARTS, LIVE)
    borrow('lightning-tower', LIVE_HEAD_PARTS, LIVE_HEAD)
    split_face()
    for s in 'LR': PARTS['LW_Brow_' + s][0].location += V((0, -.34, .10))                              # out of its own hair
    for make in (dryer, chair, cape, hands, hair, stuck, lids, sign, poles, cable_, ground, wind, bolts): make()
    return PARTS


# names that are both a paint and something here
cape_, hair_, ball_, spark = T['cape'], T['hair'], T['ball'], T['bolt']
