"""Opens the .blend and the three GLBs again and compares them, also with the first six babies and with the map of tower-babies: python verify.py"""
import os

HERE = os.path.dirname(os.path.abspath(__file__)); exec(compile(open(HERE + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))
import numpy as np
from PIL import Image

NAME = HOME + '/tower-baby-whistler'; LIMIT = {'Baby_Whistler': 6500, 'Shot_Whistler': 900}; CLIPS = {'Baby_Whistler': (('Baby_Suck', 73), ('Baby_Fire', 19)), 'Shot_Whistler': (('Shot_Fly', 13),)}; bad = []


def need(ok, message):
    if not ok: bad.append(message)


def bounds(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); p = [e.matrix_world @ v.co for v in m.vertices]; r = [f(q[i] for q in p) for i in range(3) for f in (min, max)]; e.to_mesh_clear(); return r


def switch(name):
    # Blender only notices tracks that are switched on after loading when something else in the scene changes too
    play(name); o = bpy.data.objects.new('poke', None); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); bpy.data.objects.remove(o); bpy.context.view_layer.update()


def skeleton(rig): return {b.name: (b.parent and b.parent.name, [round(v, 4) for v in (*b.head_local, *b.tail_local)]) for b in rig.data.bones}
def tracks(o): return {t.name: (t.strips[0].frame_start, t.strips[0].frame_end) for t in o.animation_data.nla_tracks}


for file in ('Babies_Paint.png', 'Babies_ORM.png'):
    ours, theirs = (np.asarray(Image.open(path + '/source/maps/' + file).convert('RGB'))[:768] for path in (HOME, BABIES_HOME)); need((ours == theirs).all(), file + ' differs from tower-babies above the lower quarter. Run paint.py again')
bpy.ops.wm.open_mainfile(filepath=LAST + '/roof-tower.blend'); old = bpy.data.objects['Baby_Riptide_Rig']; bones, clips = skeleton(old), tracks(old)
bpy.ops.wm.open_mainfile(filepath=NAME + '.blend'); s = bpy.context.scene; O = bpy.data.objects; want, size = {}, {}; O['Shot_Baby_Whistler'].location = (0, 0, 0)
for i in bpy.data.images: need(i.source != 'FILE' or i.packed_file, 'not packed ' + i.name)
need(skeleton(O['Baby_Whistler_Rig']) == bones, 'other bones than the first six'); need(tracks(O['Baby_Whistler_Rig']) == clips, 'other clips than the first six')
for name, most in LIMIT.items():
    for l in ('', '_LOD1', '_LOD2'):
        o = O[name + l]; size[name + l] = tris(o)
        need(not o.vertex_groups or all(abs(sum(g.weight for g in v.groups) - 1) < .01 and len(v.groups) <= 4 for v in o.data.vertices), 'weights ' + o.name)
        for clipname, end in CLIPS[name]:
            switch(clipname)
            for f in range(1, end + 1) if not l else (1, 6, end // 2, end): s.frame_set(f); want[name + l, clipname, f] = bounds(o)
            if clipname != 'Baby_Fire': need(max(abs(a - b) for a, b in zip(want[name + l, clipname, 1], want[name + l, clipname, end])) < .003, 'loop jumps ' + name)
    need(size[name] <= most, '%s has %d triangles' % (name, size[name])); r = [b for k, b in want.items() if k[0] == name]; print('OUT space', name, [round(f(b[i] for b in r), 3) for i, f in enumerate((min, max) * 3)])
worst = 0
for l, file in (('', ''), ('_LOD1', '-lod1'), ('_LOD2', '-lod2')):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; bpy.ops.import_scene.gltf(filepath=NAME + file + '.glb'); O = bpy.data.objects
    for o in O:
        if o.animation_data: o.animation_data.action = None
    for name in LIMIT:
        need(name + l in O, 'missing ' + name + l); need(abs(tris(O[name + l]) - size[name + l]) <= 4 + .02 * size[name + l], 'triangles differ ' + name + l)
        for clipname, end in CLIPS[name]:
            switch(clipname)
            for f in (1, 6, end // 2, end): s.frame_set(f); g = max(abs(x - y) for x, y in zip(want[name + l, clipname, f], bounds(O[name + l]))); worst = max(worst, g); need(g < .02, 'pose differs %s %s %d: %.3f' % (name + l, clipname, f, g))
print('OUT triangles', size); print('OUT worst pose difference %.4f m' % worst); print('OUT problems', bad)
