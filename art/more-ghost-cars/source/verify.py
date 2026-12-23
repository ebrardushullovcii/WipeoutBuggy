"""Opens more-ghost-cars.blend and the three GLBs again and compares them, also with the finished ghosts in last-weapons, and drives the real wheels under the sheets: python verify.py"""
import os

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec')); exec(compile(open(HERE + '/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))
from mathutils.bvhtree import BVHTree
CARS_ = {'TowTruck': ('tow', 28, .20), 'IceCreamTruck': ('icecream', 32, .20), 'ShoppingCart': ('cart', 25, .12)}
FILE = HOME + '/more-ghost-cars'; bad = []


def need(ok, message):
    if not ok: bad.append(message)


def load(names, path):
    with bpy.data.libraries.load(path) as (a, b): b.objects = [n for n in a.objects if names(n)]
    return b.objects


def switch(name):
    # Blender only notices tracks that are switched on after loading when something else in the scene changes too
    play(name); o = bpy.data.objects.new('poke', None); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); bpy.data.objects.remove(o); bpy.context.view_layer.update()


def points(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); p = [e.matrix_world @ v.co for v in m.vertices]; m.calc_loop_triangles(); f = [list(t.vertices) for t in m.loop_triangles]; e.to_mesh_clear(); return p, f
def bounds(o): p = points(o)[0]; return [f(q[i] for q in p) for i in range(3) for f in (min, max)]
def tracks(o): return {t.name: (t.strips[0].frame_start, t.strips[0].frame_end) for t in o.animation_data.nla_tracks}


bpy.ops.wm.open_mainfile(filepath=LAST + '/ghost-cars.blend'); old = bpy.data.objects['Ghost_Buggy_Rig']; bones, clips, mats = [b.name for b in old.data.bones], tracks(old), {m.name for m in bpy.data.objects['GhostSheet_Buggy'].data.materials}
bpy.ops.wm.open_mainfile(filepath=FILE + '.blend'); s = bpy.context.scene; O = bpy.data.objects; want = {}; size = {}
for i in bpy.data.images: need(i.source != 'FILE' or i.packed_file, 'not packed ' + i.name)
for car in CARS_:
    rig = O['Ghost_%s_Rig' % car]; need([b.name for b in rig.data.bones] == bones, car + ': other bones'); need(tracks(rig) == clips, car + ': other clips'); need({m.name for m in O['GhostSheet_' + car].data.materials} == mats, car + ': other sheet material'); need('Puff_Spot_' + car in O, 'no puff spot'); O['Ghost_' + car].location = (0, 0, 0)
meshes = [o for o in O if o.type == 'MESH']; need(len(meshes) == 36, 'pieces %d' % len(meshes))
for o in meshes:
    size[o.name] = tris(o); need(size[o.name] <= 5300, 'too many triangles ' + o.name); need(len(o.data.uv_layers) == 1, 'uv ' + o.name)
    for v in o.data.vertices:
        if abs(sum(g.weight for g in v.groups) - 1) > .01 or len(v.groups) > 4: need(0, 'weights ' + o.name); break
for c, (a, e) in clips.items():
    switch(c)
    for f in (1, int(e) // 2, int(e)):
        s.frame_set(f)
        for o in meshes: want[o.name, c, f] = bounds(o)
    if c == 'Ghost_Drift': need(max(abs(x - y) for o in meshes for x, y in zip(want[o.name, c, 1], want[o.name, c, int(e)])) < .003, 'the loop jumps')
# the real wheels under the drifting sheet: rest, full steering, and full travel up. How far does a tyre stick out through the cloth?
switch('Ghost_Drift'); sheets = {(car, f): None for car in CARS_ for f in (1, 13, 25, 37)}
for car, f in sheets: s.frame_set(f); sheets[car, f] = points(O['GhostSheet_' + car])
for car, (key, steer, travel) in CARS_.items():
    path = ART + '/' + CARS[key]['file']; wheels = load(lambda n: n in ('Wheel_FL', 'Wheel_FR', 'Wheel_RL', 'Wheel_RR'), path); [s.collection.objects.link(w) for w in wheels]; bpy.context.view_layer.update(); out = {}
    for label, angle, lift, wide in (('at rest', 0, 0, 0), ('steering', steer, 0, 0), ('full travel up', 0, travel, 0), ('test of this test: wheels 0.5 m too far out', 0, 0, .5)):
        worst = 0
        for w in wheels:
            c = w.matrix_world.translation.copy(); far = 1 if c.x > 0 else -1
            for turn_ in ((angle, -angle) if angle and w.name[6] == 'F' else (0,)):
                M = Matrix.Translation(c + V((far * wide, 0, lift))) @ E3(0, 0, turn_).to_4x4() @ Matrix.Translation(-c) @ w.matrix_world; tyre = [M @ v.co for v in list(w.data.vertices)[::7]]
                for (car_, f), (p, t) in sheets.items():
                    if car_ != car: continue
                    tree = BVHTree.FromPolygons(p, t)
                    for q in tyre:
                        h, n, i, d = tree.ray_cast(q + V((far * 3, 0, 0)), V((-far, 0, 0)), 3)     # from outside: is the tyre met before the cloth?
                        g, n2, i2, d2 = tree.ray_cast(q, V((-far, 0, 0)), .5)
                        if g and not h: worst = max(worst, d2)
        out[label] = round(worst, 3)
    need(max(list(out.values())[:3]) < .01, car + ': a tyre comes through the cloth'); need(out['test of this test: wheels 0.5 m too far out'] > .05, car + ': the wheel test does not notice anything')
    print('OUT tyre through the cloth, metres', car, out, flush=True)
    for w in wheels: bpy.data.objects.remove(w)
worst = 0
for l, file in (('', ''), ('_LOD1', '-lod1'), ('_LOD2', '-lod2')):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; bpy.ops.import_scene.gltf(filepath=FILE + file + '.glb'); O = bpy.data.objects
    for o in O:
        if o.animation_data: o.animation_data.action = None
    here = [n for n in size if (n.endswith(l) if l else '_LOD' not in n)]
    for n in here: need(n in O and abs(tris(O[n]) - size[n]) <= 4 + .02 * size[n], 'missing or different in GLB: ' + n)
    for c, (a, e) in clips.items():
        switch(c)
        for f in (1, int(e) // 2, int(e)):
            s.frame_set(f)
            for n in here: g = max(abs(x - y) for x, y in zip(want[n, c, f], bounds(O[n]))); worst = max(worst, g); need(g < .02, 'pose differs %s %s %d: %.3f' % (n, c, f, g))
print('OUT triangles', size); print('OUT clips', clips); print('OUT worst pose difference %.4f m' % worst); print('OUT problems', bad)
