"""Builds ../moon-pieces.blend: everything that the moon brings of its own besides the map. One picture for all of it.

  python build.py        (Blender 5.3 as a Python module, or blender -b --factory-startup -P build.py)

Then: blender -b --factory-startup -P Game/Tools/export_pieces.py -- art --beside Moon"""
import sys
from pathlib import Path
import bpy
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); bpy.ops.wm.read_factory_settings(use_empty=True)
import atlas, lamps
S = bpy.context.scene; S.render.fps = 30; objects = []


def add(name, me, detail=1., at=(0, 0, 0)): o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.location = at; o['detail'] = detail; objects.append(o); return o


for i, (n, me) in enumerate(lamps.meshes(lamps.P.glow_).items()): add(n.replace(' ', '_'), me, .5, (40 * i, 0, 0))
g = lamps.np.random.default_rng(61); corn = lamps.P.Piece('Moon popcorn', 60); corn.add(lamps.P.corn((0, 0, 0), .55, g)); add('Moon_popcorn', corn.mesh(), .8, (0, 30, 0))      # one piece of the popcorn that rains down, about 1.4 m
for i, (n, me) in enumerate(lamps.twin().items()): add(n.replace(' ', '_'), me, .5, (40 * i, 60, 0))
atlas.share(objects, 'moon-pieces', 1024, path=str(HERE / 'moon-pieces.png'))
for o in objects: o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), 'triangles', [m.name for m in o.data.materials])
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.data.images['moon-pieces'].filepath_raw = '//source/moon-pieces.png'
bpy.ops.wm.save_as_mainfile(filepath=str(HERE.parent / 'moon-pieces.blend'), compress=True)
