"""The wave under the golden board on the last ride. kings-wave is the one he throws at you: 5.3 m of water with a crown on top, far too tall to
carry a board. This one lies low in the middle, stands up on both sides and wears the crown round the stern.

blender -b -P ride_wave.py            writes ../kings-ride-wave.blend and .glb

Origin on the water, below the middle of the board: the origin of kings-board belongs LIFT metres above it. Forward is -Y.
Water, foam and pictures are taken from kings-wave.blend, so both waves look the same. Bones and clips have the same names."""
from base import *
import water as W

LIFT, WIDE = .9, 7.2                                    # finale.json: the board at 27.4 m, the lake at 26.5 m
BONES = {'root': ((0, 0, 0), (0, 0, 1), None), 'mid': ((0, 1, 0), (0, 1, 1), 'root'), 'lip': ((0, 4.6, 0), (0, 5.4, .5), 'mid'), 'crown': ((0, 6.1, .1), (0, 6.1, 1.6), 'lip')}
for s, t in ((1, '.L'), (-1, '.R')): BONES.update({'wing' + t: ((s * 3.2, 1.4, 0), (s * 3.2, 1.4, 1.2), 'mid'), 'tip' + t: ((s * 4.7, 1.6, 1.3), (s * 4.7, 1.0, 2.2), 'wing' + t)})
SLAB = [(-5.0, -.25), (-4.5, .0), (-3.7, .16), (-2.7, .24), (-1.7, .26), (-.6, .26), (.5, .26), (1.6, .26), (2.7, .26), (3.8, .26), (4.8, .2), (5.7, .02), (6.6, -.25)]
FACE = [(0, -.06), (.5, .07), (1.25, .25), (1.55, .5), (1.15, .75), (.2, .91), (-.35, .9), (-.2, .99), (.9, 1.0), (2.2, .85), (3.4, .5), (4.8, .19), (6.2, -.06)]      # the outline of kings-wave


def section(x):
    """One slice at x from -1 to 1: flat under the board, a curling shoulder on either side of it."""
    a = abs(x); k = float(np.interp(a, [0, .335, .42, .5, .6, 1], [0, 0, .3, .75, 1, 1])); H = float(np.interp(a, [0, .36, .5, .62, .72, .84, .94, 1], [.3, .5, 1.55, 2.15, 2.1, 1.35, .5, .12])); y0 = -2.7 + 2.6 * a ** 2; deep = .62
    return [(x * WIDE, (1 - k) * ys + k * (y0 + yf * deep * (.6 + .4 * min(1, H / 2))), (1 - k) * zs + k * zf * H) for (ys, zs), (yf, zf) in zip(SLAB, FACE)]


def blobs(o):
    """The foam of kings-wave, taken apart: every ball and every point of the crown with its own piece of the picture."""
    im = next(i for i in bpy.data.images if 'color' in i.name); px = np.empty(im.size[0] * im.size[1] * 4, 'f'); im.pixels.foreach_get(px); px = px.reshape(im.size[1], im.size[0], 4)
    def light(b): u = np.array([q for p in b['uv'] for q in p]); c = px[(u[:, 1] * im.size[1]).astype(int) % im.size[1], (u[:, 0] * im.size[0]).astype(int) % im.size[0], :3]; return float(np.quantile(c.min(1), .15))
    me = o.data; r = list(range(len(me.vertices))); uv = me.uv_layers[0].data
    def top(x):
        while r[x] != x: r[x] = r[r[x]]; x = r[x]
        return x
    for e in me.edges: r[top(e.vertices[0])] = top(e.vertices[1])
    P = {}
    for p in me.polygons: P.setdefault(top(p.vertices[0]), []).append(p)
    out = []
    for ps in P.values():
        ids = sorted({v for p in ps for v in p.vertices}); at = {v: i for i, v in enumerate(ids)}; q = np.array([me.vertices[v].co[:] for v in ids]); out.append({'v': q, 'f': [[at[v] for v in p.vertices] for p in ps], 'uv': [[uv[i].uv[:] for i in p.loop_indices] for p in ps], 'mid': (q.max(0) + q.min(0)) / 2, 'size': float(np.ptp(q, 0).max())})
    horns = sorted((b for b in out if np.ptp(b['v'][:, 2]) > 2 and b['mid'][2] > 4), key=lambda b: b['mid'][0]); assert len(horns) == 5
    big = sorted((b for b in out if b['size'] < 1.5 and 20 < len(b['v']) < 60), key=light); print('FOAM', len(big), [round(light(b), 2) for b in big[::12]]); return horns[2], big[len(big) * 2 // 3:]      # only the brightest: the others lay in the shade when they were baked


def build():
    R = random.Random(8); horn, balls = blobs(bpy.data.objects['KW_Foam']); sea, dry_ = bpy.data.objects['KW_Water'].data.materials[0], bpy.data.objects['KW_Foam'].data.materials[0]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    w = W.Water(); S = [cr(section(sin(pi / 2 * q) * .55 + q * .45), 2) for q in np.linspace(-1, 1, 45)]; n = len(S[0]) - 1
    P = w.grid(lambda u, v: S[int(round(u * 44))][int(round(v * n))], 44, n, lambda p, u, v: W.shade(p.z + .5, 3.1)); water = w.build('KR_Water', sea)
    v, f, uv, owner = [], [], [], []
    def put_(b, at_, size, bone, turn=0., lean=0., stretch=1., tilt=0.):
        M = Matrix.Translation(at_) @ Matrix.Rotation(lean, 4, 'Y') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Diagonal((size, size, size * stretch, 1)); k = len(v); c = V(b['mid'])
        v.extend(M @ (V(q) - c) for q in b['v']); f.extend([k + i for i in p] for p in b['f']); uv.extend(b['uv']); owner.extend([bone] * len(b['v']))
    def ball(p, r, bone): b = R.choice(balls); put_(b, V(p), 2 * r / b['size'], bone, R.uniform(0, tau), 0, .85)
    def row(line, r, step, bone, jump=.25, small=.5):
        """Foam along a line, big and small."""
        line = [V(p) for p in line]; d = 0; nxt = 0
        for a, c in zip(line, line[1:]):
            L = (c - a).length
            while nxt <= d + L:
                p = a.lerp(c, (nxt - d) / max(L, 1e-6)); q = r * R.uniform(.72, 1.2); b = bone(p) if callable(bone) else bone; ball(p + V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.4, .6))) * q * jump, q, b)
                if R.random() < small: e = R.uniform(0, tau); ball(p + V((cos(e), sin(e), R.uniform(-.1, .5))) * q * 1.05, q * R.uniform(.35, .55), b)
                nxt += step * R.uniform(.85, 1.15)
            d += L
    side = lambda q: '.L' if q.x > 0 else '.R'
    # king's board: 2.08 m to each side, this follows its rail from the nose to the tail
    rail = lambda t: 2.02 * max(0, 1 - abs(t) ** 3) ** .62
    for s_ in (-1, 1):
        row([(s_ * (rail(t) + .28), t * 5.3, .3 - .22 * max(0, -t - .72) / .28) for t in np.linspace(-.93, .9, 30)], .3, .46, 'mid')
        row([(s_ * (rail(t) + .62 + .3 * max(0, t)), t * 5.3, .3) for t in np.linspace(-.55, .8, 20)], .2, .5, 'mid')
        cols = [i for i in range(45) if (P[0][i].x > 0) == (s_ > 0) and abs(P[0][i].x) > .44 * WIDE]
        lip = [P[12][i] + V((0, -.06, .04)) for i in cols]; row(lip, .27, .36, lambda q: 'tip' + side(q)); row([P[15][i] + V((0, .12, .05)) for i in cols[1:-1]], .2, .4, lambda q: 'tip' + side(q), .5, .4); row([P[18][i] + V((0, .1, .02)) for i in cols[2:-3]], .15, .55, lambda q: 'tip' + side(q), .9, .3)
        row([P[0][i] + V((0, -.12, .1)) for i in cols], .3, .46, lambda q: 'wing' + side(q)); row([P[-1][i] + V((0, .0, .1)) for i in cols[::2]], .26, .6, lambda q: 'wing' + side(q))
    row([(x, 5.75 - .16 * x * x, .1) for x in np.linspace(-1.7, 1.7, 9)], .3, .42, 'lip'); row([(x, 6.5 - .2 * x * x, .02) for x in np.linspace(-2.6, 2.6, 11)], .34, .5, 'lip')
    # the crown, round the stern: the tallest point in the middle behind the board, two on each shoulder
    for x, size in ((-5.15, .4), (-3.85, .46), (0, .4), (3.85, .46), (5.15, .4)):
        lean = .16 * (x > 0) - .16 * (x < 0); long = 1.25; h = np.ptp(horn['v'][:, 2]) * size * long; up = Matrix.Rotation(lean, 3, 'Y') @ Matrix.Rotation(.1, 3, 'X') @ V((0, 0, 1)); foot = V((0, 6.1, -.05)); bone = 'crown'
        if x: j = min(range(45), key=lambda q: abs(P[0][q].x - x)); foot = P[17][j] - V((0, 0, .32)); bone = 'tip' + side(foot)
        put_(horn, foot + up * h * .5, size, bone, 0, lean, long, .1); ball(foot + up * h * .98, .19, bone)
    me = bpy.data.meshes.new('KR_Foam'); me.from_pydata(v, [], f); me.materials.append(dry_); me.shade_smooth(); me.uv_layers.new(name='UV').data.foreach_set('uv', [c for p in uv for q in p for c in q]); foam = bpy.data.objects.new('KR_Foam', me); bpy.context.scene.collection.objects.link(foam)
    c = coords(water); x, y, z = c.T; ax = np.abs(x); L = (x > 0) * 1.; wing = st(ax, 2.5, 3.7)[:, 0]; up = st(z, .9, 1.9)[:, 0] * wing; back = st(y, 4.4, 5.8)[:, 0] * (1 - wing); q = {'mid': (1 - wing) * (1 - back), 'lip': back}
    for t, k in (('.L', L), ('.R', 1 - L)): q['wing' + t] = wing * (1 - up) * k; q['tip' + t] = up * k
    put(water, q); put(foam, {b: np.array([float(o == b) for o in owner]) for b in set(owner)}); return [water, foam]


def clips(A):
    """Same names and lengths as in bigwave.py. In Roll the middle keeps still, so the water never touches the deck."""
    def p(rise=1, t=0, lean=0):
        q = my.Pose(BONES); q.set('mid', 0, 0, 0, off=(0, 0, -3.6 * (1 - rise))); q.set('lip', 5 * sin(t)); q.set('crown', 9 * sin(t - .9), 6 * sin(t + 1), 0)
        for i, (s, k) in enumerate(((1, '.L'), (-1, '.R'))): q.set('wing' + k, lean * .3, s * 2.5 * sin(t + i), 0, off=(0, .16 * sin(t + 1.4 + i), .05 * sin(t + i))); q.set('tip' + k, 7 * sin(t + .8 + i) + lean, 0, 0)
        return q
    ease_ = my.ease
    my.clip(A, 'Roll', 24, True, lambda f: p(1, tau * f / 24), floor=False); my.clip(A, 'Rise', 14, False, lambda f: p(my.track(f, (0, 0), (10, 1.08, 'out'), (14, 1)), tau * f / 24 - tau * 14 / 24, -10 * (1 - f / 14)), floor=False); my.clip(A, 'Break', 26, False, lambda f: p(1 - ease_(f / 26), tau * f / 24, 40 * ease_(f / 18)), floor=False)


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'kings-wave.blend')); S = bpy.context.scene; obs = build(); [bpy.data.armatures.remove(a) for a in list(bpy.data.armatures)]; bpy.data.orphans_purge(do_recursive=True)
    A = my.skeleton('KR_Rig', BONES); A['forward'] = '-Y'; A['scale'] = '1 unit = 1 m'; A['board_above'] = LIFT
    for o in obs: my.bind(o, A)
    clips(A); S.name = 'kings-ride-wave'
    for i in bpy.data.images:
        if i.packed_file: i.name = i.name.replace('kings-wave', 'kings-ride-wave')
    for o in S.objects: o.select_set(True)
    for t in A.animation_data.nla_tracks: t.mute = False
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, 'kings-ride-wave.glb'), export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_extras=True, export_rest_position_armature=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    my.use(A, 'Roll', 1); S.frame_start, S.frame_end = 1, 24; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'kings-ride-wave.blend'), compress=True)
    P = np.concatenate([coords(o) for o in obs]); print('SAVED kings-ride-wave', sum(tri_count(o) for o in obs), 'tris', np.ptp(P, 0).round(2), P.min(0).round(2), P.max(0).round(2))
