# Beyond the ground cars drive on: green hills behind the airport that turn into the ski valley's mountains, a village in the snow, clouds, sun and sky. Runs inside dress.py.
from mathutils.bvhtree import BVHTree
wave = lambda x, y, k: np.sin(x * .0071 * k + 1.3) * np.cos(y * .0063 * k + .4) + .6 * np.sin(x * .0131 * k - y * .0113 * k + 2.1) + .35 * np.sin(x * .023 * k + y * .019 * k); ease_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
out_ = np.r_[0, 4, 12, 24, 44, np.linspace(70, 420, 11), np.linspace(480, 1900, 25)]; gx, gy = [np.r_[a - out_[::-1], np.linspace(a, b, int((b - a) / 27))[1:-1], b + out_] for a, b in ((X0, X1), (Y0, Y1))]; U, W_ = np.meshgrid(gx, gy); e = np.maximum.reduce([X0 - U, U - X1, Y0 - W_, W_ - Y1, 0 * U])
base = np.array([[ht(min(max(x, X0), X1), min(max(y, Y0), Y1)) for x in gx] for y in gy]); far_plain = np.interp(e / .8, (0, 260, 900, 1600), (0, 20, 36, 10)); winter = ease_(950, 1500, U); t = ease_(0, 200, e)
hill = 22 + ease_(110, 520, e) * (20 + 24 * wave(U, W_, 1)); crag = ski.far.Crags(41).ridge(U, W_, 430.); peak = ease_(520, 1300, e) * (np.maximum(0, 30 + 90 * np.abs(wave(U, W_, .62))) * (1 - winter) + 560 * np.clip(crag - .25, 0, 1) ** 1.15 * winter)
for x, y, wide, high in ((2950, 260, 520, 330), (2700, 900, 480, 300), (2850, -760, 520, 340), (1950, 1250, 420, 250), (1800, -1300, 430, 240), (3500, -200, 620, 420)): peak += high * np.clip(1 - np.hypot(U - x, W_ - y) / wide, 0, 1) ** 1.3 * (.7 + .6 * crag)
H = np.where(e <= .01, base - 3, np.maximum((base - .25) * (1 - t) + hill * t, np.where(e < 210, base * (1 - e / 210.) + 15 * e / 210. + .8 * ease_(0, 30, e) - .25, far_plain + 3)) + peak)
q = np.zeros((*U.shape, 3)) + rgb('8fd062'); lay = lambda c, w: q.__iadd__(np.clip(w, 0, 1)[..., None] * (rgb(c) - q)); lay('4db26c', ease_(-.2, .9, -wave(U, W_, 1.7))); lay('c0e468', ease_(.4, 1.3, wave(U, W_, 1.7)) * .8); lay('8fc6a0', ease_(420, 900, e) * .7); lay('b9a3cf', ease_(40, 130, peak) * (1 - winter)); lay('ffe6df', ease_(120, 190, peak) * (1 - winter))
gz = np.gradient(H, axis=0) / np.maximum(np.gradient(gy)[:, None], 1), np.gradient(H, axis=1) / np.maximum(np.gradient(gx)[None], 1); steep = np.hypot(*gz); snow = ease_(.35, .65, winter + .22 * wave(U, W_, 2.6)); lay('f3f1fb', snow); lay('d9dcf5', snow * ease_(-.1, .9, -wave(U, W_, 2.1)) * .7); lay('8c86b4', winter * ease_(.62, .95, steep) * ease_(480, 620, e)); lay('ffe3dc', winter * ease_(170, 320, peak) * ease_(.8, .4, steep) * .6)
w_ = len(gx); F_ = [(j * w_ + i, j * w_ + i + 1, j * w_ + w_ + i + 1, j * w_ + w_ + i) for j in range(len(gy) - 1) for i in range(w_ - 1) if not (X0 - .01 <= gx[i] and gx[i + 1] <= X1 + .01 and Y0 - .01 <= gy[j] and gy[j + 1] <= Y1 + .01)]; H[e <= .01] = base[e <= .01] - .12; co = np.stack([U, W_, H], -1).reshape(-1, 3)
FAR = painted('Far fields', 0, .85, 0, 0); shades = np.c_[np.clip(q.reshape(-1, 3), 0, 1) ** 2.2, np.ones(len(co))].astype('f')
for part in range(4):                                                                        # west, middle, east, so the game can leave out what's behind you
    lo, hi = [(-1e9, 500), (500, 1200), (1200, 1900), (1900, 1e9)][part]; Fp = [f for f in F_ if lo <= (co[f[0]][0] + co[f[1]][0]) / 2 < hi]; used = sorted({k for f in Fp for k in f}); new = {k: i for i, k in enumerate(used)}; me = db.meshes.new('Far land %d' % part); me.from_pydata(co[used].tolist(), [], [tuple(new[k] for k in f) for f in Fp]); me.polygons.foreach_set('use_smooth', [True] * len(Fp)); a = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); a.data.foreach_set('color', shades[used].ravel()); me.color_attributes.active_color = a; me.materials.append(FAR); put('Far land %d' % part, me, Matrix(), '12')
tree = BVHTree.FromPolygons([V(v) for v in co], F_)
def far(x, y): hit = tree.ray_cast(V((x, y, 1500)), V((0, 0, -1))); return hit[0].z if hit[0] else ht(x, y)
def yonder(name, x, y, ang, up=-.6, size=1., f=None, room=20.): taken.append((x, y, room)); return stand(name, at(x, y, far(x, y) + up) @ rot('Z', ang), f, '12', size)


for i, (x, y, t) in enumerate(((X0 - 40, 120, -20), (X0 - 44, -140, 25), (60, Y1 + 46, -80), (420, Y1 + 50, -100), (700, Y0 - 50, 80))): yonder('Whole plane %d' % (i % 4), x, y, t, -.1, 1.15, room=30)
yonder('Hangar 0', X0 - 60, 40, 0, -1.2, 1.15, room=36); yonder('Hangar 1', 240, Y1 + 60, -90, -1.2, 1.15, room=36); yonder('Radar', 560, Y1 + 60, -60); yonder('Fuel tanks', 340, Y0 - 60, 90, room=34)
V_ = {**ski.far.church(ski.M), **{k: v for i in range(3) for k, v in ski.far.chalet(ski.M, i).items()}}; H_ = ski.far.hotel(ski.M); r_v = np.random.default_rng(4)
def village(parts, x, y, ang, size=1., z=None):
    taken.append((x, y, 14 * size)); z = far(x, y) if z is None else z
    for n_, me in parts.items(): put(n_, me, at(x, y, z - .5) @ rot('Z', ang), '12', size)
church = {k: v for k, v in V_.items() if 'halet' not in k}; huts = [{k: v for k, v in V_.items() if k.startswith('Chalet %d' % i)} for i in range(3)]; nose = float(R.line(R.L + 60)[2])
village(H_ if isinstance(H_, dict) else {'Hotel': H_}, X1 + 60, -20, degrees(nose) + 90, 1.9); village(church, X1 + 40, -190, degrees(nose) + 60, 2.)
for i in range(26):                                                                          # chalets up the slopes on both sides of the runway's end
    x, y = ((X1 + r_v.uniform(20, 260), r_v.uniform(-300, 260)), (r_v.uniform(1500, X1), Y1 + r_v.uniform(16, 150)), (r_v.uniform(1500, X1), Y0 - r_v.uniform(16, 130)))[i % 3]
    if all(hypot(x - p, y - q_) > k + 14 for p, q_, k in taken): village(huts[i % 3], x, y, degrees(atan2(-60 - y, 1900 - x)) + 90 + r_v.uniform(-25, 25), r_v.uniform(1.3, 1.8))
for i in range(20): t = radians(9 + i * 18); g_ = np.random.default_rng(i); stand('Cumulus %d' % (i % 4), at(1030 + 1900 * cos(t), -10 + 1350 * sin(t), float(g_.uniform(300, 520))) @ rot('Z', degrees(t) + 90), None, '12', 2.1)
# ---- A pink morning. The same sun as on the airport's map
sun = db.objects.new('Sun', db.lights.new('Sun', 'SUN')); cols['13'].objects.link(sun); sun['look'] = '13'; sun.data.energy = 6.4; sun.data.angle = .03; sun.data.color = (1, .83, .68); sun.rotation_euler = V((-.52, -.56, .62)).to_track_quat('Z', 'Y').to_euler()
w = s.world = db.worlds.new('Pink morning'); w.use_nodes = True; w.use_fake_user = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); ra = N('ShaderNodeValToRGB'); bg = N('ShaderNodeBackground'); out = N('ShaderNodeOutputWorld'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], ra.inputs[0]); nt.links.new(ra.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0]); bg.inputs[1].default_value = .72
E_ = ra.color_ramp.elements; E_[0].position = 0.; E_[0].color = (1.35, .84, .55, 1); E_[1].position = 1.; E_[1].color = (.05, .25, .85, 1)
for p_, c_ in ((.07, (1.3, .74, .64, 1)), (.20, (1., .62, .86, 1)), (.42, (.32, .58, 1.1, 1))): E_.new(p_).color = c_
