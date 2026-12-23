# Her sticker, with the camera, light and edge of art/icons. blender -b -P icon.py, then python icon.py
import os,sys;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
try:import bpy
except ImportError:bpy=None
if bpy:
 import towers;I=os.path.dirname(os.path.dirname(H))+'/icons/source/common.py';__file__=I;exec(open(I,encoding='utf8').read());OUT=H+'/work';begin();cam=stage();s=bpy.context.scene
 C=towers.tower(s.collection,(0,0),Matrix(),'rest',turn={'GL_LidTop':(9,0,0),'GL_Brow_L':(0,9,0),'GL_Brow_R':(0,-9,0),'GL_Eye':(2,0,-9),'GL_Yaw':(0,0,-14)});C['GL_House'].hide_render=C['GL_Plate'].hide_render=C['GL_Counter'].hide_render=C['GL_Vane'].hide_render=True
 P=[p for p in points([o for n,o in C.items() if o.type=='MESH' and not o.hide_render]) if p.z>7.7];s.cycles.texture_limit_render='2048';snap('icon',view(-4,3),P,1.04,(-.02,0,1.02,1.02));print('RESULT icon')
else:
 sys.path.insert(0,os.path.dirname(os.path.dirname(H))+'/icons/source')
 from finish import finish,soften
 from PIL import Image
 finish(soften(Image.open(H+'/work/icon.png').convert('RGBA'))).save(os.path.dirname(H)+'/renders/icon.png')
