"""Rock for the canyon: layers on the bare cliffs, and the loose rocks beside the road.

  python source/cliffs.py          writes cliffs.blend

 Cliff • layers      slabs of sandstone along the steep ground near the road, only to look at. They follow the ground of race-canyon.blend, so run this
                     again when that has changed. World coordinates
 Ironstone 0 to 3    the loose rocks. The same rings as the plain ones, so they stop a car where those did. Origin on the ground"""
from common import *
from skimage import measure
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
import common
STRATA=[(2.1,'cf5636'),(1.0,'f6aa66'),(1.8,'e06a3e'),(.8,'8b3036'),(2.4,'ef8d4f'),(1.1,'ffcb86'),(1.7,'c64c31'),(2.6,'e97a40')]  # Redwater's layers, a little thicker. Thickness, colour
FROM,TO=70.,1500.;REACH=78.                                             # stations with layers, and how far from the road
def layers():
 p=Part(61);b=p.stone;ground(0,0);gx,gy,H=common._ground;dx=float(gx[1]-gx[0]);gyv,gxv=np.gradient(gaussian_filter(H,.6),dx);steep=np.hypot(gxv,gyv)
 at_=lambda A,x,y:map_coordinates(A,[(np.atleast_1d(y)-gy[0])/dx,(np.atleast_1d(x)-gx[0])/dx],order=1)
 S=np.arange(-40,R.L+30,1.);x,y,_=R.line(S);near=(S>FROM)&(S<TO);mine_=cKDTree(np.c_[x,y][near]);other=cKDTree(np.c_[x,y][~near]);sh=R.shoulder(S);cx=[];cw=[]
 for k in (0,1):
  l=np.arange(0,R.cutlen(k),1.);a,c,_=R.short(k,l);cx+=list(np.c_[a,c]);cw+=list(R.shortcut_width(k,l))
 sh=np.minimum(sh,R.width(S)+5)                                          # beside the arch the shoulder is counted far into the rock
 cut=cKDTree(np.array(cx));cw=np.array(cw);r=Random(77);z=float(H.min())//1;n=0;i=0
 GR=np.array(R.grade(S))
 while z<H.max():
  th,c=STRATA[i%len(STRATA)];i+=1
  level=(GR-z>-9)&(GR-z<th+1.4);road_=cKDTree(np.c_[x,y][level]) if level.any() else None;shl=sh[level]                # a road high above or far below is not in the way
  for path in measure.find_contours(H,z+th*.5):
   P=np.c_[gx[0]+path[:,1]*dx,gy[0]+path[:,0]*dx];d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
   if d[-1]<4:continue
   t=np.arange(0,d[-1],1.5);Q=np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])]
   if len(Q)>6:
    W=np.pad(Q,((2,2),(0,0)),'edge');Q=(W[:-4]+W[1:-3]*2+W[2:-2]*2+W[3:-1]*2+W[4:])/8
   st=at_(steep,Q[:,0],Q[:,1]);dr,ir=road_.query(Q) if road_ else (np.full(len(Q),99.),np.zeros(len(Q),int));dn=mine_.query(Q)[0];do=other.query(Q)[0];dc,ic=cut.query(Q);gxq,gyq=at_(gxv,Q[:,0],Q[:,1]),at_(gyv,Q[:,0],Q[:,1]);g=np.hypot(gxq,gyq)+1e-9;out_=np.c_[-gxq/g,-gyq/g]
   ok=(st>1.15)&(dn<REACH)&(dn<do+1)&(dr>(shl[ir] if road_ else 0)+1.2)&(dc>cw[ic]+2.2);k=0
   while k<len(Q):
    if not ok[k]:k+=1;continue
    e=k
    m=r.choice((3,4,5,7,9))
    while e<len(Q)-1 and e-k<m and ok[e+1]:e+=1
    if e-k<2:k=e+1;continue
    push=r.uniform(.22,.62);tone=mix(c,'d8683f',r.uniform(0,.22));hi,lo=mix(tone,'ffe2ae',.4),mix(tone,'4f1f33',.42);V_=[];dz=r.uniform(-.1,.1)
    for j in range(k,e+1):
     q=Q[j];o=out_[j];run=th/max(st[j],1.15);w=push*(.45 if j in(k,e) else 1.)+r.uniform(-.07,.07);z0,z1=z+dz+.02,z+dz+th
     for a,h in ((-run-1.3,z1),(w-.28-.1*run,z1),(w,z1-.24),(w+.05,z0+.3),(w-.22,z0),(-run-1.3,z0)):
      f=q+o*(a+(0 if h>z+th*.5 else run*.18));V_.append(V((f[0],f[1],h+(r.uniform(-.06,.06) if h>z0 else 0))))
    nn=e-k+1;F_=[[a*6+s,a*6+6+s,a*6+6+(s+1)%6,a*6+(s+1)%6] for a in range(nn-1) for s in range(5)]+[list(range(6)),list(range((nn-1)*6,nn*6))];C=[(hi,hi,tone,lo,lo)[s] for a in range(nn-1) for s in range(5)]+[mix(tone,lo,.4)]*2
    mid=V_[(nn//2)*6].lerp(V_[(nn//2)*6+4],.5);b.add(V_,F_,C,False,None,.05,sum(V_,V())/len(V_));n+=1;k=e
    if r.random()<.2:k+=1
  z+=th
 print(n,'slabs');return p
def rock(name,seed):
 """The plain rock's rings, each cut into layers with a dark joint between them. Nothing reaches further out than the plain one."""
 with bpy.data.libraries.load(os.path.join(RACE,'race-canyon.blend')) as (a,c):c.meshes=[name]
 me=c.meshes[0];P=[v.co.copy() for v in me.vertices];me.name='plain';k=9;rings=[];i=0;fs=[f for f in me.polygons]
 while i<len(fs):                                                      # nine walls and a lid for each block
  wall=fs[i:i+k];A=[P[f.vertices[0]] for f in wall];B_=[P[f.vertices[3]] for f in wall];rings.append((A,B_));i+=k+1
 bpy.data.meshes.remove(me);p=Part(seed);b=p.stone;r=Random(seed);n=k*2;q=0
 for g,(A,B_) in enumerate(rings):
  ca,cb=sum(A,V())/k,sum(B_,V())/k;h=(cb-ca).length;parts=1 if h<1.75 else 2;cuts=[0]+sorted((j+r.uniform(-.18,.18))/parts for j in range(1,parts))+[1];wob=[r.uniform(0,.05) for _ in range(n)]
  def ring(t,inset):
   c0=ca.lerp(cb,t);o=[]
   for j in range(n):
    a=A[j//2].lerp(B_[j//2],t);e=A[(j//2+1)%k].lerp(B_[(j//2+1)%k],t);w=a if j%2==0 else a.lerp(e,.5);w=w+(c0-w)*(inset+wob[j]*(1 if j%2==0 else .3));o.append(w)
   return o
  for m,(t0,t1) in enumerate(zip(cuts,cuts[1:])):
   c=('d95f37','f0a05c','bd4a30','f6b878','e97a40')[(g+seed)%5];tone=mix(c,'8b3036' if m else 'ffcb86',.12);q+=1;hi,lo=mix(tone,'ffe2ae',.38),mix(tone,'4f1f33',.42);in_=r.uniform(0,.09);e=min(.2/h,.3*(t1-t0));rows=[ring(t0,in_+.09),ring(t0+e,in_),ring(t1-e,in_+.005),ring(t1,in_+.06)]
   pts=[w for row in rows for w in row];F_=[[a*n+j,a*n+(j+1)%n,a*n+n+(j+1)%n,a*n+n+j] for a in range(3) for j in range(n)]+[list(range(3*n,4*n))]+([list(range(n))[::-1]] if g or m else []);C=[(lo,tone,hi)[a] for a in range(3) for j in range(n)]+[mix(tone,'ffd79c',.5)]+([lo] if g or m else [])
   b.add(pts,F_,C,False,None,.04)
 b.shade(-1.5,1.4,.76);return p
if __name__=='__main__':
 M=fresh('Cliffs');o=layers().save('Cliff • layers',M,0,collection='07')
 for i in range(4):rock('Ironstone %d'%i,60+i).save('Ironstone %d'%i,M,1,collection='04')
 lighter(o,.4);store('cliffs.blend')
