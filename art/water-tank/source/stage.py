# Shot stage in the coast map's look: its sky, sun, haze, plants and ground pigments around a four-road clearing.
import numpy as np
from mathutils import noise as mn
ART=os.path.dirname(D)
ran=random.Random(31)
def load(path,**kw):
 with bpy.data.libraries.load(path) as (a,b):
  for k,f in kw.items():setattr(b,k,[n for n in getattr(a,k) if f(n)])
 return b
MP=load(ART+'/map-coast/map-coast.blend',materials=lambda n:n in('Pigment • trail dust','Lagoon • ripples'),worlds=lambda n:n=='Trades',objects=lambda n:n.startswith('Cumulus') or n=='Sea breeze')
SOIL=next(m for m in MP.materials if 'trail' in m.name);WET=next(m for m in MP.materials if 'Lagoon' in m.name)
S.world=MP.worlds[0]
for o in MP.objects:S.collection.objects.link(o)
KIT={o.name.split('.')[0]:o.data for o in load(ART+'/map-coast/kit.blend',objects=lambda n:True).objects}
WIDE=os.getenv('VIEWS','').startswith('damage')
def hexc(q):return np.array([(int(q[i:i+2],16)/255)**2.2 for i in(0,2,4)])
def sstep(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nz(x,y,f,s=0):return np.array([mn.noise(V((a*f+s,b*f-s,s*.7))) for a,b in zip(x.ravel(),y.ravel())]).reshape(x.shape)
def roads(x,y):
 # distance to the nearest of the four approach roads
 if WIDE:return np.minimum(abs(y+33+2*np.sin(x*.05)),abs(y-90))
 return np.minimum(abs(x-5*np.sin(y*.035)*sstep(20,70,abs(y))),abs(y-7*np.sin(x*.03)*sstep(20,70,abs(x))))
SX=95 if WIDE else 0
def clearing(x,y):return np.hypot(np.maximum(0,abs(x)-SX),y)
def terrain(x,y):
 c=clearing(x,y);far=sstep(30,75,c);r=np.hypot(x*(.62 if WIDE else 1),y)
 h=far*(3.2+7*nz(x,y,.021,3)+2*nz(x,y,.055,9))
 h=h*(.35+.65*sstep(5,20,roads(x,y)))
 return h*sstep(178,140,r)-13*sstep(140,190,r+14*nz(x,y,.02,20)),c,r
def ground():
 n=250;L=230
 g=np.sign(np.linspace(-1,1,n))*abs(np.linspace(-1,1,n))**1.5*L;kx=1.5 if WIDE else 1
 x,y=np.meshgrid(g*kx,g);h,c,r=terrain(x,y);M_=nz(x,y,.05,1);N_=nz(x,y,.25,5);Q=nz(x,y,.9,8)
 mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
 gr=mix(hexc('53a938'),hexc('c5dc44'),sstep(-.5,.7,M_*1.3+.5*N_+.25*Q));gr=mix(gr,hexc('23855a'),.8*sstep(.1,.7,nz(x,y,.09,33)))
 tr=mix(hexc('de8a47'),hexc('ffca79'),sstep(-.7,.6,M_+N_*.7));tr=mix(tr,hexc('b9703f'),.45*sstep(.15,.6,N_+.6*Q))
 d=np.minimum(roads(x,y)-5.2,c-23.5)+1.9*N_+1.0*Q+1.5*M_
 C=mix(gr,tr,sstep(1.6,-.6,d));C=mix(C,hexc('97602f'),.35*sstep(1.6,.2,abs(d-.4)))
 ru=abs(abs(roads(x,y)+.3*N_)-1.1);C=mix(C,hexc('a8683c'),.5*sstep(.55,.1,ru)*sstep(17,24,c))
 C=mix(C,hexc('ffe69b'),sstep(-4,-7.4,h));v=np.stack([x,y,h],2).reshape(-1,3)
 i=np.arange(n*n).reshape(n,n)[:-1,:-1];f=np.stack([i,i+1,i+n+1,i+n],2).reshape(-1,4)
 me=bpy.data.meshes.new('Clearing');me.from_pydata(v.tolist(),[],f.tolist());me.materials.append(SOIL);a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');q=np.ones((n*n,4),np.float32);q[:,:3]=C.reshape(-1,3);a.data.foreach_set('color',q.ravel())
 me.polygons.foreach_set('use_smooth',[True]*len(f));S.collection.objects.link(bpy.data.objects.new('Clearing',me))
 me=bpy.data.meshes.new('Sea');k=1400;me.from_pydata([(-k,-k,-8),(k,-k,-8),(k,k,-8),(-k,k,-8)],[],[(0,1,2,3)]);me.materials.append(WET);a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT')
 for z in a.data:z.color=(*hexc('0a8fc4'),1)
 S.collection.objects.link(bpy.data.objects.new('Sea',me))
ground()
def H1(x,y):return float(terrain(np.array([[x]],float),np.array([[y]],float))[0][0,0])
def put(n,x,y,s=1,z=0,rot=None):
 o=bpy.data.objects.new(n,KIT[n]);S.collection.objects.link(o);o.location=(x,y,H1(x,y)+z);o.scale=(s,)*3 if not hasattr(s,'__len__') else s;o.rotation_euler.z=ran.uniform(0,tau) if rot is None else rot;return o
CAMS=[]     # keep-clear corridors, filled by each shot before planting
def clear_of(x,y,m):
 for (a,b,c_,d,w) in CAMS:
  p=V((x-a,y-b));q=V((c_-a,d-b));t=max(0,min(1,p.dot(q)/q.length_squared))
  if (p-q*t).length<w+m:return False
 return True
def plant(small=1500,near=None):
 R=lambda a,b:ran.uniform(a,b);k=1.6 if WIDE else 1
 for i in range(210):
  x,y=R(-150,150)*k,R(-150,150);x_,y_=np.array([[x]]),np.array([[y]])
  if clearing(x_,y_)[0,0]<33 or roads(x_,y_)[0,0]<9 or H1(x,y)<-3 or not clear_of(x,y,3):continue
  u=ran.random()
  if u<.62:put('Coconut • wind %d'%ran.randrange(5),x,y,R(1.0,1.55),-.2)
  elif u<.85:r=R(1.2,3.6);put('Tuff %02d'%ran.randrange(8),x,y,(r,r*R(.7,1.1),r*R(.7,1.2)),-.4*r)
  for j in range(5):
   a,b=x+R(-4,4),y+R(-4,4)
   if clear_of(a,b,.5):put(ran.choice(['Heliconia %d'%ran.randrange(6),'Wax myrtle %d'%ran.randrange(4)]),a,b,R(1.1,2.2),-.12)
 c0=near or (0,0,120)
 for i in range(small):
  x,y=c0[0]+R(-1,1)*c0[2],c0[1]+R(-1,1)*c0[2];x_,y_=np.array([[x]]),np.array([[y]])
  if clearing(x_,y_)[0,0]<27.5 or roads(x_,y_)[0,0]<7.2 or H1(x,y)<-3:continue
  put(ran.choice(['Sea oats %d'%ran.randrange(4)]*3+['Island poppies %d'%ran.randrange(7)]*2),x,y,R(1.1,2.3),-.05)
 for i in range(60):
  t=R(0,tau);r=R(23,30);x,y=r*cos(t)+ran.choice([-1,1])*SX*ran.random(),r*sin(t)
  if roads(np.array([[x]]),np.array([[y]]))[0,0]>7:put('Shingle %02d'%ran.randrange(5),x,y,R(1.5,3.5),0)
# ---- render settings shared with the map
S.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
for d_ in pr.devices:d_.use=d_.type=='METAL'
S.cycles.device='GPU';S.cycles.samples=int(os.getenv('SPP','8'));S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.cycles.diffuse_bounces=3;S.cycles.transparent_max_bounces=14;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03
S.render.resolution_x=1600;S.render.resolution_y=1000;S.render.resolution_percentage=int(os.getenv('PCT','45'));S.render.image_settings.file_format='PNG'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.3
S.view_layers[0].use_pass_mist=True;S.world.mist_settings.falloff='LINEAR';S.world.mist_settings.start=60;S.world.mist_settings.depth=520
ct=bpy.data.node_groups.new('Haze','CompositorNodeTree');S.compositing_node_group=ct;ct.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=ct.nodes.new('CompositorNodeRLayers');out=ct.nodes.new('NodeGroupOutput');mx=ct.nodes.new('ShaderNodeMix');mx.data_type='RGBA';fa=ct.nodes.new('ShaderNodeMath');fa.operation='MULTIPLY';fa.inputs[1].default_value=.32
ct.links.new(rl.outputs['Mist'],fa.inputs[0]);ct.links.new(fa.outputs[0],mx.inputs[0]);ct.links.new(rl.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.52,.91,1.26,1);ct.links.new(mx.outputs[2],out.inputs[0])
def area(p,t,e,size,c):l=bpy.data.lights.new('fill','AREA');l.energy=e;l.size=size;l.color=c;o=bpy.data.objects.new('fill',l);S.collection.objects.link(o);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();return o
def baylights(x=0,y=0,k=1):
 for yy in(-7.8,7.8):area((x,y+yy,6.0),(x,y+yy,0),190*k,3.4,(1,.82,.58))
 area((x,y,5.9),(x,y,0),420*k,3.6,(.5,.92,1));area((x-3,y-2.6,5.9),(x-5,y-1,0),150*k,2,(1,.82,.58));area((x+3,y+2.6,5.9),(x+5,y+1,0),150*k,2,(1,.82,.58))
# ---- cast
with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (a,b):b.collections=['HERO BUGGY']
CAR=b.collections[0]
NA_=load(ART+'/drivers/nana-nitro/nana-nitro.blend',objects=lambda n:True,actions=lambda n:'Seated' in n)
for o in NA_.objects:S.collection.objects.link(o)
rig=next(o for o in NA_.objects if o.type=='ARMATURE');rig.animation_data.use_nla=False;rig.animation_data.action=NA_.actions[0];rig.animation_data.action_slot=NA_.actions[0].slots[0];S.frame_set(1)
for o in NA_.objects:
 if o.type=='MESH':ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(ev);me.transform(ev.matrix_world);CAR.objects.link(bpy.data.objects.new('Nana seated',me))
for o in list(NA_.objects):bpy.data.objects.remove(o,do_unlink=True)
def buggy(x,y,ang,z=0,pitch=0,roll=0):
 # ang 0 drives towards -Y, 180 towards +Y
 o=bpy.data.objects.new('Buggy',None);S.collection.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=CAR;o.location=(x,y,z);o.rotation_mode='XYZ';o.rotation_euler=(radians(pitch),radians(roll),radians(ang));return o
def cannon(x,y,ang,pitch=4,yaw=0):
 obs=load(ART+'/water-cannon/water-cannon.blend',objects=lambda n:True).objects
 for o in obs:
  S.collection.objects.link(o)
  if not o.parent:o.location=(x,y,H1(x,y));o.rotation_euler.z=radians(ang)
  if o.name.startswith('02'):o.rotation_euler.z=radians(yaw)
  if o.name.startswith('03'):o.rotation_euler.x=radians(-pitch)
 return obs
def poses(name,frames):
 obs=load(ART+'/surfers/'+name+'.blend',objects=lambda n:True).objects;out_=[]
 for o in obs:S.collection.objects.link(o)
 for f in frames:
  S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();out_.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in obs if o.type=='MESH'])
 for o in list(obs):bpy.data.objects.remove(o,do_unlink=True)
 return out_
def clone(k,pos,rot=0):
 show(k);dup={}
 for o in OBJ:
  if o.hide_render or o.type!='MESH':continue
  c=o.copy();S.collection.objects.link(c);c.parent=None;c.matrix_world=Matrix.Translation(pos)@Matrix.Rotation(radians(rot),4,'Z')@o.matrix_world;dup[o.name]=c
 return dup
def hide_master():
 for o in OBJ:o.hide_render=True
def camera(p,t,lens,fstop=0,focus=None):
 c=bpy.data.cameras.new('shot');o=bpy.data.objects.new('shot',c);S.collection.objects.link(o);S.camera=o;o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_end=2500;c.clip_start=.1
 if fstop:c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.focus_distance=focus or (V(t)-V(p)).length
def render(n):
 S.render.filepath=D+'/'+os.getenv('OUT','work')+'/'+n+'.png';bpy.ops.render.render(write_still=True)
