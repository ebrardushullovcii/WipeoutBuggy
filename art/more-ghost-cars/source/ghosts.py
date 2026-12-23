"""The ghosts of the tow truck, the ice cream truck and the shopping cart: a sheet that is too short, two eye holes and the washing instructions.

Sheet, skeleton and clips come from last-weapons/source/ghosts.py. New here: the eyes and the tag lie on the cloth instead of being stretched over it, and every sheet has one thing of its own.
"""
# eye: x and z of the middle, half width and height. hem: height above the ground. tag: middle and size. puff: how far out the exhaust is. stiff: how far an eye may bend back at a fold
GC3 = {
    'tow': dict(eye=(.62, 1.24, .28, .35), hem=.78, tag=(0, 1.62, .80), puff=.62),
    'icecream': dict(eye=(.60, 1.12, .27, .34), hem=.76, tag=(0, 1.40, .90), puff=1.02),
    'cart': dict(eye=(.60, 1.62, .24, .32), hem=.70, tag=(0, 1.42, .85), puff=.45, stiff=.05),
}
NAMES = {'tow': 'TowTruck', 'icecream': 'IceCreamTruck', 'cart': 'ShoppingCart'}      # as in data/cars.csv


class Cloth:
    """Finds places on the finished sheet, and lays flat things on it."""
    def __init__(self, tree, eye, tag, back, stiff=9):
        self.tree, self.tag, self.back, self.stiff = tree, tag, back, stiff; ex, ez = eye[:2]; self.eye = {}
        for s in (-1, 1): p, right, up, normal = self.place(V((s * ex, -20, ez)), Y, .20, up=Z); normal = (normal - Y * (2 if stiff < 1 else 0)).normalized(); up = (Z - normal * normal.z).normalized(); self.eye[s] = (p, up.cross(normal), up, normal, V((s * ex, 0, ez)))
        # the tag is a card that hangs from two pegs: straight, and just clear of the cloth in every row
        tx, tz, ts = tag; n = 10; rows = [max(back(tx + ts * (i / n - .5), tz + ts * (j / n - .5)).y for i in range(n + 1)) for j in range(n + 1)]
        self.top = rows[-1]; self.lean = max(0, max((rows[j] - self.top) / (ts * (1 - j / n)) for j in range(n)))

    def place(self, start, way, r, up=Y):
        """Middle, right, up and outward direction of the cloth where a ray meets it, averaged over a circle of radius r."""
        way = V(way).normalized(); p, n, i, d = self.tree.ray_cast(start, way); side = way.orthogonal().normalized(); other = way.cross(side); normal = V((0, 0, 0))
        assert p, ('no cloth at', start)
        for k in range(16):
            a = tau * k / 16; q, m, i, d = self.tree.ray_cast(start + (side * cos(a) + other * sin(a)) * r, way)
            if q: normal += m if m.dot(way) < 0 else -m
        normal.normalize(); up = V(up); up = (up - normal * up.dot(normal)).normalized(); return p, up.cross(normal), up, normal

    def lay(self, at, x, y, o):
        """Point x to the right and y up from a place, o above the cloth."""
        p, right, up, normal = at[:4]; q = p + right * x + up * y; h, n, i, d = self.tree.ray_cast(q + normal * .5, -normal, 1.2); return (h or q) + normal * o

    def on(self, x, z, o=0.):
        if self.stiff < 1 and o > .06: o += .03        # the light in the eye stays clear of a black that hardly bends
        at = self.eye[1 if x > 0 else -1]; q = self.lay(at, x - at[4].x, z - at[4].z, o); back = o - self.stiff - (q - at[0]).dot(at[3]); return q + at[3] * max(0, back)

    def card(self, x, z, o=0.): return V((x, self.top + self.lean * (self.tag[1] + self.tag[2] / 2 - z) + .02 + o, z))

    def walk(self, at, way, stops):
        """Points on the way from a place along the cloth, over every edge. way: right and up, stops: how far each point is. Gives position, outward direction and heading."""
        p, right, up, normal = at[:4]; d = (right * way[0] + up * way[1]).normalized(); out = [(p, normal, d)]
        for before, stop in zip([0] + list(stops), stops):
            q = p + d * (stop - before); h, m, k, t = self.tree.ray_cast(q + normal * .12, -normal, .6); m = m if h and m.dot(normal) > 0 else normal
            normal = (normal + m * 1.5).normalized(); p = h or q; d = (d - normal * d.dot(normal)).normalized(); out.append((p, normal, d))
        return out

    def drip(self, b, at, way, start, length, w, colour):
        """A run of melted ice cream: starts beside a place, goes down the cloth and ends in a fat drop."""
        p, right, up, normal = at[:4]; first = (p + right * way[0], right, up, normal); far = start + length
        neck = far - w * 3.4; stops = [start * .8] + [start * 1.25 + (neck - start * 1.25) * k / 4 for k in range(5)] + [far - w * k for k in (2.3, 1.3, .55, .12)]
        shape = [(1.0, .008), (1.0, .026), (.86, .032), (.74, .032), (.64, .030), (.60, .028), (.92, .040), (1.12, .050), (.88, .040), (.40, .022)]
        fine = self.walk(first, (0, way[1]), [far * k / 40 for k in range(1, 41)]); path = [fine[max(1, round(40 * t / far))] for t in stops]; v0, f0 = len(b.v), len(b.f); G = []
        for (q, m, d), (half, high) in zip(path, shape): side = m.cross(d); G.append([b.vt(q + side * w * half * s + m * (high if s == 0 else high * .3)) for s in (-1, 0, 1)])
        for g, h in zip(G, G[1:]):
            for i in (0, 1): b.fc([g[i], h[i], h[i + 1], g[i + 1]], colour, [(.5, .72)] * 4)
        b.close(v0, f0, path[len(path) // 2][1])

    def blot(self, b, at, outline, o, colour, rings=3):
        """A flat patch with any outline that follows the cloth."""
        n = len(outline); cx = sum(p[0] for p in outline) / n; cy = sum(p[1] for p in outline) / n; v0, f0 = len(b.v), len(b.f); G = [[b.vt(self.lay(at, cx, cy, o))]]
        for r in range(1, rings + 1): G.append([b.vt(self.lay(at, cx + (x - cx) * r / rings, cy + (y - cy) * r / rings, o if r < rings else o * .35)) for x, y in outline])
        uv = lambda k: [(.5, .72)] * k
        for k in range(n):
            j = (k + 1) % n; b.fc([G[0][0], G[1][k], G[1][j]], colour, uv(3))
            for r in range(1, rings): b.fc([G[r][k], G[r + 1][k], G[r + 1][j], G[r][j]], colour, uv(4))
        b.close(v0, f0, at[3])


def oval(x, y, rx, ry, n=9, turn=0): return [(x + rx * cos(tau * k / n) * cos(turn) - ry * sin(tau * k / n) * sin(turn), y + rx * cos(tau * k / n) * sin(turn) + ry * sin(tau * k / n) * cos(turn)) for k in range(n)]


def paws(c, b):
    """The dachshund from the kennel has walked over the clean sheet, from the front corner over the hood and the roof and down again."""
    path = catmull([V((1.15, -2.25)), V((.55, -1.70)), V((-.15, -1.30)), V((-.35, -.70)), V((.05, -.10)), V((.42, .50)), V((.95, 1.05)), V((1.25, 1.75))], 12); step = .46; left = 0.; k = 0
    for p, q in zip(path, path[1:]):
        d = q - p; left -= d.length
        if left > 0: continue
        left += step; k += 1; d.normalize(); s = .13 * (1 if k % 2 else -1); at = c.place(V((p.x - d.y * s, p.y + d.x * s, 9)), -Z, .14, up=(d.x, d.y, 0)); r = .150
        c.blot(b, at, oval(0, -.30 * r, .62 * r, .50 * r, 10), .028, 'orange', 2)
        for x, y, t in ((-.72, .28, .45), (-.27, .72, .12), (.27, .72, -.12), (.72, .28, -.45)): c.blot(b, at, oval(x * r, y * r, .20 * r, .30 * r, 7, t), .028, 'orange', 1)


def melted(c, b):
    """Eight scoops under a warm sheet: every flavour soaks through and runs down, in front and behind."""
    ran = random.Random(4)
    for s in (-1, 1):
        for x, y, r, colour in ((1.60, 2.36, .25, 'nose'), (1.16, 2.34, .22, 'cream'), (.78, 2.31, .19, 'mint'), (.47, 2.27, .165, 'orange')):
            at = c.place(V((s * x, y, 9)), -Z, r * .7, up=Y); n = 18; v0, f0 = len(b.v), len(b.f); G = [[b.vt(at[0] + at[3] * .03)]]; w = [ran.uniform(1.0, 1.22) for _ in range(n)]; uv = lambda k: [(.5, .72)] * k
            walks = [c.walk(at, (sin(tau * k / n), cos(tau * k / n)), [r * w[k] * i / 3 for i in (1, 2, 3)]) for k in range(n)]
            for i in range(1, 4): G.append([b.vt(q + m * (.03 if i < 3 else .012)) for q, m, d in (walk[i] for walk in walks)])
            for k in range(n):
                j = (k + 1) % n; b.fc([G[0][0], G[1][j], G[1][k]], colour, uv(3)); [b.fc([G[i][k], G[i][j], G[i + 1][j], G[i + 1][k]], colour, uv(4)) for i in (1, 2)]
            for way in (-1, 1):
                for off, longer in ((-.55, ran.uniform(.9, 2.0)), (.0, ran.uniform(1.6, 3.4)), (.55, ran.uniform(.9, 2.2))):
                    c.drip(b, at, (off * r, way), r * .6, r * (.6 + longer), r * ran.uniform(.16, .22), colour)


def half_price(c, b):
    """The sheet is from the shop and still has its price on. One sticker on each side, and two times half price is free."""
    text = bpy.data.curves.new('t', 'FONT'); text.body = '-50%'; text.font = bpy.data.fonts.load(ART + '/screens/fonts/BowlbyOne-Regular.ttf', check_existing=True); text.align_x = 'CENTER'; text.align_y = 'CENTER'; text.resolution_u = 2; o = bpy.data.objects.new('t', text); COL.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); wide = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices); R_ = .43
    for s in (-1, 1):
        at = c.place(V((s * 9, .15, 1.45)), (-s, 0, 0), .35, up=Z); p, right, up, normal = at; far = max((c.lay(at, x * .1, y * .1, 0) - p).dot(normal) for x in range(-4, 5) for y in range(-4, 5) if x * x + y * y < 17)
        M = frame(right, up, normal, p + normal * (far + .035)) @ T(r=(0, 0, 12)); star_ = [(R_ * (1 if k % 2 else .84) * cos(tau * k / 28), R_ * (1 if k % 2 else .84) * sin(tau * k / 28)) for k in range(28)]
        b.prism(star_, .03, 'red', None, 0, M); b.prism(oval(0, 0, R_ * .76, R_ * .76, 24), .01, 'yellow', None, 0, M @ T((0, 0, .02))); k = R_ * 1.36 / wide; v0, f0 = len(b.v), len(b.f)
        with b.on(M @ T((0, 0, .032), s=(k, k * 1.25, 1))):
            ids = [b.vt(v.co) for v in me.vertices]
            for f in me.polygons: b.fc([ids[i] for i in f.vertices], 'navy', [(.5, .3)] * len(f.vertices))
        b.close(v0, f0, normal)


OWN = {'tow': ('GhostPaws_', paws), 'icecream': ('GhostStains_', melted), 'cart': ('GhostPrice_', half_price)}


def own_thing(car, cloth, skin):
    b = B(); name, make = OWN[car]; make(cloth, b); o = b.make(name + NAMES[car], None, sharp=30 if car == 'cart' else 85); skin(o); return o


# tight folds cross themselves and look torn once the sheet is thinned out, so they are ironed a little first
IRON = " for k in range(5):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)\n"
script = open(LAST + '/source/ghosts.py', encoding='utf8').read()
for a, b in (("'GhostSheet_'+car.capitalize()", "'GhostSheet_'+NAMES[car]"), ("nm=car.capitalize();", "nm=NAMES[car];"),
             ("b=B()\n def on(x,z,o=.0):", "b=B()\n def on_front(x,z,o=.0):"),                                       # eyes: across the cloth, not straight from the front
             (" def oval(x,z,a,c_,sw,o,n=22,jag=0):", " back_=lambda x,z:(lambda h:h[0] if h[0] else V((x,lo.y,z)))(T3.ray_cast(V((x,hi.y+3,z)),V((0,-1,0))));cloth=Cloth(T3,C['eye'],C['tag'],back_,C.get('stiff',9));on=cloth.on\n def oval(x,z,a,c_,sw,o,n=22,jag=0):"),
             ("b.vt(back(tx+ts*(i/n-.5),tz+ts*(j/n-.5),.085+.05*ts*(1-j/n)))", "b.vt(cloth.card(tx+ts*(i/n-.5),tz+ts*(j/n-.5)))"),
             ("p=back(tx+s*ts*.38,tz+ts*.5,.13)", "p=cloth.card(tx+s*ts*.38,tz+ts*.5,.02)"),
             (" for v in bm.verts:\n  if v.co.z<C['hem']+.02", IRON + " for v in bm.verts:\n  if v.co.z<C['hem']+.02"),
             ("skin(g_);", "skin(g_);own_thing(car,cloth,skin);")):
    assert script.count(a) == 1, a; script = script.replace(a, b)
exec(compile(script, 'ghosts.py', 'exec')); GC = GC3
INSPECT = {'Ghost_TowTruck': (0, 0, 0), 'Ghost_IceCreamTruck': (5, 0, 0), 'Ghost_ShoppingCart': (10, 0, 0)}


def build(cars=tuple(GC3)):
    collection('Ghost cars, three more'); return [ghost_car(c) for c in cars]
