"""Room under him, size, and parts that run into each other.   sh run.sh "whistler check" check.py room|mix|turn
room: every legal mix, every move, 10 moments a second, and how low anything hangs into the way through. mix: parts of different paths. turn: what code turns."""
exec(compile(open('build.py').read(),'build.py','exec'))
import tiers,json,numpy as np
from mathutils.bvhtree import BVHTree
what=sys.argv[-1];mixes=[(a,b) for a in range(7) for b in range(7) if tiers.legal(a,b)]
C={n:np.array([v.co for v in o.data.vertices]) for n,o in P.items()}
def mats(name=None,t=0):
 K=moves.pose(name,t) if name else {};M={}
 def w(n):
  if n in M:return M[n]
  o=P[n];l,q,s=K.get(n,(None,None,None));m=Matrix.LocRotScale(l if l is not None else moves.REST[n],q if q is not None else o.rotation_quaternion,s if s is not None else V((1,1,1)));M[n]=(w(o.parent.name)@m) if o.parent else m;return M[n]
 for n in P:w(n)
 return M
def pts(n,M):m=np.array(M[n]);return C[n]@m[:3,:3].T+m[:3,3]
if what=='room':
 # nothing may hang into the way through: 4.05 m is the monster truck with the tallest weapons on its roof
 names=[n for n in P if '_Col_' not in n and n!='LP_Base'];worst={};jobs=[(None,0)]+[(k,i/10) for k,m in moves.table().items() for i in range(int(m['keys'][-1][0]*10)+1)]
 for mv,t in jobs:
  M=mats(mv,t)
  for n in names:
   p=pts(n,M);q=p[(np.abs(p[:,0])<2.6)&(np.abs(p[:,1])<8)]
   if len(q):
    k=q[:,2].argmin();v=(round(float(q[k,2]),2),mv or 'rest',t,[round(float(c_),1) for c_ in q[k]])
    if v<worst.get(n,(99,)):worst[n]=v
 for v,n in sorted((v,n) for n,v in worst.items())[:7]:print('OUT low %-14s'%n,*v)
 M=mats();hi={m:max(pts(n,M)[:,2].max() for n in tiers.visible(*m)) for m in mixes};print('OUT height',{str(m):round(float(hi[m]),1) for m in((0,0),(3,0),(5,0),(6,0),(0,3),(0,5),(0,6),(6,2),(2,6))})
 for n in names:
  p=pts(n,M);g=p[p[:,2]<3];x=np.abs(p[:,0]).max();y=np.abs(p[:,1]).max()
  if x>6.2 or y>6.2 or (len(g) and np.abs(g[:,0]).max()>5.8):print('OUT reach %-14s x %.1f, y %.1f, near the ground x %.1f'%(n,x,y,np.abs(g[:,0]).max() if len(g) else 0))
elif what=='turn':
 # what code turns freely: more contact than at rest means it runs into something
 T0=mats();tree=lambda n,M:BVHTree.FromPolygons([M[n]@v.co for v in P[n].data.vertices],[p.vertices[:] for p in P[n].data.polygons]);kids=lambda n:[n]+[k for c in P[n].children for k in kids(c.name)]
 at={n:tree(n,T0) for n in P if '_Col_' not in n}
 for n,ang,most in(('LP_Head',(-35,-18,18,35),None),('LP_Eye_L',(-25,25),None),('LP_Eye_R',(-25,25),None),('R5_Rotor',(15,45,75),None),('R6_Rotor',(15,45,75),None)):
  piv=V(P[n]['pivot']);grp=[k for k in kids(n) if k in at];axis=Z
  bad={}
  for d in ang:
   R=Matrix.Translation(piv)@Matrix.Rotation(radians(d),4,axis)@Matrix.Translation(-piv)
   for k in grp:
    tk=BVHTree.FromPolygons([R@T0[k]@v.co for v in P[k].data.vertices],[p.vertices[:] for p in P[k].data.polygons])
    for o in at:
     if o in grp or not any(k in tiers.visible(*m) and o in tiers.visible(*m) for m in mixes):continue
     c1=len(tk.overlap(at[o]));c0=len(at[k].overlap(at[o]))
     if c1>c0*1.5+30:bad[(k,o)]=max(bad.get((k,o),(0,0)),(c1,d))
  print('OUT',n,'free' if not bad else sorted(((v,k) for k,v in bad.items()),reverse=True)[:6])
else:
 M=mats();T={n:BVHTree.FromPolygons([M[n]@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]) for n,o in P.items() if '_Col_' not in n};seen={}
 for m in mixes:
  v=tiers.visible(*m)
  for i,a in enumerate(v):
   for b in v[i+1:]:
    if (a,b) in seen or (a.startswith('LP_') and b.startswith('LP_')) or a[:2]==b[:2]:continue
    seen[(a,b)]=len(T[a].overlap(T[b]))
 for (a,b),k in sorted(seen.items(),key=lambda q:-q[1]):
  if k>25:print('OUT %4d faces  %s x %s'%(k,a,b))
