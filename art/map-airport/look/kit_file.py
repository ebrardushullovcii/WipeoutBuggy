"""All the airport's pieces in one file, so that a race can reuse them:   python look/kit_file.py   writes airport-kit.blend

Every piece stands with its foot in the origin and its front along +X. Append the mesh by its name. Rows are only for browsing."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]; os.chdir(HERE.parent)
from tools import *
bpy.ops.wm.read_factory_settings(use_empty=True)                                             # before pieces makes any material
import pieces, skins, design
x = y = row = 0.
P = pieces.everything(); tails = {'Plane tail ' + q[0].title(): (lambda q=q: pieces.tail(design.PLANE[0], design.PLANE[2], q)) for q in skins.LIVERY[:4]}
for name, f in sorted({**P, **tails}.items(), key=lambda k: k[0]):
    o = bpy.data.objects.new(name, mesh(name + ' • float', f())); bpy.context.scene.collection.objects.link(o); w = max(o.dimensions[:2]) + 3
    if x + w > 260: x, y, row = 0., y - row, 0.
    o.location = (x + w / 2, y - w / 2, 0); x += w; row = max(row, w); o.asset_mark()
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(Path('airport-kit.blend').resolve()), compress=True)
A = [o for o in bpy.data.objects]; print('KIT', len(A), 'pieces,', sum(len(p.vertices) - 2 for o in A for p in o.data.polygons), 'triangles')
