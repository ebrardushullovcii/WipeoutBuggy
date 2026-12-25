"""Put the track into Blender with race-coast's 13 collections and marker names. Plain shapes only.
python source/build.py   (bpy 5.3.1, after route.py, neighbour.py and land.py). Writes race-drain.blend and recovery.json"""
import bpy,os,sys,json,random
sys.path[:0]=[os.path.abspath('source')]
from route import *
from land import funnel,STREAM,stream_on,SEABED,BED
from mathutils import Matrix,Vector as V
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Down the Drain | the dam to the ship';s.unit_settings.system='METRIC';db=bpy.data;rnd=random.Random(2312)
NAMES=['01   |   Land • from the dam to the sea','02   |   Drive • road, flood and shortcuts','03   |   Water • waterfalls and sea','04   |   Solid • ship, aqueduct, roofs, containers','05   |   Canopy • trees','06   |   Understorey','07   |   Landmarks • gates and posts','08   |   Flags • route furniture','09   |   Breakaways • intact at frame 1','10   |   Gameplay • forward local Y','11   |   Staging • hide for export','12   |   Neighbours • only to look at','13   |   Lenses']
cols={}
for n in NAMES:c=db.collections.new(n);s.collection.children.link(c);cols[int(n[:2])]=c
q=np.load('work/land.npz');GX,GY,H,RGB=q['x'],q['y'],q['z'].astype(float),q['rgb'].astype(float);gx0,gy0,ST=float(GX[0,0]),float(GY[0,0]),float(GX[0,1]-GX[0,0])
def ht(x,y):
 i=min(max((x-gx0)/ST,0),H.shape[1]-1.001);j=min(max((y-gy0)/ST,0),H.shape[0]-1.001);a,b=int(i),int(j);r,t=i-a,j-b
 return float((1-t)*(H[b,a]*(1-r)+H[b,a+1]*r)+t*(H[b+1,a]*(1-r)+H[b+1,a+1]*r))
# ---- Materials: plain painted colours, named so that the game's import finds the right parent for each
def material(n,rough=.85,glow=0.):
 m=db.materials.new(n);m.use_nodes=True;nt=m.node_tree;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Dye';b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;nt.links.new(v.outputs[0],b.inputs['Base Color']);b.inputs['Emission Strength'].default_value=glow
 return m
soil=material('Pigment • valley');dirt=material('Compressed sand • track',.9);enamel=material('Marine enamel',.6);wood=material('Salted cedar',.8);flood=material('Flood • driving surface',.25);sea=material('Lagoon • sea',.2);fall_=material('Ice • backlit',.2);leaf=material('Canopy • plain',.7)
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
def sheet(n,c,x,y,z,rgb,mat,smooth=True):return obj(n,mesh(n,np.stack([x,y,z],-1).reshape(-1,3),quads(*z.shape),np.asarray(rgb).reshape(-1,3),mat,smooth),c)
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
 def text(b,word,p,w,h,c,t=0.,depth=.12):
  """The game's own font as a plate of letters, w by h metres, facing local -Y."""
  cu=db.curves.new('t','FONT');cu.body=word;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.02;cu.resolution_u=3;o=db.objects.new('t',cu);s.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  P=np.array([v.co[:] for v in me.vertices]);lo,hi=P.min(0),P.max(0);P=(P-(lo+hi)/2)/np.maximum(hi-lo,1e-6);R=Matrix.Rotation(t,3,'Z');P=[V(p)+R@V((a*w,-g*depth,e*h)) for a,e,g in P]
  for f in me.polygons:b.face([P[i] for i in f.vertices],c)
  db.objects.remove(o);db.curves.remove(cu);db.meshes.remove(me)
 def mesh(b,n,mat):return mesh(n,b.v,b.f,np.array(b.c),mat)
 def save(b,n,c,mat,p=(0,0,0),t=0.):return obj(n,b.mesh(n,mat),c,p,t)
font=db.fonts.load(os.path.abspath('../screens/fonts/BowlbyOne-Regular.ttf'))
# plain grays, and one colour for each kind of thing: orange throws you, yellow is a shortcut, red falls on you, blue is water
light,mid,dark,ink,white,orange,yellow,red='c9ccce','a3a8ac','74797e','2b3238','f2f1ec','e8803a','f0bf3c','d2402f'
yaw=lambda p:float(line(float(p))[2])-pi/2
def at_(p,u=0.,h=0.):x,y,z=cross(float(p),float(u));return V((float(x),float(y),float(z)+h))
def beside(p,u,h=0.):q=at_(p,u);q.z=ht(q.x,q.y)+h;return q
# ================================================================ 01 land
f=quads(*H.shape);z=H.ravel()[f];short_=abs(z[:,0]-z[:,2])<=abs(z[:,1]-z[:,3]);f=np.where(short_[:,None],f[:,[0,1,2,0,2,3]],f[:,[0,1,3,1,2,3]]).reshape(-1,3)
obj('Headlands • ground',mesh('Headlands • ground',np.stack([GX,GY,H],-1).reshape(-1,3),f,RGB.reshape(-1,3),soil,True),1)
n=np.load('work/damground.npz');dx,dy=np.meshgrid(n['X'][::4],n['Y'][::4]);xx,yy=from_dam(dx,dy);zz=n['Z'][::4,::4]+DAM_Z;inside=(xx>gx0+2)&(xx<GX[0,-1])&(yy>gy0+2)&(yy<GY[-1,0]-2);f=quads(*zz.shape);keep=~inside.ravel()[f].all(1)
g=n['C'][::4,::4].astype(float).mean(-1,keepdims=True);c=np.clip(g,0,1)**(1/2.2)*np.array([.97,1.,.93]);obj('Hinterland • dam',mesh('Hinterland • dam',np.stack([xx,yy,np.where(inside,zz-3,zz)],-1).reshape(-1,3),f[keep],c.reshape(-1,3),soil,True),1)
fx=np.r_[np.linspace(-1000,gx0,20),np.linspace(gx0,GX[0,-1],120)[1:-1],np.linspace(GX[0,-1],2700,16)];fy=np.r_[np.linspace(-1000,gy0,18),np.linspace(gy0,GY[-1,0],40)[1:-1],np.linspace(GY[-1,0],1200,18)];xx,yy=np.meshgrid(fx,fy)
cx=np.clip(xx,gx0,GX[0,-1]);cy=np.clip(yy,gy0,GY[-1,0]);edge=np.array([[ht(a,b) for a,b in zip(r,t)] for r,t in zip(cx,cy)]);out=np.hypot(xx-cx,yy-cy);roll=9*np.sin(xx*.011+1)*np.sin(yy*.013)+5*np.sin(xx*.027+yy*.02);land_=ease(1150,850,xx)
zz=edge+ease(0,240,out)*(land_*(np.interp(xx,[-200,1000],[95,30])+roll)+(1-land_)*-9-edge)-.1
on_dam_=np.array([[0<=(a-n['X'][0])<=n['X'][-1]-n['X'][0] and 0<=(b-n['Y'][0])<=n['Y'][-1]-n['Y'][0] for a,b in zip(*to_dam(r,t))] for r,t in zip(xx,yy)]);f=quads(*zz.shape);keep=(~((out==0)|on_dam_)).ravel()[f].any(1)
zz=np.where(on_dam_&(out>0),zz-6,zz);obj('Hinterland • far',mesh('Hinterland • far',np.stack([xx,yy,zz],-1).reshape(-1,3),f[keep],mix('a9b094','8f9b84',ease(-6,9,roll)[...,None]).reshape(-1,3),soil,True),1)
# ================================================================ 02 road and flood
def wet(a):return (a>=FLOOD[0]-.01)&(a<=FLOOD[1]+.01)
for k,(a0,a1) in enumerate(sand):
 a=np.linspace(a0,a1,ceil(a1-a0)+1)[:,None];r=racing(a);w_=bool(wet((a0+a1)/2));wide=np.maximum(width(a),r+.5) if not w_ else np.maximum(shoulder(a)+1.5,r+.5)      # the flood fills its whole bed
 half=np.concatenate([np.linspace(0,1,15)[1:]*(r-1.3),r-1.25,r-.95,r-.45,r+.05,r+.35,r+.35+(wide-r-.35)*np.linspace(0,1,7)[1:]],1);u=np.concatenate([-half[:,::-1],0*r,half],1);a=a+0*u;r=r+0*u;x,y,z=cross(a,u)
 if w_:                                                                 # water: streaks that run along, foam on the standing waves
  c=mix('3f8fb5','5aa9c9',(.5+.5*np.sin(u*1.7+.9*np.sin(a*.06)))[...,None]);c=c+(col('8cc7dc')-c)*(.6*ease(.75,.95,np.sin(u*2.9+1.3*np.sin(a*.05+u))*np.sin(a*.09+u*.7)))[...,None];c=c+(col('2f7396')-c)*(.5*ease(r+.5,r+4,abs(u)))[...,None]
  for p,q_ in crests:c=c+(col('eef7f8')-c)*(.85*ease(4.,1.4,abs(a-p-1.2*np.sin(u*.8)))*ease(1.25,1.,abs(u)/r))[...,None]
 else:
  c=mix('a9a69c','b8b4a8',(.5+.5*np.sin(a*2*pi/13))[...,None]);kerb=ease(r-1.25,r-.95,abs(u))*ease(r+.35,r+.05,abs(u));c=c+(np.where((np.floor(a/2.6)%2==0)[...,None],col(ink),col(white))-c)*(.95*kerb)[...,None]
  for p,q_ in crests:c=c+(col(orange)-c)*(.8*ease(2.6,1.2,abs(a-p))*ease(1.,.85,abs(u)/r))[...,None]
  c=c+(col('b7ab93')-c)*(.95*ease(r-.2,r+1.4,abs(u)))[...,None]
  if a0>J[3]:c=np.where((abs(u)>r+.35)[...,None],col('c4b79c'),c)
 sheet(('Flood • %04d' if w_ else 'Packed sand • %04d')%max(a0,0),2,x,y,z,c,flood if w_ else dirt)
for i,(p,g,m,h,gap) in enumerate(jumps):                                # kicks with a sand wing on both sides
 for name,U,mat in (('Kick %d • deck'%(i+1),np.linspace(-15,15,31),wood),('Runout %d • sand'%(i+1),None,soil)):
  b=Shape();rows=np.linspace(p-20,p,41)
  for u0,u1 in (zip(U,U[1:]) if U is not None else [(k,k+1.5) for k in np.r_[np.arange(-27,-15,1.5),np.arange(15,27,1.5)]]):
   for j,(a0,a1) in enumerate(zip(rows,rows[1:])):
    P=[]
    for a,u in ((a0,u0),(a0,u1),(a1,u1),(a1,u0)):x,y,_=cross(a,u);P.append((float(x),float(y),float(ramp_z(i,a,u))))
    mid_=(u0+u1)/2;arrow=((a0-p)+abs(mid_)*.55)%6.7<2.3 and abs(mid_)<9.5;b.face(P,(white if arrow else orange) if U is not None else mid)
  b.save(name,2,mat)
def strip(name,i,paint,mat,step=1.):
 d=cutlen(i);L_=np.linspace(0,d,ceil(d/step)+1);b=Shape()
 for a,c in zip(L_,L_[1:]):
  w0,w1=(float(shortcut_width(i,k)) for k in (a,c));T=np.linspace(-1,1,17)
  for t0,t1 in zip(T,T[1:]):b.face([[float(k) for k in short(i,l,t*w)] for l,t,w in ((a,t0,w0),(a,t1,w0),(c,t1,w1),(c,t0,w1))],paint((a+c)/2,(t0+t1)/2*w0,w0))
 b.save(name,2,mat)
strip('Carpool Lane • boardwalk',0,lambda l,u,w:yellow if abs(u)>w-.8 and int(l/2)%2 else white if abs(u)>w-.8 or (abs(u)<.4 and int(l/4)%2) else dark,wood)
def lids(l,u,w):
 if abs(u)>w-.8:return yellow if int(l/2)%2 else white
 return [light,mid][int(l/12.2)%2] if l%12.2>.8 else dark
strip('Express Shipping • boardwalk',1,lids,wood)
# ================================================================ 04 solid: aqueduct, roofs, containers, the ship
b=Shape();xs=np.linspace(-ARCH,ARCH,24)
def rib(v):
 k=min(1,abs(v)/26.);o=[]
 for u in (-12.8,-10.6,-7.6,0,7.6,10.6,12.8,11.6,-11.6):
  top=len(o)<7;x,y,_=cross(over+v,u);o.append((float(x),float(y),float(surface(over+v,np.clip(u,-10.6,10.6)))-.45 if top else float(grade(over+v))-2.3-5.*k**4))
 return o
R=[rib(v) for v in xs]
for i,(p,q_) in enumerate(zip(R,R[1:])):
 for j in range(9):k=(j+1)%9;b.face([p[j],p[k],q_[k],q_[j]],light if j<6 else dark if j==7 else mid)
b.face(R[0][::-1],mid);b.face(R[-1],mid);b.save('Aqueduct • bridge',4,soil)
b=Shape();av=np.linspace(over-ARCH,over+ARCH,60)
for a0,a1 in zip(av,av[1:]):
 for k in (-1,1):
  P=[]
  for a,u in ((a0,10.9),(a1,10.9),(a1,12.6),(a0,12.6)):x,y,z=cross(a,k*u);P.append((float(x),float(y),float(surface(a,k*10.6))+(.05 if u<11 else -.9)))
  b.face(P[::-1] if k>0 else P,white if int((a0-over)/3)%2 else ink)
b.save('Aqueduct • rim',4,soil)
b=Shape();lo,wi,hi=ROOF;P=[(-wi/2,-lo/2,-.35),(wi/2,-lo/2,-.35),(wi/2,lo/2,-.35),(-wi/2,lo/2,-.35),(-wi/2+2.7,0,hi),(wi/2-2.7,0,hi)]      # long shallow ramps along the way, short ones to the sides
for f_ in ((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)):b.face([P[k] for k in f_],orange if len(f_)==4 else light)
roof=b.mesh('Floating roof',enamel)
for p,u in roofs:
 q_=at_(p,u);t=yaw(p);n_=V((float(cross(p+2,u)[0]-cross(p-2,u)[0]),float(cross(p+2,u)[1]-cross(p-2,u)[1]),float(surface(p+2,u)-surface(p-2,u))));o=obj('Floating roof',roof,4,q_,t);o.rotation_mode='YXZ';o.rotation_euler=(atan2(n_.z,hypot(n_.x,n_.y)),-atan(float(surface(p,u+1)-surface(p,u-1))/2),t)
def road_gap(i,l,half,reach=0):
 """Free metres between the road's kerb and something this wide under a shortcut."""
 a=np.arange(cuts[i][0]-5,cuts[i][1]+5,1.);x,y,_=line(a);return min(float((np.hypot(x-X,y-Y)-racing(a)).min()) for e in (-reach,reach) for u in (-half,half) for X,Y in [[float(k) for k in short(i,l+e,u)[:2]]])
# rows of containers under the second shortcut
d1=cutlen(1);t1=float(line(cuts[1][0])[2]);b=Shape()
for k in range(17):
 l=6.1+12.2*k
 if not 32<l<d1-32 or road_gap(1,l,6.3,6.1)<1.5:continue
 x,y,_=short(1,l,0);top=min(float(deck(1,l+e,0)) for e in (-6,-3,0,3,6))-.12
 for j,u in enumerate((-5.05,-2.52,0,2.52,5.05)):
  x,y,_=short(1,l,u);h=top+1.2;b.box((float(x),float(y),top-h/2),(12.,2.44,h),[mid,light,dark][(k+j)%3],t1)
b.save('Containers',4,enamel)
# the back of the ship. Its deck runs down from the last landing and then stays level
def beam(l):return 64+46*ease(0,46,l)-70*ease(230,330,l)
tS=float(line(L)[2]);LL=np.r_[np.arange(0,150,3.),np.arange(150,331,10.)];VV=np.linspace(-1,1,33);b0=np.array([float(k) for k in line(STERN)[:2]])
def on_ship(l,v,z):return (b0[0]+l*cos(tS)+v*sin(tS),b0[1]+l*sin(tS)-v*cos(tS),z)
deck_z=lambda l:float(grade(STERN+l))-.2 if l<L+55-STERN else DECK-.2
Z=np.array([[deck_z(l)-.011*max(abs(v)*beam(l)-6,0)*(abs(v)*beam(l)<40)-.374*(abs(v)*beam(l)>=40) for v in VV] for l in LL]);P=np.array([[on_ship(l,v*beam(l),0)[:2] for v in VV] for l in LL])
c=np.where((np.arange(33)%2==0)[None,:,None],col('c4b79c'),col('b9ab8e'))+0*Z[...,None];sheet('Ship • deck',4,P[...,0],P[...,1],Z,c,enamel,False)
b=Shape();o_=[(l,-beam(l)) for l in LL]+[(l,beam(l)) for l in LL[::-1]]
for (l0,v0),(l1,v1) in zip(o_,o_[1:]+o_[:1]):
 A=[on_ship(l0,v0,0),on_ship(l1,v1,0)];z0,z1=deck_z(l0)-.5,deck_z(l1)-.5
 for lo_,hi_,cc in ((-7.,3.,'8b3a30'),(3.,None,white)):b.face([(*A[0][:2],lo_),(*A[1][:2],lo_),(*A[1][:2],z1 if hi_ is None else hi_),(*A[0][:2],z0 if hi_ is None else hi_)][::-1],cc)
b.save('Ship • hull',4,enamel)
b=Shape();b.text('UNSINKABLE 7',on_ship(-.3,0,8.),66,4.6,ink,tS-pi/2);b.text('PLEASE STAY BEHIND THE SHIP',on_ship(-.3,0,4.2),44,1.5,red,tS-pi/2)
b.box(on_ship(285,0,DECK+14),(24,60,28),light,tS)
for k in (-1,0,1):b.tube(on_ship(282,24*k,DECK+28),on_ship(282,24*k,DECK+50),7,red if k==0 else mid,18)
b.save('Ship • name and funnels',7,enamel)
# ================================================================ 07 gates, trestles, posts
b=Shape()
for k in (-1,1):
 for x in (16.5,25.5):
  for e in (-1,1):b.tube((k*x,e*2.4,-5.),(k*x,e*.9,7.9),.4,dark,8)
 b.box((k*18.5,0,8.3),(23,2.2,.9),mid);b.tube((k*8.5,0,7.9),(k*16.5,0,4.6),.32,dark,8)
trestle=b.mesh('Breakaway • trestle',enamel)
b=Shape()
for k,(y_,z_) in enumerate(((-1.15,1.1),(0,1.1),(1.15,1.1),(-.6,2.1),(.6,2.1))):b.tube((-7.1,y_,z_),(7.1,y_,z_),.56,red if k%2 else 'b0362a',9)
for x in (-4,4):b.box((x,0,1.55),(.5,3.7,2.5),ink)
b.box((0,-1.95,1.5),(5.2,.2,1.5),white);b.text('LOOK UP',(0,-2.08,1.5),4.6,1.,red)
span=b.mesh('Breakaway • cargo span',enamel)
for j,p in enumerate(bridges,1):obj('Breakaway • trestle',trestle,7,at_(p),yaw(p));obj('DROP %d • cargo span'%j,span,9,at_(p,0,7.5),yaw(p))
def gate(name,p,word,c1,half=17.5):
 b=Shape()
 for k in (-1,1):b.box((k*half,0,4.),(2.4,2.4,16.),mid);b.box((k*half,0,12.4),(3.2,3.2,1.),c1)
 b.box((0,0,12.6),(2*half-2,1.4,4.2),c1);b.text(word,(0,-.75,12.6),min(2*half-6,len(word)*2.3),2.5,white);return b.mesh(name,enamel)
obj('Race derby • START',gate('Race derby • START',4,'DOWN THE DRAIN',ink),7,at_(4.),yaw(4.))
obj('Race derby • FINISH',gate('Race derby • FINISH',L,'FINISH. REALLY',ink),7,at_(L+1.5),yaw(L))
# The finish that floats away: a banner on two pontoons, moored after the waterfall. In 09, so that the game can move it. Its name sorts after the three DROPs
b=Shape();fh=12.4
for k in (-1,1):b.box((k*fh,0,.4),(3.2,9,1.6),orange);b.box((k*fh,0,5.6),(1.,1.,9.),white);b.tube((k*fh,-3.6,.6),(k*fh,-.5,6),.16,ink,6);b.tube((k*fh,3.6,.6),(k*fh,.5,6),.16,ink,6)
b.box((0,0,10.),(2*fh+1,.7,3.4),red);b.text('FINISH',(0,-.4,10.),15,2.4,white)
obj('FINISH • floating line',b.mesh('Floating finish',enamel),9,at_(MOOR),yaw(MOOR))
def checker(name,p):
 b=Shape()
 for i in range(20):
  for j in range(2):P=[tuple(at_(p+j+a,-10+i+e,.06)) for a,e in ((0,0),(0,1),(1,1),(1,0))];b.face(P,ink if (i+j)%2 else white)
 b.save(name,8,enamel)
checker('Line • START',0.);checker('Line • FINISH',L)
b=Shape()                                                               # what holds up the highway
x0,y0,t0=(float(k) for k in line(cuts[0][0]))
for l in cutlen(0)/2+np.arange(-72,73,24):                              # one round pillar each, so that a stray car slides off it
 if road_gap(0,l,1)<9:continue
 x,y,z=[float(k) for k in short(0,l,0)];b.tube((x,y,ht(x,y)-1.5),(x,y,float(deck(0,l))-.6),1.1,mid,16)
 b.box((float(x),float(y),float(deck(0,l))-1.),(1.8,13,1.2),light,t0)
b.save('Carpool Lane • posts',4,enamel)
b=Shape()
for l in np.arange(24,cutlen(0)-22,3.):                                 # low rails, to look at
 for k in (-1,1):
  w=float(shortcut_width(0,l))+.35;A,B_=[V([float(q_) for q_ in short(0,e,k*w)]) for e in (l,l+3)];b.tube(A+V((0,0,.55)),B_+V((0,0,.55)),.12,white,6)
b.save('Carpool Lane • rails',8,enamel)
# The dam's gate, 45 m behind the start line, as this race suggests it
b=Shape()
for k in (-1,1):b.box((0,k*13,10),(3,3,24),mid)
b.box((0,0,21.5),(2.4,26,3.6),ink);b.text('THIS WAY OUT',(1.3,0,21.5),20,2.2,white,pi/2);b.save('Dam gate • as suggested',7,enamel,(-45,0,float(grade(-45))))
# ================================================================ 03 and 08 water to look at
def cascade(name,p,u0,u1,z0,z1,out_):
 """A curtain of water: falls from z0 to z1 while it moves `out_` metres along the road's direction. The game's export wants 'curtain' in the name and many rows."""
 T=np.linspace(0,1,25);UU=np.linspace(u0,u1,14);t=yaw(p);f=V((-sin(t),cos(t),0));P=[];C=[]
 for a in T:
  for i,u in enumerate(UU):q_=at_(p,u)+f*(out_*a**.6);P.append((q_.x,q_.y,z0+(z1-z0)*a*a));C.append(mix('ffffff','bfe3ee',.35+.5*sin(i*1.9)*(1-a)))
 obj(name,mesh(name,np.array(P),quads(25,14),np.array(C),fall_,True),3)
def pool(name,i,z,side,c1='4f9cbd'):
 """The water in a gap, as wide as its bed."""
 p,*_,gap=jumps[i];P=[]
 for u in np.linspace(-side,side,40):
  for k in (-1,1):q_=at_(p+gap/2,u);t=yaw(p);w=k*(gap/2+3+max(0,abs(u)-40)*.1);P.append((q_.x-sin(t)*w,q_.y+cos(t)*w,z))
 obj(name,mesh(name,P,[(2*k,2*k+2,2*k+3,2*k+1) for k in range(39)],np.tile(col(c1),(len(P),1)),flood),8)
pool('Pool • weir',0,float(grade(J[0]+18))-4.6,38);pool('Pool • waterfall',1,float(grade(J[1]+24))-9.,38)
cascade('Waterfall • curtain 1',J[1]+1.,-24,24,float(ramp_z(1,J[1],0))-1.2,float(grade(J[1]+24))-8.9,6);cascade('Flood • curtain 2',J[2]+1.,-24,24,float(ramp_z(2,J[2],0))-1.2,.05,6)
c0,hw,_,dw=STREAM;a=np.arange(-58,J[0]+4,3.)[:,None];w=hw+(-dw+STREAM[2])/.55;u=c0+w*np.linspace(-1,1,9)[None];x,y,_=line(a+0*u);t=line(a+0*u)[2];x,y=x+np.sin(t)*u,y-np.cos(t)*u
c=mix('3f8fb5','a5d3e2',(.5+.5*np.sin(a*.5+u*2.1))[...,None]*.8);sheet('Stream • beside the start',8,x,y,grade(a)+0*u-dw,c,flood)
rr=np.linspace(3.,DRAIN[2]-15.8,16);tt=np.linspace(0,2*pi,73);rg,tg=np.meshgrid(rr,tt,indexing='ij');x,y=DRAIN[0]+rg*np.cos(tg),DRAIN[1]+rg*np.sin(tg);z=np.array([[ht(a,b) for a,b in zip(r_,s_)] for r_,s_ in zip(x,y)])+.35
c=mix('2f7396','a5d3e2',(.5+.5*np.sin(3*tg+14*np.log(rg)))[...,None]);sheet('Whirlpool • swirl',8,x[::-1],y[::-1],z[::-1],c[::-1],flood)
b=Shape();zc=ht(*DRAIN[:2]);b.tube((0,0,-.2),(0,0,.5),5.,ink,28);b.tube((0,0,.5),(0,0,.7),5.8,mid,28,4.9,False);b.save('Drain • hole',8,enamel,(DRAIN[0],DRAIN[1],zc+.4))
b=Shape();b.tube((0,0,0),(0,0,3.2),5.2,ink,28,4.4);b.tube((0,0,3.2),(0,0,3.9),1.1,mid,14)                  # the plug, pulled out
for k in range(9):b.tube((0,0,3.9+2.1*k),(0,0,3.9+2.1*k+1.7),.32,light,8)
b.save('Drain • plug',8,enamel,(DRAIN[0],DRAIN[1],zc+15))
xx,yy=np.meshgrid(np.linspace(850,2700,3),np.linspace(-1000,1200,3));sheet('Sea • only here',3,xx,yy,0*xx,np.tile(col('3d86a6'),(9,1)),sea)      # the game brings its own sea
# ================================================================ 08 route furniture, all drive-through
b=Shape()
for z0,z1,c in ((-.5,.35,ink),(.35,.7,white),(.7,1.05,orange),(1.05,1.35,white)):b.tube((0,0,z0),(0,0,z1),.14,c,8)
post=b.mesh('PASS_Post',enamel)
b=Shape();b.tube((0,0,-.3),(0,0,.5),.55,orange,10,.5);b.tube((0,0,.5),(0,0,1.5),.4,white,10,.1);buoy=b.mesh('PASS_Buoy',enamel)
b=Shape();b.tube((0,0,-.4),(0,0,6.),.1,ink,7);b.face([(0,0,5.9),(0,0,3.2),(2.2,0,4.1),(2.4,0,5.4)],orange);b.face([(0,.02,5.9),(2.4,.02,5.4),(2.2,.02,4.1),(0,.02,3.2)],orange);flag=b.mesh('Sail 0',enamel)
def on_cut(x,y):
 for i,(a0,_) in enumerate(cuts):
  x0,y0,t0=line(a0);l=(x-x0)*cos(t0)+(y-y0)*sin(t0);u=(x-x0)*sin(t0)-(y-y0)*cos(t0)
  if -8<l<cutlen(i)+8 and abs(u)<float(shortcut_width(i,min(max(l,0),cutlen(i))))+2:return True
 return False
for a in np.arange(-24,L+28,9.):
 if any(j[0]-1<a<j[0]+j[4]+2 for j in jumps):continue
 for k in (-1,1):
  q_=at_(a,k*(float(racing(a))+.8))
  if not on_cut(q_.x,q_.y):o=obj('PASS_Post',buoy if wet(a) else post,8,q_,yaw(a));o['blocking']=False
for i,(p,g,m,h,gap) in enumerate(jumps):
 for k in (-1,1):
  for l in (-19,-10,-1.5):q_=at_(p+l,k*15.5);q_.z=float(ramp_z(i,p+l,k*15.5));obj('Sail 0',flag,8,q_,yaw(p)+pi*(k<0))
  for l in (gap+3,gap+15):obj('Sail 0',flag,8,at_(p+l,k*(float(racing(p+l))+.85)),yaw(p)+pi*(k<0))
def board(word,p,u,turn=0.,w=9.,h=2.4,c=ink,up=4.4,t2=None):
 """Sign beside the road, read from the car."""
 b=Shape()
 for k in (-1,1):b.tube((k*w*.36,.3,-2),(k*w*.36,.3,up),.2,dark,8)
 b.box((0,0,up),(w,.3,h),c);b.text(word,(0,-.16,up+(h*.18 if t2 else 0)),w*.86,h*(.4 if t2 else .55),white)
 if t2:b.text(t2,(0,-.16,up-h*.27),w*.7,h*.24,yellow)
 q_=at_(p,u);q_.z=max(q_.z,ht(q_.x,q_.y));b.save('Course sign',8,enamel,q_,yaw(p)+turn)
board('CARPOOL LANE',cuts[0][0]-13,17.,.12,10,2.8,ink,4.4,'BRING YOUR OWN POOL');board('EXPRESS SHIPPING',cuts[1][0]-13,-17.,-.12,10,2.8,ink,4.4,'THIS SIDE UP. MOSTLY')
board('MIND THE WEIR',J[0]-34,17,0,8,2.4,orange);board('WATERFALL',J[1]-34,17,0,9,2.8,orange,4.4,'NO SWIMMING. FALLING IS FINE');board('END OF RIVER',J[2]-34,17,0,8,2.4,orange);board('ALL ABOARD',J[3]-34,-17,0,8,2.8,orange,4.4,'THE SHIP LEAVES. NOW')
board('PULL PLUG TO EMPTY',at(11)+30,-19,.2,10,2.6,ink,4.6)
# Things the flood carries along, outside the road
b=Shape();b.box((0,0,.2),(7,9,1.),light)
for k in (-1,1):b.face([(k*4,-5,.6),(k*4,5,.6),(0,5,3.4),(0,-5,3.4)][::k],mid);b.face([(k*3.6,k*4.7,.6),(-k*3.6,k*4.7,.6),(0,k*4.7,3.2)][::-1],light)
b.box((1.6,2.4,3.4),(1.1,1.1,2.),dark);house=b.mesh('Drifting house',enamel)
for p,u,t in ((J[0]+60,-27,.4),(J[1]+70,33,1.),(J[1]+48,-36,2.)):q_=at_(p,u);q_.z=ht(q_.x,q_.y)+.1;obj('Drifting house',house,8,q_,t)
# ================================================================ 05 a few trees, far enough from the road
def tree(name,h,c):b=Shape();b.tube((0,0,-.6),(0,0,h*.4),.34,'6b5a4a',7);b.tube((0,0,h*.25),(0,0,h),h*.24,c,8,.05);return b.mesh(name,leaf)
trees=[tree('Fir_00_LOD0',9.,'6f8a70'),tree('Fir_01_LOD0',12.,'5f7c66')]
sA=np.arange(-40,L+60,2.);lx,ly,_=line(sA);cl=[np.array(short(i,np.arange(0,cutlen(i),3.))[:2]) for i in (0,1)];LAND=np.array(line(np.concatenate([np.arange(j[0],j[0]+110,4.) for j in jumps]))[:2]);cnt=0
for k in range(520):
 p=rnd.uniform(-10,1480);u=rnd.choice([-1,1])*rnd.uniform(28,95);c=at_(p,u);road=min(float(np.hypot(lx-c.x,ly-c.y).min()),*[float(np.hypot(q_[0]-c.x,q_[1]-c.y).min()) for q_ in cl])
 if road<max(38,float(shoulder(p))+12) or np.hypot(LAND[0]-c.x,LAND[1]-c.y).min()<52 or hypot(c.x-DRAIN[0],c.y-DRAIN[1])<DRAIN[2]+26 or stream_on(p)>0 and -52<u<-20 or c.x<-20 or ht(c.x,c.y)<3:continue
 c.z=ht(c.x,c.y)-.1;o=obj('Fir',trees[k%2],5,c,rnd.uniform(0,tau));o.scale=(rnd.uniform(.8,1.4),)*3;cnt+=1
# ================================================================ 10 markers, named as on race-coast
def point(tag,p,t,**kw):
 o=obj(tag,None,10,p,t);o.empty_display_type='ARROWS';o.empty_display_size=1.26
 for k,v in kw.items():o[k]=v
 return o
def marker(tag,p,u=0.,h=.06,**kw):return point(tag,at_(p,u,h),yaw(p),station_m=float(p),**kw)
def free_lane(p,before=36,after=7):return not any(j[0]-before<p<j[0]+j[4]+after for j in jumps)
CP=[0,120,240,340,500,650,735,850,1000,1150,1300,1420,1540,1700,1845,1930,2060,L]
for i,p in enumerate(CP):marker('CP %02d'%i,p,clear_half_width=float(max(14,width(p))),order=i)
for i,p in enumerate(np.arange(-20,L+14,10)):
 if not any(j[0]-21<p<j[0]+j[4]+10 for j in jumps):marker('Line %03d'%i,p)
RESET=[-10,40,90,140,180,215,250,330,360,410,460,510,560,610,655,690,728,810,860,905,950,1000,1050,1100,1150,1200,1250,1300,1350,1400,1445,1525,1565,1610,1660,1710,1760,1810,1850,1890,1928,2015,2060,2110];bad=[p for p in RESET if not free_lane(p)];assert not bad,bad
for i,p in enumerate(RESET):marker('Reset %02d'%i,p,0,.42)
ITEM=[46,176,346,476,652,838,980,1118,1232,1408,1548,1704,1884,2040]
for j,p in enumerate(ITEM):
 for i,u in enumerate([-5.4,-1.8,1.8,5.4]):marker('Item %02d.%d'%(j,i),p,u,1)
for j,p in enumerate([-3,-10,-17,-24]):
 for i,u in enumerate([-3.5,3.5]):marker('Grid %02d'%(2*j+i+1),p,u)
marker('Tank 04',L+40,-3)                                                # where the coast has its tank. The ship's own tank stands far behind the finish
marker('RaceGate',L+50,0,barrier='none',dam_gate_x=GATE[0],dam_gate_y=GATE[1],dam_gate_heading=GATE[2])
for i,(p,g,m,h,gap) in enumerate(jumps,1):
 marker('Jump %d • lip'%i,p,gap_m=float(gap));marker('Jump %d • catch'%i,p+gap);marker('Jump %d • miss reset'%i,p+gap+7,0,.63,forward_speed=21)
 for k in (-1,1):q_=at_(p+gap*.56,k*4.6);q_.z=max(ht(q_.x,q_.y),0)+.4;point('Jump %d • catch volume %d'%(i,k),q_,yaw(p),target='Jump %d • miss reset'%i)
for j,p in enumerate(bridges,1):marker('Release %d'%j,p+7,trigger_target='DROP %d • cargo span'%j);marker('Pivot %d'%j,p,0,7.5)
rescue=[]
for i,(p,g,m,h,gap) in enumerate(jumps,1):
 for k in (-1,1):rescue.append(dict(marker='Jump %d • catch volume %d'%(i,k),target='Jump %d • miss reset'%i,right_m=[-42,0] if k<0 else [0,42],from_lip_m=[-1,gap+2],below_world_z_m=round(float(grade(p+gap))-1.3,3)))
for i,name in enumerate(cut_names):
 d=cutlen(i);t=yaw(cuts[i][0]);st=np.linspace(48,d-48,5);lim=[34.]+[(a+c)/2 for a,c in zip(st,st[1:])]+[d-34.]
 pt=lambda l,u=0.,h=0.:V([float(v) for v in short(i,l,u)])+V((0,0,h))
 for k,l in enumerate(st):
  point(name+' • line %d'%k,pt(l,0,.14),t);point(name+' • recover %d'%k,pt(l+5,0,.59),t,forward_speed=19)
  for e in (-1,1):
   q_=pt(l,e*(float(shortcut_width(i,l))+2.1));q_.z=max(ht(q_.x,q_.y),0)+.4;tag=name+' • catch %d.%d'%(k,e);point(tag,q_,t,target=name+' • recover %d'%k);rescue.append(dict(marker=tag,target=name+' • recover %d'%k,side=e,from_fork_m=[round(float(v),2) for v in lim[k:k+2]],outside_deck_m=[0,13],below_deck_m=.65))
 point(name+' • fork',pt(0),t,main_m=float(cuts[i][0]));point(name+' • join',pt(d),t,main_m=float(cuts[i][1]))
Path('recovery.json').write_text(json.dumps(rescue,indent=2,ensure_ascii=False)+'\n')
# ================================================================ light and sky
sun=db.lights.new('Morning sun','SUN');sun.energy=4.2;sun.angle=.03;sun.color=(1,.93,.84);o=db.objects.new('Morning sun',sun);cols[13].objects.link(o);o.rotation_euler=V((-.42,-.62,.66)).normalized().to_track_quat('Z','Y').to_euler()
w=s.world=db.worlds.new('Morning');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.78,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=3;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.resolution_x,s.render.resolution_y=1600,900
cam=db.cameras.new('start');cam.lens=24;cam.clip_end=6000;o=obj('start',cam,13,at_(-34,0,5));o.rotation_euler=(at_(20,0,3)-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
bpy.ops.outliner.orphans_purge(do_recursive=True)
for f in list(db.fonts):db.fonts.remove(f)
bpy.context.preferences.filepaths.save_version=0
tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons)
print('markers',len(cols[10].objects),'objects',len(s.objects),'triangles',sum(tri(o.data) for o in s.objects if o.type=='MESH'),'trees',cnt);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('race-drain.blend'),compress=True);print('MB',round(os.path.getsize('race-drain.blend')/1e6,1))
