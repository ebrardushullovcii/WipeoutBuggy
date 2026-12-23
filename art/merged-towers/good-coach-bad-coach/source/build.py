"""Builds the whole tower in memory: python build.py count. Other scripts call model() and get everything by name."""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
import bmesh
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

import clips
import tiles as my_tiles
import towers

ROAD = ('GB_Arrow_Left', 'GB_Arrow_Right', 'GB_Bonk')        # they lie on the road, not on the tower
BLUE = {(5, 5): 'bluecloth', (1, 5): 'blueleg', (4, 0): 'bluedark'}      # her paints (column, row from the top) and what they become on his side


def materials(kit):
    paint, orm = (bpy.data.images.load(HERE + '/maps/Coach_%s.png' % n) for n in ('Paint', 'ORM')); orm.colorspace_settings.name = 'Non-Color'; kit.MATS.clear()
    for i in (paint, orm): i.pack()
    for name in ('M_Coach_Paint', 'M_Coach_Glow'):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links.new; b = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = paint; t.location = (-810, 260)
        if 'Glow' in name: l(t.outputs[0], b.inputs['Emission Color']); b.inputs[0].default_value = (0, 0, 0, 1); b.inputs['Emission Strength'].default_value = 2.2
        else:
            l(t.outputs[0], b.inputs[0]); t = n.new('ShaderNodeTexImage'); t.image = orm; t.location = (-810, -140); s = n.new('ShaderNodeSeparateColor'); s.location = (-400, -120)
            l(t.outputs[0], s.inputs[0]); l(s.outputs[1], b.inputs['Roughness']); l(s.outputs[2], b.inputs['Metallic'])
        kit.MATS.append(m)


def dye(o, kit):
    """cuts a part along the middle and gives everything on his side the blue cloth, with the same folds in the same places"""
    x0 = -o['pivot'][0]; bm = bmesh.new(); bm.from_mesh(o.data)
    if any((v.co.x - x0) * s > .01 for s in (1,) for v in bm.verts) and any(v.co.x - x0 < -.01 for v in bm.verts): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x0, 0, 0), plane_no=(1, 0, 0), dist=1e-4)
    uv = bm.loops.layers.uv.active; o.data.materials.append(kit.MATS[0]); slot = len(o.data.materials) - 1
    for f in bm.faces:
        if f.calc_center_median().x < x0: continue
        c = [l[uv].uv.copy() * 6 for l in f.loops]; m = sum(c, V((0, 0))) / len(c); key = int(m.x), 5 - int(m.y)
        if key not in BLUE: continue
        x, y, w, h = my_tiles.REG[BLUE[key]]; f.material_index = slot
        for l, p in zip(f.loops, c): u, v = p.x - key[0], p.y - (5 - key[1]); l[uv].uv = ((x + w * min(.99, max(.01, u))) / my_tiles.SIZE, 1 - (y + h - h * min(.99, max(.01, v))) / my_tiles.SIZE)
    bm.to_mesh(o.data); bm.free(); o.data.update()


def model():
    """everything the other scripts need: P has {name: object}"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.system = 'METRIC'; link = bpy.context.scene.collection.objects.link
    ki = towers.kicker(); P = dict(ki['P']); S = Matrix.Scale(towers.BIG, 4)
    for o in list(bpy.data.objects):
        if o.name not in P or P[o.name] is not o: bpy.data.objects.remove(o, do_unlink=True)
    for me in {o.data for o in P.values() if o.data}: me.transform(S); me.update()
    for o in P.values(): o.location *= towers.BIG; o['pivot'] = tuple(V(o['pivot']) * towers.BIG)
    base = bpy.data.objects.new('GB_Base', None); base.empty_display_size = 3; link(base); base['pivot'] = (0, 0, 0); P['KK_Base'].parent = base
    t = P.pop('KK_Torso'); t.name = 'GB_Torso'; P = {'GB_Base': base, 'GB_Torso': t, **P}; P['MV_Torso'] = P['KK_Torso'] = t      # both heads and both arms ask for a torso of their own
    kit = towers.kit(my_tiles, P); materials(kit); kit.start()
    for n in ('KK_Leg_L', 'KK_Hips', 'GB_Torso'): dye(P[n], kit)
    towers.max_head(P); g = dict(kit.__dict__); g.update(towers=towers, random=random, ki=ki, P=P, my_tiles=my_tiles); exec(compile(open(HERE + '/coach.py', encoding='utf8').read(), 'coach.py', 'exec'), g)
    del P['MV_Torso'], P['KK_Torso']
    for n, o in P.items():                                   # arms and heads turn, so nothing may use euler angles
        o.rotation_mode = 'QUATERNION'
        if not o.get('shown', True): o.scale = (.001,) * 3
    clips.setup(dict(P=P, coach=g, kit=kit, ki=ki)); return clips.M


tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons) if o.data else 0
solid = lambda n: '_Col_' in n
if __name__ == '__main__':
    M = model(); P = M['P']; total = {}
    for n, o in P.items():
        k = 'collision' if solid(n) else 'road' if n in ROAD else n[:2]; total[k] = total.get(k, 0) + tris(o)
        if o.data: print('%-18s %6d' % (n, tris(o)), tuple(round(x, 1) for x in o['pivot']))
    print('OUT', total, sum(v for k, v in total.items() if k in ('KK', 'MV', 'GB')))
