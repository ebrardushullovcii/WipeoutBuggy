# Large pictures of each part alone on a plain background: python source/closeups.py [name,name|all] [percent] [samples] [folder]
import bpy,os,sys
from math import *
from mathutils import Vector as V,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:];A+=['all','50','16','work'][len(A):];D=bpy.data
CB,SC=R+'/crab-bombers.blend',R+'/surfer-crab.blend'
# name: file, [(rig, meshes, clip, frame, (x, y, z, turn))], (azimuth, height angle, distance), aim, lens, floor
SHOTS={
 'bomber':(CB,[('CrabBomber_Rig',('CrabBomber_Mesh','CrabBomber_Tips'),'Bomber_Fly',7,(0,0,0,0))],(26,3,18.5),(.1,-.4,.25),62,None),
 'pilot':(CB,[('CrabBomber_Rig',('CrabBomber_Mesh',),'Bomber_Fly',9,(0,0,0,0))],(-24,5,13),(-.1,-1.2,1.85),75,None),
 'snack':(CB,[('CrabBomber_Rig',('CrabBomber_Mesh',),'Bomber_Snack',17,(0,0,0,0))],(32,4,17),(0,-.6,1.2),62,None),
 'jump':(CB,[('CrabBomb_Rig',('CrabBomb_Mesh',),'Bomb_Fall',5,(0,0,0,0))],(18,-6,9.5),(0,0,1.35),68,None),
 'landing':(CB,[('CrabBomb_Rig',('CrabBomb_Mesh',),'Bomb_Land',5,(0,0,0,0))],(16,13,16),(0,0,1.95),62,0),
 'pit-stop':(CB,[('CrabBomb_Rig',('CrabBomb_Mesh',),'Bomb_Land',42,(0,0,0,0))],(16,15,16),(0,0,1.15),62,0),
 'airport':(CB,[('CrabTower_Rig',('CrabTower_Mesh',),'Tower_Idle',12,(0,0,0,180))],(24,9,4.5),(.0,0,.73),72,0),
 'racing-surfer':(SC,[(None,('surfer','Extra_KartKit'),'Surfer_Kart',5,(0,0,0,0))],(34,11,8.4),(0,.15,1.25),70,0),
 'surfer-pit-stop':(SC,[(None,('surfer','Extra_KartKit','Extra_Jack'),'Surfer_PitStop',12,(0,0,0,0))],(-40,9,10.6),(0,.15,1.62),70,0),
 'racing-surfer-back':(SC,[(None,('surfer','Extra_KartKit'),'Surfer_KartWheelie',12,(0,0,0,0))],(142,12,9.2),(0,.25,1.35),70,0)}
def shot(name):
 f,parts,(az,el,dist),aim,lens,floor=SHOTS[name];bpy.ops.wm.open_mainfile(filepath=f,load_ui=False);s=bpy.context.scene;O=D.objects
 for o in O:
  if o.type=='LIGHT':o.hide_render=True
 for rig,ms,clip,fr,(x,y,z,turn) in parts:
  arm=O[rig] if rig else next(o for o in O if o.type=='ARMATURE')
  for o in O:
   if o.type=='MESH':o.hide_render=not (o.name in ms or ('surfer' in ms and o.parent==arm and not o.name.startswith('Extra')))
  for t in arm.animation_data.nla_tracks:t.mute=t.name!=clip
  s.frame_set(fr);r=arm
  while r.parent:r=r.parent
  r.location=(x,y,z);r.rotation_euler=(0,0,radians(turn))
 a,e=radians(az),radians(el);v=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
 def lite(rx,rz,en,c,an):l=D.lights.new('L','SUN');l.energy=en;l.color=c;l.angle=an;o=O.new('L',l);s.collection.objects.link(o);o.rotation_euler=(radians(rx),0,radians(rz)+a)
 lite(46,-34,3.8,(1,.94,.84),.25);lite(58,55,1.2,(.75,.88,1),.6);lite(-62,20,2.6,(.8,.95,1),.3)
 w=D.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree;b=n.nodes['Background'];b.inputs[0].default_value=(.62,.78,.88,1);b.inputs[1].default_value=.8
 # what the camera sees behind the model is one plain colour, whatever lights it
 q=n.nodes.new('ShaderNodeBackground');q.inputs[0].default_value=(.33,.60,.66,1);lp=n.nodes.new('ShaderNodeLightPath');mx=n.nodes.new('ShaderNodeMixShader');n.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);n.links.new(b.outputs[0],mx.inputs[1]);n.links.new(q.outputs[0],mx.inputs[2]);n.links.new(mx.outputs[0],n.nodes['World Output'].inputs[0])
 if floor is not None:me=D.meshes.new('floor');me.from_pydata([(-400,-400,floor),(400,-400,floor),(400,400,floor),(-400,400,floor)],[],[(0,1,2,3)]);o=O.new('floor',me);s.collection.objects.link(o);o.is_shadow_catcher=True
 c=O.new('c',D.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.lens=lens;c.data.clip_end=2000;c.location=V(aim)+v*dist;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(A[2]);s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=True;s.render.film_transparent=False;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.15
 s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=2000,1500,int(A[1]);s.render.image_settings.file_format='PNG';s.render.filepath='%s/%s/close-%s.png'%(R,A[3],name) if not os.path.isabs(A[3]) else A[3]+'/close-%s.png'%name;bpy.ops.render.render(write_still=True);print('OUT',name)
for n in SHOTS if A[0]=='all' else A[0].split(','):shot(n)
