"""Measures the finished pieces against the plain shapes they replace.  python source/check.py [folder for the GLB test]"""
import bpy,os,sys,tempfile,numpy as np
from math import cos,sin
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));PIECES=os.path.dirname(HERE);RACE=os.path.normpath(os.path.join(PIECES,'..','..'));sys.path[:0]=[HERE,os.path.join(RACE,'source')]
from place import FILES
bad=[]
def need(ok,what):
 print('ok     ' if ok else 'PROBLEM',what)
 if not ok:bad.append(what)
bpy.ops.wm.read_factory_settings(use_empty=True)
SAME=['Breakaway • cargo span','Breakaway • trestle','Open Pipe • boardwalk','Open Pipe • quay','Rock arch • bridge','Rock arch • rim']
with bpy.data.libraries.load(os.path.join(RACE,'race-canyon.blend')) as (a,b):b.meshes=[n for n in a.meshes if n in SAME or n.startswith(('Water main','Leak','Open Pipe','Kick 1','Kick 2','Kick 3','Pool Roofs','Timber face 0','Timber face 1','Timber face 2','Ironstone','Sail'))]
plain={m.name:m for m in b.meshes};[setattr(m,'name','plain '+n) for n,m in plain.items()]
new={}
for f in FILES:
 with bpy.data.libraries.load(os.path.join(PIECES,f)) as (a,b):b.objects=a.objects
 for o in b.objects:bpy.context.scene.collection.objects.link(o);new[o.name]=o
co=lambda m:np.array([v.co for v in m.vertices]);tree=lambda m:BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices for p in m.polygons])
OTHER={'Leak • curtain 1':'Leak • falls 1'}                                # finished under another name. pieces/place.py takes the plain one out, see GONE there
gone=[n for n in plain if OTHER.get(n,n) not in new];need(not gone,'every plain mesh has a finished one with the same name'+(' - missing: '+', '.join(gone) if gone else ''))
def far(points,t):return np.array([t.find_nearest(V(p))[3] for p in points])
for n in ('Open Pipe • boardwalk','Open Pipe • quay','Kick 1 • deck','Kick 2 • deck','Kick 3 • deck','Pool Roofs • boardwalk'):                # both ways: nothing sticks out, nothing is missing
 A,B=new[n].data,plain[n];d=far(co(A),tree(B)).max();e=far(co(B),tree(A)).max();need(max(d,e)<.02,'%s: at most %.1f mm from the plain surface'%(n,1000*max(d,e)))
for n,more in (('Breakaway • cargo span',.25),('Breakaway • trestle',.2)):
 a,b=co(new[n].data),co(plain[n]);g=np.maximum(b.min(0)-a.min(0),a.max(0)-b.max(0)).round(2);need(g.max()<=more,'%s: size %s, plain %s, at most %.2f m bigger on a side'%(n,(a.max(0)-a.min(0)).round(1),(b.max(0)-b.min(0)).round(1),max(g.max(),0)))
for i in range(4):                                                      # loose rocks: from above and from eight sides, never further out than the plain ones
 n='Ironstone %d'%i;a,b=co(new[n].data),co(plain[n]);need(all((a@np.array([cos(w),sin(w),0])).max()<=(b@np.array([cos(w),sin(w),0])).max()+.03 for w in np.arange(0,6.28,.785)) and abs(a[:,2].max()-b[:,2].max())<.05,'%s: nowhere wider than the plain one, and as high'%n)
import route as R
for n in ('Rock arch • bridge','Rock arch • rim'):
 T=tree(new[n].data),tree(plain[n]);hi=[];lo=[]
 for v in np.arange(-44,44.1,.5):
  for u in np.arange(-12.4,12.5,.8):
   x,y,_=R.cross(R.over+v,u);z=float(R.grade(R.over+v));r=[t.ray_cast(V((x,y,z+30)),V((0,0,-1)))[0] for t in T];q=[t.ray_cast(V((x,y,z-20)),V((0,0,1)))[0] for t in T]
   if r[0] and r[1]:hi.append(r[0].z-r[1].z)
   if q[0] and q[1]:lo.append(q[0].z-q[1].z)
 if 'rim' in n:need(max(hi)<.05,'%s: top at most %.2f m above the plain one'%(n,max(hi)))
 else:
  gap=[];air=[]
  for v in np.arange(-44,44.1,.5):
   for u in np.arange(-10.4,10.5,.8):
    x,y,_=R.cross(R.over+v,u);z=float(R.surface(R.over+v,u));q=T[0].ray_cast(V((x,y,z+9)),V((0,0,-1)))[0];gap.append(z-q.z if q else 9.)
   if abs(v)<30:
    for u in np.arange(-15,15.1,1.):x,y,z=(float(k) for k in R.cross(R.under+v,u));q=T[0].ray_cast(V((x,y,z)),V((0,0,1)));air.append(q[3] if q[0] else 99.)
  need(min(gap)>.3,'%s: always at least %.2f m under the road that lies on it'%(n,min(gap)));need(min(air)>9,'%s: at least %.1f m of air over the road below'%(n,min(air)))
# trim must leave the air over the roads free
S=np.arange(-20,R.L,.5);X_,Y_,H_=R.line(S);from scipy.spatial import cKDTree;K=cKDTree(np.c_[X_,Y_]);low=9e9
def above(o,M=None):
 P=np.array([(M or o.matrix_basis)@v.co for v in o.data.vertices]);h=[]
 for p in P:
  for i in K.query_ball_point(p[:2],14):
   u=(p[0]-X_[i])*np.sin(H_[i])-(p[1]-Y_[i])*np.cos(H_[i])
   if abs((p[0]-X_[i])*np.cos(H_[i])+(p[1]-Y_[i])*np.sin(H_[i]))<.3 and abs(u)<R.racing(S[i])-.5:
    d=p[2]-float(R.grade(S[i]))
    if d>-.3:h.append(d)
 return min(h) if h else 99.
for n in ('Rock arch • trim','Water main 1','Water main 2','Water main 3','Water main 4','Water main 5','Water main 6','Water main 7','Water main 8','Water main • broken end'):d=above(new[n]);need(d>5,'%s: %s'%(n,'not over the road' if d>90 else 'lowest point over a road %.1f m'%d))
from mathutils import Matrix
for i,s in enumerate(R.bridges,1):
 x,y,z=(float(k) for k in R.cross(s,0));M=Matrix.Translation((x,y,z))@Matrix.Rotation(float(R.line(s)[2])-np.pi/2,4,'Z');d=above(new['Breakaway • trim'],M);need(d>4.5,'Breakaway • trim at DROP %d: lowest point over the road %.1f m'%(i,d))
# the layers on the cliffs: none on the road or within two metres of it, and inside the shoulder they lie close against the wall that's there
with bpy.data.libraries.load(os.path.join(RACE,'race-canyon.blend')) as (a,b):b.meshes=['Headlands • ground']
G_=tree(b.meshes[0]);P=co(new['Cliff • layers'].data);h=[];side=[]
for p in P:
 near=False
 for i in K.query_ball_point(p[:2],40):
  if abs((p[0]-X_[i])*np.cos(H_[i])+(p[1]-Y_[i])*np.sin(H_[i]))<.3:
   u=abs((p[0]-X_[i])*np.sin(H_[i])-(p[1]-Y_[i])*np.cos(H_[i]))
   if u<R.shoulder(S[i])+.4:
    k=p[2]-float(R.surface(S[i],min(u,float(R.width(S[i])))))
    if u<R.width(S[i])+2:h.append(k)
    elif -.3<k<7:near=True
 if near:
  q,no,_,d=G_.find_nearest(V(p))
  if (V(p)-q).dot(no)>0:side.append(d)                                    # in the air, not in the rock
h=np.array(h or [99.]);need(not ((h>-.3)&(h<7)).any(),'Cliff • layers: nothing on the road or within 2 m of it, nor less than 7 m over it')
need(max(side or [0])<1.3,'Cliff • layers: inside the shoulder they stand at most %.2f m out from the wall (%d corners)'%(max(side or [0]),len(side)))
for n in ('Kick • trim',):
 T=[tree(new['Kick %d • deck'%i].data) for i in (1,2,3)];h=[min(t.find_nearest(v.co)[3] or 99 for t in T) for v in new[n].data.vertices];need(max(h)<.3,'%s: at most %.0f cm from the ramps'%(n,100*max(h)))
# the shortcut's own air
P=co(new['Open Pipe • trim'].data);a,b=R.cuts[1];x0,y0,t0=(float(k) for k in R.line(a));l=(P[:,0]-x0)*np.cos(t0)+(P[:,1]-y0)*np.sin(t0);u=(P[:,0]-x0)*np.sin(t0)-(P[:,1]-y0)*np.cos(t0);h=P[:,2]-R.deck(1,l,u);w=R.shortcut_width(1,l);k=(abs(u)<w-1)&(h>.5);need(h[k].min()>4.5,'Open Pipe • trim: lowest tooth or sign %.1f m over the floor, everything else lies at most %.2f m high'%(h[k].min(),h[(abs(u)<w-1)&(h<=.5)].max()))
# every mesh: colours, names, triangles, and there and back through a GLB
d=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp();tris=lambda m:sum(len(p.vertices)-2 for p in m.polygons);total=0
for n,o in list(new.items()):
 m=o.data;total+=0 if n.endswith('• far') else tris(m);ok='Dye' in m.color_attributes and all(k.name.startswith('Redwater') for k in m.materials) and np.isfinite(co(m)).all();area=sum(p.area<1e-9 for p in m.polygons)
 bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);f=os.path.join(d,'t.glb');bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_vertex_color='ACTIVE',export_apply=False);old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);back=[q for q in bpy.data.objects if q not in old and q.type=='MESH'];k=sum(tris(q.data) for q in back)
 used=lambda m:{i for p in m.polygons for i in p.vertices};size=np.ptp(np.array([q.matrix_world@q.data.vertices[i].co for q in back for i in used(q.data)]),axis=0);mine=np.ptp(np.array([o.matrix_basis@m.vertices[i].co for i in used(m)]),axis=0);same=abs(size-mine).max()<.02 and bool(back[0].data.color_attributes)
 if not(ok and same and abs(k-tris(m))<=area+2):need(False,'%s: colours %s, size back %s, triangles %d and %d back, %d empty faces'%(n,ok,same,tris(m),k,area))
 for q in back:bpy.data.objects.remove(q)
print(len(new),'meshes went through a GLB and back,',total,'triangles without the far ones');print('%d PROBLEMS'%len(bad) if bad else 'all good');sys.exit(bool(bad))
