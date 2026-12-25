"""Put the track into Blender with race-coast's 13 collections and marker names. Run source/route.py, neighbours.py and land.py first.
python source/build.py   (bpy 5.3.1)   or   blender -b --factory-startup --python-exit-code 1 -P source/build.py"""
import bpy,os,sys,json
sys.path[:0]=[os.path.abspath('source')]
from route import *
import random
from mathutils import Matrix,Vector as V
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Pipe Dream | Redwater to the giant dam';s.unit_settings.system='METRIC';db=bpy.data;rnd=random.Random(1911)
NAMES=['01   |   Land • red canyon to autumn hills','02   |   Drive • packed sand, roofs and pipe','03   |   Water • what is left of it','04   |   Rock • sandstone','05   |   Canopy • trees','06   |   Understorey','07   |   Landmarks • pipe, town and gates','08   |   Flags • route furniture','09   |   Breakaways • intact at frame 1','10   |   Gameplay • forward local Y','11   |   Staging • hide for export','12   |   Neighbours • only to look at','13   |   Lenses']
cols={}
for n in NAMES:c=db.collections.new(n);s.collection.children.link(c);cols[int(n[:2])]=c
q=np.load('work/land.npz');GX,GY,H,RGB=q['x'],q['y'],q['z'].astype(float),q['rgb'].astype(float);gx0,gy0,ST=float(GX[0,0]),float(GY[0,0]),1.5
def ht(x,y):
 i=min(max((x-gx0)/ST,0),H.shape[1]-1.001);j=min(max((y-gy0)/ST,0),H.shape[0]-1.001);a,b=int(i),int(j);r,t=i-a,j-b
 return float((1-t)*(H[b,a]*(1-r)+H[b,a+1]*r)+t*(H[b+1,a]*(1-r)+H[b+1,a+1]*r))
# ---- Materials: plain painted colours, named so that the game's import finds the right parent for each
def material(n,rough=.85,alpha=1.,glow=0.):
 m=db.materials.new(n);m.use_nodes=True;nt=m.node_tree;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Dye';b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Alpha'].default_value=alpha;nt.links.new(v.outputs[0],b.inputs['Base Color'])
 b.inputs['Emission Strength'].default_value=glow
 return m
soil=material('Pigment • canyon');dirt=material('Compressed sand • track',.9);enamel=material('Marine enamel',.55);wood=material('Salted cedar',.8);water=material('Lagoon • ripples',.45);fall_=material('Ice • backlit',.2);leaf=material('Canopy • plain',.7);far_=material('Far • haze',.95)
col=lambda c:np.array(list(bytes.fromhex(c)))/255. if isinstance(c,str) else np.asarray(c,float)
def mix(a,b,t):return col(a)+(col(b)-col(a))*np.clip(t,0,1)
def obj(n,me,c,p=(0,0,0),t=0.):o=db.objects.new(n,me);cols[c].objects.link(o);o.location=p;o.rotation_euler.z=t;return o
def mesh(n,p,f,rgb,mat,smooth=False):
 """Points, faces and one colour per point."""
 m=db.meshes.new(n);p=np.asarray(p,'f').reshape(-1,3)
 if isinstance(f,np.ndarray):
  k=f.shape[1];m.vertices.add(len(p));m.vertices.foreach_set('co',p.ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.astype('i').ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i'));m.polygons.foreach_set('use_smooth',np.full(len(f),smooth));m.update()
 else:m.from_pydata(p.tolist(),[],f);m.update()
 m.materials.append(mat);a=m.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');c=np.ones((len(p),4),'f');c[:,:3]=np.clip(rgb,0,1)**2.2;a.data.foreach_set('color',c.ravel());m.validate();return m
def quads(ny,nx):i=np.arange(ny*nx).reshape(ny,nx)[:-1,:-1].ravel();return np.stack([i,i+1,i+nx+1,i+nx],1)
def sheet(n,c,x,y,z,rgb,mat,smooth=True,flip=False):
 f=quads(*z.shape);f=f[:,::-1] if flip else f
 return obj(n,mesh(n,np.stack([x,y,z],-1).reshape(-1,3),f,np.asarray(rgb).reshape(-1,3),mat,smooth),c)
class Shape:
 """Flat faces, each with its own points and colour."""
 def __init__(b):b.v=[];b.f=[];b.c=[]
 def face(b,pts,c):k=len(b.v);b.v+=[tuple(map(float,p)) for p in pts];b.f.append(tuple(range(k,k+len(pts))));b.c+=[col(c)]*len(pts)
 def box(b,p,d,c,t=0.):
  R=Matrix.Rotation(t,3,'Z');h=V(d)/2;q=lambda i,j,k:V(p)+R@V((i*h.x,j*h.y,k*h.z))
  for g in ([(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)],[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],[(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],[(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)]):b.face([q(*k) for k in g],c)
 def tube(b,p,q,r,c,n=12,r2=None,caps=True):
  p,q=V(p),V(q);d=(q-p).normalized();a=d.orthogonal().normalized();e=d.cross(a);r2=r if r2 is None else r2
  A=[p+(a*cos(tau*i/n)+e*sin(tau*i/n))*r for i in range(n)];B_=[q+(a*cos(tau*i/n)+e*sin(tau*i/n))*r2 for i in range(n)]
  for i in range(n):j=(i+1)%n;b.face([A[i],A[j],B_[j],B_[i]],c)
  if caps:b.face(A[::-1],c);b.face(B_,c)
 def text(b,word,p,w,h,c,t=0.,flat=False,depth=.12):
  """The game's own font as a plate of letters, w by h metres, facing local -Y (or lying flat, read when driving along +Y)."""
  cu=db.curves.new('t','FONT');cu.body=word;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.02;cu.resolution_u=3;o=db.objects.new('t',cu);s.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  P=np.array([v.co[:] for v in me.vertices]);lo,hi=P.min(0),P.max(0);P=(P-(lo+hi)/2)/np.maximum(hi-lo,1e-6);R=Matrix.Rotation(t,3,'Z')
  P=[V(p)+R@(V((a*w,e*h,g*depth)) if flat else V((a*w,-g*depth,e*h))) for a,e,g in P]
  for f in me.polygons:b.face([P[i] for i in f.vertices],c)
  db.objects.remove(o);db.curves.remove(cu);db.meshes.remove(me)
 def mesh(b,n,mat):return mesh(n,b.v,b.f,np.array(b.c),mat)
 def save(b,n,c,mat,p=(0,0,0),t=0.):return obj(n,b.mesh(n,mat),c,p,t)
font=db.fonts.load(os.path.abspath('../screens/fonts/BowlbyOne-Regular.ttf'))
navy,cream,coral,gold,teal,mint,brass,rust,orange='17314a','ffe6c0','e4513a','ffbc31','138995','32d4be','c98b2c','ac422c','ef8a3c'
yaw=lambda p:float(line(float(p))[2])-pi/2
def at_(p,u=0.,h=0.):x,y,z=cross(float(p),float(u));return V((float(x),float(y),float(z)+h))
def beside(p,u,h=0.):q=at_(p,u);q.z=ht(q.x,q.y)+h;return q
# ================================================================ 01 land
f=quads(*H.shape);z=H.ravel()[f];short_=abs(z[:,0]-z[:,2])<=abs(z[:,1]-z[:,3]);f=np.where(short_[:,None],f[:,[0,1,2,0,2,3]],f[:,[0,1,3,1,2,3]]).reshape(-1,3)   # split each square along the flatter diagonal: no saw teeth on cliffs
obj('Headlands • ground',mesh('Headlands • ground',np.stack([GX,GY,H],-1).reshape(-1,3),f,RGB.reshape(-1,3),soil,True),1)
n=np.load('work/neighbours.npz')
from land import autumn
def neighbour(key,off,step,cut,tag):
 X,Y=n[key+'_x'][::step]+off[0],n[key+'_y'][::step]+off[1];xx,yy=np.meshgrid(X,Y);zz=n[key+'_z'][::step,::step]+off[2];c=np.clip(n[key+'_c'][::step,::step].astype(float),0,1)**(1/2.2);c=autumn(c) if key=='dam' else c
 inside=(xx>gx0)&(xx<GX[0,-1])&(yy>gy0)&(yy<GY[-1,0]);f=quads(*zz.shape);keep=~inside.ravel()[f].all(1);low=np.where(inside,np.minimum(zz,zz-2.),zz)
 obj(tag,mesh(tag,np.stack([xx,yy,low],-1).reshape(-1,3),f[keep],c.reshape(-1,3),soil,True),1)
neighbour('red',RED,4,None,'Hinterland • Redwater');neighbour('dam',DAM,3,None,'Hinterland • dam')
# Land beyond the edge of the map, only to look at
fx=np.r_[np.linspace(-1100,gx0,26),np.linspace(gx0,GX[0,-1],150)[1:-1],np.linspace(GX[0,-1],2900,26)];fy=np.r_[np.linspace(-1500,gy0,26),np.linspace(gy0,GY[-1,0],60)[1:-1],np.linspace(GY[-1,0],1250,26)];xx,yy=np.meshgrid(fx,fy)
cx=np.clip(xx,gx0,GX[0,-1]);cy=np.clip(yy,gy0,GY[-1,0]);edge=np.array([[ht(a,b) for a,b in zip(r,t)] for r,t in zip(cx,cy)]);out=np.hypot(xx-cx,yy-cy);roll=7*np.sin(xx*.013+1)*np.sin(yy*.016)+4*np.sin(xx*.031+yy*.02)
hill=ease(500,1500,xx)*ease(60,500,out)*34*(1+.8*np.sin(xx*.008)*np.cos(yy*.009));rim=(xx<gx0+.1)|(xx>GX[0,-1]-.1)|(yy<gy0+.1)|(yy>GY[-1,0]-.1);zz=np.where(rim,edge+(14+roll+hill-edge)*ease(0,200,out)-.1,-60.)
def over_(key,off):return (xx>off[0]+n[key+'_x'][0]+1)&(xx<off[0]+n[key+'_x'][-1]-1)&(yy>off[1]+n[key+'_y'][0]+1)&(yy<off[1]+n[key+'_y'][-1]-1)
zz=np.where(over_('red',RED)|over_('dam',DAM),-60,zz);t=ease(900,1350,xx+.2*yy)[...,None];c=mix('ee9a58','d2603a',(ease(-4,9,roll)[...,None]))*(1-t)+mix('cfae44','5f9a52',(ease(-4,7,roll)[...,None]))*t;f=quads(*zz.shape);keep=(zz.ravel()[f]>-50).all(1)
obj('Hinterland • far',mesh('Hinterland • far',np.stack([xx,yy,zz],-1).reshape(-1,3),f[keep],c.reshape(-1,3),soil,True),1)
# ================================================================ 02 road
for k,(a0,a1) in enumerate(sand):
 a=np.linspace(a0,a1,ceil(a1-a0)+1)[:,None];r=racing(a);wide=np.maximum(width(a),r+.5)                # columns follow the kerb, so its edge stays clean where the road widens
 half=np.concatenate([np.linspace(0,1,15)[1:]*(r-1.3),r-1.25,r-.95,r-.45,r+.05,r+.35,r+.35+(wide-r-.35)*np.linspace(0,1,7)[1:]],1);u=np.concatenate([-half[:,::-1],0*r,half],1);a=a+0*u;r=r+0*u;x,y,z=cross(a,u);desert=ease(1790,1500,a)
 c=mix('c9a878','f3b36e',desert[...,None])
 c=c*(1+.035*np.sin(.23*a+.72*u)[...,None]);band=ease(.6,.8,np.sin(a*2*pi/13))*ease(1.02,.9,abs(u)/r);c=c+(col('dd8b48')-c)*(.28*band)[...,None]
 for w in (-4,0,4):c=c+(col('a05a35')-c)*(.24*ease(.7,.2,abs(abs(u-w+.4*np.sin(a*.17+w))-1.05)))[...,None]
 kerb=ease(r-1.25,r-.95,abs(u))*ease(r+.35,r+.05,abs(u));c=c+(np.where((np.floor(a/2.6)%2==0)[...,None],col('ff4924'),col('fff2cb'))-c)*(.95*kerb)[...,None]
 for p,q_ in crests:c=c+(col('ffe9ae')-c)*(.75*ease(3.2,1.2,abs(a-p))*ease(1.,.85,abs(u)/r))[...,None]
 apron=ease(r-.2,r+1.4,abs(u));c=c+(mix('cfa142','e08a50',desert[...,None])-c)*(.95*apron)[...,None]
 sheet('Packed sand • %04d'%max(a0,0),2,x,y,z,c,dirt,flip=False)
for i,(p,g,m,h,gap) in enumerate(jumps):                                 # wooden kicks with a sand wing on both sides
 for name,U,mat in (('Kick %d • deck'%(i+1),np.linspace(-15,15,31),wood),('Runout %d • sand'%(i+1),None,soil)):
  b=Shape();rows=np.linspace(p-20,p,41)
  for u0,u1 in (zip(U,U[1:]) if U is not None else [(k,k+1.5) for k in np.r_[np.arange(-27,-15,1.5),np.arange(15,27,1.5)]]):
   for j,(a0,a1) in enumerate(zip(rows,rows[1:])):
    P=[]
    for a,u in ((a0,u0),(a0,u1),(a1,u1),(a1,u0)):x,y,_=cross(a,u);P.append((float(x),float(y),float(ramp_z(i,a,u))))
    mid=(u0+u1)/2;arrow=((a0-p)+abs(mid)*.55)%6.7<2.3 and abs(mid)<9.5
    tone=(gold if arrow else 'e2b277' if j%2 else 'd9a469') if abs(mid)<14 else (coral if j//3%2 else cream)
    b.face(P,tone if U is not None else mix('e08a50','cfa142',1 if i>1 else 0))
  b.save(name,2,mat)
def strip(name,i,l0,l1,paint,mat,step=1.):
 L_=np.linspace(l0,l1,ceil((l1-l0)/step)+1);b=Shape()
 for a,c in zip(L_,L_[1:]):
  w0,w1=(float(shortcut_width(i,k)) for k in (a,c));T=np.linspace(-1,1,17)
  for t0,t1 in zip(T,T[1:]):b.face([[float(k) for k in short(i,l,t*w)] for l,t,w in ((a,t0,w0),(a,t1,w0),(c,t1,w1),(c,t0,w1))],paint((a+c)/2,(t0+t1)/2*w0,w0))
 b.save(name,2,mat)
d0=cutlen(0);TOWN=town                                                  # the row of houses, 12 m each
def pools(l,u,w):
 if l>cut_lip[0]-1:return coral if int(u+20)%2 else cream                 # the edge you jump off
 if not TOWN[0]<l<TOWN[1]:return coral if abs(u)>w-.8 and int(l/2)%2 else cream if abs(u)>w-.8 else gold if (l+abs(u)*.8)%14<1.6 and abs(u)<5 else ('d9a26a' if int(l)%2 else 'c98048')
 k=(l-TOWN[0])%12;n_=int((l-TOWN[0])//12)
 if n_%4==3:return [coral,cream][int(k)%2] if abs(abs(u)-3)<2.2 else 'f0b682'                # sunbathing towels
 if k<1.5 or k>10.5 or abs(u)>5.2:return cream if int(k*2+u)%2 else 'f0b682'
 return 'b8ecdd' if abs((u+8)%3.4-1.7)<.22 else ['56c6c4','2a9fb0'][n_%2]
strip('Pool Roofs • boardwalk',0,0,cut_lip[0],pools,wood)
d1=cutlen(1)
def lining(l,u,w):
 if l<44 or l>d1-44:return coral if abs(u)>w-.8 and int(l/2)%2 else cream if abs(u)>w-.8 else gold if (l+abs(u)*.8)%14<1.6 and abs(u)<5 else ('d9a26a' if int(l)%2 else 'c98048')
 return mint if abs(u)<.45 and int(l/3)%2 else '9adbd2' if int(l/12)%2 and l%12<.9 else mix('2f8f94','1c6472',abs(u)/w)
strip('Open Pipe • boardwalk',1,0,d1,lining,wood)
# ================================================================ 04 rock: the arch you drive under, then over
b=Shape();xs=np.linspace(-ARCH,ARCH,24)
def rib(v):
 k=min(1,abs(v)/27.);o=[]
 for u in (-12.8,-10.6,-7.6,0,7.6,10.6,12.8,11.6,-11.6):                 # the top follows the road's own shape
  top=len(o)<7;x,y,z=cross(over+v,u);o.append((float(x),float(y),float(surface(over+v,np.clip(u,-10.6,10.6)))-.45 if top else float(grade(over+v))-2.1-5.*k**4))
 return o
R=[rib(v) for v in xs]
for i,(p,q_) in enumerate(zip(R,R[1:])):
 for j in range(9):k=(j+1)%9;b.face([p[j],q_[j],q_[k],p[k]],'e08a50' if j<6 else 'a8402c' if j==7 else 'c8573a' if i%3 else 'f0a468')
b.face(R[0],rust);b.face(R[-1][::-1],rust);b.save('Rock arch • bridge',4,soil)
b=Shape();av=np.linspace(over-ARCH,over+ARCH,60)                        # its raised rim, painted
for a0,a1 in zip(av,av[1:]):
 for k in (-1,1):
  P=[];
  for a,u in ((a0,10.9),(a1,10.9),(a1,12.6),(a0,12.6)):x,y,z=cross(a,k*u);P.append((float(x),float(y),float(surface(a,k*10.6))+(.05 if u<11 else -.9)))
  b.face(P[::-1] if k>0 else P,cream if int((a0-over)/3)%2 else coral)
b.save('Rock arch • rim',4,soil)
def boulder(name,seed):
 r=random.Random(seed);b=Shape();k=9;w=r.uniform(2.4,3.6);z0=-1.5;tone=['d2603a','e58a52','a8402c','f0a468']
 for i in range(r.randint(3,5)):
  h_=r.uniform(1.3,2.4);w1=w*r.uniform(.78,1.05);off=r.uniform(-.5,.5)
  A=[(off+w*cos(tau*j/k),w*.85*sin(tau*j/k),z0) for j in range(k)];B_=[(off+w1*cos(tau*j/k),w1*.85*sin(tau*j/k),z0+h_) for j in range(k)]
  for j in range(k):e=(j+1)%k;b.face([A[j],A[e],B_[e],B_[j]],tone[i%4])
  b.face(B_,tone[i%4]);z0+=h_;w=w1*r.uniform(.8,1.12)
 return b.mesh(name,soil)
rocks=[boulder('Ironstone %d'%i,40+i) for i in range(4)]
occupied=[]
sA=np.arange(-40,L+60,2.);lx,ly,_=line(sA)
cl=[np.array(short(i,np.arange(0,cutlen(i),3.))[:2]) for i in (0,1)]
def clear_of_road(x,y):return min(float(np.hypot(lx-x,ly-y).min()),*[float(np.hypot(q_[0]-x,q_[1]-y).min()) for q_ in cl])
def stand(me,name,c,p,u,size=1.,sink=.1,room=22.):
 q_=beside(p,u,-sink)
 if clear_of_road(q_.x,q_.y)<room or any(hypot(q_.x-a,q_.y-b_)<r for a,b_,r in occupied):return None
 o=obj(name,me,c,q_,rnd.uniform(0,tau));o.scale=(size,)*3;return o
LAND=np.array(line(np.concatenate([np.arange(j[0],j[0]+110,4.) for j in jumps]))[:2])              # cars come down here, sometimes far off line
for k in range(150):
 p=rnd.uniform(20,1500);u=rnd.uniform(29,62);t=rnd.uniform(.8,2.2)
 if u>float(shoulder(p))+7+2*t:
  u*=rnd.choice([-1,1]);c=at_(p,u)
  if np.hypot(LAND[0]-c.x,LAND[1]-c.y).min()>54:stand(rocks[k%4],'Ironstone %d'%(k%4),4,p,u,t,.4,29)
# ================================================================ 07 landmarks. The finished pieces from Redwater's harbour stand in where we already have them
with db.libraries.load(os.path.abspath('../map-redwater/redwater-look.blend')) as (a,b_):
 want=['Mining house 0','Mining house 1','Mining house 2','The Drip','The Drip • drop','Sign • next drop','Bathtub','Drum bucket 0','Drum bucket 1','Drum bucket 2','Fishing boat Hope','Rowing boat 0','Red butte 0','Red butte 1','Red butte 2','Joshua_00_LOD0','Ocotillo_00_LOD0','Barrel_00_LOD0','Goldgrass_00_LOD0','Marigold_00_LOD0'];b_.meshes=[w for w in want if w in a.meshes]
kit={m.name.split('.')[0]:m for m in b_.meshes};assert len(kit)==len(want),set(want)-set(kit)
swap={'Redwater leaves':leaf}
for m in kit.values():
 for i,k in enumerate(m.materials):
  if k and k.name.split('.')[0] in swap:m.materials[i]=swap[k.name.split('.')[0]]
def rename(old,new):kit[old].name=new;return kit[old]
houses=[rename('Mining house %d'%i,'Boathouse %d'%i) for i in range(3)]
buckets=[rename('Drum bucket %d'%i,'Bucket %d'%i) for i in range(3)]
for k in range(round((TOWN[1]-TOWN[0])/12)):
 l=TOWN[0]+6+12*k;x,y,z=short(0,l,0);obj('Boathouse',houses[[0,1,0,2][k%4]],7,(float(x),float(y),float(min(deck(0,l-5.9),deck(0,l+5.9),deck(0,l)))-.42))
for k,(l,u) in enumerate([(62,24),(74,24),(98,24),(110,24),(122,24)]):       # the other side of the street
 x,y,_=short(0,l,u);obj('Boathouse',houses[k%3],7,(float(x),float(y),12.2+6.1))
tap=rename('The Drip','The Drip • lighthouse');q_=beside(34,-34);tz=q_.z;obj('The Drip • lighthouse',tap,7,(q_.x,q_.y,tz),radians(180));occupied.append((q_.x,q_.y,14))
obj('Drop',kit['The Drip • drop'],8,(q_.x,q_.y+15,tz+13.4-6.4)).scale=(1.25,)*3
o=obj('Bathtub',kit['Bathtub'],8,beside(34,-19.5));o.rotation_euler.z=.3
for k in range(7):q2=beside(37+1.6*k,-19.5+.2*k);obj('Bucket',buckets[k%3],8,q2,k)
obj('Sign • next drop',kit['Sign • next drop'],8,beside(22,-20.5),radians(-70))
for p,u,nm,t in ((J[0]+9,-38,'Fishing boat Hope',.5),(J[0]+9,34,'Rowing boat 0',1.2),(J[0]+7,50,'Rowing boat 0',2.4)):q2=beside(p,u,-.3);obj(nm,kit[nm],8,q2,yaw(p)+t)
# ---- The water main. It runs along the whole course, from the dam to a tap that never dripped
PIPE=1.75
def pipe(b,P,r=PIPE,c=None):
 P=[V(p) for p in P]
 for i,(p,q_) in enumerate(zip(P,P[1:])):
  d=(q_-p);k=max(1,round(d.length/9));tone=[teal,'1a9aa3']
  for j in range(k):b.tube(p+d*j/k,p+d*(j+1)/k,r,c or tone[j%2],14,caps=False);b.tube(p+d*(j+.94)/k,p+d*(j+1.)/k,r*1.16,brass,14)
 for p in P[1:-1]:b.tube(p-V((0,0,r*1.1)),p+V((0,0,r*1.1)),r*1.12,brass,14)
def frame(b,x,z0,z1,c=orange,half=2.4):
 for k in (-1,1):b.tube((x,k*half,z0),(x,k*.9,z1),.4,c,8)
 b.box((x,0,z1),(1.2,3.6,.6),navy)
b=Shape()
for k in (-1,1):                                                        # a crossing: two posts at 20.8 m, the loose piece hangs between them
 for x in (16.5,25.5):frame(b,k*x,-4.,7.9)
 pipe(b,[(k*7.25,0,9.7),(k*20.5,0,9.7),(k*29,0,9.7)]);b.box((k*11.5,0,7.6),(9.5,1.,.7),navy);b.tube((k*8.5,0,7.6),(k*16.5,0,4.6),.32,orange,8)
trestle=b.mesh('Breakaway • trestle',enamel)
b=Shape();pipe(b,[(-7.2,0,2.2),(0,0,2.2),(7.2,0,2.2)],PIPE*1.02,coral);b.tube((0,0,2.2),(0,-2.3,2.2),1.1,gold,12)
for x in (-5,-1.7,1.7,5):b.box((x,0,.45),(1.,3.6,.5),navy)
b.text('LOOK UP',(0,-2.35,2.2),1.7,.5,navy)
span=b.mesh('Breakaway • cargo span',enamel)
for j,p in enumerate(bridges,1):
 obj('Breakaway • trestle',trestle,7,at_(p),yaw(p));obj('DROP %d • cargo span'%j,span,9,at_(p,0,7.5),yaw(p))
def main(pts,name):
 """Pipe beside the road, given as (station, side, height above the ground), on posts."""
 P=[];b=Shape();c=Shape()
 for p,u,h in pts:                                                      # a height above 25 m is measured from sea level
  q_=beside(p,u);P.append(V((q_.x,q_.y,h if h>25 else q_.z+h)))
 pipe(b,P)
 for p,q_ in zip(P,P[1:]):
  k=max(1,round((q_-p).length/24))
  for j in range(k):
   m=p+(q_-p)*(j+.5)/k;g=ht(m.x,m.y)
   if m.z-g>2.2:b.tube((m.x,m.y,g-2),(m.x,m.y,m.z-PIPE*.8),.5,orange,8)
 b.save(name,7,enamel)
main([(18,-44,10),(60,-42,9),(150,-105,9),(300,-46,9),(360,-33,9),(422,-40,9)],'Water main 1')
main([(500,-40,10),(552,-34,9.5),(572,-29,9.7)],'Water main 2');main([(572,29,9.7),(600,33,12),(640,34,12),(700,46,12),(762,40,12),(800,48,8)],'Water main 3')
main([(985,-42,12),(1040,-38,12),(1100,-29,9.7)],'Water main 4')
main([(1100,29,9.7),(1130,20.5,17)],'Water main 5')
LEAK=float(grade(J[2]))+6.5
main([(1672,-44,12),(1708,-40,LEAK+4),(J[2]-3,-30,LEAK)],'Water main 6');main([(1800,-40,10),(1860,-36,12),(bridges[2],-29,9.7)],'Water main 7');main([(bridges[2],29,9.7),(1950,34,10),(2010,40,9),(2060,46,8),(2130,58,14),(2200,70,12)],'Water main 8')
# ---- The open pipe: walls that grow out of the deck and ribs overhead
b=Shape();r0,r1=52.,d1-52.
def shell(l):
 w=float(shortcut_width(1,l));k=float(ease(r0,r0+22,l)*ease(r1,r1-22,l));x,y,z=short(1,l,0);base=float(deck(1,l,0));edge=float(deck(1,l,w));o=[]
 for u,dz in ((w-.05,edge-.03),(w+.45+.35*k,edge+.1+1.3*k),(w+.55+.5*k,edge+.15+2.9*k),(w+1.15+.5*k,edge+.1+2.9*k),(w+1.6,edge-.4),(w-.6,base-1.3)):o.append((u,dz))
 return o
LL=np.linspace(r0,r1,44)
for i,(a0,a1) in enumerate(zip(LL,LL[1:])):
 p,q_=shell(a0),shell(a1)
 for k in (-1,1):
  for j in range(5):
   P=[(*[float(v) for v in short(1,l,k*u)[:2]],z) for l,(u,z) in ((a0,p[j]),(a1,q_[j]),(a1,q_[j+1]),(a0,p[j+1]))]
   b.face(P if k>0 else P[::-1],[('2f8f94','3aa7a8'),('3aa7a8','4cc0bb'),(brass,gold),(teal,'1a9aa3'),(teal,'1a9aa3')][j][i%2])
b.save('Open Pipe • quay',7,enamel)
b=Shape();x0,y0,t0=(float(k) for k in line(cuts[1][0]))
for l in np.arange(70,d1-60,17.5):                                      # ribs, 8.6 m above the middle
 P=[]
 for k in range(13):a=pi*k/12;u=8.*cos(a);P.append(V((*[float(v) for v in short(1,l,u)[:2]],float(deck(1,l,0))+1.8+6.8*sin(a))))
 for p,q_ in zip(P,P[1:]):b.tube(p,q_,.42,brass,8)
for k in range(9):
 l=30+k*(d1-60)/8
 if r0<l<r1:x,y,z=short(1,l,0);b.box((float(x),float(y),float(z)-3.2),(3.4,1.,4.),orange,t0)
b.save('Open Pipe • bents',7,enamel)
b=Shape()
for l in np.arange(20,cut_lip[0],24):
 if TOWN[0]-2<l<TOWN[1]+2:continue
 for k in (-1,1):
  w=float(shortcut_width(0,l))-.6;x,y,z=short(0,l,k*w);g=ht(float(x),float(y))
  if z-g>.8:b.tube((float(x),float(y),g-1.5),(float(x),float(y),float(z)-.1),.4,orange,8)
b.save('Pool Roofs • bents',7,wood)
# ---- Quays: timber faces under the lips and catches, only to look at
for i,(p,g,m,h,gap) in enumerate(jumps,1):
 b=Shape()
 for a,sg in ((p,1),(p+gap,-1)):
  for j in range(-7,8):
   q_=at_(a,j*2.1)-V((0,0,.35));f=V((cos(yaw(a)+pi/2),sin(yaw(a)+pi/2),0))*(3.1*sg);b.tube(q_+f-V((0,0,11)),q_+f,.33,['c98048','a8663f'][j%2],7)
  q_=at_(a,0,-.75)+V((-sin(yaw(a)),cos(yaw(a)),0))*(3.4*sg);b.box(q_,(31,.6,.7),coral if sg>0 else cream,yaw(a))
 b.save('Timber face %d'%(i-1),7,wood)
# ---- Gates
def gate(name,p,word,c1,c2):
 b=Shape()
 for k in (-1,1):
  b.box((k*17.5,0,4.),(2.6,2.6,16.),c1);b.box((k*17.5,0,12.4),(3.4,3.4,1.),gold)
  for j in range(4):b.box((k*17.5,0,1.+3*j),(2.75,2.75,.9),cream)
 b.box((0,0,12.6),(33,1.4,4.2),c2);b.box((0,0,15.),(34.5,1.8,.7),gold);b.text(word,(0,-.75,12.6),min(29,len(word)*2.7),2.7,cream);b.save(name,7,enamel,at_(p),yaw(p))
gate('Race derby • START',4.,'PIPE DREAM',teal,navy);gate('Race derby • FINISH',L+1.5,'FINISH',coral,navy)
def checker(name,p):
 b=Shape();w=10.
 for i in range(20):
  for j in range(2):u=-w+i;P=[tuple(at_(p+j+a,u+e,.06)) for a,e in ((0,0),(0,1),(1,1),(1,0))];b.face(P,navy if (i+j)%2 else 'fff8e6')
 b.save(name,8,enamel)
checker('Line • START',0.);checker('Line • FINISH',L)
# The dam map's own gate, 40 m past the finish. Nothing the race needs is behind it, so it works open or closed
gx,gy=DAM[0]-345,DAM[1]-250;gz=DAM[2]
b=Shape()
for k in (-1,1):b.box((0,k*12,17),(3,3,34),teal)
b.box((0,0,34.7),(3,27,1.4),teal);b.save('Dam derby • gate',7,enamel,(gx,gy,gz))
b=Shape();b.box((0,0,0),(1,21,8.6),gold)
for k in range(-4,5):b.box((-.06,k*2.3,0),(1.,.9,8.7),navy)
o=b.save('LOCK • rising barrier',8,enamel,(gx,gy,gz+35.7));o['closed_z']=gz+25.7;o['blocking']=False
b=Shape();b.text('THE DAM',(0,0,0),17,2.6,cream,-pi/2);b.save('Dam sign',8,enamel,(gx-1.7,gy,gz+36.9))
# ================================================================ the dam and Redwater as you see them from the track
with db.libraries.load(os.path.abspath('../map-dam/map-dam.blend')) as (a,b_):b_.objects=[k for k in a.objects if k.startswith(('Dam bridge','Sluice gate','Gate leg','Tank ','Garage ','Lake house','Roof ','Stranded')) or k=='Ultimate wave 1']
for o in b_.objects:
 cols[12].objects.link(o);o.location=V(o.location)+V(DAM);o.animation_data_clear();o.data.materials.clear();o.data.materials.append(far_)
import bmesh
o=db.objects['Ultimate wave 1'];b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.x+o.location.x<GX[0,-1]+30],context='VERTS');b.to_mesh(o.data);b.free()      # the king's wave is 2 km wide: here only the part behind the lake
x0_,x1_,y0_,y1_=DAM[0]-392,DAM[0]+1200,DAM[1]-60,DAM[1]+900;m=mesh('Lake • far',[(x0_+260,y0_+30,0),(x1_,y0_+30,0),(x1_,y1_,0),(x0_+100,y1_,0)],[(0,1,2,3)],np.tile(col('2f9fbd'),(4,1)),water);obj('Lake • far',m,12,(0,0,DAM[2]+20))
for j in range(20):
 a=radians(70+j*11.5);q2=(350+cos(a)*(950+90*sin(j*2.)),-150+sin(a)*(620+70*cos(j*3.)))
 if q2[0]<1000 and not(-700<q2[0]<250 and abs(q2[1])<330):o=obj('Red butte',kit['Red butte %d'%(j%3)],12,(q2[0],q2[1],0),j);o.scale=(1.3+.4*sin(j),)*3
for j in range(26):                                                    # rounded far mountains
 a=radians(-100+j*8.5);x=1500+cos(a)*(1050+80*sin(j*2.1));y=-120+sin(a)*(980+70*cos(j*3.3));b=Shape();b.tube((0,0,-20),(0,0,70+45*sin(j*4)**2),150,'7f9a6a' if j%2 else '94a56e',9,55);b.save('Rim',12,far_,(x,y,0),j)
# ================================================================ 03 water
def pool(name,p,gap,z,half,side,c1='1fa3b8'):
 """River in a gap, as wide as the bed."""
 P=[];F=[];n_=0;U=np.linspace(-side,side,40)
 for u in U:
  for k in (-1,1):q_=at_(p+gap/2,u);t=yaw(p);f=V((-sin(t),cos(t),0));w=k*(half+4+max(0,abs(u)-40)*.12);q_=q_+f*w;P.append((q_.x,q_.y,z))
 F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(U)-1)];return obj(name,mesh(name,P,F,np.tile(col(c1),(len(P),1)),water),3)
pool('River • gorge',J[2],16,float(grade(J[2]+16))-7.2,8,78);pool('River • spillway',J[3],20,float(grade(J[3]+26))-9.6,10,118)
def cascade(name,p,u0,u1,z0,z1,out,c='bfeef2'):
 """A curtain of water: falls from z0 to z1 while it moves `out` metres along the road's direction. The game's export wants 'curtain' in the name and many rows."""
 T=np.linspace(0,1,25);UU=np.linspace(u0,u1,12);t=yaw(p);f=V((-sin(t),cos(t),0));P=[];C=[]
 for a in T:
  for i,u in enumerate(UU):q_=at_(p,u)+f*(out*a**.6);P.append((q_.x,q_.y,z0+(z1-z0)*a*a));C.append(mix('ffffff',c,.35+.5*sin(i*1.9)*(1-a)))
 obj(name,mesh(name,np.array(P),quads(25,12),np.array(C),fall_,True),3)
cascade('Leak • curtain 1',J[2]+.5,-31.6,-28.4,LEAK+.6,float(grade(J[2]+16))-7.1,9)
cascade('Spillway • curtain 2',J[3]+3,58,112,float(grade(J[3]))-3.,float(grade(J[3]+26))-9.5,9)
q_=at_(J[2]-3,-30);q_.z=LEAK;b=Shape();b.tube(q_,q_+V((-sin(yaw(J[2])),cos(yaw(J[2])),0))*3.4,PIPE*1.05,coral,14,PIPE*1.35,False);b.save('Water main • broken end',7,enamel)
# ================================================================ 05/06 plants
def fir(name,h):
 b=Shape();b.tube((0,0,-.6),(0,0,h*.3),.34,'7a4a30',7);z=h*.16
 for k in range(3):b.tube((0,0,z),(0,0,z+h*.42),h*(.24-.05*k),['2f6b4c','3b7d55','4a9060'][k],8,.05);z+=h*.22
 return b.mesh(name,leaf)
def round_tree(name,h,c):
 b=Shape();b.tube((0,0,-.6),(0,0,h*.55),.32,'6b4030',7,.2)
 for x,y,z,r in ((0,0,.72,.27),(.2,.05,.6,.2),(-.18,.1,.62,.21),(.02,-.2,.58,.19)):
  for a,b1,b2 in ((0,-.95,-.3),(1,-.3,.45),(2,.45,1.)):R1,R2=(sqrt(max(1-b1*b1,.0)),sqrt(max(1-b2*b2,.0)));b.tube((x*h,y*h,h*(z+b1*r)),(x*h,y*h,h*(z+b2*r)),max(R1*r*h,.02),mix(c,'fff0b0',.12*a),8,max(R2*r*h,.02),a==0)
 return b.mesh(name,leaf)
trees=[fir('Fir_00_LOD0',9.),fir('Fir_01_LOD0',12.),round_tree('MapleRed_00_LOD0',7.5,'d8472a'),round_tree('MapleGold_00_LOD0',8.5,'ee8a2a'),round_tree('Birch_00_LOD0',8.,'f0bf3a')]
cnt=0
for k in range(520):
 p=rnd.uniform(1520,2215);u=rnd.choice([-1,1])*rnd.uniform(26,85);g=int(p/23)*31%7
 if p>2040 and abs(u)<44 or rnd.random()<(.75 if g in(0,3,5) else .1) or (p>2070 and rnd.random()<.45):continue
 q_=beside(p,u);k_=(g*3+(rnd.random()<.3)*rnd.randrange(5))%5
 if ht(q_.x+1.5,q_.y)-ht(q_.x-1.5,q_.y)>3.2 or any(abs(p-(j[0]+j[4]/2))<24 for j in jumps):continue
 if abs(u)<float(shoulder(p))+6:continue
 cnt+=stand(trees[k_],trees[k_].name,5,p,u,rnd.uniform(.8,1.35),.1,25) is not None
for k in range(46):
 p=rnd.uniform(-10,1450);nm='Joshua_00_LOD0';stand(kit[nm],nm,5,p,rnd.choice([-1,1])*rnd.uniform(float(shoulder(p))+6,float(shoulder(p))+24),rnd.uniform(.75,1.15),.1,21.5)
for k in range(330):
 p=rnd.uniform(-20,1520);nm=rnd.choice(['Barrel_00_LOD0','Goldgrass_00_LOD0','Goldgrass_00_LOD0','Marigold_00_LOD0','Ocotillo_00_LOD0']);stand(kit[nm],nm,6,p,rnd.choice([-1,1])*rnd.uniform(18,32),rnd.uniform(.8,1.3),.08,17.5)
# ================================================================ 08 route furniture, all drive-through
b=Shape()
for z0,z1,r_,c in ((-.5,.35,.13,navy),(.35,.7,.14,cream),(.7,1.05,.14,coral),(1.05,1.35,.14,cream)):b.tube((0,0,z0),(0,0,z1),r_,c,8)
post=b.mesh('PASS_Post',enamel)
b=Shape();b.tube((0,0,-.4),(0,0,6.),.1,navy,7);b.face([(0,0,5.9),(0,0,3.2),(2.2,0,4.1),(2.4,0,5.4)],coral);b.face([(0,.02,5.9),(2.4,.02,5.4),(2.2,.02,4.1),(0,.02,3.2)],coral);flag=b.mesh('Sail 0',enamel)
def on_cut(x,y):
 for i,(a0,_) in enumerate(cuts):
  x0,y0,t0=line(a0);l=(x-x0)*cos(t0)+(y-y0)*sin(t0);u=(x-x0)*sin(t0)-(y-y0)*cos(t0)
  if -8<l<cutlen(i)+8 and abs(u)<float(shortcut_width(i,min(max(l,0),cutlen(i))))+2:return True
 return False
for a in np.arange(-24,L+28,9.):
 if any(p-1<a<p+j[4]+2 for j in jumps for p in (j[0],)):continue
 for k in (-1,1):
  q_=at_(a,k*(float(racing(a))+.8))
  if not on_cut(q_.x,q_.y):o=obj('PASS_Post',post,8,q_,yaw(a));o['blocking']=False
for i,(p,g,m,h,gap) in enumerate(jumps):
 for k in (-1,1):
  for l in (-19,-10,-1.5):q_=at_(p+l,k*15.5);q_.z=float(ramp_z(i,p+l,k*15.5));obj('Sail 0',flag,8,q_,yaw(p)+pi*(k<0))
  for l in (gap+3,gap+15):obj('Sail 0',flag,8,at_(p+l,k*(float(racing(p+l))+.85)),yaw(p)+pi*(k<0))
def board(word,p,u,turn=0.,w=9.,h=2.4,c=navy,up=4.4,t2=None):
 """Sign beside the road, read from the car."""
 b=Shape()
 for k in (-1,1):b.tube((k*w*.36,.3,-2),(k*w*.36,.3,up),.2,orange,8)
 b.box((0,0,up),(w,.3,h),c);b.text(word,(0,-.16,up+(h*.18 if t2 else 0)),w*.86,h*(.4 if t2 else .55),cream)
 if t2:b.text(t2,(0,-.16,up-h*.27),w*.7,h*.24,gold)
 b.save('Course sign',8,enamel,beside(p,u),yaw(p)+turn)
board('POOL ROOFS',84,-16.5,-.12,9,2.6,teal,4.2,'NO RUNNING. DRIVING IS FINE');board('OPEN PIPE',1422,17.,.12,9,2.6,teal,4.2,'WATER: ANY DAY NOW')      # both shortcuts go straight on
board('LEAP',J[0]-34,17,0,6,2.4,coral);board('LONG WAY DOWN',J[1]-34,17,0,11,2.4,coral);board('LEAK AHEAD',J[2]-32,17,0,9,2.4,coral);board('LAST JUMP',J[3]-34,-17,0,9,2.4,coral)
# ================================================================ 10 markers, named as on race-coast
def point(tag,p,t,**kw):
 o=obj(tag,None,10,p,t);o.empty_display_type='ARROWS';o.empty_display_size=1.26
 for k,v in kw.items():o[k]=v
 return o
def marker(tag,p,u=0.,h=.06,**kw):return point(tag,at_(p,u,h),yaw(p),station_m=float(p),**kw)
def free_lane(p,before=36,after=7):return not any(j[0]-before<p<j[0]+j[4]+after for j in jumps)
CP=[0,74,360,423,520,640,780,890,1010,1140,1274,1410,1716,1800,1940,2060,L]
for i,p in enumerate(CP):marker('CP %02d'%i,p,clear_half_width=float(max(14,width(p))),order=i)
for i,p in enumerate(np.arange(-20,L+14,10)):
 if not any(j[0]-21<p<j[0]+j[4]+10 for j in jumps):marker('Line %03d'%i,p)
RESET=[-10,64,122,184,236,290,340,392,472,520,586,626,672,712,752,836,884,930,980,1030,1080,1140,1190,1250,1300,1350,1400,1446,1500,1560,1620,1672,1706,1770,1830,1880,1930,1980,2036,2118,2170,2220];assert all(free_lane(p) for p in RESET),[p for p in RESET if not free_lane(p)]
for i,p in enumerate(RESET):marker('Reset %02d'%i,p,0,.42)
ITEM=[44,226,388,546,664,970,1070,1186,1346,1530,1856,1968,2032]
for j,p in enumerate(ITEM):
 for i,u in enumerate([-5.4,-1.8,1.8,5.4]):marker('Item %02d.%d'%(j,i),p,u,1)
for j,p in enumerate([-3,-10,-17,-24]):
 for i,u in enumerate([-3.5,3.5]):marker('Grid %02d'%(2*j+i+1),p,u)
marker('Tank 03',L+38,-3)                                                # where the coast has its tank; the dam's own tank is far behind the gate
marker('RaceGate',L+40,0,barrier='LOCK • rising barrier',map_offset_x=DAM[0],map_offset_y=DAM[1],map_offset_z=DAM[2])
for i,(p,g,m,h,gap) in enumerate(jumps,1):
 marker('Jump %d • lip'%i,p,gap_m=float(gap));marker('Jump %d • catch'%i,p+gap);marker('Jump %d • miss reset'%i,p+gap+7,0,.63,forward_speed=21)
 for k in (-1,1):q_=at_(p+gap*.56,k*4.6);q_.z=ht(q_.x,q_.y)+.4;point('Jump %d • catch volume %d'%(i,k),q_,yaw(p),target='Jump %d • miss reset'%i)
for j,p in enumerate(bridges,1):marker('Release %d'%j,p+7,trigger_target='DROP %d • cargo span'%j);marker('Pivot %d'%j,p,0,7.5)
rescue=[]
for i,(p,g,m,h,gap) in enumerate(jumps,1):
 for k in (-1,1):rescue.append(dict(marker='Jump %d • catch volume %d'%(i,k),target='Jump %d • miss reset'%i,right_m=[-42,0] if k<0 else [0,42],from_lip_m=[-1,gap+2],below_world_z_m=round(float(grade(p+gap))-1.3,3)))
for i,name in enumerate(cut_names):
 d=cutlen(i);t=yaw(cuts[i][0]);st=np.linspace(48,min(d-48,cut_end(i)-9),5);lim=[34.]+[(a+c)/2 for a,c in zip(st,st[1:])]+[d-34.]
 pt=lambda l,u=0.,h=0.:V([float(v) for v in short(i,l,u)])+V((0,0,h))
 for k,l in enumerate(st):
  point(name+' • line %d'%k,pt(l,0,.14),t);point(name+' • recover %d'%k,pt(l+5,0,.59),t,forward_speed=19)
  for e in (-1,1):
   q_=pt(l,e*(float(shortcut_width(i,l))+2.1));q_.z=ht(q_.x,q_.y)+.4;tag=name+' • catch %d.%d'%(k,e);point(tag,q_,t,target=name+' • recover %d'%k);rescue.append(dict(marker=tag,target=name+' • recover %d'%k,side=e,from_fork_m=[round(float(v),2) for v in lim[k:k+2]],outside_deck_m=[0,13],below_deck_m=.65))
 point(name+' • fork',pt(0),t,main_m=float(cuts[i][0]));point(name+' • join',pt(d),t,main_m=float(cuts[i][1]))
Path('recovery.json').write_text(json.dumps(rescue,indent=2,ensure_ascii=False)+'\n')
# ================================================================ light and sky
sun=db.lights.new('Canyon sun','SUN');sun.energy=4.6;sun.angle=.03;sun.color=(1,.86,.68);o=db.objects.new('Canyon sun',sun);cols[13].objects.link(o);o.rotation_euler=V((-.42,-.66,.62)).normalized().to_track_quat('Z','Y').to_euler()
w=s.world=db.worlds.new('Late morning');w.use_nodes=True;nt=w.node_tree;co=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');ra=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(co.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs[2],ra.inputs[0]);nt.links.new(ra.outputs[0],nt.nodes['Background'].inputs[0]);e=ra.color_ramp.elements
e[0].position=0;e[0].color=(*(col('ffe0b8')**2.2),1);e[1].position=.6;e[1].color=(*(col('3f9cc8')**2.2),1);k=e.new(.12);k.color=(*(col('bfe0dc')**2.2),1);nt.nodes['Background'].inputs[1].default_value=.95
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=3;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.resolution_x,s.render.resolution_y=1600,900
cam=db.cameras.new('start');cam.lens=24;cam.clip_end=5000;o=obj('start',cam,13,at_(-34,0,5));o.rotation_euler=(at_(20,0,3)-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
bpy.ops.outliner.orphans_purge(do_recursive=True)
for f in list(db.fonts):db.fonts.remove(f)
bpy.context.preferences.filepaths.save_version=0
tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons)
print('markers',len(cols[10].objects),'objects',len(s.objects),'triangles',sum(tri(o.data) for o in s.objects if o.type=='MESH'),'trees',cnt);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('race-canyon.blend'),compress=True);print('MB',round(os.path.getsize('race-canyon.blend')/1e6,1))
