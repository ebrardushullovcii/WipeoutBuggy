"""Compares a finished goose with the coast's, then loads its GLB files fresh and compares those too: check.py -- desert|dam|coast      (export.py first)
The tests are those of ../../more-enemies-desert/source/check.py. The geese are swapped for each other in the game, so skeleton, clips, mesh names and limits have to be the same."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); place = sys.argv[-1]
if place == 'coast':      # one light mesh, which has to hang on the finished goose's skeleton and use its picture
    import bpy, numpy as np
    def read(path): bpy.ops.wm.open_mainfile(filepath=path); a = bpy.data.objects['car-hunter']; return {b.name: (b.parent.name if b.parent else '', np.array(b.matrix_local)) for b in a.data.bones}, next(i for i in bpy.data.images if i.packed_file and i.colorspace_settings.name == 'sRGB').packed_file.data[:]
    was, one = read(os.path.join(HERE, '../../more-enemies/car-hunter.blend')); now, two = read(os.path.join(HERE, '../car-hunter-coast-lod3.blend')); assert list(was) == list(now) and all(was[b][0] == now[b][0] and np.abs(was[b][1] - now[b][1]).max() < 1e-6 for b in was), 'bones'; assert one == two, 'picture'
    o = bpy.data.objects['car-hunter_LOD3']; assert all(1 <= len([g for g in v.groups if g.weight > 0]) <= 4 and abs(sum(g.weight for g in v.groups) - 1) < .01 for v in o.data.vertices); t = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); n = t(o); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, '../car-hunter-coast-lod3.glb')); m = next(o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature()); assert t(m) == n and {b.name for b in m.find_armature().data.bones} == set(was)
    print('ok ', len(was), 'bones,', n, 'triangles, same picture as the finished goose\nCHECK coast PASSED'); sys.exit()
import base
t = open(os.path.join(base.ART, 'more-enemies-desert', 'source', 'check.py'), encoding='utf8').read()
for a, b in (('sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nimport coast', 'import base as coast'), ("n = sys.argv[sys.argv.index('--') + 1]", "n = 'car-hunter'"), ("n + '-desert.blend'", "n + '-%s.blend' % place"), ("n + '-desert' +", "n + '-' + place +"), ('range(1 if big else 3)', 'range(4)'),
             ("need(was['names'] == now['names'], 'mesh names', now['names'])", "need(was['names'] + [n + '_LOD3'] == now['names'], 'mesh names', now['names'])"), ("zip(now['tris'], was['tris'])), 'triangles', now['tris']", "zip(now['tris'], was['tris'] + [364])), 'triangles', now['tris']")):
    assert t.count(a) == 1, a; t = t.replace(a, b)
exec(compile(t, 'check', 'exec'))
