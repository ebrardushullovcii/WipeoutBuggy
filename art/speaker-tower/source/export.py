"""Makes the GLB files from the finished .blend, nothing else needed. From art/speaker-tower:
blender -b speaker-tower.blend --factory-startup --python-exit-code 1 -P source/export.py          all of them
blender -b speaker-tower.blend --factory-startup --python-exit-code 1 -P source/export.py -- lod1  only one of tower, lod1, lod2, collision, extras
Without Blender: python source/export.py [name], with the bpy package"""
import bpy, os, sys, json
if not bpy.data.filepath: bpy.ops.wm.open_mainfile(filepath=os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/speaker-tower.blend')
D = os.path.dirname(bpy.data.filepath); J = json.load(open(D + '/parts.json')); O = bpy.data.objects; arg = [a for a in sys.argv[1:] if a in ('tower', 'lod1', 'lod2', 'collision', 'extras')]; N = list(J['parts']); X = J['extras']
SETS = dict(tower=[('speaker-tower.glb', N)], lod1=[('speaker-tower-lod1.glb', [n + '_LOD1' for n in N])], lod2=[('speaker-tower-lod2.glb', [n + '_LOD2' for n in N])], collision=[('speaker-tower-collision.glb', list(J['collision']))],
    extras=[('speaker-%s.glb' % k, [n + t for t in ('', '_LOD1', '_LOD2') for n in X if n.startswith(p)]) for k, p in (('cassette', 'X_Cassette'), ('sweatband', 'X_Band'), ('sweat', 'X_Sweat'))])
for c in bpy.data.collections: c.hide_viewport = c.hide_render = False
def show(l): l.hide_viewport = l.exclude = False; [show(c) for c in l.children]
show(bpy.context.view_layer.layer_collection)
for o in O: o.hide_viewport = False; o.hide_set(False)
for n in X:
    if not X[n]['parent']:
        for t in ('', '_LOD1', '_LOD2'): O[n + t].location = (0, 0, 0)
for k in arg or SETS:
    for file, names in SETS[k]:
        missing = [n for n in names if n not in O]; assert not missing, missing
        bpy.ops.object.select_all(action='DESELECT'); [O[n].select_set(True) for n in names]; bpy.context.view_layer.objects.active = O[names[0]]
        bpy.ops.export_scene.gltf(filepath=D + '/' + file, use_selection=True, export_yup=True, export_animations=False, export_materials='NONE' if k == 'collision' else 'EXPORT'); print('OUT', file, len(names), 'parts')
