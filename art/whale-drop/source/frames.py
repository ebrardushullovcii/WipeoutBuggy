"""Contact frames of clips, several groups in one Blender start. blender -b -P frames.py -- file.blend clip out_prefix front|side|far|small frame... [+ clip out_prefix view frame...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import anim
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, ARGS[0])); arm = next(o for o in D.objects if o.type == 'ARMATURE')
VIEW = {'front': ((9, -23, 6.5), (0, -.5, 4.2), 38), 'side': ((24, -4, 5), (0, .5, 4.2), 38), 'far': ((16, -36, 5), (0, 0, 13), 30), 'small': ((1.6, -6.5, 2.4), (0, -.2, .8), 45)}
for g in ' '.join(ARGS[1:]).split(' + '):
    clip, pre, view, *fr = g.split(); A, B, L = VIEW[view]
    for i in fr: anim.use(arm, clip, int(i)); quick('%s/%s_%03d.png' % (WORK, pre, int(i)), A, B, L, (480, 360), 5, 0)
