import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
cos, sin, pi = math.cos, math.sin, math.pi

FX, RX = 1.18, -1.12          # axles
FR, RR = .47, .56             # tyre radii
FW, RW = .38, .50             # tyre widths
FY, RY = .95, .98             # half track

ORANGE = (.90, .095, .004)
CREAM = (.86, .72, .50)
TEAL = (.004, .235, .245)
YELLOW = (.95, .50, .02)


def livery(t, color):
    """Cream bonnet stripes and a teal wave running along the lower body."""
    x, y, z = t.xyz()
    ay = t.math('ABSOLUTE', y)
    s1 = t.math('MULTIPLY', t.math('GREATER_THAN', ay, .045), t.math('LESS_THAN', ay, .15))
    s2 = t.math('MULTIPLY', t.math('GREATER_THAN', ay, .172), t.math('LESS_THAN', ay, .19))
    top = t.math('GREATER_THAN', z, .80)
    stripe = t.math('MULTIPLY', t.math('MAXIMUM', s1, s2), top)
    # pointed wave crests: |sin| gives cusps, the skew makes them lean forward
    ph = t.math('ADD', t.math('MULTIPLY', x, 7.5), t.math('MULTIPLY', z, 6.0))
    w = t.math('ABSOLUTE', t.math('SINE', ph))
    edge = t.math('ADD', .50, t.math('MULTIPLY', t.math('SUBTRACT', 1, w), .115))
    side = t.math('GREATER_THAN', ay, .30)
    teal = t.math('MULTIPLY', t.math('LESS_THAN', z, edge), side)
    foam = t.math('MULTIPLY', t.math('LESS_THAN', z, t.math('ADD', edge, .022)), side)
    c = t.mix(stripe, color, CREAM)
    c = t.mix(foam, c, (.9, .85, .72))
    return t.mix(teal, c, TEAL)


def fender_livery(t, color):
    """Cream band with teal pinstripes running over the arch."""
    x, y, z = t.xyz()
    off = t.math('ABSOLUTE', t.math('SUBTRACT', t.math('ABSOLUTE', y), t.mixf(t.math('GREATER_THAN', x, 0), .985, .955)))
    c = t.mix(t.math('LESS_THAN', off, .062), color, CREAM)
    pin = t.math('MULTIPLY', t.math('GREATER_THAN', off, .076), t.math('LESS_THAN', off, .090))
    return t.mix(pin, c, TEAL)


def materials():
    M = MATS
    M['body'] = paint('Body paint', ORANGE, livery)
    M['orange'] = paint('Orange paint', ORANGE)
    M['fender'] = paint('Fender paint', ORANGE, fender_livery)
    M['cream'] = paint('Cream paint', CREAM, dusty=.65)
    M['teal'] = paint('Teal paint', TEAL)
    M['yellow'] = paint('Yellow paint', YELLOW, dusty=.5)
    M['steel'] = metal('Steel', (.58, .57, .55), .32)
    M['alu'] = metal('Cast aluminium', (.62, .61, .58), .46, dusty=.35)
    M['chrome'] = metal('Chrome', (.85, .84, .82), .12, dusty=.3, grime=.25)
    M['dark'] = metal('Dark metal', (.075, .078, .085), .42)
    M['gold'] = metal('Brass', (.80, .48, .14), .24, dusty=.2, grime=.35)
    M['black'] = plain('Black plastic', (.018, .018, .02), .5, bump=.15)
    M['void'] = plain('Dark void', (.004, .004, .005), .9, dusty=0)
    M['web'] = plain('Strap webbing', (.60, .045, .03), .85, bump=.5, scale=260)
    M['webdark'] = plain('Harness webbing', (.02, .02, .025), .85, bump=.5, scale=260)
    M['rope'] = plain('Rope', (.62, .43, .22), .95, bump=.8, scale=120)
    M['red'] = plain('Red rubber', (.62, .02, .012), .4)
    M['white'] = plain('White vinyl', (.82, .78, .68), .45, bump=.1)
    M['duck'] = plain('Duck rubber', (1.0, .50, .012), .28, dusty=.05, sss=.15)
    M['beak'] = plain('Beak', (.90, .13, .01), .35, dusty=0)
    M['eyeblack'] = plain('Eye black', (.005, .005, .006), .12, dusty=0)
    M['cooler'] = plain('Cooler shell', (.012, .27, .34), .38, bump=.25, scale=150)
    M['hose'] = plain('Rubber hose', (.02, .02, .022), .6)
    M['belt'] = plain('Belt', (.015, .015, .016), .8)

    t = NT('Tyre rubber')
    n = t.noise(45, 6, .7)
    d = t.step(t.noise(4.5, 8, .7), .40, .72)
    # tread faces get sandier than the sidewall
    y = t.math('ABSOLUTE', t.xyz(t.obj())[1])
    worn = t.math('MULTIPLY', d, t.mixf(t.step(y, .12, .2), .85, .40))
    t.set(color=t.mix(worn, t.mix(n, (.013, .013, .014), (.038, .036, .034)), (.33, .22, .12)), rough=.82)
    t.bump(n, .25, .004)
    M['rubber'] = t.m

    t = NT('Seat vinyl')
    n = t.noise(190, 3)
    fade = t.step(t.noise(3, 5), .35, .7)
    t.set(color=t.mix(fade, (.70, .54, .34), (.86, .74, .54)), rough=.52, sheen=.15)
    t.bump(n, .22, .003)
    M['vinyl'] = t.m

    t = NT('Headlight glass')
    t.set(color=(.97, .98, 1), rough=.02, trans=1.0, ior=1.45)
    M['glass'] = t.m
    t = NT('Bulb')
    t.set(color=(1, .82, .5), emit=(1, .66, .28), power=9)
    M['bulb'] = t.m
    t = NT('Amber lens')
    t.set(color=(1, .40, .015), rough=.12, trans=.35, emit=(1, .30, .01), power=.7, coat=1)
    M['amber'] = t.m
    t = NT('Red lens')
    t.set(color=(.75, .008, .005), rough=.12, trans=.25, emit=(1, .012, .004), power=1.6, coat=1)
    M['redlens'] = t.m

    t = NT('Heat-tinted exhaust')
    u = t.add('ShaderNodeTexCoord').outputs['Object']
    z = t.xyz(u)[2]
    nz = t.math('ADD', z, t.math('MULTIPLY', t.math('SUBTRACT', t.noise(9, 5), .5), .12))
    r = t.add('ShaderNodeValToRGB')
    t.l.new(t.step(nz, 0, .62), r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0, (.50, .48, .45, 1)
    e[1].position, e[1].color = 1, (.05, .11, .34, 1)
    for p, c in ((.45, (.62, .42, .20, 1)), (.68, (.45, .13, .16, 1)), (.82, (.18, .06, .32, 1))):
        k = e.new(p)
        k.color = c
    t.set(color=r.outputs[0], metal=1, rough=t.mixf(t.noise(18, 6), .14, .42))
    M['heat'] = t.m

    t = NT('Surfboard')
    p = t.obj()
    x, y, z = t.xyz(p)
    ay = t.math('ABSOLUTE', y)
    c = t.mix(t.step(x, -.9, .9), (.93, .80, .56), (.97, .88, .68))
    # diagonal sunset bands
    q = t.math('ADD', x, t.math('MULTIPLY', ay, .55))
    for lo, hi, col in ((.28, .46, (.90, .13, .02)), (.46, .60, (.96, .42, .03)), (.60, .70, (.012, .33, .33)), (-.62, -.52, (.012, .33, .33)), (-.52, -.40, (.90, .13, .02))):
        c = t.mix(t.math('MULTIPLY', t.math('GREATER_THAN', q, lo), t.math('LESS_THAN', q, hi)), c, col)
    c = t.mix(t.math('LESS_THAN', ay, .006), c, (.20, .09, .035))
    c = t.mix(t.step(t.noise(11, 8, .75), .60, .72), c, (.55, .42, .27))
    t.set(color=c, rough=t.mixf(t.noise(8, 6), .12, .40), coat=1, coat_rough=.05)
    M['board'] = t.m

    t = NT('Lifebuoy')
    x, y, z = t.xyz(t.obj())
    a = t.math('ARCTAN2', y, x)
    f = t.math('GREATER_THAN', t.math('SINE', t.math('MULTIPLY', t.math('ADD', a, .39), 4)), 0)
    n = t.noise(90, 4)
    t.set(color=t.mix(t.math('MULTIPLY', t.dust(.6, 2.2), 1), t.mix(f, (.85, .80, .70), (.74, .04, .015)), SAND), rough=.55)
    t.bump(n, .2, .003)
    M['buoy'] = t.m

    t = NT('Gauge face')
    x, y, z = t.xyz(t.obj())
    a = t.math('ARCTAN2', y, x)
    rr = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', x, x), t.math('MULTIPLY', y, y)))
    tick = t.math('MULTIPLY', t.math('GREATER_THAN', t.math('SINE', t.math('MULTIPLY', a, 20)), .55), t.math('GREATER_THAN', rr, .032))
    t.set(color=t.mix(tick, (.90, .82, .64), (.03, .03, .03)), rough=.35)
    M['gauge'] = t.m


# ==================================================================== wheels
def wheel(name, R, W, rr):
    """Wheel around the Y axis at the origin; +Y is the outside."""
    before = set(lib.COL.objects)
    ax = dict(a=(0, 0, 0), b=(0, 1, 0))
    h = W / 2
    sw = R - rr                          # sidewall height
    prof = [(rr - .01, -h * .70), (rr + .02, -h * .84), (rr + sw * .30, -h * 1.0), (rr + sw * .55, -h * 1.02), (rr + sw * .78, -h * .95),
            (R - .055, -h * .80), (R - .040, -h * .45), (R - .036, 0)]
    prof = prof + [(r, -y) for r, y in reversed(prof[:-1])]
    lathe(name + ' carcass', prof, 'rubber', 72, sharp=180, **ax)
    for s in (-1, 1):                    # sidewall rings
        for f, th in ((.36, .009), (.66, .007)):
            r0 = rr + sw * f
            lathe(name + ' sidewall ring', [(r0 - th * 1.6, s * h * .985), (r0 - th * .7, s * (h * 1.0 + th)), (r0 + th * .7, s * (h * 1.0 + th)), (r0 + th * 1.6, s * h * .985)], 'rubber', 64, sharp=60, **ax)
    # chunky paddle tread: alternating V-shaped centre lugs plus shoulder lugs that wrap the edge
    n = 17 if R < .5 else 19
    bm = bmesh.new()

    def lug(pts2, r0, r1, shrink=.80):
        """pts2: (arc length, y) outline of the lug's foot."""
        cx = sum(p[0] for p in pts2) / len(pts2)
        cy = sum(p[1] for p in pts2) / len(pts2)
        lo, hi = [], []
        for u, y in pts2:
            drop = .055 * (abs(y) / h) ** 4
            th = u / R
            lo.append(bm.verts.new(((r0 - drop) * cos(th), y, (r0 - drop) * sin(th))))
            u2, y2 = cx + (u - cx) * shrink, cy + (y - cy) * shrink
            drop2 = .050 * (abs(y2) / h) ** 4
            th = u2 / R
            hi.append(bm.verts.new(((r1 - drop2) * cos(th), y2, (r1 - drop2) * sin(th))))
        k = len(pts2)
        bm.faces.new(hi)
        for i in range(k):
            bm.faces.new((lo[i], lo[(i + 1) % k], hi[(i + 1) % k], hi[i]))

    pitch = TAU * R / n
    for i in range(n):
        for s in (-1, 1):
            u = (i + (.25 if s > 0 else -.25)) * pitch
            q = pitch * .30
            lug([(u - q, s * h * .04), (u + q * .8, s * h * .04), (u + q * 1.7, s * h * .56), (u - q * .1, s * h * .56)], R - .06, R)
            v = u + pitch * .5
            lug([(v - q * 1.15, s * h * .62), (v + q * 1.0, s * h * .62), (v + q * 1.0, s * h * 1.04), (v - q * 1.15, s * h * 1.04)], R - .085, R - .004, .84)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + ' tread')
    bm.to_mesh(me)
    bm.free()
    bevel(link(me, name + ' tread', 'rubber'), .009, 1, 25)
    # rim barrel, deep dish
    d = h * .80
    lathe(name + ' rim', [(rr - .030, -d), (rr + .006, -d), (rr + .010, -d + .02), (rr - .010, -d + .03), (rr - .025, 0), (rr - .012, d - .05), (rr - .012, d - .01),
                          (rr - .035, d - .01), (rr - .045, d - .05), (rr - .05, 0), (rr - .05, -d + .02)], 'cream', 64, close=True, sharp=40, **ax)
    # beadlock ring
    lathe(name + ' beadlock', [(rr - .042, d - .012), (rr + .030, d - .012), (rr + .036, d - .004), (rr + .034, d + .012), (rr + .024, d + .020), (rr - .030, d + .020), (rr - .042, d + .010)],
          'teal', 64, close=True, sharp=40, **ax)
    for i in range(18):
        a = TAU * i / 18
        bolt(((rr - .002) * cos(a), d + .020, (rr - .002) * sin(a)), (0, 1, 0), .0085, 'steel')
    # five fat split spokes that dish inwards
    dish = h * .30
    lathe(name + ' dish', [(.03, dish - .075), (rr - .045, dish - .050), (rr - .045, dish - .062), (.03, dish - .087)], 'dark', 40, close=True, **ax)
    for i in range(5):
        a = TAU * i / 5 + .2
        ca, sa = cos(a), sin(a)
        for side in (-1, 1):
            vs = []
            for r, w0, w1, y in ((.045, .004, .044, dish + .030), (rr * .50, .010, .044, dish + .026), (rr * .80, .016, .058, dish + .034), (rr - .036, .024, .082, d - .012)):
                for w, yy in ((w0, y), (w1, y - .008), (w1, y - .046), (w0, y - .046)):
                    w *= side
                    vs.append((r * ca - w * sa, yy, r * sa + w * ca))
            fs = [(k * 4 + m, k * 4 + (m + 1) % 4, k * 4 + 4 + (m + 1) % 4, k * 4 + 4 + m) for k in range(3) for m in range(4)] + [(0, 1, 2, 3), (12, 13, 14, 15)]
            bevel(mesh(name + ' spoke', vs, fs, 'cream'), .007, 2, 30)
    cyl(name + ' hub', (0, dish - .05, 0), (0, dish + .045, 0), .072, 'dark')
    cyl(name + ' cap', (0, dish + .04, 0), (0, dish + .085, 0), .038, 'orange', .028, bv=.012)
    for i in range(5):
        a = TAU * i / 5 + .2 + pi / 5
        bolt((.056 * cos(a), dish + .044, .056 * sin(a)), (0, 1, 0), .009, 'chrome')
    cyl(name + ' brake disc', (0, -h * .20, 0), (0, -h * .20 + .018, 0), rr * .72, 'steel', seg=48)
    cyl(name + ' brake hub', (0, -h * .62, 0), (0, dish - .03, 0), .058, 'dark')
    # valve stem
    a = 1.1
    tube(name + ' valve', [((rr - .05) * cos(a), d - .03, (rr - .05) * sin(a)), ((rr - .08) * cos(a), d + .012, (rr - .08) * sin(a))], .005, 'gold')
    return join([o for o in lib.COL.objects if o not in before], name)


def wheels():
    for tag, R, W, rr, x, y in (('Front', FR, FW, .255, FX, FY), ('Rear', RR, RW, .295, RX, RY)):
        L = wheel(f'Wheel_{tag}_L', R, W, rr)
        rt = bpy.data.objects.new(f'Wheel_{tag}_R', L.data)
        lib.COL.objects.link(rt)
        steer = math.radians(16) if tag == 'Front' else 0
        L.location, L.rotation_euler = (x, y, R), (0, .3, steer)
        rt.location, rt.rotation_euler = (x, -y, R), (0, -.5, pi + steer)


# ====================================================================== body
def section(x, w, zb, zt, crown=.03, tuck=.86):
    """Half cross-section of a closed, bulbous panel, bottom centre to top centre."""
    h = zt - zb
    return [(x, y, z) for y, z in ((0, zb), (w * .55, zb), (w * tuck, zb + h * .06), (w * .985, zb + h * .28), (w, zb + h * .52),
                                   (w * .97, zb + h * .76), (w * .84, zt - h * .06), (w * .60, zt + crown * .35), (w * .30, zt + crown * .85), (0, zt + crown))]


def body():
    nose = loft('Bonnet', [section(*s) for s in (
        (.36, .60, .42, .985), (.52, .60, .41, .99), (.80, .595, .41, .985), (1.08, .58, .42, .955), (1.34, .555, .42, .90),
        (1.56, .52, .425, .845), (1.72, .455, .445, .785), (1.80, .365, .48, .735), (1.815, .22, .53, .68))], 'body', 2, cap1=True, crease_cols=())
    NB = bvh(nose)

    # cockpit tub, swooping down at the "doors"
    rows = []
    for x, w, zt in ((.44, .605, .965), (.30, .615, .93), (.12, .625, .80), (-.10, .63, .725), (-.32, .635, .735), (-.54, .64, .86), (-.70, .635, .99), (-.86, .61, 1.02)):
        zb = .40
        h = zt - zb
        rows.append([(x, 0, zb), (x, .42, zb), (x, w * .90, zb + .03), (x, w * .985, zb + .12), (x, w, zb + h * .55), (x, w * .985, zt - .045), (x, w * .955, zt - .006), (x, w * .915, zt + .004), (x, w * .885, zt - .02), (x, w * .872, zt - .08)])
    loft('Cockpit tub', rows, 'body', 2, thick=.022)
    tube('Tub rim trim L', [(r[7][0], r[7][1], r[7][2] + .008) for r in rows], .013, 'black')
    mirror(lib.COL.objects['Tub rim trim L'])
    # rear bulkhead and engine tray
    loft('Rear bulkhead', [[(-.80, 0, .42), (-.80, .35, .42), (-.80, .55, .50), (-.80, .57, .80), (-.80, .54, 1.0), (-.80, .3, 1.03), (-.80, 0, 1.04)],
                           [(-.86, 0, .42), (-.86, .35, .42), (-.86, .56, .50), (-.86, .58, .80), (-.86, .55, 1.0), (-.86, .3, 1.04), (-.86, 0, 1.05)]], 'dark', 1, cap0=True, cap1=True)

    # fenders
    def fender(name, cx, cz, r, a0, a1, y0, y1, kick0, kick1, n=14):
        rows = []
        for i in range(n):
            f = i / (n - 1)
            a = math.radians(a0 + (a1 - a0) * f)
            k = kick0 * max(0, 1 - f * 4) ** 2 + kick1 * max(0, 1 - (1 - f) * 4) ** 2
            nar = 1 - .16 * abs(2 * f - 1) ** 2.5
            pr = []
            for u, dr in ((0, -.120), (.02, -.012), (.10, .012), (.20, .016), (.25, .036), (.52, .046), (.79, .034), (.84, .010), (.93, .000), (.985, -.026), (1.0, -.062), (.985, -.080)):
                y = y0 + (y1 - y0) * u * nar
                rad = r + dr + k
                pr.append((cx + rad * cos(a), y, cz + rad * sin(a)))
            rows.append(pr)
        o = loft(name, rows, 'fender', 1, thick=.016)
        lip = [V(r_[10]) + V((0, .004, 0)) for r_ in rows]
        mirror(tube(name + ' lip', lip, .012, 'black'))
        B = bvh(o)
        for i in range(1, 16):
            a = math.radians(a0 + (a1 - a0) * i / 16)
            d = V((cos(a), 0, sin(a)))
            for s in (1, -1):
                hit = B.ray_cast(V((cx, s * (y0 + (y1 - y0) * .905 * (1 - .16 * abs(2 * i / 16 - 1) ** 2.5)), cz)) + d * (r + .4), -d)
                if hit[0]:
                    bolt(hit[0], hit[1], .0095, 'steel')
        return o
    FF = fender('Front fender', FX, FR, FR + .115, 38, 156, .52, 1.18, .085, .05)
    RF = fender('Rear fender', RX, RR, RR + .115, 22, 164, .56, 1.28, .03, .10)
    # twin tail lamps stand proud of the rear fenders
    B = bvh(RF)
    for s in (1, -1):
        for y, m, r in ((.87, 'redlens', 1.0), (1.04, 'amber', .82)):
            hit = B.ray_cast(V((-3, s * y, .98)), V((1, 0, 0)))
            p, nn = hit[0], (hit[1] + V((-1.2, 0, 0))).normalized()
            lathe('Tail lamp', [(0, -.05), (.062 * r, -.05), (.066 * r, .030), (.058 * r, .044), (.048 * r, .036), (0, .034)], 'chrome', 40, p, p + nn, 45)
            lathe('Tail lens', [(.049 * r, .034), (.040 * r, .058), (.020 * r, .070), (0, .072)], m, 36, p, p + nn, 180)

    # fender stays
    for x0, z0, x1, z1 in ((1.02, .86, .98, 1.03), (1.36, .80, 1.38, 1.01)):
        mirror(tube('Fender stay', [(x0, .40, z0), (x1, .72, z1)], .016, 'dark', smooth=False))

    def on_nose(y, z, off=0.0):
        hit = NB.ray_cast(V((3, y, z)), V((-1, 0, 0)))
        return hit[0] + hit[1] * off, hit[1]

    # ---- the grin
    HW = .315
    zu = lambda y: .625 + .115 * (abs(y) / HW) ** 2.2
    zl = lambda y: .505 + .225 * (abs(y) / HW) ** 2.0
    ys = [-HW + 2 * HW * i / 28 for i in range(29)]
    vs, fs = [], []
    for y in ys:
        for k in range(7):
            z = zl(y) + (zu(y) - zl(y)) * k / 6
            vs.append(on_nose(y, z, .004)[0])
    for i in range(28):
        for k in range(6):
            fs.append((i * 7 + k, i * 7 + k + 1, (i + 1) * 7 + k + 1, (i + 1) * 7 + k))
    mesh('Grin recess', vs, fs, 'void')
    ring = [on_nose(y, zu(y), .010)[0] for y in ys] + [on_nose(y, zl(y), .010)[0] for y in reversed(ys[1:-1])]
    tube('Grin surround', ring, .017, 'chrome', cyclic=True, smooth=False)

    def tooth(y0, y1, top):
        g = []
        for j in range(4):
            y = y0 + (y1 - y0) * j / 3
            a, b = zu(y), zl(y)
            m = b + (a - b) * .5
            lo, hi = (m + .004, a - .006) if top else (b + .006, m - .004)
            for k in range(4):
                g.append((y, lo + (hi - lo) * k / 3))
        fr = [on_nose(y, z, .020)[0] for y, z in g]
        bk = [on_nose(y, z, .002)[0] for y, z in g]
        F = [(j * 4 + k, j * 4 + k + 1, j * 4 + k + 5, j * 4 + k + 4) for j in range(3) for k in range(3)]
        rim = [0, 1, 2, 3, 7, 11, 15, 14, 13, 12, 8, 4]
        F += [tuple(16 + i for i in f) for f in F] + [(rim[i], rim[(i + 1) % 12], 16 + rim[(i + 1) % 12], 16 + rim[i]) for i in range(12)]
        bevel(mesh('Tooth', fr + bk, F, 'white'), .006, 3, 50)
    N = 8
    for i in range(N):
        a = -HW * .80 + 1.6 * HW * i / N
        b = a + 1.6 * HW / N
        if i != 5:                                   # one knocked-out tooth
            tooth(a + .004, b - .004, True)
        tooth(a + .004, b - .004, False)

    # ---- bonnet hardware
    TOP = lambda x, y: NB.ray_cast(V((x, y, 3)), V((0, 0, -1)))
    seam = [TOP(.62, -.50 + i * .05) for i in range(21)]
    tube('Bonnet seam', [h[0] - h[1] * .002 for h in seam if h[0]], .0055, 'void')
    for s in (1, -1):
        for x in (.70, 1.42):
            h = TOP(x, s * .33)
            q = h[1].to_track_quat('Z', 'X').to_euler()
            box('Latch base', h[0] + h[1] * .006, (.085, .036, .012), 'steel', q, .004)
            box('Latch handle', h[0] + h[1] * .020, (.060, .020, .012), 'black', q, .005)
        for i in range(6):                            # louvres
            h = TOP(.76 + i * .055, s * .43)
            if h[0]:
                e = h[1].to_track_quat('Z', 'X').to_euler()
                ell('Louvre', h[0] - h[1] * .003, (.018, .055, .013), 'body', e, 20)
                ell('Louvre slot', h[0] + V((.012, 0, -.001)), (.010, .046, .008), 'void', e, 16)
        for x in (.47, .54):
            for y in (.12, .30, .46):
                h = TOP(x, s * y)
                bolt(h[0], h[1], .0085)
    # fuel filler
    h = TOP(1.02, .30)
    lathe('Fuel cap', [(0, .034), (.030, .034), (.036, .030), (.038, .012), (.050, .010), (.052, 0), (0, 0)], 'chrome', 40, h[0] - h[1] * .002, h[0] + h[1])

    TB = bvh(lib.COL.objects['Cockpit tub'])
    for s in (1, -1):
        for i in range(3):
            hit = TB.ray_cast(V((.27 - i * .075, s * 2, .715 - i * .012)), V((0, -s, 0)))
            e = (hit[1].to_track_quat('Z', 'Y') @ Euler((0, 0, s * .22)).to_quaternion()).to_euler()
            ell('Gill rim', hit[0], (.021, .074 - i * .008, .010), 'cream', e, 24)
            ell('Gill', hit[0] + hit[1] * .003, (.013, .064 - i * .008, .010), 'void', e, 24)

    # ---- rubber duck mascot
    h = TOP(1.40, 0)
    z = h[0].z
    cyl('Duck base', (1.39, 0, z - .01), (1.39, 0, z + .022), .062, 'chrome', .050)
    D = lambda n, c, r, m, rot=(0, 0, 0): ell('Duck ' + n, (1.39 + c[0], c[1], z + .018 + c[2]), r, m, rot)
    D('body', (-.005, 0, .052), (.082, .060, .052), 'duck')
    D('tail', (-.078, 0, .085), (.030, .026, .018), 'duck', (0, .7, 0))
    D('head', (.044, 0, .130), (.046, .044, .044), 'duck')
    D('beak top', (.092, 0, .122), (.026, .026, .0085), 'beak', (0, -.12, 0))
    D('beak bottom', (.088, 0, .112), (.020, .020, .007), 'beak', (0, .12, 0))
    for s in (1, -1):
        D('wing', (-.018, s * .055, .062), (.044, .012, .028), 'duck', (0, .25, s * .12))
        D('eye', (.071, s * .026, .144), (.0095, .0095, .0125), 'eyeblack')

    # ---- eye headlights with sleepy lids
    for s in (1, -1):
        c = V((1.50, s * .365, .965))
        d = V((1, s * .10, -.06)).normalized()
        R = .172
        b = c + d
        lathe('Headlight bowl', [(0, -.19), (.05, -.185), (.11, -.15), (.155, -.085), (R, -.01), (R + .004, .015), (R - .012, .022), (R - .020, .008), (.12, -.05), (.05, -.085), (0, -.09)], 'cream', 48, c, b, 50)
        lathe('Headlight ring', [(R - .022, .012), (R + .010, .008), (R + .016, .020), (R + .008, .036), (R - .016, .038), (R - .024, .028)], 'chrome', 56, c, b, 50, close=True)
        lathe('Reflector', [(R - .022, .012), (.12, -.042), (.05, -.078), (0, -.083)], 'chrome', 48, c, b, 180)
        lathe('Headlight glass', [(R - .020, .026), (.12, .046), (.06, .058), (0, .062), (0, .056), (.06, .052), (.12, .040), (R - .022, .020)], 'glass', 48, c, b, 60)
        ell('Pupil bulb', c - d * .035, .043, 'bulb')
        lathe('Bulb ring', [(.052, -.05), (.064, -.05), (.064, -.022), (.052, -.022)], 'dark', 32, c, b, 40, close=True)
        # eyelid: a slice of a sphere tipped towards the middle, for a cocky look
        rows = []
        q = d.to_track_quat('X', 'Z')
        roll = Matrix.Rotation(-s * .22, 3, 'X')
        for i in range(9):
            el = math.radians(16 + 72 * i / 8)
            row = []
            for j in range(15):
                az = math.radians(-100 + 200 * j / 14)
                rad = R + .034
                p = roll @ V((cos(el) * cos(az) * (rad * .62), cos(el) * sin(az) * rad, sin(el) * rad * 1.02))
                row.append(c + d * .012 + q @ p)
            rows.append(row)
        o = loft('Eyelid', rows, 'orange', 1, mir=False, thick=.010, cap1=True)
        tube('Eyelid trim', rows[0], .008, 'chrome')
        tube('Headlight stalk', [c - d * .10 - V((0, 0, .10)), c - d * .13 - V((.02, s * .01, .24))], .045, 'dark')
        # indicators
        h = NB.ray_cast(V((1.60, s * 1.0, .70)), V((0, -s, 0)))
        lathe('Indicator', [(0, .030), (.022, .026), (.034, .012), (.036, 0), (.044, 0), (.044, -.012), (0, -.012)], 'amber', 32, h[0], h[0] + h[1], 60)


# ================================================================= chassis
def coil(name, a, b, r, wire, turns, mat):
    a, b = V(a), V(b)
    q = frame(a, b).to_3x3()
    L = (b - a).length
    n = int(turns * 14)
    pts = []
    for i in range(n + 1):
        t = i / n
        # closed end coils, like a real spring
        k = min(1, max(0, (t - .08) / .84))
        pts.append(a + q @ V((r * cos(TAU * turns * t), r * sin(TAU * turns * t), wire + (L - 2 * wire) * k)))
    return tube(name, pts, wire, mat, smooth=False)


def shock(a, b, r=.062, mat='yellow'):
    a, b = V(a), V(b)
    d = (b - a).normalized()
    L = (b - a).length
    for s in (1, -1):
        f = lambda p: (p.x, s * p.y, p.z)
        cyl('Shock rod', f(a), f(b), .014, 'chrome')
        cyl('Shock body', f(a + d * L * .48), f(b - d * .02), .036, 'gold')
        cyl('Shock seat low', f(a + d * .055), f(a + d * .075), r + .014, 'dark')
        cyl('Shock seat top', f(b - d * .070), f(b - d * .050), r + .014, 'dark')
        cyl('Shock adjuster', f(b - d * .100), f(b - d * .070), .050, 'red')
        coil('Coil spring', f(a + d * .075), f(b - d * .070), r, .0125, 6.5, mat)
        for p in (a, b):
            cyl('Shock eye', (p.x, s * p.y - .028, p.z), (p.x, s * p.y + .028, p.z), .027, 'dark')
            cyl('Shock bolt', (p.x, s * p.y - .040, p.z), (p.x, s * p.y + .040, p.z), .012, 'steel', seg=6, bv=.002)


def arm(p0, p1, hub, r=.021, mat='teal'):
    for s in (1, -1):
        f = lambda p: (p[0], s * p[1], p[2])
        for p in (p0, p1):
            tube('A-arm', [f(p), f(hub)], r, mat, smooth=False)
            cyl('A-arm bush', (p[0] - .035, s * p[1], p[2]), (p[0] + .035, s * p[1], p[2]), r * 1.55, 'black')
        m0, m1 = V(p0).lerp(V(hub), .5), V(p1).lerp(V(hub), .5)
        tube('A-arm brace', [f(m0), f(m1)], r * .75, mat, smooth=False)
        ell('Ball joint', f(hub), .036, 'steel')


def chassis():
    mirror(tube('Frame rail', [(1.66, .28, .43), (1.35, .33, .37), (.5, .42, .36), (-.75, .42, .36), (-1.25, .34, .46), (-1.72, .32, .56)], .032, 'dark'))
    for x, y, z in ((1.35, .33, .37), (.95, .37, .365), (.4, .42, .36), (-.2, .42, .36), (-.75, .42, .36), (-1.72, .32, .56)):
        tube('Crossmember', [(x, -y, z), (x, y, z)], .026, 'dark')
    # front suspension
    arm((FX + .17, .36, .42), (FX - .17, .36, .42), (FX, .77, .355), .023)
    arm((FX + .13, .44, .64), (FX - .13, .44, .64), (FX, .76, .585), .019)
    shock((FX - .02, .665, .41), (FX - .06, .625, .90), .056)
    for s in (1, -1):
        tube('Upright', [(FX, s * .77, .33), (FX, s * .785, .47), (FX, s * .76, .61)], .034, 'alu')
        tube('Tie rod', [(FX - .11, s * .34, .50), (FX - .13, s * .77, .46)], .012, 'steel', smooth=False)
        for i in range(5):
            cyl('Steering boot', (FX - .11 + .002 * i, s * (.36 + i * .017), .499), (FX - .11, s * (.375 + i * .017), .498), .030 - .003 * i, 'black')
        tube('Brake line', [(FX - .05, s * .40, .56), (FX - .09, s * .55, .68), (FX - .04, s * .70, .58), (FX, s * .76, .50)], .0055, 'black')
        # shock tower
        tube('Shock tower', [(FX + .10, s * .50, .84), (FX - .06, s * .615, .935), (FX - .22, s * .50, .86)], .022, 'teal')
        # rear trailing arm: boxed and drilled
        p, q = V((-.52, s * .52, .44)), V((RX, s * .72, RR - .02))
        for t0, t1, w in ((0, 1, .042),):
            tube('Trailing arm', [p, p.lerp(q, .5) + V((0, 0, -.02)), q], w, 'teal')
        cyl('Trailing arm pivot', p - V((0, .06, 0)), p + V((0, .06, 0)), .055, 'black')
        tube('Trailing link', [(-1.15, s * .36, .47), (RX, s * .70, RR - .04)], .024, 'teal', smooth=False)
        cyl('Rear hub carrier', (RX, s * .66, RR), (RX, s * .80, RR), .085, 'alu')
        # drive shaft and boots
        tube('Drive shaft', [(RX, s * .20, .60), (RX, s * .70, RR)], .022, 'steel', smooth=False)
        for i in range(5):
            for y0, k in ((.235, 1), (.655, -1)):
                y = y0 + k * i * .015
                cyl('CV boot', (RX, s * y, .597 - .04 * (y - .2)), (RX, s * (y + .013), .597 - .04 * (y - .2)), .058 - .006 * i, 'black')
        # mud flap
        box('Mud flap', (RX - .725, s * .93, .56), (.012, .46, .46), 'black', (0, .10, 0), .005)
        for y in (.78, .93, 1.08):
            bolt((RX - .714, s * y, .72), (-1, 0, .12), .010)
    shock((RX + .10, .60, .60), (RX + .30, .565, 1.17), .070)

    # skid plate and bumper
    vs = [(1.62, -.34, .37), (1.62, .34, .37), (2.0, .25, .52), (2.0, -.25, .52), (1.30, .36, .325), (1.30, -.36, .325)]
    bevel(solid(mesh('Skid plate', vs, [(0, 1, 2, 3), (5, 4, 1, 0)], 'alu', False), .012), .004, 2)
    for x, z, y in ((1.70, .405, .24), (1.70, .405, -.24), (1.93, .497, .17), (1.93, .497, -.17), (1.45, .352, .28), (1.45, .352, -.28)):
        bolt((x, y, z - .012), (-.37, 0, -1), .012)
    tube('Bumper', [(1.52, -.42, .47), (1.86, -.44, .47), (2.00, -.28, .475), (2.00, .28, .475), (1.86, .44, .47), (1.52, .42, .47)], .036, 'teal', fillet=.14)
    tube('Bumper hoop', [(2.00, -.24, .475), (2.05, -.20, .345), (2.05, .20, .345), (2.00, .24, .475)], .024, 'teal', fillet=.07)
    for s in (1, -1):                                # tow hooks
        tube('Tow hook', [(1.99, s * .15, .50), (2.06, s * .15, .515), (2.10, s * .15, .47), (2.07, s * .15, .425), (2.03, s * .15, .435)], .016, 'red')
        cyl('Bumper collar', (2.0, s * .205, .475), (2.0, s * .275, .475), .044, 'steel')
    # side nerf bars
    mirror(tube('Nerf bar', [(.52, .50, .40), (.42, .80, .40), (-.30, .83, .40), (-.42, .52, .40)], .030, 'teal', fillet=.14))
    mirror(tube('Nerf stay', [(.05, .45, .37), (.05, .81, .40)], .022, 'dark', smooth=False))
    for s in (1, -1):
        o = box('Step plate', (.04, s * .705, .412), (.50, .16, .012), 'alu', bv=.004)
        for i in range(6):
            for j in range(2):
                box('Step grip', (-.16 + i * .08, s * (.67 + j * .07), .421), (.045, .012, .010), 'alu', (0, 0, (.7 if (i + j) % 2 else -.7)), .003, 2)


# ==================================================================== cage
def cage():
    r = .031
    hoop = [(-.66, .555, .62), (-.66, .575, 1.10), (-.74, .50, 1.79), (-.74, -.50, 1.79), (-.66, -.575, 1.10), (-.66, -.555, .62)]
    tube('Main hoop', hoop, r, 'teal', fillet=.16)
    front = [(.52, .53, .86), (.44, .535, 1.02), (.10, .475, 1.74), (.10, -.475, 1.74), (.44, -.535, 1.02), (.52, -.53, .86)]
    tube('Front hoop', front, r, 'teal', fillet=.14)
    for s in (1, -1):
        tube('Roof rail', [(.09, s * .43, 1.752), (-.32, s * .455, 1.81), (-.74, s * .445, 1.80)], r, 'teal')
        tube('Rear stay', [(-.73, s * .47, 1.68), (-1.20, s * .43, 1.27), (-1.70, s * .33, .64)], r, 'teal')
        tube('Side bar', [(-.68, s * .575, 1.17), (-.20, s * .60, .90), (.40, s * .545, 1.00)], .024, 'teal')
        tube('A-pillar gusset', [(.18, s * .497, 1.56), (-.10, s * .455, 1.775)], .020, 'teal', smooth=False)
        for a, b in (((-.735, s * .475, 1.62), (-.735, s * .475, 1.69)), ((.155, s * .492, 1.60), (.132, s * .487, 1.65)), ((-1.17, s * .433, 1.30), (-1.215, s * .428, 1.255)), ((-.66, s * .572, 1.06), (-.66, s * .575, 1.12))):
            a, b = V(a), V(b)
            m, d = (a + b) / 2, (b - a).normalized()
            cyl('Clamp', m - d * .032, m + d * .032, .043, 'steel')
            for k in (-.018, .018):
                bolt(m + d * k + V((0, s * .042, 0)), (0, s, 0), .008)
    tube('Roof cross A', [(.05, .44, 1.765), (-.72, -.44, 1.80)], .022, 'teal', smooth=False)
    tube('Roof cross B', [(.05, -.44, 1.765), (-.72, .44, 1.80)], .022, 'teal', smooth=False)
    tube('Hoop diagonal', [(-.735, .47, 1.72), (-.665, -.55, 1.06)], .022, 'teal', smooth=False)
    tube('Shoulder bar', [(-.665, .57, 1.13), (-.665, -.57, 1.13)], .026, 'teal', smooth=False)
    # foam pads
    for s in (1, -1):
        cyl('Cage pad', (-.10, s * .449, 1.786), (-.52, s * .456, 1.814), .050, 'black', bv=.014)
    # lamp bar
    tube('Lamp bar', [(.10, -.50, 1.70), (.19, -.46, 1.765), (.19, .46, 1.765), (.10, .50, 1.70)], .022, 'dark', fillet=.05)
    for y in (-.36, -.125, .125, .36):
        c = V((.225, y, 1.862))
        b = c + V((1, y * .12, -.05))
        lathe('Roof lamp', [(0, -.10), (.045, -.095), (.085, -.045), (.098, .005), (.102, .020), (.094, .030), (.086, .024), (.086, .012), (.05, -.04), (0, -.055)], 'yellow', 40, c, b, 50)
        lathe('Roof lamp lens', [(.087, .018), (.05, .032), (0, .037)], 'glass', 36, c, b, 180)
        lathe('Roof lamp mirror', [(.086, .012), (.05, -.038), (0, -.052)], 'chrome', 36, c, b, 180)
        ell('Roof lamp bulb', c - V((.012, 0, 0)), .024, 'bulb', seg=20)
        tube('Lamp bracket', [(.19, y, 1.765), (.20, y, 1.80)], .015, 'steel', smooth=False)
    tube('Lamp wire', [(.17, -.42, 1.74), (.14, -.40, 1.79), (.15, -.2, 1.785), (.15, 0, 1.79), (.15, .2, 1.785), (.12, .42, 1.76)], .006, 'black')


# ================================================================ interior
def interior():
    for i in range(9):
        box('Floor rib', (-.35 + i * .085, 0, .432), (.022, .92, .012), 'dark', bv=.004)
    # dash
    loft('Dash', [[(.44, 0, .96), (.44, .3, .955), (.44, .52, .93)], [(.36, 0, .985), (.36, .3, .98), (.36, .53, .95)], [(.30, 0, .96), (.30, .3, .955), (.30, .53, .93)], [(.29, 0, .82), (.29, .3, .82), (.29, .53, .81)], [(.34, 0, .74), (.34, .3, .74), (.34, .53, .74)]], 'cream', 2, thick=.012)
    for y, r in ((.34, .062), (.19, .046), (.485, .036), (.05, .036)):
        c = V((.286, y, .895))
        d = V((-1, 0, .12)).normalized()
        lathe('Gauge bezel', [(r - .006, 0), (r + .006, 0), (r + .008, .016), (r - .002, .022), (r - .008, .012)], 'chrome', 40, c, c + d, 45, close=True)
        cyl('Gauge face', c, c + d * .006, r - .004, 'gauge')
        box('Needle', c + d * .010, (.003, .006, r * .9), 'red', (y * 3, 0, 0), .001, 1)
    for i in range(4):
        cyl('Toggle', (.288, -.12 - i * .055, .90), (.262, -.12 - i * .055, .912), .0065, 'chrome')
    # steering wheel
    c, d = V((.09, .29, .965)), V((-.86, 0, .50)).normalized()
    q = d.to_track_quat('Z', 'X').to_matrix()
    tube('Steering rim', [c + q @ V((.165 * cos(a), .165 * sin(a), 0)) for a in [TAU * i / 40 for i in range(40)]], .019, 'black', cyclic=True, smooth=False)
    for a in (pi / 2, pi / 2 + 2.1, pi / 2 - 2.1):
        o = strap('Steering spoke', [c + q @ V((k * cos(a), k * sin(a), -.03 + .03 * (k / .16))) for k in (.03, .08, .12, .16)], .032, .007, 'alu', d)
        bevel(o, .002, 2)
    cyl('Horn', c - d * .035, c + d * .008, .042, 'orange', .036, bv=.01)
    tube('Steering column', [c - d * .03, c - d * .30], .022, 'dark')
    # gear lever with a coconut-brown ball
    tube('Gear lever', [(.10, 0, .45), (.05, 0, .62), (.03, .02, .74)], .011, 'chrome')
    ell('Gear knob', (.028, .02, .765), .033, 'red')
    for i in range(5):
        cyl('Gear boot', (.10 - .003 * i, 0, .44 + i * .016), (.10 - .003 * i, 0, .455 + i * .016), .058 - .009 * i, 'black')
    # tuck-and-roll seats
    for s in (1, -1):
        cx, cy = -.36, s * .285
        loft('Seat shell', [[(cx + x, cy + y * w, z + abs(y) ** 3 * lift) for y in (-1, -.8, -.4, 0, .4, .8, 1)] for x, z, w, lift in
                            ((.27, .60, .20, .02), (.22, .575, .22, .06), (.0, .545, .23, .09), (-.12, .56, .23, .11), (-.19, .68, .23, .10), (-.235, .90, .225, .06), (-.29, 1.14, .19, .04), (-.315, 1.24, .13, .0))],
             'black', 1, mir=False, thick=.030)
        for i in range(5):
            y = cy + (i - 2) * .074
            e = abs(i - 2) * .010
            tube('Seat roll', [(cx + .235, y, .628 + e), (cx + .10, y, .612 + e), (cx - .06, y, .602 + e), (cx - .125, y, .625 + e)], .041, 'vinyl')
            tube('Back roll', [(cx - .125 + e * .8, y, .675), (cx - .165 + e * .8, y, .83), (cx - .205 + e * .8, y, 1.0), (cx - .235 + e * .6, y, 1.10 - e * 1.5)], .041, 'vinyl')
        for k in (-1, 1):
            y = cy + k * .205
            tube('Seat bolster', [(cx + .20, y, .655), (cx + .02, y, .665), (cx - .08, y, .70), (cx - .14, y, .84), (cx - .20, y * 1.0, 1.02)], .036, 'orange')
        o = box('Headrest', (cx - .245, cy, 1.215), (.085, .235, .135), 'vinyl', (0, -.16, 0), .034, 5)
        for k in (-1, 1):
            strap('Harness', [(cx - .30, cy + k * .07, 1.14), (cx - .185, cy + k * .075, 1.135), (cx - .135, cy + k * .085, 1.0), (cx - .085, cy + k * .10, .78), (cx - .03, cy + k * .06, .665), (cx + .01, cy + k * .015, .663)], .042, .006, 'web', (1, 0, .35))
        box('Harness buckle', (cx + .02, cy, .672), (.06, .055, .018), 'chrome', (0, .05, 0), .006)
    # little hula-style windscreen frame
    tube('Mirror stalk', [(.115, 0, 1.735), (.16, 0, 1.66)], .008, 'dark')
    ell('Mirror', (.165, 0, 1.645), (.018, .125, .036), 'black')
    ell('Mirror glass', (.152, 0, 1.644), (.010, .115, .030), 'chrome')
    for s in (1, -1):
        tube('Side mirror arm', [(.40, s * .54, 1.08), (.42, s * .68, 1.14)], .010, 'dark', smooth=False)
        ell('Side mirror', (.43, s * .725, 1.165), (.040, .068, .048), 'orange')
        ell('Side mirror glass', (.402, s * .725, 1.165), (.016, .058, .040), 'chrome')


# ================================================================== engine
def engine():
    box('Gearbox', (-1.14, 0, .59), (.34, .30, .26), 'alu', bv=.045, seg=4)
    for i in range(5):
        box('Gearbox rib', (-1.03 - i * .055, 0, .59), (.014, .33, .28), 'alu', bv=.006)
    box('Crankcase', (-1.42, 0, .66), (.38, .34, .34), 'alu', bv=.04, seg=4)
    box('Sump', (-1.42, 0, .475), (.32, .36, .08), 'dark', bv=.02)
    for i in range(6):
        box('Sump fin', (-1.55 + i * .05, 0, .43), (.012, .34, .035), 'dark', bv=.004, seg=2)
    for s in (1, -1):
        for cx in (-1.33, -1.52):
            for i in range(8):                          # cylinder cooling fins
                y = .185 + i * .021
                box('Cooling fin', (cx, s * y, .665), (.165, .0075, .205 - .004 * i), 'alu', bv=.003, seg=2)
            cyl('Barrel', (cx, s * .16, .665), (cx, s * .36, .665), .062, 'dark')
        box('Rocker cover', (-1.425, s * .378, .665), (.37, .060, .185), 'orange', bv=.024, seg=4)
        for i in range(3):
            box('Rocker rib', (-1.425, s * .411, .625 + i * .04), (.27, .010, .012), 'chrome', bv=.004)
        for x in (-1.57, -1.28):
            bolt((x, s * .409, .665), (0, s, 0), .012, 'chrome')
    # fan shroud with a visible turbine
    cx, cz = -1.47, .985
    out = []
    for i in range(25):
        a = math.radians(-35 + 250 * i / 24)
        out.append((cos(a) * .205, sin(a) * .185))
    out = [(.33, -.16), (.31, -.13)] + out + [(-.31, -.13), (-.33, -.16)]
    vs = [(cx + x, y, cz + z) for x in (.085, -.085) for y, z in out]
    n = len(out)
    fs = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    bevel(mesh('Fan shroud', vs, fs, 'teal'), .022, 4, 40)
    F = V((cx - .086, 0, cz))
    B = F + V((-1, 0, 0))
    lathe('Fan ring', [(.128, -.03), (.158, -.004), (.160, .016), (.148, .026), (.128, .014)], 'chrome', 56, F, B, 45, close=True)
    cyl('Fan void', F + V((.012, 0, 0)), F - V((.002, 0, 0)), .130, 'void')
    for i in range(14):
        a = TAU * i / 14
        p0, p1 = V((0, .035 * cos(a), .035 * sin(a))), V((0, .124 * cos(a + .28), .124 * sin(a + .28)))
        strap('Fan blade', [F + V((-.006, 0, 0)) + p0, F + V((-.010, 0, 0)) + p0.lerp(p1, .5), F + V((-.008, 0, 0)) + p1], .030, .003, 'alu', (-1, .6 * -sin(a), .6 * cos(a)))
    lathe('Fan nut', [(0, .034), (.020, .030), (.040, .014), (.042, 0), (0, 0)], 'orange', 32, F, B, 50)
    # belt and pulleys
    P = [((-1.70, 0, .66), .078), ((-1.70, .175, .84), .048), ((-1.70, -.165, .82), .040)]
    for (x, y, z), r in P:
        lathe('Pulley', [(0, .018), (r * .45, .018), (r * .55, .008), (r * .86, .010), (r + .010, .018), (r + .010, .012), (r - .004, .002), (r - .004, -.004), (r + .010, -.014), (r + .010, -.020), (0, -.020)], 'steel', 40, (x, y, z), (x - 1, y, z), 40)
        cyl('Pulley shaft', (x + .16, y, z), (x, y, z), .022, 'dark')
        bolt((x - .018, y, z), (-1, 0, 0), .014, 'chrome')
    pts = []
    for (x, y, z), r, a0, a1 in ((P[0][0], P[0][1], 215, 325), (P[1][0], P[1][1], -35, 95), (P[2][0], P[2][1], 95, 215)):
        for i in range(9):
            a = math.radians(a0 + (a1 - a0) * i / 8)
            pts.append((x, y + (r + .002) * cos(a), z + (r + .002) * sin(a)))
    strap('Drive belt', pts, .022, .008, 'belt', lambda p: (0, p.y, p.z - .77), cyclic=True)
    # twin carburettors with trumpets
    for s in (1, -1):
        for x in (-1.33, -1.52):
            tube('Intake runner', [(x, s * .30, .77), (x, s * .32, .86), (x, s * .315, .93)], .036, 'alu')
            box('Carburettor', (x, s * .315, .965), (.095, .095, .085), 'gold', bv=.014)
            lathe('Trumpet', [(.036, 0), (.034, .05), (.040, .10), (.062, .135), (.070, .138), (.070, .132), (.058, .125), (.030, .09), (.026, 0)], 'chrome', 40, (x, s * .315, 1.005), (x - .02, s * .325, 2), 50)
            cyl('Trumpet throat', (x, s * .315, 1.04), (x, s * .3155, 1.05), .030, 'void')
        tube('Fuel line', [(-1.33, s * .265, .965), (-1.42, s * .22, 1.00), (-1.52, s * .265, .965)], .009, 'red')
        for x in (-1.36, -1.49):                       # ignition leads
            tube('Ignition lead', [(x, s * .10, .84), (x + .01, s * .20, .90), (x, s * .30, .84), (x, s * .345, .765)], .0075, 'yellow')
    # exhaust: four headers into two upswept megaphones
    for s in (1, -1):
        hub = (-1.78, s * .40, .60)
        for x, dz in ((-1.33, .0), (-1.52, .02)):
            tube('Header', [(x, s * .30, .565), (x - .02, s * .36, .49 + dz), (x - .16, s * .40, .465 + dz), (-1.70, s * .40, .53)], .030, 'heat')
        a, b = V((-1.68, s * .40, .515)), V((-2.03, s * .43, 1.02))
        cyl('Exhaust collar', a - (b - a) * .04, a + (b - a) * .08, .060, 'steel')
        lathe('Megaphone', [(.040, 0), (.055, .06), (.066, .16), (.082, .50), (.096, .60), (.102, .605), (.102, .595), (.090, .58), (.074, .48), (.050, .10), (0, .09)], 'heat', 48, a, b, 60)
        for k in (.32, .62):
            c, d = a.lerp(b, k), (b - a).normalized()
            rr = .070 + .016 * k
            lathe('Exhaust band', [(rr, -.014), (rr + .008, -.014), (rr + .008, .014), (rr, .014)], 'steel', 40, c, c + d, 40, close=True)
        tube('Exhaust hanger', [a.lerp(b, .32) + V((.05, -s * .03, .03)), (-1.66, s * .34, .70)], .011, 'dark', smooth=False)
    # number plate
    box('Plate', (-1.905, 0, .475), (.012, .40, .135), 'cream', (0, .10, 0), .012)
    fc = bpy.data.curves.new('Plate text', 'FONT')
    fc.body, fc.size, fc.extrude, fc.align_x, fc.align_y = 'W1PE 0UT', .088, .004, 'CENTER', 'CENTER'
    fc.resolution_u = 3
    fc.materials.append(MATS['teal'])
    o = bpy.data.objects.new('Plate text', fc)
    lib.COL.objects.link(o)
    o.matrix_world = Matrix.Translation((-1.913, 0, .476)) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    # rear bumper
    tube('Rear bumper', [(-1.60, -.33, .50), (-1.86, -.30, .46), (-1.86, .30, .46), (-1.60, .33, .50)], .032, 'teal', fillet=.10)


# =============================================================== beach gear
def gear():
    # surfboard on the roof
    L = 1.22
    rows = []
    for i in range(17):
        t = -1 + 2 * i / 16
        x = t * L
        w = .285 * max(0, 1 - abs(t) ** 2.6) ** .62 * (1 - .10 * t) + .012
        if t < -.9:
            w = max(w, .085)
        rock = .11 * max(0, t) ** 2.6 + .035 * max(0, -t) ** 2.5
        th = .040 * (1 - abs(t) ** 4) + .012
        rows.append([(x, 0, rock - th), (x, w * .55, rock - th * .95), (x, w * .92, rock - th * .45), (x, w, rock + th * .1), (x, w * .90, rock + th * .55), (x, w * .5, rock + th * .85), (x, 0, rock + th * .95)])
    o = loft('Surfboard', rows, 'board', 2, cap0=True, cap1=True, mir=False)
    md = o.modifiers.new('Mirror', 'MIRROR')
    md.use_axis, md.use_clip = (False, True, False), True
    o.modifiers.move(len(o.modifiers) - 1, 0)
    rot = Euler((0, -.045, math.radians(4)))
    c = V((-.40, .02, 1.955))
    o.location, o.rotation_euler = c, rot
    q = rot.to_matrix()
    for y, x, k in ((0, -1.02, 1.0), (.15, -.88, .72), (-.15, -.88, .72)):
        pr = [(0, 0), (.15, 0), (.125, .035), (.075, .10), (.02, .150), (-.028, .165), (-.015, .12), (-.012, .05)]
        n = len(pr)
        vs = [(px * k, yy, pz * k) for yy in (-.006, .006) for px, pz in pr]
        f = mesh('Board fin', vs, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'orange')
        bevel(f, .004, 2, 40)
        f.matrix_world = Matrix.Translation(c) @ q.to_4x4() @ Matrix.Translation((x - .05, y, .045))
    B = bvh(o)
    for x in (-.02, -.66):                              # roof straps follow the deck
        pts = [V((x, .455, 1.80))]
        for i in range(13):
            y = .262 - .524 * i / 12
            h = B.ray_cast(o.matrix_world.inverted() @ V((x, y + .02, 3)), V((0, 0, -1)))
            if h[0]:
                pts.append(o.matrix_world @ h[0] + V((0, 0, .006)))
        pts.append(V((x, -.455, 1.80)))
        strap('Board strap', pts, .042, .006, 'web', lambda p: (0, p.y * 1.6, 1))
        box('Cam buckle', pts[4] + V((0, 0, .012)), (.056, .050, .018), 'steel', (0, 0, 0), .005)
    for x in (.02, -.70):
        cyl('Board pad', (x, -.40, 1.845), (x, .40, 1.845), .036, 'black', bv=.012)

    # rear rack
    z = 1.235
    tube('Rack frame', [(-1.02, -.36, z), (-1.70, -.36, z), (-1.70, .36, z), (-1.02, .36, z), (-1.02, -.36, z)], .018, 'dark', fillet=.05)
    for y in (-.22, -.07, .07, .22):
        tube('Rack slat', [(-1.02, y, z), (-1.70, y, z)], .012, 'dark', smooth=False)
    for s in (1, -1):
        tube('Rack leg', [(-1.66, s * .36, z), (-1.60, s * .355, .80)], .016, 'dark', smooth=False)
    # cooler box
    c = V((-1.37, .07, z + .175))
    box('Cooler', c, (.44, .50, .30), 'cooler', bv=.040, seg=5, taper=(1.05, 1.05))
    box('Cooler lid', c + V((0, 0, .190)), (.49, .555, .085), 'white', bv=.030, seg=5)
    box('Cooler lid inset', c + V((0, 0, .233)), (.37, .43, .012), 'white', bv=.010)
    fc = bpy.data.curves.new('Cooler text', 'FONT')
    fc.body, fc.size, fc.extrude, fc.align_x, fc.align_y = 'ICE', .20, .005, 'CENTER', 'CENTER'
    fc.resolution_u, fc.offset = 3, .008
    fc.materials.append(MATS['white'])
    for s in (1, -1):
        o = bpy.data.objects.new('Cooler text', fc)
        lib.COL.objects.link(o)
        o.matrix_world = Matrix.Translation(c + V((0, s * .258, -.02))) @ Matrix(((-s, 0, 0, 0), (0, 0, s, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        tube('Cooler handle', [c + V((-.13, s * .262, .10)), c + V((-.11, s * .305, .125)), c + V((.11, s * .305, .125)), c + V((.13, s * .262, .10))], .013, 'rope')
    for y in (-.15, .15):
        box('Cooler latch', c + V((-.242, y, .115)), (.022, .050, .105), 'black', bv=.008)
        strap('Cooler strap', [c + V((.262, y * .8, -.17)), c + V((.262, y * .8, .16)), c + V((.255, y * .8, .235)), c + V((-.255, y * .8, .238)), c + V((-.262, y * .8, .16)), c + V((-.245, y * .8, -.17))], .036, .006, 'web', lambda p: (p.x - c.x, 0, (p.z - c.z) * 1.1))
    # rolled towel beside it
    tw = [V((-1.10 - .52 * i / 6, -.285, z + .085)) for i in range(7)]
    tube('Towel', tw, .074, 'cream', smooth=False)
    for i, k in enumerate((.12, .22, .78, .88)):
        p = tw[0].lerp(tw[-1], k)
        lathe('Towel stripe', [(.0745, -.018), (.0765, -.018), (.0765, .018), (.0745, .018)], 'orange' if i % 2 else 'teal', 40, p, p + V((1, 0, 0)), 40, close=True)
    # lifebuoy on the back of the cooler
    R, rr = .165, .050
    prof = [(R + rr * cos(TAU * i / 20), rr * sin(TAU * i / 20)) for i in range(20)]
    p = c + V((-.305, -.02, -.005))
    lathe('Lifebuoy', prof, 'buoy', 64, p, p + V((-1, 0, .10)), 180, close=True)
    q = frame((0, 0, 0), (-1, 0, .10)).to_3x3()
    pts = []
    for i in range(48):
        a = TAU * i / 48
        sag = abs(sin(2 * a))
        rad = R + rr + .004 + .020 * sag
        pts.append(p + q @ V((rad * cos(a), rad * sin(a), .010)))
    tube('Lifebuoy rope', pts, .0085, 'rope', cyclic=True, smooth=False)
    for i in range(4):
        a = TAU * i / 4
        m = p + q @ V((R * cos(a), R * sin(a), 0))
        d = q @ V((-sin(a), cos(a), 0))
        lathe('Lifebuoy band', [(rr + .001, -.016), (rr + .006, -.016), (rr + .006, .016), (rr + .001, .016)], 'white', 32, m, m + d, 40, close=True)
    # whip aerial with a flag and a tennis ball
    b = V((-1.70, -.33, 1.23))
    pts = [b + V((-.10 * (i / 8) ** 2, -.05 * (i / 8) ** 2, 1.12 * i / 8)) for i in range(9)]
    tube('Aerial', pts, .0055, 'black')
    coil('Aerial spring', b, b + V((0, 0, .11)), .017, .0045, 7, 'chrome')
    ell('Aerial ball', pts[-1], .032, 'duck')
    vs, fs = [], []
    a0 = pts[-2]
    for i in range(13):
        u = i / 12
        for j in range(5):
            v = j / 4 - .5
            vs.append(a0 + V((-.015 - .34 * u, .040 * sin(u * 8) * u + .02 * u, .02 + v * .20 * (1 - u) - .03 * u)))
    for i in range(12):
        for j in range(4):
            fs.append((i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j))
    subd(solid(mesh('Flag', vs, fs, 'orange'), .003), 1)


def build():
    random.seed(4)
    collection('Buggy')
    materials()
    for f in (wheels, body, chassis, cage, interior, engine, gear):
        f()
