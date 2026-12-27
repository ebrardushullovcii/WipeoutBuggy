# The title's car as a real animation, from the same scene as title.py: same models, light and camera. Writes only to OUT.
# blender -b -P title-alive.py          then: python title-alive-pack.py <OUT>
# OUT=folder PASS=ground,car,back,front FRAMES=0-51 STEP=1 SPP=64 SIZE=1 DEVICE=GPU|CPU CORES=5 AGAIN=1   All have defaults. Finished pictures are skipped.
# car    = car and driver on transparent, held at one height. The game moves this layer up and down itself, so it is smooth at any frame rate.
# back   = the whole picture without the car, but with its shadow, the puddle, the rings and the water behind it. The packer keeps what differs from "clean".
# front  = the water in front of the car, on transparent.
# ground = "clean", the picture without anything of the car, once in full size and once in the size of "back".
# all    = everything in one picture, to compare with.
# The old car hung so close to the camera that the ground below it was outside the picture. This one is K times as big and K times as far away,
# which looks the same and brings the ground into view.
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));TEXT=open(HERE+'/title.py').read()
# The tank's stage asks for a Mac's graphics card, which stops Blender on Windows. device() below picks the right one.
STAGE="exec(open(SRC+'/stage.py').read())";assert STAGE in TEXT
TEXT=TEXT.replace(STAGE,STAGE[:-1]+'''.replace("pr.compute_device_type='METAL'","0"))''')
__file__=HERE+'/title.py'
cut=lambda a,b:TEXT[TEXT.index(a):TEXT.index(b)]
exec(TEXT[:TEXT.index('# ---- the car')])
exec(cut('BX,BY,BZ=','car=buggy('))
exec(cut('# ---- surfers. On','# ---- light, camera'))
from math import exp,sqrt
PASSES=os.getenv('PASS','ground,car,back,front').split(',');OUT=os.getenv('OUT','/tmp/title');os.makedirs(OUT,exist_ok=True)
FPS,N=30,52;P=N/FPS;K=1.2
EYE=V((CAMX,CAMY,2.5));AT=EYE+K*(V((BX,BY,BZ))-EYE);HOLD=AT.z   # HOLD: height of the wheels in the old picture
BASE=H1(AT.x,AT.y)
exec(cut('area((CAMX-4','S.render.resolution_x'))
for o in [o for o in S.objects if o.type=='LIGHT' and o.name.startswith('fill') and (o.location-V((BX,BY,2.4))).length<9 and o.location.y<-50]:
 o.location=EYE+K*(o.location-EYE);o.data.energy*=K*K;o.data.size*=K
exec(cut('S.render.resolution_x','isc=lambda'))
# The ground rises towards the camera. The car stands on that slope.
FW=V((sin(radians(YAW)),-cos(radians(YAW)),0));SW=V((-FW.y,FW.x,0))
rise=lambda d:(H1(AT.x+d.x,AT.y+d.y)-H1(AT.x-d.x,AT.y-d.y))/2
SF,SS=rise(FW),rise(SW);LEAN=(-degrees(atan2(SF,1)),-degrees(atan2(SS,1)))
def gz(q):d=q-AT;return BASE+SF*(d.x*FW.x+d.y*FW.y)+SS*(d.x*SW.x+d.y*SW.y)
# ---- how it moves. Two jumps: a small one, whose top is the old picture, and a big one. title_motion.py is shared with the check of the game's own numbers
exec(open(HERE+'/title_motion.py').read())
print('HOP',HOLD-BASE,'must be',HOLD_,'lean',LEAN)
# ---- the car in parts that can move
def empty(n,parent=None):o=bpy.data.objects.new(n,None);S.collection.objects.link(o);o.parent=parent;o.rotation_mode='XYZ';return o
BODY=empty('Title car');BODY.scale=(K,)*3
PARTS={}
for o in list(CAR.objects):
 if o.name.startswith('Nana'):continue
 c=o.copy();S.collection.objects.link(c);c.parent=BODY;c.matrix_parent_inverse=I4.copy();c.rotation_mode='XYZ';PARTS[o.name.split('.')[0]]=c
WHEELS={k:(PARTS['Wheel_'+k],PARTS['Caliper_'+k],PARTS['Wheel_'+k].location.copy(),PARTS['Caliper_'+k].location.copy()) for k in('FL','FR','RL','RR')}
NN=load(ART+'/drivers/nana-nitro/nana-nitro.blend',objects=lambda n:True,actions=lambda n:'Seated' in n)
for o in NN.objects:S.collection.objects.link(o)
RIG=next(o for o in NN.objects if o.type=='ARMATURE');RIG.animation_data.use_nla=False;RIG.animation_data.action=NN.actions[0];RIG.animation_data.action_slot=NN.actions[0].slots[0];S.frame_set(1)
SEAT={p.name:p.matrix_basis.copy() for p in RIG.pose.bones};RIG.animation_data_clear()
RIG.parent=BODY;RIG.matrix_parent_inverse=I4.copy();RIG.rotation_mode='XYZ';RIGAT=RIG.location.copy()
NANA=[o for o in NN.objects if o.type=='MESH']
FLAG=PARTS['Beach pennant'];FLAG.data=FLAG.data.copy();fv=np.empty(len(FLAG.data.vertices)*3,np.float32);FLAG.data.vertices.foreach_get('co',fv);fv=fv.reshape(-1,3)
FZ0,FZ1=fv[:,2].min(),fv[:,2].max();pole=fv[fv[:,2]<FZ0+.4*(FZ1-FZ0)].mean(0);DUCK=PARTS['Hood duck'];DUCK0=DUCK.location.copy();BOARD=PARTS['Surfboard'];BOARD0=BOARD.location.copy()
CARS=set(PARTS.values())|set(NANA)
def pose_car(t,f,held):
 b=body(t);z=HOLD if held else BASE+b['z'];on=1-b['up']
 BODY.location=(AT.x,AT.y,z);BODY.rotation_euler=[radians(a) for a in(b['pit']+LEAN[0]*on,b['rol']+LEAN[1]*on,b['yaw'])]
 for path in('location','rotation_euler'):BODY.keyframe_insert(path,frame=f)
 M=Euler(BODY.rotation_euler).to_matrix()
 for k,(w,c,w0,c0) in WHEELS.items():
  q=M@(K*(w0-V((0,0,w0.z))));low=q.z+BASE+b['z']-gz(V((AT.x+q.x,AT.y+q.y,0)));up=min(max(-DROOP,-low/K),TRAVEL)
  w.location=w0+Z*up;c.location=c0+Z*up;w.rotation_euler=(tau*TURNS*t/P,0,0)
  w.keyframe_insert('location',frame=f);c.keyframe_insert('location',frame=f);w.keyframe_insert('rotation_euler',frame=f)
 DUCK.location=DUCK0+Z*max(0,.35*b['late'](.05));DUCK.rotation_euler=(radians(70*b['late'](.06)),radians(45*b['late'](.11)),0)
 BOARD.location=BOARD0+Z*max(0,.12*b['late'](.03))
 for o in(DUCK,BOARD):o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def soft(t):
 # what bends: flag, driver, scarf and curls. Set for each picture
 b=body(t);l=b['late'];h=np.clip((fv[:,2]-FZ0)/(FZ1-FZ0),0,1);c=fv.copy();out=fv[:,1]-pole[1];a=-1.1*l(.09)
 c[:,1]+=.55*a*h**2*(FZ1-FZ0);cl=np.clip(np.abs(out)/.3,0,1)*(h>.55)
 c[:,2]+=.30*l(.13)*cl-.1*a*a*h;c[:,0]+=.05*np.sin(out*14-tau*4*t/P)*cl
 FLAG.data.vertices.foreach_set('co',c.ravel().astype(np.float32));FLAG.data.update()
 RIG.location=RIGAT+Z*max(-.02,min(.05,.22*l(.04)))
 for p in RIG.pose.bones:p.matrix_basis=SEAT[p.name].copy()
 bpy.context.view_layer.update();E=lambda x,y=0:Euler((radians(x),radians(y),0)).to_matrix()
 def add(n,R):
  p=RIG.pose.bones[n];m=p.bone.matrix_local.to_3x3();p.matrix_basis=p.matrix_basis@(m.transposed()@R@m).to_4x4()
 add('neck',E(28*l(.07),-.3*b['rol']));add('head',E(34*l(.10),-.35*b['rol']))
 add('chignon',E(-60*l(.13)))
 for i in range(1,5):add('curl_0%d'%i,E(-75*l(.10+.035*i)))
def nearer(o,v,k):
 # does it fly between this wheel and the camera?
 q=.3;p=o+v*q-Z*.5*9.81*q*q;m=foot(k,0)+Z*.6*K;return (p-EYE).length<(m-EYE).length-.3
# ---- the water. It leaves the wheels when they hit the ground, then only gravity has a say
G=9.81;w=random.Random(21);R_=w.uniform
yawm=Matrix.Rotation(radians(YAW),3,'Z')
def foot(k,t):
 # where this wheel touches the ground
 o=WHEELS[k][2];q=V((AT.x,AT.y,0))+yawm@(K*V((o.x*1.06,o.y,0)));q.z=gz(q);return q
JETS=[];DROPS=[]
for t0,power in((HITS[0],1.0),(HITS[1],.62)):
 for k in('FL','FR','RL','RR'):
  s=-1 if k[1]=='L' else 1;front=k[0]=='F';o=foot(k,0)
  for i in range(int((17 if front else 12)*(.45+.55*power))):
   d=(SW*s*R_(.45,1.25)+FW*R_(-.75,.75)*(1 if front else .8)).normalized();up=sqrt(2*G*R_(.35,1.55)*power);out=R_(1.0,3.0)*sqrt(power)
   v=d*out+Z*up;at=o+SW*s*R_(.30,.50)+FW*R_(-.35,.45);JETS.append((t0+R_(0,.035),at,v,R_(.06,.145)*(.7+.3*power),R_(.42,.68)*(.5+.5*power),(wjet,foam,wjet)[i%3],front and nearer(at,v,k),R_(.88,.99)))
  for i in range(int(60*power)):
   d=(SW*s*R_(-.1,1.3)+FW*R_(-1,1)).normalized();up=sqrt(2*G*R_(.1,1.9)*power)
   v=d*R_(.5,3.2)*sqrt(power)+Z*up;at=o+SW*s*R_(.32,.6)+FW*R_(-.35,.45)+Z*.05;DROPS.append((t0+R_(0,.07),at,v,R_(.02,.075),foam if i%4 else wjet,front and nearer(at,v,k)))
def water(t,front):
 start()
 for t0,o,v,r,dur,m,fr,thin in JETS:
  if fr!=front:continue
  a=(t-t0)%P;pts=[];rad=[];n=15
  for j in range(n+1):
   s=dur*j/n                      # left the wheel s seconds after the first drop, a little slower each time
   q=a-s
   if q<0:q=0
   k=1-(1-thin)*j/n*2;p=o+v*k*q-Z*.5*G*q*q
   if p.z<gz(p)-.03 and q>.02:continue
   pts.append(p);rad.append(r*min(1,(j+.25)/n*1.5)**.7*min(1,(n-j+.3)/n*4)**.6*min(1,.35+a*7)*max(0,1-a/1.55)**.6)
  keep=[(p,x) for i,(p,x) in enumerate(zip(pts,rad)) if not i or (p-pts[i-1]).length>.012]
  if len(keep)>2:sweep([p for p,_ in keep],[max(.006,x) for _,x in keep],m,8)
 for t0,o,v,r,m,fr in DROPS:
  if fr!=front:continue
  a=(t-t0)%P;p=o+v*a-Z*.5*G*a*a
  if p.z>gz(p)-r*.5 and a<1.6:ball(p,r*min(1,.4+a*6),m,12,7)
 return finish('Title water '+('front' if front else 'back'))
PUD=random.Random(5)
start();c0=V((AT.x,AT.y,0))
splat(c0+FW*.3,2.9,PUD,wsurf,110,0);splat(c0+SW*2.6+FW*.8,1.3,PUD,wsurf,80,-.004);splat(c0-SW*2.6+FW*.9,1.35,PUD,wsurf,80,-.002)
for v in vs:v.z+=.035+H1(v.x,v.y)
puddle_=finish('Title pool')
def rings(t):
 # foam that runs outward from each wheel and gets thin
 start()
 for t0,power in((HITS[0],1.0),(HITS[1],.62)):
  a=(t-t0)%P
  for k in('FL','FR','RL','RR'):
   for lag,sp in((0,2.6),(.12,1.9)):
    q=a-lag
    if not 0<q<.95:continue
    R=.35+.8*sp*sqrt(power)*q*(1-.35*q);th=(.065 if not lag else .04)*power*(1-q/.95)**.8*min(1,q*14);o=foot(k,0)
    sweep([(lambda g:V((g.x,g.y,gz(g)+.05)))(o+V((cos(tau*i/40)*R*(1+.07*sin(i*1.7+R)),sin(tau*i/40)*R*(1+.07*sin(i*1.3)),0))) for i in range(40)],[max(.004,th*(1+.5*sin(i*2.3))) for i in range(40)],foam,6,True)
 return finish('Title rings')
# ---- rendering: the graphics card if there is one, except on a Mac, where it would make the screen stutter
SIZE=float(os.getenv('SIZE','1'));S.cycles.samples=int(os.getenv('SPP','64'));S.cycles.seed=7;S.cycles.use_animated_seed=False;S.render.use_persistent_data=False
def device():
 want=os.getenv('DEVICE','CPU' if sys.platform=='darwin' else 'GPU')
 if want=='GPU':
  for kind in('OPTIX','CUDA','HIP','ONEAPI','METAL'):
   try:pr.compute_device_type=kind
   except TypeError:continue
   pr.get_devices();found=[d for d in pr.devices if d.type==kind]
   if found:
    for d in pr.devices:d.use=d.type==kind
    S.cycles.device='GPU';S.cycles.denoising_use_gpu=True;return kind+' '+found[0].name
 S.cycles.device='CPU';S.cycles.denoising_use_gpu=False;S.render.threads_mode='FIXED';S.render.threads=int(os.getenv('CORES','5'));return 'CPU'
print('DEVICE',device(),flush=True)
GROUND=bpy.data.objects['Clearing']
HAZE=S.compositing_node_group;OLD=[(o,o.visible_camera) for o in S.objects if o.type in('MESH','EMPTY')]
WIDE_={'car':2112,'back':1152,'front':1152,'all':1152}     # 1.1 and 0.6 times the size on a 1080p screen
PART={'ground':(0,1,.18),'car':(.57,.93,.62),'back':(.35,1,.47),'front':(.35,1,.47)}
def setup(p,wide):
 S.render.resolution_x=round(wide*SIZE/16)*16;S.render.resolution_y=S.render.resolution_x*9//16;S.render.resolution_percentage=100
 for o in(GROUND,puddle_):o.location.z=-.5 if p=='car' else 0     # the held car's lowest wheel would be under the ground, and black
 S.camera.data.shift_y=-.06 if p=='car' else 0     # the hanging wheels reach below the picture, so the car's layer looks 115 pixels lower. The packer knows
 # only the part where something moves, which saves memory and time. The rest stays empty
 x0,x1,y1=PART.get(p if p!='small' else 'back',(0,1,1));S.render.use_border=(x0,x1,y1)!=(0,1,1);S.render.use_crop_to_border=False;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,0,y1
 clear=p in('car','front');S.render.film_transparent=clear;S.compositing_node_group=None if clear else HAZE;S.render.image_settings.color_mode='RGBA' if clear else 'RGB'
 for o,v in OLD:o.visible_camera=v and not clear
 for o in CARS:o.visible_camera=p in('car','all');o.hide_render=p in('ground','small')
 puddle_.hide_render=p in('ground','small');S.render.use_motion_blur=p=='car';S.render.motion_blur_shutter=.45
def shoot(name):
 to=OUT+'/'+name+'.png';S.render.filepath=OUT+'/part.png';bpy.ops.render.render(write_still=True);os.replace(OUT+'/part.png',to);print('DONE',name,flush=True)
todo=lambda name:os.getenv('AGAIN') or not os.path.exists(OUT+'/'+name+'.png')
for f in range(-1,N+2):pose_car(f/FPS,f+10,False)
a,_,b=os.getenv('FRAMES','0-%d'%(N-1)).partition('-')
for p in PASSES:
 if p=='ground':
  for name,wide in(('clean',2560),('clean-small',WIDE_['back'])):
   if todo(name):setup('small' if 'small' in name else p,wide);shoot(name)
  continue
 setup(p,WIDE_[p])
 for f in range(-1,N+2):pose_car(f/FPS,f+10,p=='car')
 for f in range(int(a),int(b or a)+1,int(os.getenv('STEP','1'))):
  if not todo(f'{p}-{f:02d}'):continue
  S.frame_set(f+10);soft(f/FPS);tmp=[water(f/FPS,True),water(f/FPS,False),rings(f/FPS)]
  for o,n in zip(tmp,('front','back','back')):o.visible_camera=p in('all',n)
  shoot(f'{p}-{f:02d}')
  for o in tmp:me=o.data;bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(me)
print('FINISHED',flush=True)
