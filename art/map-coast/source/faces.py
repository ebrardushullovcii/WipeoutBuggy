"""Do the new pieces show their front faces? Unreal draws and collides with the front only.
Looks at every piece from above and from the four sides and lists where a back face comes first.
Takes {name: (points, triangles)}; see work/shapes_dev.py for building the pieces without Blender."""
import numpy as np
def seen(V,F,d,step):
 """First face met along direction d on a grid of rays: share of rays that meet a back face, and where."""
 d=np.array(d,float);u=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);v=np.cross(d,u);T=V[F].astype(float);A=np.stack([T@u,T@v],2);z=T@d;n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])@d
 lo=A.reshape(-1,2).min(0);s=np.ceil((A.reshape(-1,2).max(0)-lo)/step).astype(int)+1;best=np.full(s,1e9);who=np.full(s,-1)
 for t in range(len(F)):
  a,b,c=(A[t]-lo)/step-.37;i0,j0=np.maximum(0,np.ceil(np.minimum(np.minimum(a,b),c)).astype(int));i1,j1=np.minimum(s-1,np.floor(np.maximum(np.maximum(a,b),c)).astype(int))
  if i1<i0 or j1<j0:continue
  i,j=np.mgrid[i0:i1+1,j0:j1+1];k=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
  if abs(k)<1e-12:continue
  p=((i-a[0])*(c[1]-a[1])-(c[0]-a[0])*(j-a[1]))/k;q=((b[0]-a[0])*(j-a[1])-(i-a[0])*(b[1]-a[1]))/k;m=(p>=0)&(q>=0)&(p+q<=1);h=z[t,0]+p*(z[t,1]-z[t,0])+q*(z[t,2]-z[t,0]);m&=h<best[i0:i1+1,j0:j1+1]
  best[i0:i1+1,j0:j1+1][m]=h[m];who[i0:i1+1,j0:j1+1][m]=t
 hit=who>=0;bad=hit&(n[np.maximum(who,0)]>1e-9);return bad.sum()/hit.sum(),np.unique(who[bad])
def check(pieces,step=.12):
 worst=0
 for name,(V,F) in pieces.items():
  r={k:seen(V,F,d,step) for k,d in dict(above=(0,0,-1),south=(0,1,0),north=(0,-1,0),west=(1,0,0),east=(-1,0,0)).items()};worst=max(worst,max(q[0] for q in r.values()))
  print('%-34s'%name,'back faces seen from',{k:'%.1f%% (%d faces)'%(100*q[0],len(q[1])) for k,q in r.items() if q[0]>.0005} or 'nowhere')
 return worst
