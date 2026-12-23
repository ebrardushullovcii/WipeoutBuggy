"""Put the gray track into Blender with race-coast's 13 collections and marker names. Run source/route.py and source/land.py first.
python source/build.py   (bpy 5.3.1)"""
import bpy,os,sys,json,random,csv
sys.path[:0]=[os.path.abspath('source')]
from route import *
from mathutils import Matrix,Vector as V
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='Final Boarding Call | Airport to the ski valley';s.unit_settings.system='METRIC';db=bpy.data;rnd=random.Random(909)
NAMES=['01   |   Land • airport hills','02   |   Drive • road, shop floor and jet bridge','03   |   Water • none','04   |   Rock • none','05   |   Canopy • none','06   |   Understorey • none','07   |   Landmarks • buildings and planes','08   |   Flags • route furniture','09   |   Breakaways • intact at frame 1','10   |   Gameplay • forward local Y','11   |   Staging • hide for export','12   |   Neighbours • only to look at','13   |   Lenses']
cols={}
for n in NAMES:c=db.collections.new(n);s.collection.children.link(c);cols[int(n[:2])]=c
q=np.load('work/land.npz');GX,GY,H,RGB=q['x'],q['y'],q['z'].astype(float),q['rgb'].astype(float);gx0,gy0,ST=float(GX[0,0]),float(GY[0,0]),1.5
def ht(x,y):
 i=min(max((x-gx0)/ST,0),H.shape[1]-1.001);j=min(max((y-gy0)/ST,0),H.shape[0]-1.001);a,b=int(i),int(j);r,t=i-a,j-b
 return float((1-t)*(H[b,a]*(1-r)+H[b,a+1]*r)+t*(H[b+1,a]*(1-r)+H[b+1,a+1]*r))
# ---- Materials: plain painted colours, named so that the game's import finds the right parent for each
def material(n,rough=.85):
 m=db.materials.new(n);m.use_nodes=True;nt=m.node_tree;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Dye';b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;nt.links.new(v.outputs[0],b.inputs['Base Color']);return m
soil=material('Pigment • ground');dirt=material('Compressed sand • track',.9);enamel=material('Marine enamel',.6);wood=material('Salted cedar',.8)
col=lambda c:np.array(list(bytes.fromhex(c)))/255. if isinstance(c,str) else np.asarray(c,float)
def obj(n,me,c,p=(0,0,0),t=0.):o=db.objects.new(n,me);cols[c].objects.link(o);o.location=p;o.rotation_euler.z=t;return o
def mesh(n,p,f,rgb,mat,smooth=False):
 m=db.meshes.new(n);p=np.asarray(p,'f').reshape(-1,3)
 if isinstance(f,np.ndarray):
  k=f.shape[1];m.vertices.add(len(p));m.vertices.foreach_set('co',p.ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.astype('i').ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i'));m.polygons.foreach_set('use_smooth',np.full(len(f),smooth));m.update()
 else:m.from_pydata(p.tolist(),[],f);m.update()
 m.materials.append(mat);a=m.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');c=np.ones((len(p),4),'f');c[:,:3]=np.clip(rgb,0,1)**2.2;a.data.foreach_set('color',c.ravel());m.validate();return m
def quads(ny,nx):i=np.arange(ny*nx).reshape(ny,nx)[:-1,:-1].ravel();return np.stack([i,i+1,i+nx+1,i+nx],1)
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
 def slab(b,poly,z0,z1,c):
  """Flat plate with this outline, seen from above against the clock."""
  n=len(poly);b.face([(x,y,z1) for x,y in poly],c);b.face([(x,y,z0) for x,y in poly[::-1]],c)
  for i in range(n):(x,y),(u,v)=poly[i],poly[(i+1)%n];b.face([(x,y,z0),(u,v,z0),(u,v,z1),(x,y,z1)],c)
 def text(b,word,p,w,h,c,t=0.,flat=False,depth=.12):
  """The game's own font as a plate of letters, w by h metres, facing local -Y (or lying flat, read when driving along +Y)."""
  cu=db.curves.new('t','FONT');cu.body=word;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.02;cu.resolution_u=3;o=db.objects.new('t',cu);s.collection.objects.link(o);bpy.context.view_layer.update();me=db.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  P=np.array([v.co[:] for v in me.vertices]);lo,hi=P.min(0),P.max(0);P=(P-(lo+hi)/2)/np.maximum(hi-lo,1e-6);R=Matrix.Rotation(t,3,'Z')
  P=[V(p)+R@(V((a*w,e*h,g*depth)) if flat else V((a*w,-g*depth,e*h))) for a,e,g in P]
  for f in me.polygons:b.face([P[i] for i in f.vertices],c)
  db.objects.remove(o);db.curves.remove(cu);db.meshes.remove(me)
 def mesh(b,n,mat):return mesh(n,b.v,b.f,np.array(b.c),mat)
 def save(b,n,c,mat,p=(0,0,0),t=0.,solid=None):
  o=obj(n,b.mesh(n,mat),c,p,t)
  if solid is not None:o['solid']=bool(solid)
  return o
font=db.fonts.load(os.path.abspath('../screens/fonts/BowlbyOne-Regular.ttf'))
# Gray says "not finished". Orange is a ramp, teal a shortcut, near black a belt, red falls on somebody
light,gray,mid,dark,white,orange,teal,red,yellow='d9dcdf','b9bec4','8b9199','4a505a','f4f2ec','f0a257','6fc3bd','e0563f','f4c542'
yaw=lambda p:float(line(float(p))[2])-pi/2
def at_(p,u=0.,h=0.):x,y,z=cross(float(p),float(u));return V((float(x),float(y),float(z)+h))
def beside(p,u,h=0.):q=at_(p,u);q.z=ht(q.x,q.y)+h;return q
# ================================================================ 01 land
f=quads(*H.shape);z=H.ravel()[f];short_=abs(z[:,0]-z[:,2])<=abs(z[:,1]-z[:,3]);f=np.where(short_[:,None],f[:,[0,1,2,0,2,3]],f[:,[0,1,3,1,2,3]]).reshape(-1,3)
obj('Headlands • ground',mesh('Headlands • ground',np.stack([GX,GY,H],-1).reshape(-1,3),f,RGB.reshape(-1,3),soil,True),1)
k=np.r_[np.linspace(0,1,40)];E_=[(GX[0,0]+(GX[0,-1]-GX[0,0])*t,GY[0,0]) for t in k]+[(GX[0,-1],GY[0,0]+(GY[-1,0]-GY[0,0])*t) for t in k[1:]]+[(GX[0,-1]-(GX[0,-1]-GX[0,0])*t,GY[-1,0]) for t in k[1:]]+[(GX[0,0],GY[-1,0]-(GY[-1,0]-GY[0,0])*t) for t in k[1:]]
mx,my=(gx0+GX[0,-1])/2,(gy0+GY[-1,0])/2;P=[]
for d,hh in ((0,None),(260,14.),(900,30.),(1600,4.)):P+=[(x+(x-mx)/900*d*.8,y+(y-my)/300*d*.8,ht(x,y)-.05 if hh is None else hh+6*sin(i*.7)) for i,(x,y) in enumerate(E_)]
n=len(E_);obj('Hinterland • far',mesh('Hinterland • far',P,quads(4,n)[:,::-1],np.tile(col('c4cbc4'),(4*n,1)),soil,True),1)
# ================================================================ 02 road
for k,(a0,a1) in enumerate(sand):
 a=np.linspace(a0,a1,ceil(a1-a0)+1)[:,None];r=racing(a);wide=np.maximum(width(a),r+.5)
 half=np.concatenate([np.linspace(0,1,15)[1:]*(r-1.3),r-1.25,r-.95,r-.45,r+.05,r+.35,r+.35+(wide-r-.35)*np.linspace(0,1,7)[1:]],1);u=np.concatenate([-half[:,::-1],0*r,half],1);a=a+0*u;r=r+0*u;x,y,z=cross(a,u)
 c=np.zeros((*a.shape,3))+col('a4a8ae');run=a>J[3]+105;c[run]=col('8d9299')
 for p,q_ in crests:c=c+(col('f7d9a8')-c)*(.8*ease(3.2,1.2,abs(a-p))*ease(1.,.85,abs(u)/r))[...,None]                      # a pale stripe on every crest
 for p,sd in flaps:c=c+(col(orange)-c)*(.75*ease(9,7,abs(a-p))*(sd*u>.8)*ease(1.,.9,abs(u)/r))[...,None]                 # flaps
 for name,b0,b1,u0,u1,v in belts:
  on=(a>=b0)&(a<=b1)&(u>=u0)&(u<=u1);c[on]=col('50555f');way=1 if v>0 else -1;m=(u0+u1)/2;c[on&(((a*way+abs(u-m)*.9)%7)<1.7)]=col(yellow if v>0 else red)
 c[run&(abs(u)<.5)&((a%14)<8)]=col(white)
 kerb=ease(r-1.25,r-.95,abs(u))*ease(r+.35,r+.05,abs(u));c=c+(np.where((np.floor(a/2.6)%2==0)[...,None],col(orange),col(white))-c)*(.95*kerb)[...,None]
 c=c+(col('b5b0a8')-c)*(.95*ease(r-.2,r+1.4,abs(u)))[...,None]
 obj('Packed sand • %04d'%max(a0,0),mesh('Packed sand • %04d'%max(a0,0),np.stack([x,y,z],-1).reshape(-1,3),quads(*z.shape)[:,::-1],c.reshape(-1,3),dirt,True),2)
 if a0>0:                                                                # behind a gap the sheet starts a little above the ground: a strip closes the slit
  X,Y,Z=x[0],y[0],z[0];b=Shape()
  for i in range(len(X)-1):b.face([(X[i],Y[i],ht(X[i],Y[i])-.5),(X[i+1],Y[i+1],ht(X[i+1],Y[i+1])-.5),(X[i+1],Y[i+1],Z[i+1]-.01),(X[i],Y[i],Z[i]-.01)][::-1],'b5b0a8')
  b.save('Landing edge • %04d'%a0,7,soil,solid=False)
for i,(p,g,m,h,gap) in enumerate(jumps):                                 # kicks with a sloping wing on both sides
 for name,U,mat in (('Kick %d • deck'%(i+1),np.linspace(-15,15,31),wood),('Runout %d • sand'%(i+1),None,soil)):
  b=Shape();rows=np.linspace(p-20,p,41)
  for u0,u1 in (zip(U,U[1:]) if U is not None else [(k,k+1.5) for k in np.r_[np.arange(-27,-15,1.5),np.arange(15,27,1.5)]]):
   for j,(a0,a1) in enumerate(zip(rows,rows[1:])):
    P=[]
    for a,u in ((a0,u0),(a0,u1),(a1,u1),(a1,u0)):x,y,_=cross(a,u);P.append((float(x),float(y),float(ramp_z(i,a,u))))
    m_=(u0+u1)/2;arrow=((a0-p)+abs(m_)*.55)%6.7<2.3 and abs(m_)<9.5;b.face(P,(white if arrow else orange) if abs(m_)<14 else (red if j//3%2 else white) if U is not None else 'c9b79c')
  b.save(name,2,mat)
d0,d1=cutlen(0),cutlen(1)
for i,(name,d) in enumerate((('Duty Free • boardwalk',d0),('Jet Bridge • boardwalk',d1))):
 L_=np.linspace(0,d,ceil(d)+1);b=Shape();T=np.linspace(-1,1,17)
 for a,c in zip(L_,L_[1:]):
  w0,w1=(float(shortcut_width(i,k)) for k in (a,c))
  for t0,t1 in zip(T,T[1:]):
   u=(t0+t1)/2*w0;edge=abs(u)>w0-.8;tone=(orange if int(a/2)%2 else white) if edge else white if (a+abs(u)*.8)%14<1.6 and abs(u)<5 else teal if (int(a/3)+int((u+20)/3))%2 or i else '86cfca'
   b.face([[float(k) for k in short(i,l,t*w)] for l,t,w in ((a,t0,w0),(a,t1,w0),(c,t1,w1),(c,t0,w1))],tone)
 b.save(name,2,wood)
# ================================================================ 07 landmarks. The property "solid" tells the race import what stops a car
def portal(name,p,word,half=17.5,high=11.,c=gray,c2=dark,cut=None,solid=True,w=None):
 b=Shape()
 for k in (-1,1):b.box((k*half,0,high/2-1),(2.2,2.2,high+2),c)
 b.box((0,0,high+1.4),(half*2+2.4,1.6,3.4),c2)
 if word:b.text(word,(0,-.9,high+1.4),w or min(half*1.7,len(word)*2.1),2.2,white)
 q_=at_(p) if cut is None else V([float(v) for v in short(cut,p)]);return b.save(name,7,enamel,q_,yaw(p) if cut is None else yaw(cuts[cut][0]),solid)
portal('Race derby • START',4.,'CHECK-IN',19.)
b=Shape()                                                               # the check-in hall: posts, a roof high above, desks beside the road
for p in (20,34,48):
 for k in (-1,1):q_=at_(p,k*21.5);b.box((q_.x,q_.y,q_.z+5),(1.6,1.6,14),gray)
b.save('Check-in hall • posts',7,enamel,solid=True)
b=Shape();b.box((31.5,0,26.6),(47,47,.9),light)
for k in range(8):b.box((16+5*k,-25.5,15.2),(3.6,2.2,2.4),mid)
b.save('Check-in hall • roof',7,enamel,solid=False)
rx,ry,_=line(np.arange(0,L,2.));b=Shape()                                # the shop you drive through
for l in np.arange(44,d0-40,14):
 for k in (-1,1):
  w=float(shortcut_width(0,l));x,y,z=(float(v) for v in short(0,l,k*(w+4.5)));g=ht(x,y)
  if np.hypot(rx-x,ry-y).min()>21:b.box((x,y,g+7),(1.3,1.3,16),gray)
b.save('Duty Free • posts',7,enamel,solid=True)
b=Shape();m=V([float(v) for v in short(0,d0/2)]);b.box((m.x,m.y,m.z+11.5),(d0-78,24,1.),light);b.box((m.x-d0/2+40,m.y,m.z+13.8),(1.,20,3.6),dark);b.text('DUTY FREE',(m.x-d0/2+39.4,m.y,m.z+13.8),16,2.4,white,-pi/2)
for l in np.arange(50,d0-44,7):
 for k in (-1,1):
  w=float(shortcut_width(0,l));x,y,_=(float(v) for v in short(0,l,k*(w+7.5)))
  if np.hypot(rx-x,ry-y).min()>19:b.box((x,y,ht(x,y)+1.6),(5,1.6,3.6),[light,gray,mid][int(l)%3])
b.save('Duty Free • roof and shelves',7,enamel,solid=False)
b=Shape();q_=beside(at(7)+30,-62);b.tube((0,0,-3),(0,0,34),4.2,gray,12,3.2);b.tube((0,0,34),(0,0,41),5.5,light,12,7.5);b.box((1,0,45),(10,5,7),orange);b.tube((-1,0,48.5),(3,0,48.5),.5,dark,6);b.save('Control tower',7,enamel,q_,.4,True)   # with the suitcase stuck on top
for n_,(p,_) in enumerate(flaps):
 if n_%2==0:portal('Baggage sorter • gantry %d'%(n_//2+1),p,['LEFT BAGS','RIGHT BAGS','LOST BAGS'][n_//2],19.,10.)
x0,y0,t0=line(at(9));cx,cy=float(x0)-50*sin(float(t0)),float(y0)+50*cos(float(t0));cz=ht(cx,cy);b=Shape()              # the carousel in the middle of the loop, low enough to see across
b.tube((0,0,-.4),(0,0,1.4),17,mid,28,11);b.tube((0,0,1.4),(0,0,5.5),6,light,16,2.5);b.save('Baggage carousel',7,enamel,(cx,cy,cz),0,True);b=Shape()
for k in range(11):a_=k*tau/11;b.box((11*cos(a_),11*sin(a_),2.6),(3.4,1.6,2.4),[orange,teal,gray,red][k%4],a_+pi/2);b.box((11*cos(a_),11*sin(a_),4.),(1.,.3,.5),dark,a_+pi/2)
b.save('Baggage carousel • bags',7,enamel,(cx,cy,cz),0,False)
def jet(b,s_=1.,body=light,wing=gray,gear=True):
 """A plain plane, nose to +Y, middle at 0. 46 m long and wide at size 1."""
 Y=[-23,-14,-6,10,17,21.5,23];R_=[.6,2.4,3.,3.,2.7,1.5,.3];Z=[5.8,5.,4.6,4.6,4.5,4.2,4.1]
 for i in range(6):b.tube((0,Y[i]*s_,Z[i]*s_),(0,Y[i+1]*s_,Z[i+1]*s_),R_[i]*s_,body,14,R_[i+1]*s_,i in(0,5))
 w=lambda P,z0,z1,c:b.slab([(x*s_,y*s_) for x,y in P],z0*s_,z1*s_,c)
 w([(-23,-6),(-22.5,-9),(0,-3),(22.5,-9),(23,-6),(0,8)],3.4,3.9,wing);w([(-9,-21),(-9,-23),(0,-20),(9,-23),(9,-21),(0,-15)],5.9,6.3,wing)
 b.face([(0.3*s_,-23*s_,6*s_),(0.3*s_,-14*s_,6.8*s_),(0.3*s_,-20*s_,14*s_),(0.3*s_,-24*s_,14*s_)],orange);b.face([(-.3*s_,-24*s_,14*s_),(-.3*s_,-20*s_,14*s_),(-.3*s_,-14*s_,6.8*s_),(-.3*s_,-23*s_,6*s_)],orange)
 for k in (-1,1):b.tube((k*9*s_,-3*s_,2.6*s_),(k*9*s_,3*s_,2.6*s_),1.2*s_,mid,10)
 if gear:
  for x,y in ((-3,-3),(3,-3),(0,15)):b.tube((x*s_,y*s_,0),(x*s_,y*s_,3*s_),.5*s_,dark,6)
b=Shape();jet(b);parked=b.mesh('Parked plane',enamel)
for p,u,t in ((190,52,.6),(300,60,2.),(at(8)+60,60,.4),(at(8)+110,-66,-.6),(at(14)+66,-62,1.2),(J[3]+190,-58,.3),(J[3]+260,62,-.4),(J[3]+330,-60,.3)):o=obj('Parked plane',parked,7,beside(p,u),yaw(p)+t);o['solid']=True
b=Shape();jet(b,.95,gear=False);q_=at_(J[2]+8,0);q_.z=float(grade(J[2]+16))-8.2;b.save('Plane in the ditch',7,enamel,q_,yaw(J[2]+8)-pi/2,False)     # you fly over it
# ---- The jet bridge: walls that grow out of the floor and ribs overhead
b=Shape();r0,r1=52.,d1-52.
def shell(l):
 w=float(shortcut_width(1,l));k=float(ease(r0,r0+22,l)*ease(r1,r1-22,l));base=float(deck(1,l,0));edge=float(deck(1,l,w))
 return [(w-.05,edge-.03),(w+.45+.35*k,edge+.1+1.3*k),(w+.55+.5*k,edge+.15+2.9*k),(w+1.15+.5*k,edge+.1+2.9*k),(w+1.6,edge-.4),(w-.6,base-1.3)]
LL=np.linspace(r0,r1,44)
for i,(a0,a1) in enumerate(zip(LL,LL[1:])):
 p,q_=shell(a0),shell(a1)
 for k in (-1,1):
  for j in range(5):P=[(*[float(v) for v in short(1,l,k*u)[:2]],z) for l,(u,z) in ((a0,p[j]),(a1,q_[j]),(a1,q_[j+1]),(a0,p[j+1]))];b.face(P if k>0 else P[::-1],[teal,teal,white,gray,gray][j])
b.save('Jet Bridge • walls',7,enamel,solid=True);b=Shape()
for l in np.arange(70,d1-60,17.5):
 P=[]
 for k in range(13):a=pi*k/12;u=8.2*cos(a);P.append(V((*[float(v) for v in short(1,l,u)[:2]],float(deck(1,l,0))+1.8+7.4*sin(a))))
 for p,q_ in zip(P,P[1:]):b.tube(p,q_,.42,light,8)
b.save('Jet Bridge • ribs',7,enamel,solid=False)
# ---- The containers you can drop, on a crossing of their own
b=Shape()
for k in (-1,1):b.box((k*21.4,0,4.5),(1.6,2.4,17),gray)
b.save('tmp',11,enamel);trestle=db.objects['tmp'].data;trestle.name='Breakaway • trestle';db.objects.remove(db.objects['tmp'])
b=Shape();b.box((0,0,12.6),(44.5,1.4,1.2),dark)
for k in (-1,1):b.tube((k*5,0,10.6),(k*5,0,12.2),.25,dark,6)
beam=b.mesh('Breakaway • beam',enamel)
b=Shape();b.box((0,0,1.6),(14.4,3.4,3.2),red);b.text('HEAVY',(0,-1.75,1.7),8,1.9,white)
for x in (-6.4,6.4):b.box((x,0,1.6),(.7,3.6,3.4),dark)
span=b.mesh('Breakaway • cargo span',enamel)
for j,p in enumerate(bridges,1):
 o=obj('Breakaway • trestle',trestle,7,at_(p),yaw(p));o['solid']=True;o=obj('Breakaway • beam',beam,7,at_(p),yaw(p));o['solid']=False
 obj('DROP %d • cargo span'%j,span,9,at_(p,0,7.5),yaw(p))
# ---- Flight 10. Its tail is the finish line. It stands behind the last line here, and PLANE is where it waits in the race
HOLD,FLOOR,RAMP=46.,2.,14.                                              # end of the hold, height of its floor, length of the ramp, in metres from the tail
def flight():
 floor=Shape();hw=lambda y:10.-3.2*float(ease(0,RAMP,y));fz=lambda y:.03+(FLOOR-.03)*min(y/RAMP,1.)
 Y=list(np.linspace(0,RAMP,9))+list(np.linspace(RAMP,HOLD,9))[1:]
 for a,c in zip(Y,Y[1:]):
  for k in range(8):
   t0,t1=-1+k/4,-1+(k+1)/4;floor.face([(t0*hw(a),a,fz(a)),(t1*hw(a),a,fz(a)),(t1*hw(c),c,fz(c)),(t0*hw(c),c,fz(c))],(orange if (int(a/3.5)+k)%2 else white) if a<RAMP else teal if k in(3,4) else gray)
 for a,c in zip(Y,Y[1:]):                                               # sides that lean outward and guide a car in
  for k in (-1,1):
   e=lambda y:min(3.,.25+y*.22);P=[(k*hw(a),a,fz(a)),(k*hw(c),c,fz(c)),(k*(hw(c)+.8),c,fz(c)+e(c)),(k*(hw(a)+.8),a,fz(a)+e(a))];floor.face(P if k<0 else P[::-1],light)
 floor.face([(-6.8,HOLD,FLOOR),(6.8,HOLD,FLOOR),(6.8,HOLD+1,9),(-6.8,HOLD+1,9)],orange)       # the net at the end
 hull=Shape();n=20;R_=lambda y:9.*(1 if y<44 else max(0.,1-((y-44)/20.)**2.4)**.5)
 def ring(y):
  o=[];r=max(R_(y),.4)
  for i in range(n):a=-pi/2+tau*(i+.5)/n;o.append((r*cos(a)*.98,y,max(9.+r*sin(a)-(9-r)*.25,1.1)))
  return o
 Ys=[14,24,34,44,50,55,59,62,63.6];Q=[ring(y) for y in Ys];I=[[(x*.985,y,9+(z-9)*.985) for x,y,z in r] for r in Q]       # the inside sits a little further in, or the two would flicker
 for p,q_,a,c in zip(Q,Q[1:],I,I[1:]):
  for i in range(n):
   k=(i+1)%n;hull.face([p[i],p[k],q_[k],q_[i]],light);hull.face([c[i],c[k],a[k],a[i]],mid)       # you see it from inside, too
 hull.face([(7,14,14.6),(-7,14,14.6),(-3,-3,17.6),(3,-3,17.6)],light);hull.face([(3,-3,17.7),(-3,-3,17.7),(-7,14,18),(7,14,18)],light)       # the open back door, folded up
 for k in (-1,1):hull.face([(k*7,14,14.6),(k*3,-3,17.6),(k*3,-3,17.7),(k*7,14,18)],light);hull.face([(k*7,14,18),(k*3,-3,17.7),(k*3,-3,17.6),(k*7,14,14.6)],light)
 hull.slab([(-31,22),(-30,17),(-8,26),(-8,42)],7.,7.9,gray);hull.slab([(8,26),(30,17),(31,22),(8,42)],7.,7.9,gray)
 hull.slab([(-15,3),(-14.5,-1),(0,6),(14.5,-1),(15,3),(0,13)],18.4,19.,gray)
 for k in (-1,1):
  hull.tube((k*18,24,5.2),(k*18,35,5.2),2.4,mid,14);hull.face([(k*.5,-2,18),(k*.5,13,18),(k*.5,4,29),(k*.5,-2,29)][::k],orange)
  for y in (24,34):hull.tube((k*7.6,y,1.),(k*8.6,y,1.),1.,dark,12)
 hull.tube((-.7,54,1.),(.7,54,1.),1.,dark,12);hull.box((0,54,2.4),(.8,.8,3),dark)
 hull.box((0,-3,18.7),(9,.3,2.2),dark);hull.text('FLIGHT 10',(0,-3.2,18.7),7.6,1.3,white);hull.box((0,HOLD-1,9.6),(11.6,.3,2.8),dark);hull.text('THIS ONE GOES SKIING',(0,HOLD-1.2,9.6),10.6,1.1,white)
 return floor.mesh('Flight 10 • floor',enamel),hull.mesh('Flight 10 • hull',enamel)
fl,hu=flight();PARK=L+4.
for n_,me,so in (('Flight 10 • floor',fl,True),('Flight 10 • hull',hu,False)):o=obj(n_,me,7,at_(PARK),yaw(PARK));o['solid']=so;o['waits_at_m']=PLANE;o['tail_is_finish']=True
np.savez('work/plane.npz',tri=np.array([[fl.vertices[i].co[:] for i in t.vertices] for t in (fl.calc_loop_triangles(),fl.loop_triangles)[1]]))
# ================================================================ 08 route furniture, all drive-through
b=Shape()
for z0,z1,r_,c in ((-.5,.35,.13,dark),(.35,.7,.14,white),(.7,1.05,.14,orange),(1.05,1.35,.14,white)):b.tube((0,0,z0),(0,0,z1),r_,c,8)
post=b.mesh('PASS_Post',enamel);b=Shape();b.tube((0,0,-.4),(0,0,6.),.1,dark,7);b.face([(0,0,5.9),(0,0,3.2),(2.2,0,4.1),(2.4,0,5.4)],orange);b.face([(0,.02,5.9),(2.4,.02,5.4),(2.2,.02,4.1),(0,.02,3.2)],orange);flag=b.mesh('Sail 0',enamel)
b=Shape();b.tube((0,0,-.4),(0,0,.5),.3,dark,8);b.tube((0,0,.5),(0,0,1.),.34,yellow,8,.1);lamp=b.mesh('Runway light',enamel)
def on_cut(x,y):
 for i,(a0,_) in enumerate(cuts):
  x0,y0,t0=line(a0);l=(x-x0)*cos(t0)+(y-y0)*sin(t0);u=(x-x0)*sin(t0)-(y-y0)*cos(t0)
  if -8<l<cutlen(i)+8 and abs(u)<float(shortcut_width(i,min(max(l,0),cutlen(i))))+2:return True
 return False
for a in np.arange(-24,L+28,9.):
 if any(p-1<a<p+j[4]+2 for j in jumps for p in (j[0],)):continue
 for k in (-1,1):
  q_=at_(a,k*(float(racing(a))+.8))
  if not on_cut(q_.x,q_.y):obj('PASS_Post' if a<J[3]+110 else 'Runway light',post if a<J[3]+110 else lamp,8,q_,yaw(a))
for i,(p,g,m,h,gap) in enumerate(jumps):
 for k in (-1,1):
  for l in (-19,-10,-1.5):q_=at_(p+l,k*15.5);q_.z=float(ramp_z(i,p+l,k*15.5));obj('Sail 0',flag,8,q_,yaw(p)+pi*(k<0))
  for l in (gap+3,gap+15):obj('Sail 0',flag,8,at_(p+l,k*(float(racing(p+l))+.85)),yaw(p)+pi*(k<0))
def board(word,p,u,turn=0.,w=9.,h=2.4,c=dark,up=4.4,t2=None):
 """Sign beside the road, read from the car."""
 b=Shape()
 for k in (-1,1):b.tube((k*w*.36,.3,-2),(k*w*.36,.3,up),.2,mid,8)
 b.box((0,0,up),(w,.3,h),c);b.text(word,(0,-.16,up+(h*.18 if t2 else 0)),w*.86,h*(.4 if t2 else .55),white)
 if t2:b.text(t2,(0,-.16,up-h*.27),w*.7,h*.24,yellow)
 b.save('Course sign',8,enamel,beside(p,u),yaw(p)+turn)
board('DUTY FREE',98,17,.12,9,2.6,teal,4.2,'STRAIGHT ON. SOLD OUT');board('JET BRIDGE',cuts[1][0]-13,-17,-.12,9,2.6,teal,4.2,'STAFF ONLY. YOU ARE STAFF NOW')
board('NO LIQUIDS',J[0]-34,18,0,8,2.6,dark,4.4,'DROP THEM IN THE DITCH');board('OVERSIZE BAGGAGE',J[1]-36,18,0,11,2.6,dark,4.4,'THAT MEANS YOU');board('MIND THE PLANE',J[2]-32,18,0,9,2.6,dark);board('ALL FLIGHTS',J[3]-34,-18,0,9,2.6,dark,4.4,'DOWN THERE')
board('WRONG WAY',belts[3][1]-12,18,0,9,2.6,red);board('RUNWAY 2',J[3]+112,20,0,9,2.6,dark,4.4,'MIND THE BUMPS');board('YOUR PLANE IS LEAVING',CALL-14,-20,0,14,2.8,red,4.6,'NO REALLY');board('LAST CALL',LAST,21,0,10,3.,red,4.6);board('TOO LATE',L-2,21,0,8,2.4,dark)
def stripe(name,p,c1,c2):
 b=Shape();w=float(racing(p));n_=int(w*2/1.5)
 for i in range(n_):
  for j in range(2):u=-w+i*2*w/n_;P=[tuple(at_(p+j+a,u+e,.06)) for a,e in ((0,0),(0,2*w/n_),(1,2*w/n_),(1,0))];b.face(P,c1 if (i+j)%2 else c2)
 b.save(name,8,enamel)
stripe('Line • START',0.,dark,white);stripe('Line • FINISH',L,dark,white);stripe('Line • CALL',CALL,red,white);stripe('Line • LAST CALL',LAST,red,white)
# ================================================================ 12 in the distance
b=Shape()
for x,y,w,h_ in ((300,420,180,26),(700,470,120,40),(1200,430,240,22),(1700,480,150,34),(500,-560,220,24),(1050,-600,160,44),(1600,-560,260,20)):b.box((x,y,h_/2),(w,60,h_+20),gray)
for j in range(24):a=tau*j/24;b.tube((1030+cos(a)*2300,-45+sin(a)*1900,-20),(1030+cos(a)*2300,-45+sin(a)*1900,150+90*sin(j*4)**2),330,'c9ced6',8,60)
b.save('Rim',12,enamel)
# ================================================================ 10 markers, named as on race-coast
def point(tag,p,t,**kw):
 o=obj(tag,None,10,p,t);o.empty_display_type='ARROWS';o.empty_display_size=1.26
 for k,v in kw.items():o[k]=v
 return o
def marker(tag,p,u=0.,h=.06,**kw):return point(tag,at_(p,u,h),yaw(p),station_m=float(p),**kw)
def free_lane(p,before=36,after=7):return not any(j[0]-before<p<j[0]+j[4]+after for j in jumps)
CP=[0,86,370,460,560,700,800,930,1055,1149,1240,1318,1606,1710,1800,1885,2010,CALL-10,PLANE+20,LAST-60,L]
for i,p in enumerate(CP):marker('CP %02d'%i,p,clear_half_width=float(max(14,width(p))),order=i)
for i,p in enumerate(np.arange(-20,L+14,10)):
 if not any(j[0]-21<p<j[0]+j[4]+10 for j in jumps):marker('Line %03d'%i,p)
RESET=[p for p in [-10,40,86,122,176,232,290,336,372,416,446,520,556,596,640,680,730,774,808,890,940,985,1030,1080,1125,1165,1215,1260,1310,1350,1400,1450,1500,1550,1598,1668,1710,1752,1810,1850,1876,1956,2010,2060,2110,2160,2210,2260,2310,2360,2410] if free_lane(p)]
for i,p in enumerate(RESET):marker('Reset %02d'%i,p,0,.42)
ITEM=[44,232,400,560,664,960,1056,1190,1290,1450,1710,1846,2020,CALL-34]
for j,p in enumerate(ITEM):
 for i,u in enumerate([-5.4,-1.8,1.8,5.4]):marker('Item %02d.%d'%(j,i),p,u,1)
for j,p in enumerate([-3,-10,-17,-24]):
 for i,u in enumerate([-3.5,3.5]):marker('Grid %02d'%(2*j+i+1),p,u)
for i,(p,g,m,h,gap) in enumerate(jumps,1):
 marker('Jump %d • lip'%i,p,gap_m=float(gap));marker('Jump %d • catch'%i,p+gap);marker('Jump %d • miss reset'%i,p+gap+7,0,.63,forward_speed=21)
 for k in (-1,1):q_=at_(p+gap*.56,k*4.6);q_.z=ht(q_.x,q_.y)+.4;point('Jump %d • catch volume %d'%(i,k),q_,yaw(p),target='Jump %d • miss reset'%i)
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
   q_=pt(l,e*(float(shortcut_width(i,l))+2.1));q_.z=ht(q_.x,q_.y)+.4;tag=name+' • catch %d.%d'%(k,e);point(tag,q_,t,target=name+' • recover %d'%k);rescue.append(dict(marker=tag,target=name+' • recover %d'%k,side=e,from_fork_m=[round(float(v),2) for v in lim[k:k+2]],outside_deck_m=[0,13],below_deck_m=.65))
 point(name+' • fork',pt(0),t,main_m=float(cuts[i][0]));point(name+' • join',pt(d),t,main_m=float(cuts[i][1]))
# New on this track: the plane and the belts
marker('Plane • call',CALL);marker('Plane • waits',PLANE,roll_mps=ROLL,start_mps2=GO);marker('Plane • last call',LAST,lift_mps2=LIFT,door_seconds=float(DOOR));marker('Plane • parked',PARK)
rows=[]
for j,(name,b0,b1,u0,u1,v) in enumerate(belts,1):marker('Belt %d'%j,b0,(u0+u1)/2,.06,to_m=float(b1),left_m=u0,right_m=u1,speed_mps=v);rows.append(['FinalBoardingCall','Belt',name,'','','','',round(u1-u0,1),'',round(b0,1),round(b1,1),round((u0+u1)/2,1),v])
os.makedirs('data',exist_ok=True)
with open('data/map_zones.csv','w',newline='') as f_:w_=csv.writer(f_,lineterminator='\n');w_.writerow('Map,Kind,Name,X,Y,ToX,ToY,Width,Road,FromM,ToM,SideM,Speed'.split(','));w_.writerows(rows)
Path('recovery.json').write_text(json.dumps(rescue,indent=1,ensure_ascii=False)+'\n')
# ================================================================ light and sky
sun=db.lights.new('Sun','SUN');sun.energy=3.6;sun.angle=.05;sun.color=(1,.94,.86);o=db.objects.new('Sun',sun);cols[13].objects.link(o);o.rotation_euler=V((-.42,-.62,.66)).normalized().to_track_quat('Z','Y').to_euler()
w=s.world=db.worlds.new('Plain sky');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.60,.71,.82,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=3;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.resolution_x,s.render.resolution_y=1600,900
cam=db.cameras.new('start');cam.lens=24;cam.clip_end=6000;o=obj('start',cam,13,at_(-34,0,5));o.rotation_euler=(at_(20,0,3)-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
bpy.ops.outliner.orphans_purge(do_recursive=True)
for f_ in list(db.fonts):db.fonts.remove(f_)
bpy.context.preferences.filepaths.save_version=0
tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons)
print('markers',len(cols[10].objects),'objects',len(s.objects),'triangles',sum(tri(o.data) for o in s.objects if o.type=='MESH'));bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('race-airport.blend'),compress=True);print('MB',round(os.path.getsize('race-airport.blend')/1e6,1))
