"""Takes folder names of the computer it was made on out of the finished .blend files. All pictures are packed, so nothing needs them. blender -b -P clean.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
bpy.context.preferences.filepaths.save_version = 0; PAD = '-' * 900       # these fields have a fixed size: a short name alone would leave the old one's tail in the file
for n in ARGS or ['whale', 'squashed-surfer', 'marks', 'splash', 'whale-signal']:
    p = ROOT + '/%s.blend' % n; bpy.ops.wm.open_mainfile(filepath=p, load_ui=False)
    for i in D.images:
        if i.packed_file:
            for name in (PAD, '//' + i.name.removesuffix('.png') + '.png'): i.filepath_raw = name; [setattr(q, 'filepath', name) for q in i.packed_files]
    for s in D.scenes:
        for name in (PAD, '//'): s.render.filepath = name
    for c in D.screens:
        for a in c.areas:
            for q in a.spaces:
                if q.type == 'FILE_BROWSER' and q.params: q.params.directory = PAD.encode(); q.params.directory = b'//'
    bpy.ops.wm.save_as_mainfile(filepath=p, compress=True); print('CLEAN', n, [(i.name, i.filepath, bool(i.packed_file)) for i in D.images if i.type == 'IMAGE'], flush=True)
