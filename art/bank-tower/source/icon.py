"""Sticker icon in the style of art/icons. python icon.py, then python icon.py finish"""
import os
import sys
import stage as st
W = st.WORK
if 'finish' in sys.argv:
    sys.path.insert(0, st.ART + '/icons/source')
    from finish import finish
    from PIL import Image
    finish(Image.open(W + '/icon_raw.png').convert('RGBA')).save(st.HERE + '/../icon.png'); sys.exit()
import moves
from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True); OUT = W; t = open(st.ART + '/icons/source/common.py', encoding='utf8').read(); g = st.model(); exec(t[t.index('def view('):])         # light and camera of all our icons
s = bpy.context.scene; stage(); st.cycles(s, 24); q, sh, hi = moves.pose(g, 'Idle', .3); T = st.tower(g, 0, 0, pose=q, show=sh, hide=['CL_Ground', 'CL_Steps', 'CL_Bank', 'CL_Columns', 'CL_Beam'])
os.environ['PX'] = '1024'; s.render.resolution_x = s.render.resolution_y = 1024; snap('icon_raw', view(-10, 6), points([o for o in T.values() if o.type == 'MESH']))
