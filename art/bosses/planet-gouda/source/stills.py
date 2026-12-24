"""Single frames side by side: python stills.py Clip:frame[:step[:view]],... [size] [samples] [out]"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from base import *
from PIL import Image, ImageDraw
VIEWS = {'front': ((7, -40, 7), (0, 0, 7.8), 50), 'side': ((-44, -12, 8), (0, 0, 7.6), 50), 'left': ((44, -10, 8), (0, 0, 7.6), 50), 'three': ((-24, -34, 8), (0, 0, 7.8), 50), 'face': ((5, -24, 7), (0, -4, 7.4), 50), 'tiny': ((3, -12, 4), (0, -.4, 1.6), 35), 'back': ((20, 38, 12), (0, 0, 8), 50), 'top': ((10, -30, 30), (0, 0, 6), 50), 'wide': ((10, -70, 12), (0, 0, 8), 50)}
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'planet-gouda.blend')); A = bpy.data.objects['PG_Rig']; px = int(ARGS[1]) if len(ARGS) > 1 else 420; I = []; out = ARGS[3] if len(ARGS) > 3 else 'stills'
for q in ARGS[0].split(','):
    c, f, step, view = (q.split(':') + ['', '', ''])[:4]; step = step or ('3' if c.startswith('Tiny') else '0'); view = view or ('tiny' if step == '3' else 'front')
    for o in bpy.data.objects:
        if o.name.startswith('PG_S'): o.hide_render = not (step in o.name.split('_')[1] and o.name.endswith('LOD0')); o.hide_set(o.hide_render)
    my.use(A, c, float(f)); p = WORK + '/tmp-%s.png' % out; quick(p, *VIEWS[view], size=(px, px), samples=int(ARGS[2]) if len(ARGS) > 2 else 6, floor='9aa0ad', bg=(.05, .07, .16), world=2.2); im = Image.open(p).convert('RGB'); ImageDraw.Draw(im).text((6, 4), q, fill=(255, 255, 0)); I.append(im); os.remove(p)
w = 3 if len(I) <= 9 else 4; s = Image.new('RGB', (w * px, -(-len(I) // w) * px)); [s.paste(im, ((k % w) * px, (k // w) * px)) for k, im in enumerate(I)]; s.save(WORK + '/%s.png' % out)
