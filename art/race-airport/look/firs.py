"""Takes over the ski valley's firs, once, as plants/Snow.blend: the same trees without the hidden trunks that stop a car, because nothing new may stop one in this race.

  SKI_LOOK=<the ski valley's look folder> python look/firs.py"""
import ski
from course import *
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(ski.FOLDER / 'plants/Snow.blend')) as (a, b): b.meshes = [m for m in a.meshes if not m.startswith('UCX_')]
for m in b.meshes: o = bpy.data.objects.new(m.name, m); bpy.context.scene.collection.objects.link(o)
(RACE / 'plants').mkdir(exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(RACE / 'plants/Snow.blend'), compress=True); print('FIRS', len(b.meshes))
