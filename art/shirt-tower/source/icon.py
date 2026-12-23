"""Sticker icon in the style of art/icons. python icon.py ; then python icon.py finish"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(H))
if 'finish' in sys.argv:
    sys.path.insert(0, ART + '/icons/source')
    from finish import finish
    from PIL import Image
    finish(Image.open(H + '/../work/icon_raw.png').convert('RGBA')).save(H + '/../icon.png'); sys.exit()
sys.path.insert(0, H)
import stage as st, moves
from kit import *
OUT = H + '/../work'; t = open(ART + '/icons/source/common.py').read(); exec(t[t.index('def view('):])          # light and camera of all our icons
g = st.model(); s = bpy.context.scene; stage(); p, sh, hi = moves.pose(g, 'Idle', .30)
T = st.tower(g, 0, 0, yaw=-24, pose=p, show=sh, hide=['TT_Ground', 'TT_Counter', 'TT_Piles', 'TT_Flag_L', 'TT_Flag_R'])
os.environ['PX'] = '1024'; s.render.resolution_x = s.render.resolution_y = 1024
s.cycles.device = 'CPU'
snap('icon_raw', view(-13, 4), points([o for o in T.values() if o.type == 'MESH']))
