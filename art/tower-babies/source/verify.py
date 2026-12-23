"""Opens tower-babies.blend and the three GLBs again and compares them, also with the first six babies in last-weapons: python verify.py"""
import os

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))
LIMIT = {'Baby_Glare': 6500, 'Baby_Gurgle': 6500, 'Shot_Glare': 900, 'Shot_Gurgle': 900}; LOOPS = ('Baby_Suck', 'Shot_Fly'); bad = []


def need(ok, message):
    if not ok: bad.append(message)


def bounds(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); p = [e.matrix_world @ v.co for v in m.vertices]; r = [f(q[i] for q in p) for i in range(3) for f in (min, max)]; e.to_mesh_clear(); return r


def switch(name):
    # Blender only notices tracks that are switched on after loading when something else in the scene changes too
    play(name); o = bpy.data.objects.new('poke', None); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); bpy.data.objects.remove(o); bpy.context.view_layer.update()


def skeleton(rig): return {b.name: (b.parent and b.parent.name, [round(v, 4) for v in (*b.head_local, *b.tail_local)]) for b in rig.data.bones}
def tracks(o): return {t.name: (t.strips[0].frame_start, t.strips[0].frame_end) for t in o.animation_data.nla_tracks}


bpy.ops.wm.open_mainfile(filepath=LAST + '/roof-tower.blend'); old = bpy.data.objects['Baby_Riptide_Rig']; bones, clips = skeleton(old), tracks(old)
bpy.ops.wm.open_mainfile(filepath=HOME + '/tower-babies.blend'); s = bpy.context.scene; O = bpy.data.objects; want = {}
for i in bpy.data.images: need(i.source != 'FILE' or i.packed_file, 'not packed ' + i.name)
for n in ('Glare', 'Gurgle'):
    rig = O['Baby_%s_Rig' % n]; need(skeleton(rig) == bones, n + ': other bones than the first six'); need(tracks(rig) == clips, '%s: clips %s, not %s' % (n, tracks(rig), clips)); rig.location = (0, 0, 0)
O['Shot_Babies'].location = (0, 0, 0); size = {}
for name, most in LIMIT.items():
    for l in ('', '_LOD1', '_LOD2'):
        o = O[name + l]; size[name + l] = tris(o)
        for v in o.data.vertices:
            if o.vertex_groups and (abs(sum(g.weight for g in v.groups) - 1) > .01 or len(v.groups) > 4): need(0, 'weights ' + o.name); break
        for clipname, end in (('Baby_Suck', 73), ('Baby_Fire', 19)) if 'Baby' in name else (('Shot_Fly', 13),):
            switch(clipname)
            for f in (1, 6, end // 2, end): s.frame_set(f); want[name + l, clipname, f] = bounds(o)
            if clipname in LOOPS: need(max(abs(a - b) for a, b in zip(want[name + l, clipname, 1], want[name + l, clipname, end])) < .003, 'loop jumps ' + name)
    need(size[name] <= most, '%s has %d triangles' % (name, size[name]))
# Glare's iris has to float just above the eyeball in every frame, also when it widens for the shot
o, rig = O['Baby_Glare'], O['Baby_Glare_Rig']; EYE = V((0, -.004, .626)); jaw = o.vertex_groups['jaw'].index; iris = [v.index for v in o.data.vertices if any(g.group == jaw for g in v.groups)]; near = []
for clipname, end in (('Baby_Suck', 73), ('Baby_Fire', 19)):
    switch(clipname)
    for f in range(1, end + 1):
        s.frame_set(f); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; b = rig.pose.bones['head']; back = (b.matrix @ b.bone.matrix_local.inverted()).inverted(); near += [(back @ m.vertices[i].co - EYE).length / .120 for i in iris]
need(min(near) >= 1 and max(near) < 1.05, 'the iris leaves the eyeball: %.3f to %.3f' % (min(near), max(near)))
# does everything stay inside its half when twins sit 0.47 m apart?
wide = {k[0]: max(abs(v) for q, b in want.items() if q[0] == k[0] for v in b[:2]) for k in want if k[0].startswith('Baby') and '_LOD' not in k[0]}; tall = {n: max(b[5] for q, b in want.items() if q[0] == n) for n in wide}
worst = 0
for l, file in (('', 'tower-babies'), ('_LOD1', 'tower-babies-lod1'), ('_LOD2', 'tower-babies-lod2')):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; bpy.ops.import_scene.gltf(filepath=HOME + '/%s.glb' % file); O = bpy.data.objects
    for o in O:
        if o.animation_data: o.animation_data.action = None
    for (name, clipname, f), b in want.items():
        if not (name.endswith(l) if l else '_LOD' not in name): continue
        need(name in O, 'missing in %s: %s' % (file, name)); switch(clipname); s.frame_set(f); g = max(abs(x - y) for x, y in zip(b, bounds(O[name]))); worst = max(worst, g); need(g < .02, 'pose differs %s %s %d: %.3f' % (name, clipname, f, g))
        need(abs(tris(O[name]) - size[name]) <= 4 + .02 * size[name], 'triangles differ ' + name)
print('OUT triangles', size); print('OUT farthest from the middle', wide, 'highest', tall); print('OUT worst pose difference %.4f m' % worst); print('OUT problems', bad)
