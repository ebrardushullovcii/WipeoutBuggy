"""Builds the whole tower in memory: python build.py count. Other scripts call model() and get everything by name."""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

import clips
import tiles as my_tiles
import towers

ROAD = ('GF_Pool_Water', 'GF_Pool_Rim', 'GF_Pool_Hole', 'GF_Pool_Petals', 'GF_Ring', 'GF_Surfer_Slices')      # they lie on the road or sit on surfers, not on the tower
GONE = {'GU_Fork'}


def materials(kit):
    paint, orm = (bpy.data.images.load(HERE + '/maps/Flow_%s.png' % n) for n in ('Paint', 'ORM')); orm.colorspace_settings.name = 'Non-Color'; kit.MATS.clear()
    for i in (paint, orm): i.pack()
    for name in ('M_Flow_Paint', 'M_Flow_Glow'):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links.new; b = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = paint; t.location = (-810, 260)
        if 'Glow' in name: l(t.outputs[0], b.inputs['Emission Color']); b.inputs[0].default_value = (0, 0, 0, 1); b.inputs['Emission Strength'].default_value = 2.2
        else:
            l(t.outputs[0], b.inputs[0]); t = n.new('ShaderNodeTexImage'); t.image = orm; t.location = (-810, -140); s = n.new('ShaderNodeSeparateColor'); s.location = (-400, -120)
            l(t.outputs[0], s.inputs[0]); l(s.outputs[1], b.inputs['Roughness']); l(s.outputs[2], b.inputs['Metallic'])
        kit.MATS.append(m)


def model():
    """everything the other scripts need: P has {name: object}"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.system = 'METRIC'; link = bpy.context.scene.collection.objects.link
    gu, gu_moves = towers.gurgle(); gu_all = {**gu, 'P': {n: towers.Memory(o) for n, o in gu['P'].items()}}; hand = gu['GRIP'].copy()
    P = {n: o for n, o in gu['P'].items() if n.startswith('GU_') and n not in GONE}
    for o in list(bpy.data.objects):
        if o.name not in P or P[o.name] is not o: bpy.data.objects.remove(o, do_unlink=True)
    S = Matrix.Scale(towers.BIG, 4)
    for me in {o.data for o in P.values() if o.data}: me.transform(S); me.update()
    for o in P.values(): o.location *= towers.BIG
    old = P['GU_Ground']; mat = bpy.data.objects.new('mat', None); link(mat); mat.location = old.location      # his square mat would stick out under the round tub
    for o in list(old.children): o.parent = mat
    bpy.data.objects.remove(old, do_unlink=True); mat.name = 'GU_Ground'; P['GU_Ground'] = mat
    base = bpy.data.objects.new('GF_Base', None); base.empty_display_size = 3; link(base); base['pivot'] = (0, 0, 0); P['GF_Base'] = base
    P['GU_Ground'].parent = base; P['GU_Ground'].location = towers.GURGLE_AT; bpy.context.view_layer.update()
    for n, o in P.items():                                   # the kit hangs new parts on old ones by their place in the world
        if n.startswith('GU_'): o['pivot'] = tuple(o.matrix_world.translation)
    kit = towers.kit(my_tiles, P); materials(kit); kit.start(); a, b, max_moves = towers.speaker(kit); max_moves.setup({**b, 'PD': None, 'BE': None, 'SHEETS': ()})
    P['MV_Base'].parent = base; P['MV_Base'].location = towers.MAX_AT; P['MV_Base'].rotation_mode = 'QUATERNION'; P['MV_Base'].rotation_quaternion = Quaternion((0, 0, 1), clips.radians(towers.MAX_TURN))
    g = dict(kit.__dict__); g.update(towers=towers, random=random); g['P'] = P; exec(compile(open(HERE + '/spa.py', encoding='utf8').read(), 'spa.py', 'exec'), g)
    for n, o in P.items():                                   # his lid leans back, so what hangs on it needs its place turned back
        if n.startswith('GF_') and o.parent and o.parent.name.startswith('GU_'): bpy.context.view_layer.update(); o.matrix_basis = o.parent.matrix_world.inverted() @ Matrix.Translation(o['pivot'])
    c = P['GF_Coconut']; c.data.transform(S); c.parent = P['GU_Hand_R']; P['GU_Hand_R']['pivot'] = (0, 0, 0); bpy.context.view_layer.update()
    c.matrix_basis = Matrix.Translation(V((0, -.72, -.72)) * towers.BIG)     # upright is put right in every clip
    for n, o in list(P.items()):                             # his arms and slices turn, so nothing may use euler angles
        o.rotation_mode = 'QUATERNION'
        if not o.get('shown', True): o.scale = (.001,) * 3
    M = dict(P=P, gu=gu, gu_all=gu_all, gu_moves=gu_moves, max_moves=max_moves, robe=b, spa=g, kit=kit, cord=(g['CORD_A'], g['CORD_B'])); clips.setup(M); return clips.M


tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons) if o.data else 0
solid = lambda n: '_Col_' in n
if __name__ == '__main__':
    M = model(); P = M['P']; total = {}
    for n, o in P.items():
        k = 'collision' if solid(n) else 'road' if n in ROAD else n[:2]; total[k] = total.get(k, 0) + tris(o)
        if o.data and n[:2] in ('GF', 'MV'): print('%-18s %6d' % (n, tris(o)))
    print('OUT', total, sum(v for k, v in total.items() if k in ('GU', 'MV', 'GF')))
