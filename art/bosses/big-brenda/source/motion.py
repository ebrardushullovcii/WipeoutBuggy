"""python motion.py Peck:1,20,32:side Lay:1,46:back:2 ... [size]     looks at moves (clip, frames, view, damage step), needs work/quick.blend"""
from base import *
import anim
from look import look
VIEWS = dict(stare=((-3.5, -15, 2.2), (0, -6.3, 2.6), 62), wingf=((3, -24, 7), (0, -1, 7), 50), under=((-7, -14, 2), (0, -1, 2.5), 45), ending=((3, -24, 4), (1.5, 1, 2.5), 42), keith=((-7, -7, 11), (0, .6, 9.6), 70),front=((6, -36, 9), (0, -1.5, 5.4), 50), three=((-24, -28, 9), (0, -1, 5.2), 48), side=((38, -3, 7), (0, -1.5, 5.4), 48), back=((14, 33, 9), (0, 0, 5.4), 50), face=((-6, -18, 11), (0, -3.5, 9.5), 60), far=((-20, -36, 8), (0, -1, 4), 42))
n = int(ARGS.pop()) if ARGS[-1].isdigit() else 300
bpy.ops.wm.open_mainfile(filepath=WORK + '/quick.blend'); arm = D.objects['BB_Rig']; from PIL import Image, ImageDraw
for job in ARGS:
    p = job.split(':'); clip, fr, view, step = p + [None, None, 'three', '0'][len(p):]; ims = []; fr = [int(v) for v in fr.split(',')]
    for f in fr:
        k = ('2' if f < 60 else '3') if clip == 'Wipeout' else step
        for o in D.objects:
            if o.name.startswith('BB_S'): o.hide_render = k not in o.name.split('_')[1]; o.hide_set(False)
        anim.use(arm, clip, f); p, t, l = VIEWS[view]; q = WORK + '/m.png'; look(q, p, t, l, n, 8); im = Image.open(q).convert('RGB'); ImageDraw.Draw(im).text((8, 6), '%s %d' % (clip, f), 'black'); ims.append(im)
    c = min(len(ims), 6); s = Image.new('RGB', (c * n, -(-len(ims) // c) * n)); [s.paste(im, (i % c * n, i // c * n)) for i, im in enumerate(ims)]; s.save(WORK + '/M-%s-%s.png' % (clip, view)); print('SHEET', clip, view, flush=True)
