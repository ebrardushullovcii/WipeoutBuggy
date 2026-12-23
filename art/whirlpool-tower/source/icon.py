"""Sticker icon in the style of art/icons. blender -b --factory-startup -P icon.py ; then python icon.py finish"""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));ART=os.path.dirname(os.path.dirname(H))
if 'finish' in sys.argv:
 sys.path.insert(0,ART+'/icons/source')
 from finish import finish
 from PIL import Image
 finish(Image.open(H+'/../work/icon_raw.png').convert('RGBA')).save(H+'/../icon.png');sys.exit()
sys.path.insert(0,H)
import stage as st,moves
from kit import *
OUT=H+'/../work';t=open(ART+'/icons/source/common.py').read();exec(t[t.index('def view('):])     # light and camera of all our icons
g=st.model();s=bpy.context.scene;stage();p,sh,hi=moves.pose(g,'Laugh',.62);p['GU_Body']=Matrix()
T=st.tower(g,0,0,pose=p,show=sh,hide=['GU_Ground'])
os.environ['PX']='1024';s.render.resolution_x=s.render.resolution_y=1024
snap('icon_raw',view(-14,6),points([o for o in T.values() if o.type=='MESH']))
