"""What all the pieces of Down the Drain's finished look share: the tools of the dam and of Pipe Dream, the road, and the ground of the plain race.

Metres, Z up. A piece is a mesh with painted points (Dye), no pictures. Pieces beside the road stand in a frame of their own: +Y the way the cars go, +X to their right.
Pieces that follow the road or the ground are in the race's own coordinates, with the origin at 0."""
import importlib.util,os,sys
RACE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
sys.path[:0]=[os.path.join(RACE,'source'),os.path.join(RACE,'../race-canyon/pieces')]
from race_kit import *
import route as R
HERE=os.path.join(RACE,'look')
KINDS.update(jet=('Drain • jets',0,.15,.12),cloud=('Drain • clouds',0,1.,.22),water=('Flood • moving water',0,.12,.06))
FOAM,TIDE,DEEP,SUNNY='f2fbfa','2fa3b4','17708f','7fd0cf'                 # the flood: foam, its colour, where it is deep, where the sun shines through
STREAM=(-35.,7.,4.4,2.7)                                               # beside the start, as in source/land.py: middle, half width, depth of its bed and of its water
PLANK=['d9a26a','c98048','e2b27c','b8743f']
WET=['8fa09f','a3b4bb','7f939c']
ease=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))

# ---- Where things are
def ground():
 """The plain race's ground as heights: x, y, z. Read once from race-drain.blend."""
 if not _g:
  had=set(bpy.data.materials)
  with bpy.data.libraries.load(os.path.join(RACE,'race-drain.blend')) as (a,b):b.meshes=['Headlands • ground']
  me=b.meshes[0];c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);c=c.reshape(-1,3);gx,gy=np.unique(c[:,0].round(3)),np.unique(c[:,1].round(3));_g[:]=[gx,gy,c[:,2].reshape(len(gy),len(gx)).astype(float)]
  bpy.data.meshes.remove(me)
  for m in set(bpy.data.materials)-had:bpy.data.materials.remove(m)
 return _g
_g=[]
def ht(x,y):
 """Height of the ground, on its own triangles, for one place or many."""
 gx,gy,H=ground();d=gx[1]-gx[0];x,y=np.asarray(x,float),np.asarray(y,float);i=np.clip((x-gx[0])/d,0,len(gx)-1.001);j=np.clip((y-gy[0])/d,0,len(gy)-1.001);a,b=i.astype(int),j.astype(int);r,t=i-a,j-b
 p,q,s,u=H[b,a],H[b,a+1],H[b+1,a+1],H[b+1,a];one=np.abs(p-s)<=np.abs(q-u)
 return np.where(one,np.where(r>=t,p+(q-p)*r+(s-q)*t,p+(s-u)*r+(u-p)*t),np.where(r+t<=1,p+(q-p)*r+(u-p)*t,s+(u-s)*(1-r)+(q-s)*(1-t)))
def on(a,u=0.,h=0.):
 """A point on the road's own surface: metres from the start, metres to the right, metres up."""
 x,y,z=R.cross(float(a),float(u));return V((float(x),float(y),float(z)+h))
def yaw(a):return float(R.line(float(a))[2])-pi/2
def stand(a,u=0.,h=0.,turn=0.,low=False):
 """A frame beside or on the road. low: on the ground instead of on the road's surface."""
 p=on(a,u)
 if low:p.z=float(ht(p.x,p.y))
 return Matrix.Translation(p+Z*h)@rot('Z',degrees(yaw(a))+turn)
_way=[]
def way():
 """Every place a car should drive: the road and both shortcuts, with half widths, heights and stations."""
 if not _way:
  from scipy.spatial import cKDTree
  S=np.arange(-46,R.L+60,1.);x,y,_=R.line(S);P=list(np.c_[x,y]);W=list(R.shoulder(S)+0*S);H=list(R.grade(S));T=list(S)
  for k in (0,1):
   l=np.arange(0,R.cutlen(k),1.);a,c,z=R.short(k,l);P+=list(np.c_[a,c]);W+=list(R.shortcut_width(k,l)+0*l);H+=list(z);T+=list(R.cuts[k][0]+l)
  P=np.array(P,float);_way[:]=[P,np.array(W,float),np.array(H,float),np.array(T,float),cKDTree(P)]
 return _way
def beside(x,y):
 """Metres from the edge of the nearest road, and that road's station and height."""
 P,W,H,T,tree=way();d,i=tree.query(np.stack([np.asarray(x,float),np.asarray(y,float)],-1),k=12);e=d-W[i];j=e.argmin(-1)[...,None];i=np.take_along_axis(i,j,-1)[...,0];return np.take_along_axis(e,j,-1)[...,0],T[i],H[i]

def spot(a,side,clear,turn=0.,lift=0.,sink=0.):
 """A place on the bank, `clear` metres from the edge of the nearest road."""
 for u in np.arange(12,130,.5):
  p=on(a,side*u)
  if beside(p.x,p.y)[0]>=clear:break
 return stand(a,side*u,lift-sink,turn,True)

# ---- Building and saving
def theirs(path,name):
 """The script of a finished piece, for the parts it can lend."""
 s=importlib.util.spec_from_file_location(name,os.path.join(RACE,path));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
PIECES={}
def piece(name,coll='08',frames=None,takes='',solid=0):
 """Registers a function that returns {paint: Batch}, or a whole mesh. frames: where it stands, one or several times; without them it is in the race's own coordinates.
 takes='mesh': it stands wherever the plain mesh with this name stands. takes='object': only in the place of the plain thing with this name."""
 def wrap(f):PIECES[name]=dict(make=f,coll=coll,frames=frames or [Matrix()],takes=takes,solid=solid);return f
 return wrap
def uv(me,name,put):
 """A layer of coordinates from a value per point."""
 l=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',l);me.uv_layers.new(name=name).data.foreach_set('uv',np.asarray(put,'f')[l].ravel())
def sheet(name,P,F,C,kind,U=None,foam=None):
 """A big smooth surface from arrays: points, faces, colours (0 to 1) per point. U: metres to the right and along the water, foam: how white, and how fast it drifts sideways."""
 me=bpy.data.meshes.new(name);P,F=np.asarray(P,'f'),np.asarray(F,'i');k=F.shape[1];me.vertices.add(len(P));me.vertices.foreach_set('co',P.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype='i'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update()
 me.materials.append(material(kind));a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');c=np.ones((len(P),4),'f');c[:,:3]=np.clip(C,0,1)**2.2;a.data.foreach_set('color',c.ravel());me.color_attributes.active_color=a
 if U is not None:uv(me,'UVMap',U);uv(me,'Foam',foam)
 me.validate();return me
def grid(ny,nx):i=np.arange(ny*nx).reshape(ny,nx)[:-1,:-1].ravel();return np.stack([i,i+1,i+nx+1,i+nx],1)
def paints(c,*steps):
 """Layers of paint for many points: (colour, how much) one after the other over a first colour."""
 C=np.broadcast_to(rgb(c),(*np.broadcast_shapes(*[np.shape(k) for _,k in steps]),3)).copy()
 for q,k in steps:C+=np.clip(np.asarray(k,float),0,1)[...,None]*(rgb(q)-C)
 return C
_noise={}
def cloud(x,y,size,seed=1):
 """Soft patches, about -1 to 1, that are `size` metres wide."""
 from scipy.ndimage import map_coordinates,gaussian_filter
 if seed not in _noise:n=gaussian_filter(np.random.default_rng(seed).normal(size=(256,256)),1.6,mode='wrap');_noise[seed]=n/n.std()/1.6
 return map_coordinates(_noise[seed],[np.asarray(y,float)/size*3.5%256,np.asarray(x,float)/size*3.5%256],order=1,mode='grid-wrap')
# ---- Shapes that several places use
def corrugated(b,M,l,w,h,col,doors=True,pitch=.62):
 """A shipping container with ribs: middle in M, l along X. The ribs only stand 6 cm out."""
 c=worn(col,.18,.5,.12);hi=worn(light(col,.14),.1,.5,.1);lo=worn(dark(col,.2),.25,.5,.1);e=.16
 for x in (-1,1):
  for y in (-1,1):b.box((x*(l/2-e/2),y*(w/2-e/2),0),(e,e,h),lo,M,.02)
  for z in (-1,1):b.box((x*(l/2-e/2),0,z*(h/2-e/2)),(e,w,e),lo,M,.02)
 for y in (-1,1):
  for z in (-1,1):b.box((0,y*(w/2-e/2),z*(h/2-e/2)),(l,e,e),lo,M,.02)
 n=int((l-2*e)/pitch);xs=[];ds=[]
 for i in range(n):x0=-l/2+e+(l-2*e)*i/n;k=(l-2*e)/n;xs+=[x0,x0+k*.3,x0+k*.5,x0+k*.8];ds+=[0,0,1,1]
 xs.append(l/2-e);ds.append(0);m=len(xs);cols=[(c,lo,hi,lo)[i%4] for i in range(m-1)]
 for s in (-1,1):b.add([(x,s*(w/2-.10+.07*d),z) for z in (-h/2+e,h/2-e) for x,d in zip(xs,ds)],[[i,i+1,m+i+1,m+i][::-s] for i in range(m-1)],cols,False,M,.01)
 b.add([(x,y,h/2-.1+.05*d) for y in (-w/2+e,w/2-e) for x,d in zip(xs,ds)],[[i,i+1,m+i+1,m+i] for i in range(m-1)],cols,False,M,.01)
 for s in (-1,1):
  F=M@face((s*(l/2-.08),0,0),(0,s,0),Z);quad(b,F,-w/2+e,w/2-e,-h/2+e,h/2-e,0,c)
  if doors:
   quad(b,F,-.03,.03,-h/2+e,h/2-e,.02,NIGHT)
   for u in (-.75,-.3,.3,.75):b.tube([F@V((u*w/2.44,-h/2+e,.06)),F@V((u*w/2.44,h/2-e,.06))],.035,5,'c9d2d4')
