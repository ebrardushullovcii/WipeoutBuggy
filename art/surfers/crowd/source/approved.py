"""Puts the new mouth on ../../animated/surfer.blend and writes his GLB. blender -b -P approved.py -- [paint] [glb]
Use this instead of ../../animated/tools/export.py for the surfer: that one still reads the old picture in ../../source/maps, so it would bring the old mouth back."""
import bpy, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BL = os.path.abspath(os.path.join(HERE, '../../animated/surfer.blend')); a = sys.argv[sys.argv.index('--') + 1:]
if 'paint' in a:
    packed = open(BL, 'rb').read(4) != b'BLEN'; bpy.ops.wm.open_mainfile(filepath=BL); im = next(i for i in bpy.data.images if i.name.startswith('face0')); new = bpy.data.images.load(os.path.join(HERE, 'maps', 'surfer-face.png')); assert tuple(im.size) == tuple(new.size); p = np.empty(len(new.pixels), np.float32); new.pixels.foreach_get(p); bpy.data.images.remove(new)
    im.pixels.foreach_set(p); im.update(); im.pack(); assert im.packed_file and not im.is_dirty; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=BL, compress=packed); print('PAINTED', BL, 'compressed' if packed else '')
if 'glb' in a:      # the original exporter, step for step, with one picture swapped
    T = os.path.join(os.path.dirname(BL), 'tools', 'export.py'); t = open(T, encoding='utf8').read(); q = "bpy.data.images.load(str(maps/(name+'-'+kind+'.png')))"; assert q in t; t = t.replace(q, "bpy.data.images.load(%r if kind=='base' else str(maps/(name+'-'+kind+'.png')))" % os.path.join(HERE, 'maps', 'surfer-base.png')); sys.argv = ['x', 'surfer']; exec(compile(t, T, 'exec'), {'__file__': T, '__name__': 'export'}); print('GLB', round(os.path.getsize(BL[:-5] + 'glb') / 1e6, 2), 'MB')
