"""The limo's ghost: one bed sheet is not enough, so it's three, sewn together with crooked stitches, and still too short at the back.
Cloth, skeleton, clips and tests are those of ../../more-ghost-cars and ../../last-weapons, whose scripts are only read.
ghost.py drape             drops the cloth on the finished limo, about a minute -> ../work/ghost/drape_limo.blend
ghost.py package           ../limo-ghost.blend, and .glb with two lighter versions
ghost.py verify            opens them again: bones, clips, weights, every clip in every GLB, the real wheels under the sheet
ghost.py look <clip:frame> <samples> <width> az:el ...     quick look"""
import os, re, sys
SRC_ = os.path.dirname(os.path.abspath(__file__)); ROOT_ = os.path.dirname(SRC_); ART_ = os.path.dirname(ROOT_); MG = ART_ + '/more-ghost-cars/source'
A_ = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; WHAT = A_[0]; sys.dont_write_bytecode = True; os.makedirs(ROOT_ + '/work/ghost', exist_ok=True); G = {'__name__': '__main__', '__file__': MG + '/start.py', '__builtins__': __builtins__}
read = lambda n: open(MG + '/' + n, encoding='utf8').read()

CARS_ = "exec(compile(open(LAST + '/source/cars.py', encoding='utf8').read(), 'cars.py', 'exec')); CARS = {'limo': dict(file='stretch-limo/stretch-limo.blend', coll='STRETCH LIMO', skip=('Mirror',), limit=400, grow=.05, mesh=.085, ky=.62, kx=.70)}"
SEAMS = ((-1.02, 5), (1.18, -7))          # where the three sheets meet, and how crooked, in degrees
SHORT = 1.02                              # the hem of the last sheet
MORE = r'''
GC3 = {'limo': dict(eye=(.56, .88, .25, .27), hem=.52, tag=(0, 1.42, .62), puff=.72)}; NAMES = {'limo': 'StretchLimo'}


def sheets(ob):
    """Cuts the cloth along two crooked lines, gives every piece its own pattern, and takes too much off the last one."""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); all_ = lambda: bm.verts[:] + bm.edges[:] + bm.faces[:]; no = lambda a: V((-sin(radians(a)), cos(radians(a)), 0)); side = lambda p, k: (p - V((0, SEAMS[k][0], 0))).dot(no(SEAMS[k][1]))
    for y, a in SEAMS: bmesh.ops.bisect_plane(bm, geom=all_(), dist=.012, plane_co=(0, y, 0), plane_no=no(a))
    last = [f for f in bm.faces if side(f.calc_center_median(), 1) > 0]; geom = list({*last, *(e for f in last for e in f.edges), *(v for f in last for v in f.verts)}); r = bmesh.ops.bisect_plane(bm, geom=geom, dist=.004, plane_co=(0, 0, SHORT), plane_no=(0, 0, 1)); hem = [v for v in r['geom_cut'] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if side(f.calc_center_median(), 1) > 0 and f.calc_center_median().z < SHORT], context='FACES')
    for v in hem:
        if v.is_valid and side(v.co, 1) > .02: v.co.z += .035 * sin(v.co.x * 7 + v.co.y * 5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); base = me.materials[0]
    for n in ('Roses', 'Picnic'):
        m = base.copy(); m.name = 'M_Weapons6_Sheet_' + n; i = bpy.data.images.load(LAST + '/source/maps/Sheet_%s.png' % n, check_existing=True); i.pack(); me.materials.append(m)
        for t in m.node_tree.nodes:
            if t.type == 'TEX_IMAGE': t.image = i
    for f in me.polygons: f.material_index = 2 if side(f.center, 1) > 0 else 1 if side(f.center, 0) > 0 else 0
    bm.free()


def stitches(c, b):
    """A fat seam, and red thread across it. Nobody here can sew."""
    ran = random.Random(9)
    for k, (y, a) in enumerate(SEAMS):
        d = V((cos(radians(a)), sin(radians(a)), 0)); mid = V((0, y, .55)); fine = []
        for i in range(161):          # around the cloth, from the left hem over the roof to the right hem
            t = radians(-8 + 196 * i / 160); way = -(d * cos(t) + Z * sin(t)); p, n, j, far = c.tree.ray_cast(mid - way * 4, way, 3.9)
            if p: fine.append((p, n if n.dot(way) < 0 else -n))
        path = [fine[0]]
        for q in fine:
            if (q[0] - path[-1][0]).length > .055: path.append(q)
        b.tube([p + n * .004 for p, n in path], .017, 'ghostdk', 4, ends=True); go = 0; nxt = .06; i = 0
        for (p, n), (q, m) in zip(path, path[1:]):
            go += (q - p).length
            if go < nxt: continue
            nxt = go + ran.uniform(.13, .21); i += 1; along = (q - p).normalized(); across = n.cross(along).normalized()
            for turn in ((ran.uniform(-38, 38),) if i % 6 else (42, -42)):          # every sixth one is a cross, to be sure
                w = across * cos(radians(turn)) + along * sin(radians(turn)); r = ran.uniform(.075, .125); pts = []
                for s in (-1, -.55, 0, .55, 1): h, m2, j, e = c.tree.ray_cast(p + w * r * s + n * .25, -n, .6); pts.append((h or p + w * r * s) + n * (.004 if abs(s) == 1 else .026 if s else .036))
                b.tube(pts, .015, 'red', 5)
        if k: end, n = path[-4]; n = (n + Z * .2).normalized(); b.tube([end + n * .02, end + n * .07 - Z * .10, end + n * .05 - Z * .24, end + n * .09 - Z * .30], .0135, 'red', 5, sm=3, ends=True); f = end + n * .09 - Z * .30; b.tube([f, f - Z * .10 + n * .01, f - Z * .50 + n * .04], [(.034, .014), (.026, .020), (.003, .003)], 'chrome', 7, ends=True)          # and the needle is still on it


OWN = {'limo': ('GhostSeams_', stitches)}
'''
def ready(text):
    """Puts the limo into one of their scripts."""
    text = re.sub(r"exec\(compile\(open\(os\.path\.dirname\(os\.path\.abspath\(__file__\)\) \+ '/start\.py'[^\n;]*?'exec'\)\)", 'pass', text)
    text = re.sub(r"exec\(compile\(open\(HERE ?\+ ?'/cars\.py', ?encoding='utf8'\)\.read\(\), ?'cars\.py', ?'exec'\)\)", 'exec(CARS_)', text)
    return re.sub(r"exec\(compile\(open\(HERE \+ '/ghosts\.py', encoding='utf8'\)\.read\(\), 'ghosts\.py', 'exec'\)\)", 'exec(GHOSTS)', text)
def run(name, *swaps):
    t = ready(read(name))
    for a, b in swaps: assert a in t, (name, a); t = t.replace(a, b)
    G['__file__'] = MG + '/' + name; exec(compile(t, name, 'exec'), G)


keep = sys.argv; sys.argv = ['x', *A_[1:]]; exec(compile(read('start.py'), 'start.py', 'exec'), G); G.update(HOME=ROOT_, WORK=ROOT_ + '/work/ghost', CARS_=CARS_, SEAMS=SEAMS, SHORT=SHORT)
g = read('ghosts.py'); cut = g.index('# tight folds cross themselves'); a, b = "script = open(LAST", "for a, b in (("; assert a in g and b in g
g = g[:cut] + MORE + g[cut:]; g = g.replace(b, "for a, b in ((\" me=ob.data;P=[v.co.copy()\", \" sheets(ob);me=ob.data;P=[v.co.copy()\"), (", 1); g = re.sub(r'INSPECT = \{.*?\}', "INSPECT = {'Ghost_StretchLimo': (0, 0, 0)}", g); G['GHOSTS'] = g
if WHAT == 'drape': G['ARGS'] = ['limo']; run('drape.py')
elif WHAT == 'look': G['ARGS'] = ['limo', *A_[1:]]; run('look.py', ("W = 6.6; H = 4.4", "W = 8.4; H = 5.0"))
elif WHAT == 'package': run('package.py', ("'more-ghost-cars'", "'limo-ghost'"), ("('GhostPaws', 'GhostStains', 'GhostPrice')", "('GhostSeams',)"))
elif WHAT == 'verify':
    run('verify.py', ("{'TowTruck': ('tow', 28, .20), 'IceCreamTruck': ('icecream', 32, .20), 'ShoppingCart': ('cart', 25, .12)}", "{'StretchLimo': ('limo', 30, .15)}"), ("'/more-ghost-cars'", "'/limo-ghost'"), ('len(meshes) == 36', 'len(meshes) == 12'), ("materials} == mats", "materials} == mats | {'M_Weapons6_Sheet_Roses', 'M_Weapons6_Sheet_Picnic'}"))
