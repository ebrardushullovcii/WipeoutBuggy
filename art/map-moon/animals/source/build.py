"""Builds ../moon-animals.blend. python build.py        (Blender 5.3 as a Python module)"""
import sys
from pathlib import Path
import bpy
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
import animals as A
objects = []
A.rig.model('MoonCow', A.cow(), A.COW, dict(Run=(25, A.paddle)), objects, .6, [A.cow(1), A.cow(2)])
A.rig.model('MoonMouse', A.mouse(), A.MOUSE, dict(Nibble=(121, A.nibble), Duck=(15, A.duck), Peek=(46, A.peek)), objects, 1., [A.mouse(1), A.mouse(2)], (8, 0, 0))
A.atlas.share(objects, 'moon-animals', 1024, path=str(HERE / 'moon-animals.png'))
for o in objects: o.data.calc_loop_triangles(); print('TRIS', o.name, len(o.data.loop_triangles), [m.name for m in o.data.materials], [round(k, 1) for k in o.dimensions])
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.data.images['moon-animals'].filepath_raw = '//source/moon-animals.png'
bpy.ops.wm.save_as_mainfile(filepath=str(HERE.parent / 'moon-animals.blend'), compress=True)
