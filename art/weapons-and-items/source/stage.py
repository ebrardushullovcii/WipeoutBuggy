# Shot stage in the approved coast look. Reads the sibling art folders, never writes to them. Heading is +Y.
import numpy as np
ART=os.path.dirname(ROOT);S=bpy.context.scene;ran=random.Random(9);U_=ran.uniform
def load(path,**kw):
 with bpy.data.libraries.load(path) as (a,b):
  for k,f in kw.items():setattr(b,k,[n for n in getattr(a,k) if f(n)])
 return b
def hexc(q):return np.array([(int(q[i:i+2],16)/255)**2.2 for i in(0,2,4)])
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nz(x,y,f,s=0):
 # smooth, cheap value field from a few rotated waves
 o=0
 for k in range(5):a=s*1.7+k*2.4;o=o+np.sin(f*6.0*(x*cos(a)+y*sin(a))*(1+.37*k)+s*3+k*1.9)/(1+.5*k)
 return o/2.2
def setup(race=False,exposure=-.3):
 global SOIL,KIT,RACE,hgt
 RACE=race
 mp=load(ART+'/map-coast/map-coast.blend',materials=lambda n:n in('Pigment • trail dust','Lagoon • ripples'),worlds=lambda n:n=='Trades',objects=lambda n:n.startswith('Cumulus') or n=='Sea breeze')
 SOIL,wet=[next(m for m in mp.materials if k in m.name) for k in('trail','Lagoon')];S.world=mp.worlds[0]
 for o in mp.objects:
  S.collection.objects.link(o)
  if o.type=='MESH':o.visible_shadow=False
 KIT={o.name.split('.')[0]:o.data for o in load(ART+'/map-coast/kit.blend',objects=lambda n:True).objects}
 if race:KIT.update({o.name.split('.')[0]:o.data for o in load(ART+'/race-coast/kit.blend',objects=lambda n:True).objects})
 def road(x,y):return abs(x-3.2*np.sin(y*.028)*sst(18,60,y))
 W=8.2 if race else 4.6
 def hgt(x,y):
  x,y=np.asarray(x,float),np.asarray(y,float);r=road(x,y);k=sst(W+1,W+22,r)
  h=k*(2.4+3.3*nz(x,y,.011,3)+1.0*nz(x,y,.03,9))+(3.2*sst(35,120,y)*(1+.4*nz(x,y,.012,5)) if not race else 1.6*sst(30,110,y))
  h=h+.05*nz(x,y,.12,1)*sst(5,14,np.hypot(x,y));return h-15*sst(-44,-78,x)*sst(-30,20,y)-14*sst(170,230,y)-16*sst(95,150,abs(x))
 n=300;g=np.sign(np.linspace(-1,1,n))*abs(np.linspace(-1,1,n))**1.7;x,y=np.meshgrid(g*190,g*190+30);h=hgt(x,y)
 M_,N_,Q=nz(x,y,.02,1),nz(x,y,.09,5),nz(x,y,.31,8);mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
 gr=mix(hexc('58a938'),hexc('bcd844'),sst(-.6,.8,M_+.4*N_+.2*Q));gr=mix(gr,hexc('2b8c5a'),.6*sst(.2,.9,nz(x,y,.035,33)))
 if race:gr=mix(gr,hexc('dc8a55'),sst(-20,35,y+25*M_));tr=mix(hexc('e9a45e'),hexc('ffd492'),sst(-.7,.6,M_+.6*N_))
 else:tr=mix(hexc('dc9350'),hexc('ffcf86'),sst(-.7,.6,M_+.6*N_))
 d=road(x,y)-W+.8*N_+.5*Q;C=mix(gr,tr,sst(1.2,-.5,d));C=mix(C,hexc('9a6632'),.3*sst(1.4,.2,abs(d-.3)));ru=abs(abs(road(x,y)+.15*N_)-1.05)
 C=mix(C,hexc('a8683c'),.35*sst(.45,.1,ru));C=mix(C,hexc('ffe3a0'),sst(-3.5,-6.5,h))
 me=bpy.data.meshes.new('Stage ground');i=np.arange(n*n).reshape(n,n)[:-1,:-1];me.from_pydata(np.stack([x,y,h],2).reshape(-1,3).tolist(),[],np.stack([i,i+1,i+n+1,i+n],2).reshape(-1,4).tolist());me.materials.append(SOIL)
 a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');q=np.ones((n*n,4),np.float32);q[:,:3]=C.reshape(-1,3);a.data.foreach_set('color',q.ravel());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));S.collection.objects.link(bpy.data.objects.new('Stage ground',me))
 me=bpy.data.meshes.new('Stage sea');k=1500;me.from_pydata([(-k,-k,-9),(k,-k,-9),(k,k,-9),(-k,k,-9)],[],[(0,1,2,3)]);me.materials.append(wet);a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT')
 for z in a.data:z.color=(*hexc('0a8fc4'),1)
 S.collection.objects.link(bpy.data.objects.new('Stage sea',me))
 global ROAD,WID;ROAD,WID=road,W
 S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
 for v in p.devices:v.use=v.type=='METAL'
 S.cycles.device='GPU';S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=8;S.cycles.samples=int(os.getenv('SPP','10'));S.render.use_persistent_data=False
 S.render.resolution_x=1600;S.render.resolution_y=1000;S.render.resolution_percentage=int(os.getenv('PCT','50'));S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=exposure
def Hh(x,y):return float(hgt(x,y))
def put(n,x,y,s=1,z=0,rot=None):
 o=bpy.data.objects.new(n,KIT[n]);S.collection.objects.link(o);o.location=(x,y,Hh(x,y)+z);o.scale=(s,)*3;o.rotation_euler.z=U_(0,tau) if rot is None else rot;return o
def plant(n=700,keep=lambda x,y:True,trees=70):
 for i in range(trees*4):
  x,y=U_(-75,75),U_(4,150)
  if ROAD(x,y)<WID+3.5 or Hh(x,y)<-3 or not keep(x,y) or i>trees*2.4:continue
  if RACE:
   u=ran.random()
   if u<.40:put('Ironstone %d'%ran.randrange(6),x,y,U_(.8,1.6),-.3)
   elif u<.6:put('Prickly pear %d'%ran.randrange(3),x,y,U_(1,1.7),-.1)
   else:put('Coconut • wind %d'%ran.randrange(5),x,y,U_(.9,1.4),-.2)
  elif ran.random()<.75:put('Coconut • wind %d'%ran.randrange(5),x,y,U_(.9,1.4),-.2)
  else:put('Tuff %02d'%ran.randrange(8),x,y,U_(1.2,2.6),-.6)
  for j in range(4):
   a,b=x+U_(-3.5,3.5),y+U_(-3.5,3.5)
   if ROAD(a,b)>WID+1:put(ran.choice(['Heliconia %d'%ran.randrange(6),'Wax myrtle %d'%ran.randrange(4)]),a,b,U_(.9,1.7),-.1)
 for i in range(n):
  y=5+95*ran.random()**1.6-8;x=U_(-1,1)*(9+.55*(y+8))
  if ROAD(x,y)<WID+.4 or not keep(x,y):continue
  put(ran.choice(['Sea oats %d'%ran.randrange(4)]*3+['Island poppies %d'%ran.randrange(7)]*2),x,y,U_(.8,1.6),-.04)
# ---- cast
def fetch_car():
 global CAR
 with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (a,b):b.collections=['HERO BUGGY']
 CAR=b.collections[0];na=load(ART+'/drivers/nana-nitro/nana-nitro.blend',objects=lambda n:True,actions=lambda n:'Seated' in n)
 for o in na.objects:S.collection.objects.link(o)
 r=next(o for o in na.objects if o.type=='ARMATURE');r.animation_data.use_nla=False;r.animation_data.action=na.actions[0];r.animation_data.action_slot=na.actions[0].slots[0];S.frame_set(1)
 for o in na.objects:
  if o.type=='MESH':ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev);me.transform(ev.matrix_world);CAR.objects.link(bpy.data.objects.new('Nana seated',me))
 for o in list(na.objects):bpy.data.objects.remove(o,do_unlink=True)
def buggy(x,y,ang=180,z=0,pitch=0,roll=0):
 o=bpy.data.objects.new('Buggy',None);S.collection.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=CAR;o.location=(x,y,Hh(x,y)+z);o.rotation_euler=(radians(pitch),radians(roll),radians(ang));return o
def world_turn(arm,tag,R3):
 p=arm.pose.bones[tag];m=p.bone.matrix_local.to_3x3();q=p.parent;rp=q.matrix.to_3x3()@q.bone.matrix_local.to_3x3().transposed() if q else Matrix.Identity(3);p.rotation_quaternion=(m.transposed()@rp.transposed()@R3@m).to_quaternion();bpy.context.view_layer.update()
def bone_to(arm,tag,d):b=arm.pose.bones[tag].bone;world_turn(arm,tag,(b.tail_local-b.head_local).rotation_difference(V(d)).to_matrix())
SURF_POSES=[ # arms and legs as directions in the surfer's own space (faces -Y)
 dict(ua=((-.95,-.1,.25),(.95,-.1,.45)),fa=((-.8,-.3,.6),(.9,-.2,.1)),th=((-.62,-.35,-.70),(.62,-.45,-.62)),ca=((-.25,.25,-.94),(.30,.20,-.93)),lean=(10,8),head=(-6,0,10)),
 dict(ua=((-.6,-.2,.85),(.7,-.1,.80)),fa=((-.2,-.3,.95),(.25,-.3,.95)),th=((-.55,-.5,-.66),(.55,-.35,-.75)),ca=((-.2,.35,-.9),(.25,.15,-.95)),lean=(-6,-7),head=(-14,0,0)),
 dict(ua=((-.9,.2,-.25),(.75,-.4,.55)),fa=((-.75,-.5,.45),(.3,-.75,.6)),th=((-.7,-.4,-.58),(.5,-.6,-.62)),ca=((-.35,.3,-.88),(.2,.3,-.92)),lean=(16,-10),head=(-8,0,-14)),
 dict(ua=((-.75,-.5,.5),(.95,.1,.1)),fa=((-.5,-.85,.15),(.85,.2,.5)),th=((-.75,-.25,-.6),(.42,-.7,-.55)),ca=((-.25,.2,-.94),(.15,.4,-.9)),lean=(8,16),head=(-4,0,16)),
 dict(ua=((-.8,.1,.7),(.85,.2,.6)),fa=((-.9,-.1,.45),(.7,-.2,.75)),th=((-.8,-.5,-.1),(.6,-.6,.5)),ca=((-.6,.1,-.75),(.75,-.2,-.6)),lean=(-22,10),head=(18,0,8))]  # last one: wipeout
def fetch_surfers(frames=(1,5,9,13,17),big=(1,8,15,22),riders=True):
 global KIDS,BOSS,RIDERS,DECK
 def bake(name,fr):
  obs=load(ART+'/surfers/'+name+'.blend',objects=lambda n:True).objects;out=[]
  for o in obs:S.collection.objects.link(o)
  for f in fr:
   S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();out.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in obs if o.type=='MESH'])
  return obs,out
 obs,KIDS=bake('surfer',frames);arm=next(o for o in obs if o.type=='ARMATURE');kip=next(o for o in obs if o.name.startswith('Kip'));bd=next(o for o in obs if 'ft' in o.name)
 RIDERS=[]
 if riders:
  if arm.animation_data:arm.animation_data_clear()
  me=bd.data.copy();v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);c=v.mean(0);w=v-c;_,_,ax=np.linalg.svd(w,full_matrices=False);L=ax[0] if ax[0][2]>0 else -ax[0];N=ax[2];W_=np.cross(N,L);v=np.stack([w@W_,w@L,w@N],1);me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.update();DECK=me
  for q in SURF_POSES:
   for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=I4.copy()
   bpy.context.view_layer.update();E=lambda a,b,c:Euler((radians(a),radians(b),radians(c))).to_matrix()
   world_turn(arm,'spine',E(q['lean'][0]*.5,q['lean'][1]*.5,0));world_turn(arm,'chest',E(q['lean'][0],q['lean'][1],0));world_turn(arm,'head',E(*q['head']))
   for k,sd in enumerate('RL'):
    for t,b in(('ua','upperarm.'),('fa','forearm.'),('th','thigh.'),('ca','calf.')):bone_to(arm,b+sd,q[t][k])
    world_turn(arm,'foot.'+sd,Matrix.Identity(3))
   me=bpy.data.meshes.new_from_object(kip.evaluated_get(bpy.context.evaluated_depsgraph_get()));lo=min(v.co.z for v in me.vertices);me.transform(Matrix.Translation((0,0,-lo)));RIDERS.append(me)
 for o in list(obs):bpy.data.objects.remove(o,do_unlink=True)
 BOSS=[]
 if big:
  obs,BOSS=bake('tower-breaker',big)
  for o in list(obs):bpy.data.objects.remove(o,do_unlink=True)
def inst(me,M,n='Cast'):o=bpy.data.objects.new(n,me);S.collection.objects.link(o);o.matrix_world=M;return o
def actor(x,y,yaw,big=False,z=0,s=1,tilt=(0,0)):
 for me in ran.choice(BOSS if big else KIDS):inst(me,T((x,y,Hh(x,y)+z),(tilt[0],tilt[1],yaw),s))
def rider(M,pose=0,yaw=75,s=1,board=True):
 # M: board frame, +Y along the board, +Z out of the deck
 if board:inst(DECK,M@T((0,0,.03),(0,180,0),1.12*s))
 inst(RIDERS[pose],M@T((0,0,.085*s),(0,0,yaw),s))
# ---- render-only water, sparks and dust; the game replaces these with real effects
def spray():return B()
def burst(b,p,size,rays=14,up=1.0,cols=('aqua','foam','water'),seed=1,arc=(0,tau)):
 q=random.Random(seed);p=V(p)
 for j in range(rays):
  t=arc[0]+(arc[1]-arc[0])*(j+q.uniform(-.3,.3))/rays;d=V((cos(t),sin(t),0));h=q.uniform(.5,1.15)*up;r=q.uniform(.7,1.5)
  b.tube([p+size*(d*(r*u+.1)+Z*h*(2.9*u-1.9*u*u)) for u in(0,.2,.45,.7,1)],[size*a for a in(.17,.14,.10,.06,.0)],cols[j%len(cols)],6,sm=2)
  for k in range(3):u=q.uniform(.6,1.3);rr=q.uniform(.02,.06)*size;b.ball(p+size*(d*(r*u+.2)+Z*(h*(2.9*u-1.9*u*u)+q.uniform(0,.35))),rr,'foam' if k%2 else 'aqua',6,4)
def drops(b,p,spread,n,r=(.02,.07),cols=('foam','aqua'),seed=2):
 q=random.Random(seed)
 for i in range(n):b.ball(V(p)+V([q.gauss(0,1)*s for s in spread]),q.uniform(*r),cols[i%len(cols)],6,4)
def puddle(b,x,y,rx,ry,seed=3,z=.03):
 q=random.Random(seed);ph=[q.uniform(0,tau) for _ in range(3)];n=40
 def P(rr,t,lift):
  a=x+rx*rr*cos(t)*(1+.04*sin(3*t+ph[0])+.04*sin(7*t+ph[1]));c=y+ry*rr*sin(t)*(1+.03*sin(5*t+ph[2]));return V((a,c,Hh(a,c)+lift))
 v0,f0=len(b.v),len(b.f);b.mat='water';U=lambda p:(p.x*.22,.30+.18*(p.y-y+ry)/(2*ry));G=[[b.vt(P(rr,tau*i/n,z-.02*(rr==1))) for i in range(n)] for rr in(.35,.7,1)]
 b.fc(G[0],'WATER',[U(b.v[i]) for i in G[0]])
 for k in(0,1):
  for i in range(n):j=(i+1)%n;f=[G[k][i],G[k+1][i],G[k+1][j],G[k][j]];b.fc(f,'WATER',[U(b.v[i]) for i in f])
 b.close(v0,f0,Z);b.mat='paint';b.tube([P(1,tau*i/n,.0) for i in range(n)],[.05+.03*sin(i*2.1) for i in range(n)],'foam',5,closed=True)
def track(o,name,f):
 if not o.animation_data:return
 for t in o.animation_data.nla_tracks:t.mute=t.name!=name
def camera(p,t,lens,f=0,focus=None):
 c=bpy.data.cameras.new('shot');o=bpy.data.objects.new('shot',c);S.collection.objects.link(o);S.camera=o;o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=3000
 if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=focus or (V(t)-V(p)).length
def frozen(o,M,frame=None,clipname=None):
 # evaluated copy of any rigged or animated piece, placed by matrix
 if clipname and o.animation_data:track(o,clipname,frame)
 if o.data and getattr(o.data,'shape_keys',None):pass
 S.frame_set(frame or 1);dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev);return inst(me,M,o.name+' still')
def output(n):
 S.render.filepath=ROOT+'/'+os.getenv('OUT','work')+'/'+n+'.png';bpy.ops.render.render(write_still=True)
