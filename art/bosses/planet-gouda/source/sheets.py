"""Contact sheets of the clips: python sheets.py Clip[,Clip] [pictures] [view] [size] [step] [first-last] -> work/c-<clip>.png"""
from base import *
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from PIL import Image, ImageDraw
VIEWS = {'front': ((7, -50, 7), (0, 0, 8), 42), 'side': ((-50, -12, 8), (0, 0, 8), 42), 'three': ((-30, -40, 8), (0, 0, 8), 42), 'face': ((4, -28, 7), (0, -4, 7.6), 45), 'tiny': ((3, -12, 4), (0, -.4, 1.6), 35), 'low': ((5, -32, 2.2), (0, 0, 7.6), 30), 'back': ((20, 45, 12), (0, 0, 8), 42)}
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'planet-gouda.blend')); A = bpy.data.objects['PG_Rig']; n = int(ARGS[1]) if len(ARGS) > 1 else 8; view = ARGS[2] if len(ARGS) > 2 else 'three'; px = int(ARGS[3]) if len(ARGS) > 3 else 300
for c in ARGS[0].split(','):
    step = ARGS[4] if len(ARGS) > 4 else '3' if c.startswith('Tiny') else '0'; end = int(next(t for t in A.animation_data.nla_tracks if t.name == c).strips[0].frame_end); a, b = map(int, ARGS[5].split('-')) if len(ARGS) > 5 else (1, end); I = []
    for o in bpy.data.objects:
        if o.name.startswith('PG_S'): o.hide_render = not (step in o.name.split('_')[1] and o.name.endswith('LOD0')); o.hide_set(o.hide_render)
    for i in range(n):
        f = round(a + (b - a) * i / max(1, n - 1)); my.use(A, c, f); q = WORK + '/tmp-%s.png' % c; quick(q, *VIEWS[view], size=(px, px), samples=4, floor='9aa0ad', bg=(.05, .07, .16), world=2.2); im = Image.open(q).convert('RGB'); ImageDraw.Draw(im).text((6, 4), '%s %d' % (c, f), fill=(255, 255, 0)); I.append(im)
    w = 4 if n <= 8 else 5 if n <= 10 else 6; s = Image.new('RGB', (w * px, -(-n // w) * px)); [s.paste(im, ((k % w) * px, (k // w) * px)) for k, im in enumerate(I)]; s.save(WORK + '/c-%s.png' % c); os.remove(q)
