# Fit and hygiene checks on the saved file: blender -b ../water-tank.blend -t 4 -P check.py
import bpy,os,time
from math import *
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
ART=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));S=bpy.context.scene;T0=time.time()
O=[o for o in bpy.data.objects if o.name.startswith('HT_') and o.type=='MESH']
def W(o):return (W(o.parent)@o.matrix_parent_inverse if o.parent else Matrix())@o.matrix_basis   # hidden and freshly appended objects have stale matrix_world
def tris(obs,M=None,keep=None):
 v=[];f=[]
 for o in obs:
  m=(M or Matrix())@W(o);o.data.calc_loop_triangles();P=[m@p.co for p in o.data.vertices];b=len(v);v+=P
  for t in o.data.loop_triangles:
   if keep is None or keep([P[i] for i in t.vertices]):f.append([b+i for i in t.vertices])
 return v,f
inst=lambda o,k:str(k) in o.name.split('_')[1]
with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (a,b):b.collections=['HERO BUGGY']
car=list(b.collections[0].objects)
cp=[W(o)@v.co for o in car if o.type=='MESH' for v in o.data.vertices]
print('BUGGY SIZE',[round(max(p[i] for p in cp)-min(p[i] for p in cp),2) for i in range(3)])
near=lambda P:min(abs(p.y) for p in P)<24 and min(abs(p.x) for p in P)<9 and max(p.z for p in P)>.12 and min(p.z for p in P)<9
def boxbvh(w,h,l):
 x,y=w/2,l/2;v=[V((a,b,c)) for a in(-x,x) for b in(-y,y) for c in(.13,h)];return v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
cv,cf=tris([o for o in car if o.type=='MESH'],None,lambda P:max(p.z for p in P)>.13)
for k in range(3):
 v,f=tris([o for o in O if inst(o,k)],None,near);B=BVHTree.FromPolygons(v,f)
 def hits(vv,ff,dx,yaw):
  n=0
  for i in range(-46,47):
   M=Matrix.Translation((dx,i*.5,0))@Matrix.Rotation(pi+radians(yaw),4,'Z');n+=bool(B.overlap(BVHTree.FromPolygons([M@p for p in vv],ff)))
  return n
 print('STATE',k,'actual buggy mesh, centred: blocked steps',hits(cv,cf,0,0),flush=True)
 for name,w,h,l in(('buggy box',2.52,2.75,3.74),('monster truck box',3.8,4.2,6.0),('largest box',6.4,4.4,8.0)):
  lim=0
  for d in [x*.1 for x in range(0,30)]:
   if hits(*boxbvh(w,h,l),d,0) or hits(*boxbvh(w,h,l),-d,0):break
   lim=d
  else:lim=2.9
  yaw=0
  for a in range(1,26):
   bad=False
   for i in range(-26,27):   # crossing the door line crooked, centred on the lane
    for s in(1,-1):
     M=Matrix.Translation((0,i*.5,0))@Matrix.Rotation(pi+radians(a*s),4,'Z');vv,ff=boxbvh(w,h,l)
     if B.overlap(BVHTree.FromPolygons([M@p for p in vv],ff)):bad=True;break
    if bad:break
   if bad:break
   yaw=a
  print(f'  {name} {w}x{h}x{l}: clear when centred {not hits(*boxbvh(w,h,l),0,0)}, sideways slack +-{lim:.1f} m, crooked up to {yaw} deg',flush=True)
 # clear opening by ray probes
 B2=BVHTree.FromPolygons(v,f);ys=[i*.25 for i in range(-56,57)]
 wid=min(min((B2.ray_cast(V((0,y,z)),V((s,0,0)),20)[3] or 20) for s in(1,-1)) for y in ys for z in(.6,1.5,2.7,3.5))*2
 hei=min((B2.ray_cast(V((x,y,.2)),V((0,0,1)),20)[3] or 20)+.2 for y in ys for x in(-1.6,-.8,0,.8,1.6))
 print(f'  narrowest width {wid:.2f} m, lowest headroom {hei:.2f} m')
# doors actually meet and close the mouth
for o in O:
 if '_Door_' in o.name:print('DOOR',o.name,'origin',[round(c,2) for c in W(o).translation],o['Travel'])
# goggles sweep: must not touch pipes, ribs, rails or lifebuoy
gog=bpy.data.objects['HT_S012_Goggles'];bad={}
for k in range(3):
 fx=[o for o in O if inst(o,k) and o.parent is not gog and o is not gog and not any(w in o.name for w in('Leak','Crack','Repair','Water','Duck','Door','Arm','Brush','Garage','Tongue'))]
 fixed=[(o.name,BVHTree.FromPolygons(*tris([o]))) for o in fx]
 mv,mf=tris([gog]+[o for o in O if o.parent is gog and inst(o,k) and 'Tears' not in o.name and 'Blink' not in o.name])
 for a in range(0,360,10):
  M=Matrix.Rotation(radians(a),4,'Z');B=BVHTree.FromPolygons([M@p for p in mv],mf)
  for n,f in fixed:
   if f.overlap(B):bad.setdefault((k,n),[]).append(a)
print('GOGGLE TURN overlaps',bad)
dk=bpy.data.objects['HT_S012_Duck'];bad={};wv=bpy.data.objects['HT_S012_Water_Wave']
for k,z in enumerate((19.7,17.6,14.1)):
 wv.location.z=z;fixed=[(o.name,BVHTree.FromPolygons(*tris([o]))) for o in O if inst(o,k) and any(w in o.name for w in('Pipe','Board','Lifebuoy','Frame','Glass'))];v,f=tris([dk])
 for a in range(0,360,5):
  B=BVHTree.FromPolygons([Matrix.Rotation(radians(a),4,'Z')@p for p in v],f)
  for n,q in fixed:
   if q.overlap(B):bad.setdefault((k,n),[]).append(a)
wv.location.z=19.7;print('DUCK TURN overlaps',bad)
hi=[max((W(o)@v.co).z for o in O if inst(o,k) and 'Leak' not in o.name for v in o.data.vertices) for k in range(4)]
for k in range(4):
 core=[W(o)@v.co for o in O if inst(o,k) and not any(w in o.name for w in('Leak','Flood','Puddle','Tongue','Tears','Shards','Afloat')) for v in o.data.vertices]
 nt=0
 for o in O:
  if inst(o,k) and 'Blink' not in o.name:o.data.calc_loop_triangles();nt+=len(o.data.loop_triangles)
 print('SIZE state',k,[round(max(p[i] for p in core)-min(p[i] for p in core),1) for i in range(3)],'tris',nt)
print('ZERO-AREA',sum(1 for o in O for p in o.data.polygons if p.area<1e-9),'UNPACKED',[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'MATERIALS',sorted({m.name for o in O for m in o.data.materials}))
for e in bpy.data.objects:
 if e.type=='EMPTY':print('EMPTY',e.name,[round(c,2) for c in e.location],round(degrees(e.rotation_euler.z)))
print('CHECK SECONDS',round(time.time()-T0,1))
