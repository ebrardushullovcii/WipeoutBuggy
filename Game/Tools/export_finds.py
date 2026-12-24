"""Writes the finds' invisible shapes, the ones that stop a car, one GLB for each: blender -b --factory-startup -P export_finds.py -- <art folder> <output folder>

Only the ones Finds.cpp asks for. Everything you see goes through export_weapons.py and bake_props.py like the weapons, see finds_pieces.py.
"""
import bpy, os, sys

art, out = sys.argv[sys.argv.index('--') + 1:][:2]
SHAPES = ('Nest_Col_Step', 'Wheel_Col_Platform', 'Wheel_Col_Booth', 'Wheel_Col_Disc', 'Hill_Col_Ground', 'Jury_Col_Counter', 'Jury_Col_Bench')
MORE = 'gull-heist/gull-heist', 'lunch-break/lunch-break', 'safety-inspection/safety-inspection', 'plughole-burps/plughole-burps'  # the small surprises, every shape in them
os.makedirs(out, exist_ok=True)


def write(name):
    o = bpy.data.objects[name]
    for x in bpy.context.view_layer.objects: x.hide_set(False); x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_materials='NONE')
    print('FINDS', name, len(o.data.polygons), 'faces', flush=True)


bpy.ops.wm.open_mainfile(filepath=os.path.join(art, 'finds', 'collision.blend'), load_ui=False)
for name in SHAPES: write(name)
for file in MORE:
    path = os.path.join(art, 'small-surprises', file + '.blend')
    if not os.path.exists(path): print('FINDS missing', file); continue
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
    for c in bpy.data.collections: c.hide_viewport = False
    for o in bpy.data.objects: o.hide_viewport = False
    bpy.context.view_layer.update()
    for name in sorted(o.name for o in bpy.data.objects if '_Col' in o.name): write(name)
