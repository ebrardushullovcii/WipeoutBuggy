"""Builds the whole tower in memory: python build.py count. Other scripts call model() and get everything by name."""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

import clips
import path
import tiles as my_tiles
import towers

HIDDEN = ('KK_Card', 'KK_Card_06', 'FD_FX_Splash', 'FD_FX_TongueWater') + tuple('FD_Ring_%d' % (i + 1) for i in range(clips.RIDERS))        # only seen during the ride
GONE = {'KK_Megaphone', 'S1_Col_Ramp', 'GU_Tongue'}


def materials(kit):
    paint, orm, water = (bpy.data.images.load(HERE + '/maps/Flume_%s.png' % n) for n in ('Paint', 'ORM', 'Water')); orm.colorspace_settings.name = 'Non-Color'
    for i in (paint, orm, water): i.pack()
    for name, img in (('M_Flume_Paint', paint), ('M_Flume_Water', water)):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links.new; b = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = img; t.location = (-810, 260); l(t.outputs[0], b.inputs[0])
        if img is paint:
            t = n.new('ShaderNodeTexImage'); t.image = orm; t.location = (-810, -140); s = n.new('ShaderNodeSeparateColor'); s.location = (-400, -120)
            l(t.outputs[0], s.inputs[0]); l(s.outputs[1], b.inputs['Roughness']); l(s.outputs[2], b.inputs['Metallic'])
        else: b.inputs['Roughness'].default_value = .12
        kit.MATS.append(m)


def model():
    """{name: object} of the finished tower, plus what the clips need"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.system = 'METRIC'
    gu, gu_moves = towers.gurgle(); ki, ki_moves = towers.kicker(); kit = towers.kit(my_tiles); materials(kit)
    kept = {n: towers.Memory(o) for n, o in gu['P'].items()}      # the same for him
    gu_all = {**gu, 'P': kept}; P = {n: o for n, o in gu['P'].items() if n.startswith('GU_')}; P.update({n: o for n, o in ki['P'].items() if n.startswith('KK_')})
    P = {n: o for n, o in P.items() if n not in GONE and not (n.startswith('KK_Card_') and n != 'KK_Card_06')}
    for o in list(bpy.data.objects):
        if o.name not in P or P[o.name] is not o: bpy.data.objects.remove(o, do_unlink=True)
    base = bpy.data.objects.new('FD_Base', None); base.empty_display_size = 3; bpy.context.scene.collection.objects.link(base); base['pivot'] = (0, 0, 0); P['FD_Base'] = base
    for n, x in (('GU_Ground', -path.SIDE), ('KK_Base', path.SIDE)): P[n].parent = base; P[n].location = (x, 0, 0); P[n].rotation_mode = 'QUATERNION'
    for n, o in P.items():                                    # the kit hangs new parts on old ones by their place in the world
        if n.startswith('KK_'): o['pivot'] = tuple(V(o['pivot']) + V((path.SIDE, 0, 0)))
    kit.P.clear(); kit.P.update(P); g = dict(kit.__dict__); g.update({k: v for k, v in path.__dict__.items() if k.isupper() or k == 'Line'}); g['CELL'] = my_tiles.CELL
    lever = gu['CP'] + V((-path.SIDE, 0, 0)); hand = V(towers.GRIP) + V((path.SIDE, 0, 0))
    g.update(KP=ki['POSE'], KID=dict(KS=ki['KS'], KSH=ki['KSH'], KID0=ki['KID0'], KH=ki['KH'], HEADPIVOT=V(P['KK_Kid_Head']['pivot']) - V((path.SIDE, 0, 0))), ROPE_A=hand, ROPE_B=lever)
    exec(compile(open(HERE + '/slide.py', encoding='utf8').read(), 'slide.py', 'exec'), g)
    P = kit.P
    for i in range(clips.RIDERS): o = bpy.data.objects.new('FD_Ride_%d' % (i + 1), None); o.empty_display_size = .6; bpy.context.scene.collection.objects.link(o); o.parent = base; P[o.name] = o
    for i in range(clips.RIDERS):
        o = P.get('FD_Ring_%d' % (i + 1)) or bpy.data.objects.new('FD_Ring_%d' % (i + 1), g['RINGS'])
        if not o.users_collection: bpy.context.scene.collection.objects.link(o)
        o.parent = P['FD_Ride_%d' % (i + 1)]; o.location = (0, .10, .02); P[o.name] = o
    for o in P.values(): o.rotation_mode = 'QUATERNION'
    M = dict(P=P, gu=gu, gu_all=gu_all, gu_moves=gu_moves, ki=ki, ki_moves=ki_moves, kit=kit, slide=g, lever=lever, hand=hand, horn_axis=g['HD']); clips.setup(M); P['FD_Rope'].matrix_basis = clips.rope(hand, lever)
    M['rest'] = {n: o.matrix_basis.copy() for n, o in P.items()}; bpy.context.view_layer.update(); M['grip'] = P['KK_Forearm_R'].matrix_world.inverted() @ hand; return M


tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons) if o.data else 0
solid = lambda n: '_Col_' in n
if __name__ == '__main__':
    M = model(); P = M['P']; total = {}
    for n, o in P.items():
        k = 'collision' if solid(n) else n[:2]; total[k] = total.get(k, 0) + tris(o)
        if n.startswith('FD_') and o.data: print('%-18s %6d' % (n, tris(o)))
    print('OUT', total, 'length', round(path.SLIDE_LINE.length, 1), round(path.RIDE.length, 1))
