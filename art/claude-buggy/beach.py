"""A small sunny cove to show the buggy in. The sea lies towards -Y."""
from lib import *
import lib
cos, sin, pi = math.cos, math.sin, math.pi
SHORE = -13.0


def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ground(x, y):
    n = noise.noise
    h = .16 * n(V((x * .16, y * .16, 3))) + .05 * n(V((x * .55, y * .55, 7)))
    near = smooth(1.6, 5, math.hypot(x * .8, y))
    h *= near
    h += .9 * smooth(5, 16, y) + 1.5 * smooth(9, 26, abs(x)) * smooth(SHORE - 1, -4, y) * (.6 + .5 * n(V((x * .09, y * .09, 1))))
    h -= 1.3 * smooth(-7, SHORE - 6, y)
    h += .006 * sin(x * 13 + 3.0 * n(V((x * .8, y * .8, 0)))) * near * smooth(SHORE + 2, -6, y)
    # tyre tracks leading up to the car
    for yy, w in ((.96, .23), (-.96, .23)):
        c = yy + .25 * smooth(-2, -14, x) * sin(x * .35)
        d = abs(y - c)
        if x < 1.6 and d < w * 2:
            tread = .010 * (1 if sin(x * 34 + (y - c) * 22) > 0 else -1)
            h += (-.045 + tread) * smooth(w * 1.12, w * .85, d) + .025 * math.exp(-((d - w * 1.25) / .05) ** 2)
    return h


def mats():
    t = NT('Sand')
    p = t.pos()
    n, f = t.noise(3, 9, .7, vec=p), t.noise(240, 3, .7, vec=p)
    y = t.xyz()[1]
    c = t.mix(n, (.60, .41, .22), (.80, .60, .36))
    c = t.mix(t.math('MULTIPLY', f, .5), c, (.42, .27, .14))
    wet = t.step(t.math('ADD', y, t.math('MULTIPLY', n, 1.4)), -8.2, -9.6)
    t.set(color=t.mix(wet, c, (.26, .165, .09)), rough=t.mixf(wet, .95, .28))
    t.bump(t.math('ADD', t.math('MULTIPLY', f, .35), n), .35, .02)
    MATS['sand'] = t.m

    t = NT('Sea')
    p = t.pos()
    y = t.xyz()[1]
    c = t.mix(t.step(y, SHORE + 3, -40), (.03, .56, .50), (.0, .13, .36))
    w = t.math('ADD', y, t.math('MULTIPLY', t.noise(.35, 5, vec=p), 2.4))
    foam = 0
    for a in (-9.0, -11.8, -16.5):
        k = t.math('SUBTRACT', 1, t.step(t.math('ABSOLUTE', t.math('SUBTRACT', w, a)), .10, .55))
        foam = k if foam == 0 else t.math('MAXIMUM', foam, k)
    foam = t.math('MULTIPLY', foam, t.step(t.noise(5, 9, .8, vec=p), .40, .62))
    t.set(color=t.mix(foam, c, (.92, .95, .93)), rough=t.mixf(foam, .06, .8))
    t.bump(t.math('ADD', t.noise(1.1, 6, .6, vec=p, stretch=(.5, 1.5, 1)), t.math('MULTIPLY', foam, .4)), .55, .12)
    MATS['sea'] = t.m

    for name, a, b, r in (('leaf', (.075, .24, .018), (.20, .40, .035), .5), ('grass', (.17, .30, .04), (.46, .47, .12), .7), ('bush', (.035, .15, .016), (.13, .30, .03), .75)):
        t = NT(name)
        t.set(color=t.mix(t.noise(2.4, 5, vec=t.pos()), a, b), rough=r, sss=.05)
        MATS[name] = t.m
    t = NT('Palm bark')
    z = t.xyz()[2]
    t.set(color=t.mix(t.step(t.math('SINE', t.math('MULTIPLY', z, 42)), -.2, .9), (.13, .075, .04), t.mix(t.noise(20, 6), (.34, .22, .13), (.50, .36, .23))), rough=.9)
    MATS['bark'] = t.m
    t = NT('Rock')
    n = t.noise(1.6, 10, .7, vec=t.pos())
    up = t.step(t.xyz(t.geo.outputs['Normal'])[2], .55, .95)
    t.set(color=t.mix(t.math('MULTIPLY', up, .55), t.mix(n, (.15, .11, .09), (.46, .36, .28)), (.62, .47, .29)), rough=.88)
    t.bump(n, .7, .08)
    MATS['rock'] = t.m
    t = NT('Driftwood')
    n = t.noise(7, 9, .7, stretch=(1, 14, 14))
    t.set(color=t.mix(n, (.22, .15, .10), (.62, .50, .38)), rough=.9)
    t.bump(n, .6, .01)
    MATS['wood'] = t.m
    t = NT('Headland')
    up = t.step(t.xyz(t.geo.outputs['Normal'])[2], .42, .66)
    t.set(color=t.mix(up, t.mix(t.noise(.25, 9, .7, vec=t.pos()), (.24, .17, .12), (.50, .38, .27)), t.mix(t.noise(.35, 9, .8, vec=t.pos()), (.05, .16, .02), (.17, .32, .04))), rough=.9)
    MATS['head'] = t.m


def grid(name, x0, x1, y0, y1, nx, ny, f, mat, hole=None):
    vs, fs = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
            vs.append((x, y, f(x, y)))
    for j in range(ny):
        for i in range(nx):
            fs.append((j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    return link(me, name, mat)


def palm(p, height, lean, seed):
    r = random.Random(seed)
    p = V(p)
    d = V((cos(lean), sin(lean), 0))
    pts = [p + d * (height * .30 * (i / 9) ** 1.8) + V((0, 0, height * i / 9 - .2)) for i in range(10)]
    for a, b, i in zip(pts, pts[1:], range(9)):
        cyl('Palm trunk', a, b + (b - a) * .05, .20 - .011 * i, 'bark', .185 - .011 * i, seg=20, bv=.01)
    top = pts[-1]
    for i in range(4):
        a = r.random() * TAU
        ell('Coconut', top + V((cos(a) * .17, sin(a) * .17, -.10)), .115, 'bark')
    vs, fs = [], []
    nf = 15
    for k in range(nf):
        az = TAU * k / nf + r.uniform(-.15, .15)
        up = r.uniform(.15, .95)
        L = r.uniform(2.1, 2.8) * height / 6
        h = V((cos(az), sin(az), 0))
        side = V((-sin(az), cos(az), 0))
        spine = [top + h * (L * u) + V((0, 0, L * (up * u - (.55 + up * .75) * u * u))) for u in [i / 22 for i in range(23)]]
        for i in range(1, 22):
            u = i / 22
            w = L * .30 * (sin(pi * min(1, u * .93 + .07)) ** .6)
            t = (spine[i + 1] - spine[i - 1]).normalized()
            for s in (1, -1):
                b0, b1 = spine[i] - t * L * .020, spine[i] + t * L * .020
                tip = spine[i] + side * s * w + t * w * .55 - V((0, 0, w * r.uniform(.28, .5)))
                mid = spine[i] + side * s * w * .5 + t * w * .2 + V((0, 0, w * .06))
                n = len(vs)
                vs += [b0, b1, mid + t * L * .018, mid - t * L * .018, tip]
                fs += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 4)]
        tube('Frond rib', spine[::2], .016, 'leaf', smooth=False)
    me = bpy.data.meshes.new('Palm fronds')
    me.from_pydata([tuple(v) for v in vs], [], fs)
    link(me, 'Palm fronds', 'leaf', False)


def rock(p, s, seed):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    o = V((seed * 7.3, seed * 1.7, seed * 3.1))
    for v in bm.verts:
        c = v.co.copy()
        # ridged noise gives broken planes instead of a potato
        k = .28 * noise.noise(c * 1.1 + o) + .16 * (1 - abs(noise.noise(c * 2.3 + o)) * 2) + .05 * noise.noise(c * 6 + o)
        v.co = c * (1 + k)
        v.co.z *= .72
    me = bpy.data.meshes.new('Rock')
    bm.to_mesh(me)
    bm.free()
    r = link(me, 'Rock', 'rock')
    r.location, r.scale, r.rotation_euler = p, (s, s * .85, s), (0, 0, seed)
    return r


def tuft(p, s, seed):
    r = random.Random(seed)
    vs, fs = [], []
    for _ in range(34):
        a, L = r.random() * TAU, s * r.uniform(.5, 1)
        d, o = V((cos(a), sin(a), 0)), V((r.uniform(-.12, .12), r.uniform(-.12, .12), 0)) * s
        w = V((-sin(a), cos(a), 0)) * .012 * s
        n = len(vs)
        b = V(p) + o
        m, e = b + d * L * .22 + V((0, 0, L * .62)), b + d * L * .62 + V((0, 0, L * .85))
        vs += [b - w, b + w, m + w * .8, m - w * .8, e]
        fs += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 4)]
    me = bpy.data.meshes.new('Grass')
    me.from_pydata([tuple(v) for v in vs], [], fs)
    link(me, 'Grass', 'grass', False)


def world():
    w = bpy.data.worlds.new('Sky')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']

    class W(NT):
        def __init__(self):
            self.t, self.n, self.l, self._geo = nt, nt.nodes, nt.links, None
    t = W()
    d = t.add('ShaderNodeTexCoord').outputs['Generated']
    x, y, z = t.xyz(d)
    h = t.math('MAXIMUM', z, 0)
    c = t.mix(t.math('POWER', h, .45), (.40, .72, .95), (.02, .17, .64))
    # flatten the dome so the clouds stretch towards the horizon
    k = t.math('DIVIDE', 1, t.math('ADD', h, .16))
    cv = t.add('ShaderNodeCombineXYZ')
    t.l.new(t.math('MULTIPLY', x, k), cv.inputs[0])
    t.l.new(t.math('MULTIPLY', y, k), cv.inputs[1])
    n = t.noise(.95, 9, .56, vec=cv.outputs[0])
    m = t.math('MULTIPLY', t.step(n, .53, .66), t.step(z, .015, .10))
    c = t.mix(m, c, t.mix(t.step(n, .58, .80), (1.0, .99, .96), (.74, .82, .92)))
    t.l.new(c, bg.inputs[0])
    bg.inputs[1].default_value = 1.1


def build():
    collection('Beach')
    mats()
    world()
    grid('Sand near', -9, 8, -7, 7, 340, 280, ground, 'sand')
    far = lambda x, y: ground(x, y) - (.12 if -8.9 < x < 7.9 and -6.9 < y < 6.9 else 0)
    grid('Sand', -46, 46, -26, 34, 230, 150, far, 'sand')
    grid('Sea', -400, 400, -700, SHORE + 6, 4, 4, lambda x, y: -.62, 'sea')
    s = bpy.data.lights.new('Sun', 'SUN')
    s.energy, s.angle, s.color = 5.2, .012, (1, .87, .68)
    so = bpy.data.objects.new('Sun', s)
    lib.COL.objects.link(so)
    so.rotation_euler = (math.radians(47), 0, math.radians(118))
    for i, (x, y, h, l) in enumerate(((-6.8, -9.6, 3.5, .4), (-24, -9.5, 5.4, 2.6), (-29, -5.0, 6.0, -.5), (-26, -1.5, 5.2, .5), (7.0, -9.8, 3.6, 2.8), (24, -9.5, 5.4, .6), (29, -5.5, 6.0, 3.6), (26, -1.5, 5.0, 2.9))):
        palm((x, y, ground(x, y)), h, l, i)
    for i, (x, y, k) in enumerate(((-7.6, -6.7, 1.1), (-8.9, -7.6, .75), (-6.5, -7.6, .5), (7.4, -7.8, 1.25), (8.9, -8.6, .8), (6.1, -8.4, .45), (-17, -12, 2.2), (18, -13, 2.6), (3.0, -6.4, .22), (-3.6, -5.8, .28), (-12.5, 3.5, .9), (9.5, 2.5, .6))):
        rock((x, y, ground(x, y) + k * .12), k, i + 1)
    r = random.Random(3)
    for i in range(150):
        x, y = r.uniform(-20, 20), r.uniform(-8, 10)
        if math.hypot(x, y) > 6.2 and noise.noise(V((x * .25, y * .25, 5))) > -.05:
            tuft((x, y, ground(x, y) - .02), r.uniform(.35, .8), i)
    # headlands across the bay
    def head(cx, cy, rx, ry, hh, sd):
        def f(x, y):
            u = math.hypot((x - cx) / rx, (y - cy) / ry)
            n = noise.fractal(V((x * .035, y * .035, sd)), 1, 2, 6)
            return -3 + hh * smooth(1, .25, u - .22 * n) * (1 + .28 * n)
        grid('Headland', cx - rx * 1.5, cx + rx * 1.5, cy - ry * 1.5, cy + ry * 1.5, 130, 90, f, 'head')
    head(-170, -190, 80, 45, 24, 2)
    head(170, -200, 80, 45, 26, 5)
    head(4, -360, 95, 40, 30, 8)
    # boards planted in the sand, borrowed from the roof
    b = bpy.data.objects['Surfboard']
    for i, (x, y, a, tilt) in enumerate(((-3.0, -6.5, .5, .10), (-2.3, -6.8, .2, -.07), (4.2, -7.0, -.4, .08))):
        o = b.copy()
        lib.COL.objects.link(o)
        o.location = (x, y, ground(x, y) + .86)
        o.rotation_euler = (0, -pi / 2 + tilt, a + pi / 2)
    # driftwood
    for x, y, a, L in ((-2.4, -5.4, .3, 1.7), (3.9, -5.0, -.5, 1.2), (6.0, 1.6, 1.0, 1.4)):
        d = V((cos(a), sin(a), 0))
        g = lambda k: V((x, y, 0)) + d * k * L + V((0, 0, ground(x + d.x * k * L, y + d.y * k * L) + .05))
        tube('Driftwood', [g(-.5), g(-.2) + V((0, 0, .06)), g(.15) + V((0, 0, .02)), g(.5) + V((0, 0, .16))], .075, 'wood')
        tube('Driftwood twig', [g(.1), g(.2) + V((.05, .12, .22)), g(.3) + V((.08, .25, .34))], .030, 'wood')
