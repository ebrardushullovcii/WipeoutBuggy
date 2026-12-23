import os,bpy,random
from math import *
from mathutils import Vector as V,Matrix as M
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def scene(path):
 with bpy.data.libraries.load(os.path.abspath(path+'.blend')) as (src,dst):dst.scenes=src.scenes[:1]
 return dst.scenes[0]
s=scene('../hero-buggy/buggy')
bpy.context.window.scene=s
bike=scene('motorcycle')
for ob in bike.objects:s.collection.objects.link(ob)
root=bike.objects['Scorchfin_Lean']
def append_driver(n):
 sc=scene('../drivers/'+n+'/'+n)
 for ob in sc.objects:s.collection.objects.link(ob)
 rig=next(ob for ob in sc.objects if ob.type=='ARMATURE')
 rig.parent=root
 return sc,rig
stage=bpy.data.objects['Shoreline • turntable']
buggy=bpy.data.collections['HERO BUGGY']
with bpy.data.libraries.load(os.path.abspath('riding-actions.blend')) as (src,dst):dst.actions=src.actions[:]
riders={}
p=bpy.context.preferences.addons['cycles'].preferences
import sys;KIND='METAL' if sys.platform=='darwin' else 'OPTIX'
p.compute_device_type=KIND;p.get_devices()
for dev in p.devices:dev.use=dev.type==KIND
s.render.engine='CYCLES';s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('SPP','4'));s.cycles.use_denoising=True
s.cycles.denoiser='OPTIX' if KIND=='OPTIX' else 'OPENIMAGEDENOISE'
s.cycles.max_bounces=4
s.render.resolution_percentage=int(os.getenv('PCT','44'));s.render.resolution_x=1600;s.render.resolution_y=1000
s.render.image_settings.file_format='PNG'
s.render.use_motion_blur=False
for view in os.getenv('VIEWS','front,side,back').split(','):
 riding=view in ['nana','crumbs','fit','bird','chase']
 root.location=(0,0,0);root.rotation_euler=(0,0,0)
 for sc,rig in riders.values():
  for ob in sc.objects:ob.hide_render=True
 if riding:
  k='Crumbs' if view in ['crumbs','bird'] else 'Nana'
  if k not in riders:riders[k]=append_driver('captain-crumbs' if k=='Crumbs' else 'nana-nitro')
  sc,rig=riders[k]
  for ob in sc.objects:ob.hide_render=False
  act=bpy.data.actions[k+'_Ride'];rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
 s.frame_set(10 if view!='crumbs' else 9)
 buggy.hide_render=view!='hero'
 loc,tgt,lens={
 'front':((-2.94,-3.65,1.66),(0,-.1,.74),56),
 'back':((-2.61,4.1,2.16),(0,.18,.78),57),
 'side':((-5.24,-.06,1.32),(0,.03,.77),58),
 'hero':((-4.82,-8.13,2.17),(-1.90,-.65,.89),45),
 'nana':((-2.52,-3.68,1.49),(0,-.09,.947),40),
 'crumbs':((3.17,-3.12,1.66),(0,-.11,.912),41),
 'chase':((-1.6,6.85,4.19),(0,.13,.66),41),
 'bird':((-3.62,0,1.29),(0,0,1.18),68),
 'fit':((-3.62,0,1.29),(0,0,1.18),68)
 }[view]
 loc=V(loc);tgt=V(tgt)
 cam=s.camera;cam.location=loc;cam.data.lens=lens;cam.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler()
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=6;cam.data.dof.focus_distance=(loc-tgt).length
 stage.rotation_euler.z=atan2(loc.x,-loc.y)
 if view=='hero':
  root.location=(-3.52,-1.32,0)
  root.rotation_euler.z=.43
  bpy.data.objects['Palms'].scale.x=1.5
  bpy.data.objects['Islets'].location.x=-7.36
 if view in ['nana','crumbs','chase'] and not os.getenv('DRY'):exec(open('source/effects.py').read())
 s.render.filepath=os.path.abspath(os.getenv('OUT','work')+'/'+view+'.png')
 bpy.ops.render.render(write_still=True)
