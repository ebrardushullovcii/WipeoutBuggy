"""Photographs the six surfers for the wall of shame: python mugshots.py -> work/mug-<look>.png, 512 px with a clear background.

paint.py closes their eyes and puts them in front of the height chart.
"""
import os
from math import radians

import bpy
from mathutils import Vector

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(os.path.dirname(HOME))
LOOKS = 'kip coco finn luna bo june'.split()

bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/crowd/surfer-crowd.blend', load_ui=False)
scene = bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'):
        bpy.data.objects.remove(o)
rig = bpy.data.objects['surfer-crowd']
rig.animation_data_clear()
for bone in rig.pose.bones:
    bone.matrix_basis.identity()
rig.pose.bones['board'].location = (0, 0, 50)                       # no boards in the picture

flash = bpy.data.lights.new('flash', 'AREA')
flash.energy, flash.size = 95, .5
lamp = bpy.data.objects.new('flash', flash)
scene.collection.objects.link(lamp)
lamp.location = (-.35, -3, 2.05)
lamp.rotation_euler = (Vector((0, 0, 1.5)) - lamp.location).to_track_quat('-Z', 'Y').to_euler()
camera = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.lens = 85
camera.location = (0, -3.6, 1.55)
camera.rotation_euler = (radians(90), 0, 0)
world = bpy.data.worlds.new('world')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.8, .9, 1, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = .55
scene.world = world
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = .2

for look in LOOKS:
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_viewport = False
            o.hide_render = o.name != 'surfer-%s_LOD0' % look
    scene.render.filepath = '%s/work/mug-%s.png' % (HOME, look)
    bpy.ops.render.render(write_still=True)
    print('OUT', look, flush=True)
