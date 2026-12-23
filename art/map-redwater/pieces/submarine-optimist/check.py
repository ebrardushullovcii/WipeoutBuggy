"""Measures the finished file: blender -b --factory-startup --python-exit-code 1 -P check.py

Size, slopes and steps on the hull, which way the faces look, the tower, names, materials, triangles, and a GLB there and back.
Writes work/hull.npz for drive.py. Stops with an error if anything is off."""
import bpy,os,sys,tempfile,numpy as np
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'submarine-optimist.blend'));bad=[]
def ok(what,good,value=''):print('ok ' if good else 'BAD',what,value);bad.extend([] if good else [what])
NAMES=['Submarine Optimist','Submarine Optimist • trim'];OB=bpy.data.objects;ok('two meshes with the right names',sorted(o.name for o in OB)==sorted(NAMES));sub,trim=(OB[n] for n in NAMES)
def shape(o):me=o.data;me.calc_loop_triangles();return np.array([v.co[:] for v in me.vertices]),np.array([t.vertices[:] for t in me.loop_triangles])
S={o.name:shape(o) for o in (sub,trim)};tree={n:BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,t)) for t in T]) for n,(P,T) in S.items()}
ok('origins at 0, no turn, no scale',all(o.matrix_world.is_identity for o in OB));P,T=S[NAMES[0]]
# The hull is the first connected piece of the solid mesh, the tower the second
root=list(range(len(P)))
def find(i):
 while root[i]!=i:root[i]=root[root[i]];i=root[i]
 return i
for t in T:
 a=find(t[0])
 for q in t[1:]:root[find(q)]=a
R=np.array([find(i) for i in range(len(P))]);ids=sorted(set(R),key=lambda r:P[R==r][:,2].min());ok('the solid mesh is one hull and one tower',len(ids)==2,len(ids));hull,tower=(P[R==r] for r in ids);HT=T[R[T[:,0]]==ids[0]]
ht=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,t)) for t in HT]);down=lambda x,y:ht.ray_cast(V((x,y,30)),V((0,0,-1)))
sand=hull[abs(hull[:,2])<1e-4];w=np.ptp(sand,axis=0);ok('32 m long on the sand',abs(w[0]-32)<.05,round(float(w[0]),2));ok('width on the sand',10.5<w[1]<12.5,round(float(w[1]),2));ok('back about 4 m above the sand',3.7<hull[:,2].max()<4.2,round(float(hull[:,2].max()),2));ok('goes on 3 m below the sand',abs(hull[:,2].min()+3)<1e-3)
def across(z):
 y=np.linspace(0,6.5,1301);h=np.array([(down(1.,q)[0] or V((0,0,-9))).z for q in y]);return 2*float(y[h>=z].max())
print('    width at 1, 2, 3 m up:',[round(across(z),1) for z in (1,2,3)])
# Slopes and creases of everything above the sand
tri=P[HT];N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);N/=np.linalg.norm(N,axis=1)[:,None];C=tri.mean(1);up=tri[:,:,2].max(1)>1e-3;slope=np.degrees(np.arccos(np.clip(N[:,2],-1,1)))
ok('nowhere steeper than 46 degrees',slope[up].max()<46,round(float(slope[up].max()),1));climb=np.degrees(np.arctan(abs(N[:,0]/N[:,2])))[up];ok('lengthways never steeper than 27 degrees',climb.max()<27,round(float(climb.max()),1))
rim=up&(tri[:,:,2].min(1)<1e-3);ok('meets the sand at 25 degrees or less all round',slope[rim].max()<=25,'%.1f to %.1f'%(slope[rim].min(),slope[rim].max()))
edge={}
for i,t in enumerate(HT):
 for a in range(3):edge.setdefault(tuple(sorted((int(t[a]),int(t[a-1])))),[]).append(i)
fold=[(degrees(acos(min(1,max(-1,float(N[f[0]]@N[f[1]]))))),e) for e,f in edge.items() if len(f)==2 and min(P[e[0]][2],P[e[1]][2])>1e-3];ok('no crease sharper than 12 degrees',max(fold)[0]<12,(round(max(fold)[0],1),P[max(fold)[1][0]].round(1).tolist()));ok('no holes or loose edges above the bottom rim',all(len(f)==2 or max(P[e[0]][2],P[e[1]][2])<-2.9 for e,f in edge.items()))
step=0.;worst=None
for ang in range(0,180,5):                                             # rolls over the hull in 36 directions, a lane every 0.5 m, a look every 5 cm
 c,s=cos(radians(ang)),sin(radians(ang))
 for o in np.arange(-16,16.1,.5):
  z=[(q[0].z if q[0] else 0.) for q in (down(c*u-s*o,s*u+c*o) for u in np.arange(-17,17,.05))];z=np.maximum(z,0);d=abs(np.diff(z)).max()
  if d>step:step,worst=d,(ang,o)
ok('no step: at most 5 cm up per 5 cm forward',step<=.05,'%.1f cm %s'%(step*100,worst))
ok('tower at most 2.5 m wide, towards the stern',np.ptp(tower[:,1])<=2.5 and tower[:,0].max()<0,'%.2f wide, %.2f long, X %.2f to %.2f, top %.2f'%(np.ptp(tower[:,1]),np.ptp(tower[:,0]),tower[:,0].min(),tower[:,0].max(),tower[:,2].max()))
low=[p for p in tower if p[2]<3];ok('the tower starts inside the hull',all(down(p[0],p[1])[0].z>p[2]+.05 for p in low))
# Trim: from outside, everything on the hull has to lie outside it, and only front faces may show
rng=np.random.default_rng(1)
def fronts(n,parts):
 A=[];F=[];o=0
 for q in parts:A.append(S[q][0]);F.append(S[q][1]+o);o+=len(S[q][0])
 A,F=np.vstack(A),np.vstack(F);t=BVHTree.FromPolygons([tuple(p) for p in A],[tuple(map(int,q)) for q in F]);tr=A[F];M=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]);L=np.linalg.norm(M,axis=1);w=rng.choice(len(F),n,p=L/L.sum()*.5+.5/len(F));u=rng.random((n,2));u[u.sum(1)>1]=1-u[u.sum(1)>1]
 aim=tr[w,0]+(tr[w,1]-tr[w,0])*u[:,:1]+(tr[w,2]-tr[w,0])*u[:,1:];e=rng.normal(size=(n,3));e/=np.linalg.norm(e,axis=1)[:,None];e[:,2]=abs(e[:,2]);e=e*rng.uniform(22,60,(n,1))+(0,0,.5);back={};hits=0
 for a,g in zip(e,aim):
  if g[2]<0:continue
  d=V(g-a).normalized();q=t.ray_cast(V(a),d)
  if q[2] is None:continue
  hits+=1
  if M[q[2]]@np.array(d)>1e-3*L[q[2]]:                                   # on an edge a ray can slip through, so four neighbours 4 mm away have to agree
   k=d.orthogonal().normalized()*.004;j=d.cross(k);r=[t.ray_cast(V(a)+m,d)[2] for m in (k,-k,j,-j)]
   if all(i is not None and M[i]@np.array(d)>1e-3*L[i] for i in r):
    m=V(M[q[2]]/L[q[2]]);b=t.ray_cast(q[0]-m*1e-4,-m,.12)[2]                   # letters, brass rims and hems lie up to 12 cm in front of what is behind them and may be seen edge-on through that gap
    if b is None or V(M[b]).dot(m)<=0:back[q[2]]=back.get(q[2],0)+1
 return hits,back,[A[F[i]].mean(0).round(2).tolist() for i in sorted(back,key=back.get)[::-1][:12]]+sorted(back.values())[::-1][:12]
for what,parts,n in (('the solid mesh',NAMES[:1],60000),('both together',NAMES,120000)):h,b,at=fronts(n,parts);ok('only front faces show, %s'%what,not b,'%d rays, %d backs %s'%(h,sum(b.values()),at))
A=np.ptp(S[NAMES[1]][0],axis=0);print('    trim measures',A.round(2).tolist(),'top',S[NAMES[1]][0][:,2].max().round(2))
count={n:len(S[n][1]) for n in NAMES};ok('at most 8,000 triangles together',sum(count.values())<=8000,(count,sum(count.values())))
ok('only Redwater materials',{m.name for m in bpy.data.materials}<={'Redwater enamel','Redwater cedar','Redwater brass','Redwater stone','Redwater clay'},sorted(m.name for m in bpy.data.materials));ok('paint in Dye, no textures, no fonts',all('Dye' in o.data.color_attributes for o in OB) and not bpy.data.images and not bpy.data.fonts);ok('solid or not',[sub['solid'],trim['solid']]==[1,0])
flat=sum(p.area<1e-7 for o in OB for p in o.data.polygons);ok('no faces without an area',flat==0,flat)
os.makedirs(os.path.join(HERE,'work'),exist_ok=True);g=np.arange(-80,81.);tri=P[T];np.savez(os.path.join(HERE,'work/hull.npz'),tri=tri.astype('f4'),id=(R[T[:,0]]==ids[1]).astype(int),names=np.array(['hull','tower']),gx=g,gy=g,H=np.zeros((161,161)),soft=np.ones((321,321)),water=-50.)
size={o.name:(tuple(round(q,3) for q in o.dimensions),len(o.data.loop_triangles)) for o in OB};f=os.path.join(tempfile.mkdtemp(),'t.glb');bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_vertex_color='ACTIVE');bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f);new={}
for o in bpy.data.objects:
 if o.type=='MESH':o.data.calc_loop_triangles();new[o.name]=(tuple(round(q,3) for q in o.dimensions),len(o.data.loop_triangles))
ok('a GLB comes back with the same names, sizes and triangles',new.keys()==size.keys() and all(np.allclose(new[k][0],size[k][0],atol=.003) and new[k][1]==size[k][1] for k in size),new if new!=size else '')
if bad:sys.exit('NOT READY: '+', '.join(bad))
print('ALL GOOD')
