"""Builds ../moon-hats.blend and ../moon-hats.glb: the moon's three hats for the water tank. python build.py        (Blender 5.3 as a Python module)"""
import sys
from pathlib import Path
import bpy
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
import hats
from hats import atlas, rig
objects = []; BONES = {'Root': ((0, 0, 0), None), 'Hat': ((0, 0, 0), 'Root')}; CLIP = {'Hat_Bounce': (30, hats.bounce)}
see = bpy.data.materials.new('moon-hat glass'); see.use_nodes = True; b = see.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.45, .82, 1, 1); b.inputs['Alpha'].default_value = .26; b.inputs['Roughness'].default_value = .08; see.surface_render_method = 'BLENDED'
rig.model('Hat_MoonBoot', [('Hat', hats.boot())], BONES, CLIP, objects, .5, [[('Hat', hats.boot(1))], [('Hat', hats.boot(2))]])
rig.model('Hat_TinfoilHat', [('Hat', hats.foil())], BONES, CLIP, objects, .5, [[('Hat', hats.foil(1))], [('Hat', hats.foil(2))]], (24, 0, 0))
rig.model('Hat_FishBowl', [('Hat', hats.bowl()), ('Hat', hats.goldie())], BONES, CLIP, objects, .5, [[('Hat', hats.bowl(i)), ('Hat', hats.goldie(i))] for i in (1, 2)], (48, 0, 0))
atlas.share(objects, 'moon-hats', 1024, path=str(HERE / 'moon-hats.png'))
for i in range(3):          # the glass is joined afterwards, because it needs no place on the picture
    p = hats.P.Piece('glass%d' % i); p.add(hats.glass(i), mat=see); me = p.mesh(); g = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(g); me.uv_layers.new(name='UVMap'); me.color_attributes.remove(me.color_attributes['Dye']); v = g.vertex_groups.new(name='Hat'); v.add(range(len(me.vertices)), 1, 'REPLACE'); o = bpy.data.objects['Hat_FishBowl' + ('_LOD%d' % i if i else '')]; bpy.context.view_layer.update(); g.matrix_world = o.matrix_world.copy()
    bpy.ops.object.select_all(action='DESELECT'); g.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
for o in objects: o.data.calc_loop_triangles(); print('TRIS', o.name, len(o.data.loop_triangles), [m.name for m in o.data.materials], [round(k, 1) for k in o.dimensions])
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.data.images['moon-hats'].filepath_raw = '//source/moon-hats.png'
bpy.ops.wm.save_as_mainfile(filepath=str(HERE.parent / 'moon-hats.blend'), compress=True)
