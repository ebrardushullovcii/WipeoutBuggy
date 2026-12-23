"""Do fully upgraded towers clear each other on a linked group?

Every build that owns a tier 6 is loaded with its head level, fully raised and fully lowered.
 1. Sweeps the head all the way round and adds up the widest reach of both towers at every height.
    A pair whose reaches stay under the spacing can never touch, whichever way the heads point.
 2. Tests real triangles, both heads in 15 degree steps, for the pairs that could.
 3. Tests every build against the bollards and chain of its own group.
Run from map-coast: blender -b --factory-startup -P source/neighbours.py [-- spacing]
"""
import bpy,os,sys
import numpy as np
from math import *
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.abspath('source'))
from upgraded import load,BUILDS
from layout import SPACING
d=float(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else SPACING
NOD={'cannon':('RT_Tilt_X',-18,26),'freezer':('Core_Gimbal_Pitch',-10,30),'fan':('GF_Tilt',-8,12)}
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;towers={};dz=.25;bins=int(30/dz)
def gather(group):
 vs=[np.zeros((0,3))];fs=[np.zeros((0,3),'i')];k=0
 for o in group:
  if o.type!='MESH' or o.hide_render:continue
  co=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',co);co=co.reshape(-1,3)
  m=np.array(o.matrix_world);vs.append(co@m[:3,:3].T+m[:3,3]);o.data.calc_loop_triangles()
  t=np.empty(len(o.data.loop_triangles)*3,'i');o.data.loop_triangles.foreach_get('vertices',t);fs.append(t.reshape(-1,3)+k);k+=len(co)
 return np.vstack(vs),np.vstack(fs)
def reach(vf):
 v,f=vf;out=np.zeros(bins)
 if len(f):
  t=v[f];r=np.hypot(t[:,:,0],t[:,:,1]).max(axis=1)
  a=np.clip((t[:,:,2].min(axis=1)/dz).astype(int),0,bins-1);b=np.clip((t[:,:,2].max(axis=1)/dz).astype(int),0,bins-1)
  for k in range(int((b-a).max())+1):
   m=a+k<=b;np.maximum.at(out,(a+k)[m],r[m])
 return out
for kind,a,b in BUILDS:
 objs,yaw=load(kind,a,b,s.collection);turning=set()
 def visit(o):
  turning.add(o)
  for c in o.children:visit(c)
 visit(yaw);heads=[];node=None
 if kind in NOD:node=next(o for o in objs if o.name.startswith(NOD[kind][0]));x0=node.rotation_euler.x
 for deg in (0,*NOD[kind][1:]) if node else (0,):
  if node:node.rotation_euler.x=x0+radians(deg)
  bpy.context.view_layer.update();heads.append(gather([o for o in objs if o in turning]))
 fixed=gather([o for o in objs if o not in turning])
 name='%s %d-%d'%(kind,a,b);env=np.max([reach(h) for h in heads]+[reach(fixed)],axis=0)
 towers[name]=(heads,fixed,env)
 print('%-15s widest %.1f m at %.1f m up, below 3 m %.1f m'%(name,env.max(),env.argmax()*dz,env[:12].max()),flush=True)
 for o in objs:bpy.data.objects.remove(o,do_unlink=True)
 bpy.ops.outliner.orphans_purge(do_recursive=True)
def tree(vf,deg,dx=0):
 v,f=vf;c,q=cos(radians(deg)),sin(radians(deg))
 return BVHTree.FromPolygons(np.c_[v[:,0]*c-v[:,1]*q+dx,v[:,0]*q+v[:,1]*c,v[:,2]].tolist(),f.tolist())
names=list(towers);risky=[];clear=0
for i,a in enumerate(names):
 for b in names[i:]:
  gap=d-(towers[a][2]+towers[b][2])[(towers[a][2]>0)&(towers[b][2]>0)].max()
  if gap>=0:clear+=1
  else:risky.append((gap,a,b))
print('SPACING',d,'m:',clear,'of',clear+len(risky),'build pairs can never touch, whatever the heads do')
STEP=15;A=range(0,360,STEP);cache={}
def trees(n,right):
 # Squares face away from the hub, so the fixed parts of the left tower are turned by 180 degrees.
 if (n,right) not in cache:cache[n,right]=([tree(towers[n][0][0],k,d if right else 0) for k in A],tree(towers[n][1],0 if right else 180,d if right else 0))
 return cache[n,right]
total=[]
for gap,a,b in sorted(risky):
 la,fa=trees(a,False);rb,fb=trees(b,True);g=np.zeros((len(la),len(rb)),bool);ff=bool(fa.overlap(fb))
 ha=[bool(t.overlap(fb)) for t in la];hb=[bool(t.overlap(fa)) for t in rb]
 for p,t in enumerate(la):
  for q,u in enumerate(rb):g[p,q]=ff or ha[p] or hb[q] or bool(t.overlap(u))
 total.append(g.mean());same=[k*STEP for k in range(len(la)) if g[k,k]]
 print('  %-13s + %-13s reach %.1f m over; touch at %4.1f%% of level head angles; both aiming the same way: %s'%(a,b,-gap,100*g.mean(),same or 'never'),flush=True)
print('all build pairs, all level head angles: %.2f%% touch'%(100*sum(total)/(clear+len(risky))))
if os.path.exists('work/links.blend'):
 with bpy.data.libraries.load(os.path.abspath('work/links.blend')) as (a,b):b.meshes=a.meshes
 me={m.name:m for m in b.meshes}
 for kind,n in (('pair',2),('trio',3),('quad',4)):
  R=d/2/sin(pi/n);vs=[];fs=[];k=0
  def add(m,x,y,z,t):
   global vs,fs,k
   co=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',co);co=co.reshape(-1,3);c,q=cos(t),sin(t)
   vs.append(np.c_[co[:,0]*c-co[:,1]*q+x,co[:,0]*q+co[:,1]*c+y,co[:,2]+z]);fs+=[tuple(i+k for i in p.vertices) for p in m.polygons];k+=len(co)
  add(me['Link • chain '+kind],-R,0,-.16,0)   # tower on the first square, chain and hub on its -X side
  for j in range(n):
   t=tau*j/n
   for side in (-1,1):add(me['Link • bollard'],(R-4.45)*cos(t)-side*4.5*sin(t)-R,(R-4.45)*sin(t)+side*4.5*cos(t),-.13,t+pi/2)
  link=BVHTree.FromPolygons(np.vstack(vs).tolist(),fs);hit=[]
  for name,(heads,fixed,env) in towers.items():
   if link.overlap(tree(fixed,0)) or (env[:12].max()>6 and any(link.overlap(tree(h,a)) for h in heads for a in A)):hit.append(name)
  print('links of a',kind,'touched by',hit or 'none of the builds')
