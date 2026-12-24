# Beyond the fence, where no car ever gets: land, skyline, clouds, light and sky. Runs inside look.py.
from mathutils.bvhtree import BVHTree
wave = lambda x, y, k: np.sin(x * .0071 * k + 1.3) * np.cos(y * .0063 * k + .4) + .6 * np.sin(x * .0131 * k - y * .0113 * k + 2.1) + .35 * np.sin(x * .023 * k + y * .019 * k)
out_ = np.r_[0, 3, 8, 16, 28, np.linspace(44, 420, 16), np.linspace(480, 2100, 22)]; gx, gy = [np.r_[a - out_[::-1], np.arange(a, b, 10.)[1:], b + out_] for a, b in ((X0, X1), (Y0, Y1))]; U, W_ = np.meshgrid(gx, gy); e = np.maximum.reduce([X0 - U, U - X1, Y0 - W_, W_ - Y1, 0 * U]); ease_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
base = np.array([[ht(min(max(x, X0), X1), min(max(y, Y0), Y1)) for x in gx] for y in gy]); t = ease_(0, 200, e); hill = 11 + ease_(110, 520, e) * (16 + 19 * wave(U, W_, 1)); peak = ease_(1000, 1900, e) * np.maximum(0, 40 + 190 * np.abs(wave(U, W_, .62)) ** .9 + 45 * wave(U, W_, 2.3)); H = (base - .3) * (1 - t) + hill * t + peak
q = np.zeros((*U.shape, 3)) + rgb('8fd062'); lay = lambda c, w: q.__iadd__(np.clip(w, 0, 1)[..., None] * (rgb(c) - q)); lay('4db26c', ease_(-.2, .9, -wave(U, W_, 1.7))); lay('c0e468', ease_(.4, 1.3, wave(U, W_, 1.7)) * .8); lay('8fc6a0', ease_(420, 900, e) * .7); lay('b9a3cf', ease_(40, 130, peak)); lay('ffe6df', ease_(150, 215, peak))
w_ = len(gx); F_ = [(j * w_ + i, j * w_ + i + 1, j * w_ + w_ + i + 1, j * w_ + w_ + i) for j in range(len(gy) - 1) for i in range(w_ - 1) if not (X0 - .01 <= gx[i] and gx[i + 1] <= X1 + .01 and Y0 - .01 <= gy[j] and gy[j + 1] <= Y1 + .01)]
used_ = sorted({k for f in F_ for k in f}); new_ = {k: i for i, k in enumerate(used_)}; co = np.stack([U, W_, H], -1).reshape(-1, 3)[used_]; F_ = [tuple(new_[k] for k in f) for f in F_]; o = db.objects['Far land']; old = o.data; me = db.meshes.new('new'); me.from_pydata(co.tolist(), [], F_); me.polygons.foreach_set('use_smooth', [True] * len(F_)); a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); a.data.foreach_set('color', np.c_[np.clip(q.reshape(-1, 3)[used_], 0, 1) ** 2.2, np.ones(len(co))].astype('f').ravel()); me.materials.append(db.materials.get('Far fields') or painted('Far fields', 0, .85, .0, 0)); o.data = me; db.meshes.remove(old); me.name = 'Far land'
tree = BVHTree.FromPolygons([V(v) for v in co], F_)
def far(x, y): hit = tree.ray_cast(V((x, y, 900)), V((0, 0, -1))); return hit[0].z if hit[0] else ht(x, y)
stand = []                                                                                   # what the trees leave room for


def yonder(name, x, y, ang, up=-.6, size=1.): stand.append((x, y, 34. if 'plane' in name or 'Hangar' in name else 18.)); return piece(name, x, y, ang, far(x, y), FLAT, up, size)


yonder('Main hall', 0, Y1 + 42, -90, -1.5, 1.25)
for i, y in enumerate((-60, 0, 60)): yonder('Hangar %d' % i, X0 - 62, y, 0, -1.2, 1.15)
yonder('Radar', X0 - 40, 150, -30); yonder('Fuel tanks', X1 + 48, 118, 190); yonder('Radar', X1 + 90, -200, 150, size=.8)
for i, (x, y, t) in enumerate(((X1 + 46, -30, 165), (X1 + 50, -92, 172), (-70, Y0 - 44, 78), (-10, Y0 - 48, 84), (150, Y0 - 44, 100), (X0 - 46, -150, 15), (-160, Y1 + 46, -80), (165, Y1 + 46, -100))): yonder('Whole plane %d' % (i % 4), x, y, t, -.1, 1.15)
for k, (a, b, fixed, t) in enumerate(((X0, X1, Y0 + 1.5, 90), (X0, X1, Y1 - 1.5, 90), (Y0, Y1, X0 + 1.5, 0), (Y0, Y1, X1 - 1.5, 0))):      # the fence round the airfield, bent with the ground
    if k == 0: b_ = Batch(71)
    for m in np.arange(a, b, 5.):
        q0, q1 = ((m, fixed), (min(m + 5, b), fixed)) if t else ((fixed, m), (fixed, min(m + 5, b))); z0, z1 = ht(*q0), ht(*q1); A_, B2 = V((*q0, z0)), V((*q1, z1)); b_.tube([A_, A_ + V((0, 0, 2.5))], .1, 5, CREAM); [b_.tube([A_ + V((0, 0, h_)), B2 + V((0, 0, h_))], .055, 4, CREAM if h_ > 2 else MINT) for h_ in (.35, 1.3, 2.35)]; b_.tube([A_ + V((0, 0, .35)), B2 + V((0, 0, 2.35))], .04, 3, MINT)
put('Airfield fence', mesh('Fence round the airfield • float', dict(paint=b_)), (0, 0, 0), 0, FLAT)
for i in range(16): t = radians(12 + i * 22.5); r = np.random.default_rng(i); piece('Cumulus %d' % (i % 4), 1250 * cos(t), 1250 * sin(t), degrees(t) + 90, float(r.uniform(190, 420)), FLAT, 0, 1.7)
# ---- A pink morning: low warm sun from the south-east, so everything the car drives towards has a bright side
sun = db.objects['Sun']; sun.data.energy = 6.4; sun.data.angle = .03; sun.data.color = (1, .83, .68); sun.rotation_euler = V((.62, -.46, .60)).to_track_quat('Z', 'Y').to_euler()
w = s.world; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); ra = N('ShaderNodeValToRGB'); bg = N('ShaderNodeBackground'); out = N('ShaderNodeOutputWorld'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], ra.inputs[0]); nt.links.new(ra.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0]); bg.inputs[1].default_value = .72
E_ = ra.color_ramp.elements; E_[0].position = 0.; E_[0].color = (1.35, .84, .55, 1); E_[1].position = 1.; E_[1].color = (.05, .25, .85, 1)
for p_, c_ in ((.07, (1.3, .74, .64, 1)), (.20, (1., .62, .86, 1)), (.42, (.32, .58, 1.1, 1))): E_.new(p_).color = c_
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = .7
