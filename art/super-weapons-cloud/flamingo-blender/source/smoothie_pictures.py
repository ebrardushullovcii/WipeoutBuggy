# Pictures of the smoothie: python source/smoothie_pictures.py <picture>[,<picture>] [px] [samples] -> work/smoothie-<picture>.png
# jug-1, jug-14, jug-31: the jug on the blender at that frame of Fill. splash, blob, puddle, hat, and every boss by name with the hat on
import bpy,os,sys,time
from math import *
from mathutils import Vector as V
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ART=os.path.normpath(os.path.join(R,'..','..'));A=sys.argv[1:];PX=int(A[1]) if len(A)>1 else 800;SP=int(A[2]) if len(A)>2 else 24;os.makedirs(R+'/work',exist_ok=True)
# file, first letters of its meshes, place of the hat, its scale, how far it nods forward, width and aim of the picture
HAT={'surf-van':('surf-van','SV_S',(0,-1.0,7.15),2.3,0,(15,5.6)),'board-giant':('board-giant','BG_S',(0,-.35,13.1),2.35,-4,(19,8.4)),'shark-rider':('shark-rider','SR_S',(0,-3.9,4.75),1.9,8,(16,4.6)),'kite-captain':('kite-captain','KC_S',(0,-.05,5.2),.95,0,(14,5.6)),'surfer-king':('surfer-king/surfer-king','KK_S',(0,.05,16.5),2.0,0,(27,10))}
VIEW={'splash':('SmoothieSplash','SmoothieSplash_Burst',6,18,5,5.0,(0,0,0)),'blob':('SmoothieBlob','SmoothieBlob_Fly',3,48,14,4.4,(0,.8,0)),'puddle':('SmoothiePuddle',None,1,20,36,2.7,(0,0,0)),'hat':('SmoothieHat','SmoothieHat_Idle',10,18,6,4.0,(0,0,.75))}
def load(f,want):
 with bpy.data.libraries.load(f) as (a,b):b.objects=[n for n in a.objects if want(n)]
 for o in b.objects:
  if o.name not in bpy.context.scene.collection.all_objects:bpy.context.scene.collection.objects.link(o)
  o.hide_render=False
 return b.objects
def play(arm,clip):
 arm.animation_data.action=None
 for t in arm.animation_data.nla_tracks:t.mute=t.name!=clip
def shot(name):
 bpy.ops.wm.open_mainfile(filepath=R+'/smoothie.blend',load_ui=False);O=bpy.data.objects;s=bpy.context.scene;floor=name in HAT or name[:3]=='jug';extra=[]
 if name in HAT:
  f,pre,p,k,nod,(w,z)=HAT[name];extra=load(ART+'/bosses/%s.blend'%f,lambda n:(n.startswith(pre) and '0' in n[len(pre):].split('_')[0] and not n.endswith(('LOD1','LOD2'))) or n==pre[:-1]+'Rig');piece,clip,fr,az,el,aim='SmoothieHat','SmoothieHat_Idle',10,30,6,(0,0,z)
  for o in extra:
   if o.type=='ARMATURE':play(o,None)
 elif name[:3]=='jug':extra=load(R+'/flamingo-blender.blend',lambda n:n in('MusicBlender','MusicBlender_Rig','MusicBlender_Mesh'));O['MusicBlender'].location=(0,0,0);play(O['MusicBlender_Rig'],'MusicBlender_Idle');piece,clip,fr,az,el,w,aim='SmoothieJug','SmoothieJug_Fill',int(name[4:]),16,9,1.42,(0,0,.62)
 else:piece,clip,fr,az,el,w,aim=VIEW[name]
 for o in O:
  if o.type=='LIGHT':o.hide_render=True
  if o.type=='MESH':o.hide_render=not(o in extra or o.name==piece+'_Mesh')
  if o.name==piece:o.location=(0,0,0)
 if name in HAT:O[piece].location=p;O[piece].scale=(k,)*3;O[piece].rotation_euler=(radians(nod),0,0)
 if clip:play(O[piece+'_Rig'],clip)
 s.frame_set(fr);a,e=radians(az),radians(el);v=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
 for rx,rz,en,c,an in((46,-34,3.8,(1,.94,.84),.25),(58,55,1.2,(.75,.88,1),.6),(-62,20,2.6,(.8,.95,1),.3)):l=bpy.data.lights.new('L','SUN');l.energy=en;l.color=c;l.angle=an;o=O.new('L',l);s.collection.objects.link(o);o.rotation_euler=(radians(rx),0,radians(rz)+a)
 W=s.world;W.use_nodes=True;n=W.node_tree;b=n.nodes['Background'];b.inputs[0].default_value=(.62,.78,.88,1);b.inputs[1].default_value=.8;q=n.nodes.new('ShaderNodeBackground');q.inputs[0].default_value=(.33,.60,.66,1);lp=n.nodes.new('ShaderNodeLightPath');mx=n.nodes.new('ShaderNodeMixShader')
 for x,y in((lp.outputs['Is Camera Ray'],mx.inputs[0]),(b.outputs[0],mx.inputs[1]),(q.outputs[0],mx.inputs[2]),(mx.outputs[0],n.nodes['World Output'].inputs[0])):n.links.new(x,y)
 if floor:me=bpy.data.meshes.new('floor');me.from_pydata([(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[],[(0,1,2,3)]);o=O.new('floor',me);s.collection.objects.link(o);o.is_shadow_catcher=True
 c=O.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.lens=70;c.data.clip_start=.02;c.data.clip_end=2000;c.location=V(aim)+v*w*70/36;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=SP;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=6;s.view_settings.exposure=-.15;s.render.resolution_x=s.render.resolution_y=PX;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=R+'/work/smoothie-%s.png'%name;bpy.ops.render.render(write_still=True);print('OUT',name)
if __name__=='__main__':
 for n in A[0].split(','):shot(n)
