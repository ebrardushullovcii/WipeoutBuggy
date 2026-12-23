import bpy,os,math,random
from mathutils import Vector as V,Matrix
from math import *
base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(base)
def stage():
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath('../astra-buggy/buggy.blend'))
 s=bpy.context.scene;s.cycles.samples=int(os.getenv('SPP','4'));s.cycles.use_adaptive_sampling=True;s.cycles.use_denoising=True
 s.render.resolution_percentage=int(os.getenv('PCT','40'));s.render.resolution_x=1600;s.render.resolution_y=1000
 s.render.use_file_extension=True;s.render.image_settings.file_format='PNG'
 s.view_settings.exposure=-.26
 s.world.node_tree.nodes.get("Background").inputs[1].default_value=.41
 bpy.data.objects["Edge"].data.energy=660
 bpy.data.objects["Sun"].rotation_euler.x=.89
 bpy.data.objects['Shoreline • turntable'].rotation_euler.z=0
 bpy.data.collections['SUNSKIPPER 05 | Game mesh'].hide_render=True
 return s
def add(name,pos=(0,0,0),rot=0,scale=1):
 with bpy.data.libraries.load(os.path.abspath(name+'.blend')) as (a,b): b.objects=a.objects
 for o in b.objects:
  bpy.context.scene.collection.objects.link(o)
  if not o.parent:
   o.location=pos;o.rotation_euler.z=rot;o.scale=(scale,)*3
 return b.objects
def shoot(name,loc,target,lens=65,ap=2.5):
 s=bpy.context.scene;cam=s.camera;cam.location=loc;cam.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(V(loc)-V(target)).length;cam.data.dof.aperture_fstop=ap
 s.render.filepath=base+'/renders/'+name+'.png';bpy.ops.render.render(write_still=True)
