"""Room under her, size, and parts that run into each other.   sh run.sh "kicker check" check.py room|mix|turn
room: every legal mix, every move, 10 moments a second, against the space a monster truck needs while it flies. mix: parts of different paths. turn: what code turns."""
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
 # roof of the truck for every metre of y, from work/roof.json (drive.py writes it): plain up to 2.4 m beside the middle, weapons up to 1.6 m
 R=json.load(open('work/roof.json'));lim={k:(np.array([p[0] for p in v]),np.array([p[1] for p in v])) for k,v in R.items()}
 names=[n for n in tiers.visible(0,0)]+[n for n in P if n[0]=='S' or (n[0]=='K' and n[1].isdigit())];names=[n for n in set(names) if '_Col_' not in n and 'Ramp' not in n]
 low=set(n for n in names if n in('KK_Base','S3_Hoop','S3_FX_Flames'));worst={}
 jobs=[(None,0)]+[(k,i/10) for k,m in moves.table().items() for i in range(int(m['keys'][-1][0]*10)+1)]
 for mv,t in jobs:
  M=mats(mv,t)
  for n in names:
   p=pts(n,M)
   for shape,wide in(('plain',2.4),('weapons',1.6)):
    for d in(1,-1):                                          # both driving directions
     q=p[(np.abs(p[:,0])<wide)&(np.abs(p[:,1])<11)]
     if n in low:q=q[q[:,2]>4.0]                             # the lower part of the hoop is inside the ramp
     if not len(q):continue
     gap=q[:,2]-np.interp(d*q[:,1],*lim[shape]);k=gap.argmin()
     if gap[k]<worst.get((n,shape),(9,))[0]:worst[(n,shape)]=(round(float(gap[k]),2),mv or 'rest',t,[round(float(c),1) for c in q[k]])
 for shape in('plain','weapons'):
  L=sorted((v,k[0]) for k,v in worst.items() if k[1]==shape)[:6];print('OUT',shape,'truck, tightest spots:');[print('OUT   ',n,*v) for v,n in L]
 M=mats();hi={m:max(pts(n,M)[:,2].max() for n in tiers.visible(*m)) for m in mixes};print('OUT height',{str(m):round(float(hi[m]),1) for m in((0,0),(3,0),(6,0),(0,3),(0,6),(6,2),(2,6))})
 for n in names:
  p=pts(n,M);r=np.hypot(p[:,0],p[:,1]).max();g=p[p[:,2]<3];x=np.abs(g[:,0]).max() if len(g) else 0
  if r>8 or x>5.7:print('OUT reach %-20s x %.1f, y %.1f, near the ground x %.1f'%(n,np.abs(p[:,0]).max(),np.abs(p[:,1]).max(),x))
elif what=='turn':
 # what code turns freely: more contact than at rest means it runs into something
 T0=mats();tree=lambda n,M:BVHTree.FromPolygons([M[n]@v.co for v in P[n].data.vertices],[p.vertices[:] for p in P[n].data.polygons]);kids=lambda n:[n]+[k for c in P[n].children for k in kids(c.name)]
 at={n:tree(n,T0) for n in P if '_Col_' not in n and not n.startswith('KK_Card')}
 for n,ang,most in(('KK_Head',(-40,-20,20,40),None),('KK_Kid',(-35,-18,18,35),None),('KK_Ear_L',(-50,-25,25,50),1),('KK_Ear_R',(-50,-25,25,50),-1),('KK_Eye_L',(-25,25),None),('KK_Eye_R',(-25,25),None)):
  piv=V(P[n]['pivot']);grp=[k for k in kids(n) if k in at];axis=Z
  if most:a,t=eartip(most);axis=(t-a).normalized()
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
    if (a,b) in seen or (a.startswith('KK_') and b.startswith('KK_')) or a[:2]==b[:2]:continue
    seen[(a,b)]=len(T[a].overlap(T[b]))
 for (a,b),k in sorted(seen.items(),key=lambda q:-q[1]):
  if k>25:print('OUT %4d faces  %s x %s'%(k,a,b))
