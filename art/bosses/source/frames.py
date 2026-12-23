"""Small check pictures of clips. blender -b -P frames.py -- file.blend step-switch-frame clip prefix view frame... [+ ...]   view: x,y,z/x,y,z/lens"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
import anim
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, ARGS[0])); arm = next(o for o in D.objects if o.type == 'ARMATURE'); SW = int(ARGS[1]); obs = [o for o in D.objects if o.type == 'MESH' and '_S' in o.name and not o.name.endswith(('LOD1', 'LOD2'))]
for o in D.objects:
    if o.type == 'MESH' and o not in obs: o.hide_render = True
for g in ' '.join(ARGS[2:]).split(' + '):
    clip, pre, view, *fr = g.split(); A, B, L = view.split('/'); A, B = [tuple(float(q) for q in v.split(',')) for v in (A, B)]; step = 0
    if '@' in clip: clip, step = clip.split('@')
    for i in fr:
        k = 3 if clip in ('Wipeout', 'Breakdown', 'Crash') and int(i) > SW else int(step)
        for o in obs: v = str(k) in o.name.split('_')[1]; o.hide_render = not v; o.hide_viewport = not v; o.hide_set(False)
        anim.use(arm, clip, int(i)); quick('%s/%s_%03d.png' % (WORK, pre, int(i)), A, B, float(L), (480, 330), 5, -.1)
