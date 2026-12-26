"""Writes boss/van-corn.blend: what Party Wave wears in the corn field, one mesh for each damage step, on his own bones. python boss/source/build.py, from art/map-corn.

Game/Tools/boss_clothes.py puts it on him. Every colour is a plain material. The import looks for the nearest colour in his own picture, so the wagon needs no paint of its own.
The soft shadows between the bales become darker colours."""
import os, sys
sys.path[:0] = ['boss/source', 'pieces/source']
from van_kit import *

STEPS = 9      # of each of red, green and blue
bpy.ops.wm.read_factory_settings(use_empty=True); mats = {}
def paint(c):
    if c not in mats: m = bpy.data.materials.new('SV Corn %d' % len(mats)); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .7; m.diffuse_color = (*c, 1); mats[c] = m
    return mats[c]
for step in range(4):
    d = Model('SV_S%d_Corn' % step)
    for bone, p in kit(step).items(): d.parts[bone] = (p, None, V((0, 0, 0)))
    me, own = d.mesh(paint((.5, .5, .5))); _, hue, light, _ = WAITING.pop(); me.materials.clear(); at = {}; i = 0
    for f in me.polygons:
        n = len(f.vertices); k = float(light[i:i + n].mean()); c = tuple((round((float(q) * k) ** (1 / 2.2) * STEPS) / STEPS) ** 2.2 for q in hue[i][:3]); i += n
        if c not in at: at[c] = len(at); me.materials.append(paint(c))
        f.material_index = at[c]
    o = bpy.data.objects.new(d.name, me); bpy.context.scene.collection.objects.link(o)
    for k, bone in enumerate(d.parts): o.vertex_groups.new(name=bone).add([q for q, w in enumerate(own) if w == k], 1., 'REPLACE')
    o.modifiers.new('Rig', 'ARMATURE')      # boss_clothes.py ties it to his bones
    print('STEP', step, sum(len(f.vertices) - 2 for f in me.polygons), 'triangles', len(at), 'colours')
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('boss/van-corn.blend'), compress=True)
