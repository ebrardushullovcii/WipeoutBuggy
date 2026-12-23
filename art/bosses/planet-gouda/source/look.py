"""Looking while building. python look.py build            sculpts everything into work/raw.blend
python look.py view,view step[,step] [px] [samples]    small Cycles pictures into work"""
from base import *
VIEWS = {'front': ((3, -48, 6), (0, 0, 8.4), 50), 'back': ((-14, 44, 12), (0, 0, 8.2), 50), 'three': ((-28, -36, 9), (0, 0, 8.3), 50), 'left': ((46, -6, 9), (0, 0, 8.3), 50), 'face': ((2.5, -26, 7.5), (0, -5, 8), 60), 'belly': ((-5, -24, 3.6), (0, -6, 3.6), 60), 'car': ((3.5, -26, 3), (0, 0, 8), 30), 'mouth': ((1.5, -17, 6), (0, -6, 6.6), 80), 'tiny': ((2.6, -11, 3.4), (0, -.3, .9), 55), 'mouse': ((1.0, -5.2, 2.6), (0, -.6, 1.55), 70), 'helmet': ((14, -22, 16), (5, 0, 14.8), 60)}
if ARGS[0] == 'build':
    import gouda; gouda.make(); save(WORK + '/raw.blend')
else:
    bpy.ops.wm.open_mainfile(filepath=WORK + '/raw.blend'); px = int(ARGS[2]) if len(ARGS) > 2 else 700; n = int(ARGS[3]) if len(ARGS) > 3 else 12
    for v in ARGS[0].split(','):
        for step in ARGS[1].split(','):
            for o in bpy.data.objects:
                if o.name.startswith('PG_'): o.hide_render = step not in o.name.split('_')[1]
            quick('%s/l-%s-%s.png' % (WORK, v, step), *VIEWS[v], size=(px, px), samples=n)
