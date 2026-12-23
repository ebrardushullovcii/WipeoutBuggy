"""Pictures on the coast map, from the finished files only: ramp-tower.blend and moves.json. From source, FILE=../../map-coast/map-coast.blend:
sh run.sh "kicker seat" coast.py seat|action   env: PCT SPP OUT"""
import bpy,sys,os,json,random
from math import *
from mathutils import Vector as V,Matrix,Euler
H=os.path.dirname(os.path.abspath(__file__));ART=os.path.dirname(os.path.dirname(H));W=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=ART+'/map-coast/map-coast.blend');s=bpy.context.scene;X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
sys.path.insert(0,H);sys.dont_write_bytecode=True;import tiers
actor=bpy.data.collections.new('Kicker');s.collection.children.link(actor);g=bpy.data.objects['Sunbreak • ground'];gi=g.matrix_world.inverted()
def ground(x,y):ok,p,n,_=g.ray_cast(gi@V((x,y,300)),V((0,0,-1)));return (g.matrix_world@p).z,n
for o in bpy.data.objects:                                     # only this picture's own cars and people
 if any(c.name.startswith('08') for c in o.users_collection):o.hide_render=True
SQ,K=os.getenv('SQUARE','31,75' if W=='seat' else '30,270').split(',');K=int(K);sq=bpy.data.objects['TowerSquare_'+SQ].matrix_world.translation;a=radians(K);base=V((sq.x,sq.y,ground(sq.x,sq.y)[0]+.02));F=V((sin(a),-cos(a),0));S=V((cos(a),sin(a),0))     # F: the way she looks, S: her left
at=lambda x,y,z=0:base+S*x-F*y+Z*z
def tower(st,ki,move=None,t=0,extra=()):
 names=tiers.visible(st,ki)+list(extra)
 with bpy.data.libraries.load(ART+'/ramp-tower/ramp-tower.blend') as (q,b):b.objects=list(names)
 O=dict(zip(names,b.objects))
 for o in O.values():actor.objects.link(o);o.hide_render=False;o.hide_viewport=False;o.rotation_mode='QUATERNION'
 if move:
  for n,p in json.load(open(ART+'/ramp-tower/moves.json'))['moves'][move]['parts'].items():
   if n in O:
    for c,prop in(('position','location'),('rotation_wxyz','rotation_quaternion'),('scale','scale')):
     if c in p:setattr(O[n],prop,min(p[c],key=lambda k:abs(k[0]-t))[1:])
 O['KK_Base'].location=base;O['KK_Base'].rotation_quaternion=Euler((0,0,a)).to_quaternion();return O
with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (q,b):b.collections=['HERO BUGGY']
car=b.collections[0]
def buggy(p,M):c=bpy.data.objects.new('Buggy',None);actor.objects.link(c);c.instance_type='COLLECTION';c.instance_collection=car;c.matrix_world=Matrix.Translation(p)@M.to_4x4();return c
def camera(p,t,lens):
 c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);actor.objects.link(o);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=3000;s.camera=o;return o
p=bpy.context.preferences.addons['cycles'].preferences;kind='METAL' if sys.platform=='darwin' else 'OPTIX';p.compute_device_type=kind;p.get_devices()
for d in p.devices:d.use=d.type==kind
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','8'));s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=3;s.render.resolution_percentage=int(os.getenv('PCT','50'));s.world.mist_settings.start=40;s.world.mist_settings.depth=500
turn=lambda z:Matrix.Rotation(z,3,'Z')
if W=='seat':                                                  # the game's own camera: 6.6 m behind, 2.9 m up, 78 degrees wide, 60 m before the ramp
 tower(0,0,'idle',1.3);c=at(0,-67);z,n=ground(c.x,c.y);buggy(V((c.x,c.y,z)),turn(a+pi));e=at(0,-73.6);z2=max(z+2.9,ground(e.x,e.y)[0]+1.7);q=at(0,-58);s.render.resolution_x=1600;s.render.resolution_y=900
 camera((e.x,e.y,z2),(q.x,q.y,z+1.3),22.2)
if W=='action':
 random.seed(5);tower(6,2,'idle',1.3)
 # just past the ring, 75 km/h, in the middle of a front flip
 buggy(at(.6,-12.6,5.6),turn(a)@Matrix.Rotation(radians(-16),3,'Z')@Matrix.Rotation(radians(20),3,'Y')@Matrix.Rotation(radians(34),3,'X'))
 with bpy.data.libraries.load(ART+'/surfers/surfer.blend') as (q,b):b.objects=q.objects
 L=[o for o in b.objects if o.type in('MESH','ARMATURE','EMPTY')];[actor.objects.link(o) for o in L];poses=[]
 for f in(1,5,9,13,17):s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();poses.append([(bpy.data.meshes.new_from_object(o.evaluated_get(dg)),o.matrix_world.copy()) for o in L if o.type=='MESH'])
 for o in b.objects:o.hide_render=True
 s.frame_set(1);R=random
 for i in range(24):                                          # surfers below, all looking up
  x=R.uniform(2.5,15);y=-12-R.uniform(0,9)
  c=at(x,y);z,_=ground(c.x,c.y);face_=atan2(base.x-c.x,-(base.y-c.y))+R.uniform(-.5,.5)
  for me,mw in R.choice(poses):o=bpy.data.objects.new('Surfer',me);actor.objects.link(o);o.matrix_world=Matrix.Translation((c.x,c.y,z))@Matrix.Rotation(face_,4,'Z')@Matrix.Rotation(radians(R.uniform(-14,-4)),4,'X')@Matrix.Scale(R.uniform(.94,1.07),4)
 s.render.resolution_x=1600;s.render.resolution_y=1000;e=at(-11.5,-30);camera((e.x,e.y,max(ground(e.x,e.y)[0]+1.5,base.z+1.2)),at(2.2,-4,11.7),25)
s.render.filepath=os.path.join(os.path.abspath(os.getenv('OUT','work')),W+os.getenv('TAG','')+'.png');s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True);print('OUT',W)
