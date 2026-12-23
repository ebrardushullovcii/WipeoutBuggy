"""Pictures on the coast map, from the finished files only: lifeguard-tower.blend, lifeguards.blend and moves.json. From source, FILE=../../map-coast/map-coast.blend:
sh run.sh "whistler seat" coast.py seat|action   env: PCT SPP OUT"""
import bpy,sys,os,json,random
from math import *
from mathutils import Vector as V,Matrix,Euler
H=os.path.dirname(os.path.abspath(__file__));ART=os.path.dirname(os.path.dirname(H));W=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=ART+'/map-coast/map-coast.blend');s=bpy.context.scene;X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
sys.path.insert(0,H);sys.dont_write_bytecode=True;import tiers
actor=bpy.data.collections.new('Whistler');s.collection.children.link(actor);g=bpy.data.objects['Sunbreak • ground'];gi=g.matrix_world.inverted()
def ground(x,y):ok,p,n,_=g.ray_cast(gi@V((x,y,300)),V((0,0,-1)));return (g.matrix_world@p).z,n
for o in bpy.data.objects:                                     # only this picture's own cars and people
 if any(c.name.startswith('08') for c in o.users_collection):o.hide_render=True
SQ,K=os.getenv('SQUARE','31,75' if W=='seat' else '30,270').split(',');K=int(K);sq=bpy.data.objects['TowerSquare_'+SQ].matrix_world.translation;a=radians(K);base=V((sq.x,sq.y,ground(sq.x,sq.y)[0]+.02));F=V((sin(a),-cos(a),0));S=V((cos(a),sin(a),0))     # F: the way she looks, S: her left
at=lambda x,y,z=0:base+S*x-F*y+Z*z
def tower(st,ki,move=None,t=0,extra=()):
 names=tiers.visible(st,ki)+list(extra)
 with bpy.data.libraries.load(ART+'/lifeguard-tower/lifeguard-tower.blend') as (q,b):b.objects=list(names)
 O=dict(zip(names,b.objects))
 for o in O.values():actor.objects.link(o);o.hide_render=False;o.hide_viewport=False;o.rotation_mode='QUATERNION'
 if move:
  for n,p in json.load(open(ART+'/lifeguard-tower/moves.json'))['moves'][move]['parts'].items():
   if n in O:
    for c,prop in(('position','location'),('rotation_wxyz','rotation_quaternion'),('scale','scale')):
     if c in p:setattr(O[n],prop,min(p[c],key=lambda k:abs(k[0]-t))[1:])
 O['LP_Base'].location=base;O['LP_Base'].rotation_quaternion=Euler((0,0,a)).to_quaternion();return O
with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (q,b):b.collections=['HERO BUGGY']
car=b.collections[0]
def buggy(p,M):c=bpy.data.objects.new('Buggy',None);actor.objects.link(c);c.instance_type='COLLECTION';c.instance_collection=car;c.matrix_world=Matrix.Translation(p)@M.to_4x4();return c
def camera(p,t,lens):
 c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);actor.objects.link(o);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=3000;s.camera=o;return o
p=bpy.context.preferences.addons['cycles'].preferences;kind='METAL' if sys.platform=='darwin' else 'OPTIX';p.compute_device_type=kind;p.get_devices()
for d in p.devices:d.use=d.type==kind
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','8'));s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=3;s.render.resolution_percentage=int(os.getenv('PCT','50'));s.world.mist_settings.start=40;s.world.mist_settings.depth=500
turn=lambda z:Matrix.Rotation(z,3,'Z')
with bpy.data.libraries.load(ART+'/lifeguard-tower/lifeguards.blend') as (q,b):b.objects=[n for n in q.objects];b.actions=[n for n in q.actions]
RIG={o.name:o for o in b.objects if o.type=='ARMATURE'};SKIN={o.name:o for o in b.objects if o.type=='MESH'};ACT={x.name:x for x in b.actions}
for o in list(RIG.values())+list(SKIN.values()):actor.objects.link(o);o.hide_render=True;o.hide_viewport=False
def crew(kind,clip,frame,M):                                  # one moment of a finished move
 r=RIG[kind];r.animation_data_create();r.location=(0,0,0);r.animation_data.action=ACT[kind+'_'+clip];r.animation_data.action_slot=ACT[kind+'_'+clip].slots[0];s.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
 for n,o in SKIN.items():
  if n.startswith(kind+'_') and n.endswith('LOD0') and 'Cap' not in n:q=bpy.data.objects.new('Crew',bpy.data.meshes.new_from_object(o.evaluated_get(dg)));actor.objects.link(q);q.matrix_world=M
def ground_at(x,y,turn_):c=at(x,y);return Matrix.Translation((c.x,c.y,ground(c.x,c.y)[0]))@Matrix.Rotation(turn_,4,'Z')
if W=='seat':                                                  # the game's own camera: 6.6 m behind, 2.9 m up, 78 degrees wide, 60 m before the tower. Two lifeguards ride on the roof
 tower(0,2,'point',.34);c=at(0,-62);z,n=ground(c.x,c.y);buggy(V((c.x,c.y,z)),turn(a+pi));e=at(0,-68.6);z2=max(z+2.9,ground(e.x,e.y)[0]+1.7);q=at(0,-53);s.render.resolution_x=1600;s.render.resolution_y=900
 for x,f in((-.64,5),(.64,20)):crew('Lifeguard','Hold',f,Matrix.Translation(V((c.x,c.y,z)))@turn(a+pi).to_4x4()@Matrix.Translation((x,.40,2.10))@Matrix.Rotation(radians(9 if x>0 else -9),4,'Z'))
 for x,y,cl,f,t_ in((-7.2,-9,'Run',18,a),(7.4,-12,'Stand',30,a)):crew('Lifeguard',cl,f,ground_at(x,y,t_))
 camera((e.x,e.y,z2),(q.x,q.y,z+1.3),22.2)
if W=='action':
 random.seed(8);tower(4,2,'lift',0);R=random
 # his lifeguards hold the road while the crowd pushes
 for i,(k,x,y,cl,f) in enumerate((('Lifeguard',-4.4,-13.4,'Block',6),('Muscle',-1.2,-13.8,'Block',20),('Lifeguard',2.2,-13.5,'Hit',3),('Muscle',5.4,-13.6,'Block',34),('Lifeguard',-4.6,-8.4,'Run',18))):crew(k,cl,f,ground_at(x,y,a+R.uniform(-.12,.12)))
 M=ground_at(-3.4,-19.5,a+.25);crew('Lifeguard','Arrive',8,M@Matrix.Translation((0,0,1.6)))
 with bpy.data.libraries.load(ART+'/surfers/surfer.blend') as (q,b):b.objects=q.objects
 L=[o for o in b.objects if o.type in('MESH','ARMATURE','EMPTY')];[actor.objects.link(o) for o in L];poses=[]
 for f in(1,5,9,13,17):s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();poses.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in L if o.type=='MESH'])
 for o in b.objects:o.hide_render=True
 for i in range(26):
  row=i//7;x=-5.2+(i%7)*2.1+R.uniform(-.5,.5);y=-16.4-row*2.4+R.uniform(-.5,.4);M=ground_at(x,y,a+pi+R.uniform(-.3,.3))
  if abs(x+3.4)<1.6 and row==1:continue
  for me in R.choice(poses):o=bpy.data.objects.new('Surfer',me);actor.objects.link(o);o.matrix_world=M@Matrix.Rotation(radians(R.uniform(-6,8)),4,'X')@Matrix.Scale(R.uniform(.94,1.07),4)
 c=at(-9.3,-10.2);z,_=ground(c.x,c.y);M3=turn(a+radians(-20));buggy(V((c.x,c.y,z)),M3)
 for x,f in((-.64,9),(.64,24)):crew('Lifeguard','Hold',f,Matrix.Translation(V((c.x,c.y,z)))@M3.to_4x4()@Matrix.Translation((x,.40,2.10))@Matrix.Rotation(radians(9 if x>0 else -9),4,'Z'))
 s.render.resolution_x=1600;s.render.resolution_y=1000;e=at(-20.5,-23.5);camera((e.x,e.y,max(ground(e.x,e.y)[0]+2.0,base.z+2.9)),at(-1.6,-8.6,6.3),24)
s.frame_set(1);s.render.filepath=os.path.join(os.path.abspath(os.getenv('OUT','work')),W+'.png');s.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True);print('OUT',W)
