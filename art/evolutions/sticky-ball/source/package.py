"""Builds sticky-ball.blend with the full and two lighter meshes, plus sticky-ball.glb, -lod1.glb and -lod2.glb: python package.py

The save without private paths and the export are the ones of super-weapons/source/package.py. The lighter meshes are built here, not thinned.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/sticky_ball.py', encoding='utf8').read())

SET = 'sticky-ball'
begin()
collection('01 Sticky Ball'); sticky_ball()
collection('02 The burst'); gum_burst().location = (9, 0, -RADIUS)
collection('03 Gum on the pump'); blaster_gum().location = (15, 0, -RADIUS)
LIGHTER = {'StickyBall_Mesh': ball_mesh, 'GumBurst_Mesh': burst_mesh, 'BlasterGum_Mesh': gum_on_pump}
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 48
s.frame_set(1)


def lighter(o, n, _):
    """The same builder with fewer points, on the same skeleton."""
    global COL
    COL, rig = o.users_collection[0], o.find_armature()
    ob = LIGHTER[o.name](rig, n) if rig else LIGHTER[o.name](n).make(o.name.replace('_Mesh', '_LOD%d' % n), o.parent, sharp=60)
    ob.matrix_local = o.matrix_local.copy()
    ob.hide_render = True; ob.hide_set(True)
    return ob


steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()
steps = steps[steps.index('full=[o for c in DEL'):].replace("os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')")
DEL, LODS = list(bpy.data.collections), {}
exec(steps)
