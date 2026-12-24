"""The whirlpool the whale jumps out of and dives into. Writes whale-pool.blend/.glb: one round mesh, 1 m in radius, so the game scales it by the radius it needs."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from effects import Water, uv_mesh, picture
ARMS, WIND = 3, 1.15       # foam arms, and how far they wind around the middle, in turns


def swirl(n=1024):
    """Seen from above: dark in the middle, blue towards the edge, with foam winding inwards. The outer rim is ragged."""
    y, x = np.mgrid[0:n, 0:n].astype(F) / (n - 1) * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x)
    stops = [(0, '07284f'), (.22, '0d4a86'), (.5, '1f86cf'), (.8, '49b9ee'), (1, '9be2fb')]; srgb = [tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) for _, h in stops]
    c = np.ones((n, n, 4), F)
    for k in range(3): c[..., k] = np.interp(r, [s for s, _ in stops], [s[k] for s in srgb])
    turn = a - WIND * tau * np.log(np.maximum(r, .03)) / 2.2        # the same everywhere on one foam line
    wobble = .22 * np.sin(5 * a + 9 * r) + .12 * np.sin(11 * a - 17 * r)
    line = np.cos(ARMS * turn + wobble); wide = .7 - .4 * st(r, .12, .95)
    foam = st(line, wide + .12, wide + .24) * st(r, .13, .24)
    thin = st(np.cos(ARMS * turn + 2.4 + wobble * 1.6), .9, .97) * st(r, .2, .35) * .75
    edge = .93 + .02 * np.sin(9 * a) + .018 * np.sin(17 * a + 1.3) + .012 * np.sin(29 * a + .6)
    rim = st(r, edge - .1, edge - .06)
    f = np.maximum(np.maximum(foam, thin), rim)[..., None]; c[..., :3] = c[..., :3] * (1 - f) + np.array([.965, .99, 1], F) * f
    c[..., 3] = 1 - st(r, edge, edge + .015)
    im = D.images.new('pool_color', n, n, alpha=True); im.pixels.foreach_set(c.ravel()); im.filepath_raw = MAPS + '/pool.png'; im.file_format = 'PNG'; im.save(); D.images.remove(im); return MAPS + '/pool.png'


def pool(rings=10, n=48):
    reset(); S = bpy.context.scene; rnd = random.Random(8); U = rnd.uniform
    # The rim stands up a little and the middle lies low. Nothing goes below the ground, or the ground would cover it.
    high = lambda r: .012 + .05 * float(st(np.array(r), .25, .88)) - .055 * float(st(np.array(r), .9, 1.0))
    v, f = [(0, 0, high(0))], []
    for r in range(1, rings + 1):
        q = r / rings
        for i in range(n): a = tau * i / n; v.append((cos(a) * q, sin(a) * q, high(q)))
    for i in range(n): f.append((0, 1 + i, 1 + (i + 1) % n))
    for r in range(rings - 1):
        for i in range(n): a, b = 1 + r * n + i, 1 + r * n + (i + 1) % n; f.append((a, a + n, b + n, b))
    water = uv_mesh('Whale_Pool_Mesh', v, f, [(.5 + x / 2, .5 + y / 2) for x, y, z in v], picture('Whale_Pool', swirl(), True, .35))
    # Lumps of foam on the rim, so it reads from the low camera behind the car too
    W = Water()
    for i in range(27): a = tau * (i + U(-.3, .3)) / 27; k = U(.86, .93); W.ball(V((cos(a) * k, sin(a) * k, .05)), U(.045, .085), 'pool', n=7, l=4, flat=.7)
    foam = uv_mesh('Whale_Pool_Foam', W.v, W.f, [(.5, .5)] * len(W.v), D.materials.new('Whale_Pool_Foam')); m = foam.data.materials[0]; m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.92, .98, 1, 1); p.inputs['Roughness'].default_value = .5
    b = bmesh.new(); b.from_mesh(foam.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(foam.data); b.free()
    B = {'pool': ((0, 0, 0), (0, 0, .5), None)}
    for o in (water, foam): put(o, 'pool')
    arm = rig('Whale_Pool', B, [water, foam]); S.render.fps = 30
    # One round in two seconds, the way the arms wind in
    world_clip(arm, B, 'Pool_Spin_Loop', 60, True, lambda k: {'pool': Matrix.Rotation(tau * k / 60, 4, 'Z')}); S.frame_start, S.frame_end = 1, 61
    bpy.ops.file.pack_all(); D.orphans_purge(do_recursive=True); export(ROOT + '/whale-pool.glb', [arm, water, foam]); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/whale-pool.blend', compress=True)
    print('POOL', tri_count(water) + tri_count(foam), 'tris')


if __name__ == '__main__': pool()
