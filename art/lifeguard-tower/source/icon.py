"""The sticker, with the light, camera and edge of art/icons.   sh run.sh "whistler icon" icon.py   then   python icon.py"""
import os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));I=os.path.dirname(R)+'/icons/source'
try:import bpy
except ImportError:bpy=None
if bpy:
 g={'__name__':'common','__file__':I+'/common.py'};exec(compile(open(I+'/common.py').read(),'common.py','exec'),g);globals().update({k:v for k,v in g.items() if not k.startswith('__')})
 g['OUT']=R+'/source/work';begin();stage()
 with bpy.data.libraries.load(R+'/lifeguard-tower.blend') as (a,b):b.objects=[n for n in a.objects if n.startswith('LP_') and '_Col_' not in n and 'LOD' not in n]
 O={o.name:o for o in b.objects};s=bpy.context.scene
 for o in O.values():s.collection.objects.link(o);o.hide_viewport=o.hide_render=False
 for n in O:
  if n.startswith(('LP_Base','LP_Legs','LP_Platform','LP_Roof','LP_Slide')):O[n].hide_render=True
 rot=lambda x,y,z:Euler((radians(x),radians(y),radians(z))).to_quaternion()
 O['LP_Head'].rotation_quaternion=rot(3,0,8);O['LP_Brow_R'].location.z+=.10
 bpy.context.view_layer.update();show=[O[n] for n in O if n.startswith(('LP_Head','LP_Cap','LP_Tusks','LP_Pad','LP_Whistle','LP_Body','LP_Tail','LP_Flipper','LP_Ring'))];cut=points(show,4);cut=[p for p in cut];snap('icon',view(-20,4),cut,pad=1.10)
 print('OUT icon')
else:
 sys.path.insert(0,I);sys.dont_write_bytecode=True
 from finish import finish,bust
 from PIL import Image
 im=Image.open(R+'/source/work/icon.png').convert('RGBA');out=finish(im);out.save(R+'/icon.png');out.resize((58,58),Image.LANCZOS).save(R+'/source/work/icon58.png')
