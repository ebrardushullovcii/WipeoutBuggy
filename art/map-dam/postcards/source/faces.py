"""Small see-through pictures for the back of the cards: six passengers, the ring and the king for his own stamp. python faces.py -> parts/*.png"""
import bpy,os
from math import *
from mathutils import Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));ART=os.path.join(HERE,'../../..');OUT=os.path.join(HERE,'../parts');os.makedirs(OUT,exist_ok=True)
def shoot(name,path,pick,clip,frame,mid,size,az=0,px=320,el=6):
 """mid, size: middle and height of the picture in metres."""
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
 with bpy.data.libraries.load(os.path.join(ART,path)) as (a,b):b.objects=[n for n in a.objects if pick(n)];b.actions=[n for n in a.actions if clip and n.split('.')[0]==clip]
 for o in b.objects:
  s.collection.objects.link(o);o.hide_render=False
  if o.type=='ARMATURE' and b.actions:
   o.animation_data_create();o.animation_data.use_nla=False;o.animation_data.action=b.actions[0];o.animation_data.action_slot=b.actions[0].slots[0]
 s.frame_set(frame);r=s.render;r.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';r.film_transparent=True;s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.8,.9,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=1.
 for a,e,k in ((-35,40,3.6),(60,25,1.3)):l=bpy.data.lights.new('l','SUN');l.energy=k;l.angle=.2;o=bpy.data.objects.new('l',l);v=V((sin(radians(a))*cos(radians(e)),-cos(radians(a))*cos(radians(e)),sin(radians(e))));o.rotation_euler=v.to_track_quat('Z','Y').to_euler();s.collection.objects.link(o)
 c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.type='ORTHO';c.data.ortho_scale=size;c.data.clip_end=500;a,e=radians(az),radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c.location=V(mid)+d*60;c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy';s.view_settings.exposure=.5;r.resolution_x=r.resolution_y=px;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.filepath=os.path.abspath(os.path.join(OUT,name+'.png'));bpy.ops.render.render(write_still=True)
for n in ('kip','coco','finn','luna','bo','june'):shoot('lift-'+n,'surfers/crowd/surfer-crowd.blend',lambda q,n=n:q=='surfer-%s_LOD0'%n or q=='surfer','Cheer',12,(0,0,1.45),1.25,14)
shoot('ring','map-dam/pieces/last-ride/last-ride.blend',lambda q:q.startswith('Ride Ring'),'Ring_Bob',1,(0,0,4.),14.8,12)
shoot('king','bosses/surfer-king/surfer-king.blend',lambda q:q=='KK_Rig' or q.startswith('KK_S') and '0' in q.split('_')[1] and not q.endswith(('Dizzy','Plug','Foam','Wave','Board','Carpet','Fins','Scepter')),'Ride',12,(.75,0,14.0),9.6,-16,480)
