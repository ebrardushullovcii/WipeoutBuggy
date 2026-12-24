"""Rock faces on the steep edges of the harbour. The ground has one point every 2 m, which is far too few for a wall 17 m high: its paint would be drawn out into long blocks.
So the steep part gets a skin of real rock. It follows the ground, stands out 40 cm at most, and sinks into the sand where the slope ends."""
from drain_kit import *
FACE=['9aa5a6','87949a','b4b7aa','78878f']
def steep():
 """The triangles of the ground at the harbour that are too steep for paint, cut into pieces of a metre or so."""
 gx,gy,H=ground();d=float(gx[1]-gx[0]);gv,gu=np.gradient(H,d);s=np.hypot(gu,gv);X,Y=np.meshgrid(gx,gy);from scipy.ndimage import maximum_filter
 near=(X>1000)&(Y<300)&(maximum_filter(s,3)>.5)&(maximum_filter(H,3)>-1.2);w=ease(.52,.8,s)*(X>1000);ny,nx=H.shape
 q=(near[:-1,:-1]|near[1:,1:]);j,i=np.nonzero(q);k=lambda a,b:(j+a)*nx+i+b;A,B,C,D=k(0,0),k(0,1),k(1,1),k(1,0);h=H.ravel();one=np.abs(h[A]-h[C])<=np.abs(h[B]-h[D])      # the ground's own triangles, see ht()
 T=np.vstack([np.c_[A,B,C][one],np.c_[A,C,D][one],np.c_[A,B,D][~one],np.c_[B,C,D][~one]]);P=np.c_[X.ravel(),Y.ravel(),h];use,T=np.unique(T,return_inverse=True);P,T,w=P[use],T.reshape(-1,3),w.ravel()[use]
 n=np.c_[-gu.ravel()[use],-gv.ravel()[use],np.ones(len(use))];n/=np.linalg.norm(n,axis=1)[:,None]
 for _ in range(7):                                                     # halve every long edge. Neighbours share its middle, so there's never a gap
  E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);U,inv=np.unique(E,axis=0,return_inverse=True);L=np.linalg.norm(P[U[:,0]]-P[U[:,1]],axis=1);cut=L>1.45
  if not cut.any():break
  at_=np.full(len(U),-1);at_[cut]=len(P)+np.arange(cut.sum());a,b=U[cut].T;P=np.vstack([P,(P[a]+P[b])/2]);w=np.r_[w,(w[a]+w[b])/2];n=np.vstack([n,(n[a]+n[b])/2]);M=at_[inv].reshape(3,-1).T;out=[]
  for t,m in zip(T.tolist(),M.tolist()):
   c=[x for x in range(3) if m[x]>=0]
   if len(c)==3:out+=[[t[0],m[0],m[2]],[m[0],t[1],m[1]],[m[2],m[1],t[2]],m]
   elif len(c)==2:
    o=3-sum(c);v=(o+1)%3                                                # edge o stays whole, v.. are its corners
    a,b,e=t[o],t[(o+1)%3],t[(o+2)%3];p,q_=m[(o+1)%3],m[(o+2)%3];out+=[[p,e,q_],[a,b,p],[a,p,q_]]
   elif len(c)==1:e=c[0];a,b,o=t[e],t[(e+1)%3],t[(e+2)%3];out+=[[a,m[e],o],[m[e],b,o]]
   else:out.append(t)
  T=np.array(out)
 return P,T,w,n/np.linalg.norm(n,axis=1)[:,None]
def faces():
 P,T,w,n=steep();e,S,h=beside(P[:,0],P[:,1]);rng=np.random.default_rng(9);x,y,z=P.T
 # Clear of the edge of a road, but a road high above, like the bridge of containers, doesn't count
 ledge=.5+.5*np.sin(z*2.6+2.2*cloud(x,y,17,31));lump=cloud(x+z*.7,y-z*.7,5.5,32)
 k=w*np.maximum(ease(1.2,3.,e),ease(1.5,3.,h-z))+.22*cloud(x+z,y-z,6,33)*(w>.02);out=np.where(k>.38,ease(.38,.7,k)*(.10+.14*ledge+.10*np.clip(lump,-1,1)),0)-ease(.45,.25,k)*.5
 Q=P+n*out[:,None]+rng.uniform(-.13,.13,P.shape)*ease(.4,.7,k)[:,None];show=(k[T]>.27).any(1)&(Q[T][:,:,2].max(1)>-1.5);T=T[show]
 a,b,c=Q[T].transpose(1,0,2);N=np.cross(b-a,c-a);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;m=(a+b+c)/3;x,y,z=m.T
 band=.5+.5*np.sin(z*1.5+1.8*cloud(x,y,17,31));C=paints(FACE[1],(FACE[0],.8*ease(.4,.8,band)),(FACE[2],ease(.35,.9,.5*N[:,2]+.6*cloud(x+z,y-z,9,34))),(FACE[3],.7*ease(.3,.0,band)),('87a45e',.75*ease(.62,.85,N[:,2]+.22*cloud(x,y,8,35))*ease(2.5,4.5,z)),('46636c',.85*ease(1.7,.3,z+.4*cloud(x,y,6,36))),('f1ead2',.5*ease(.35,.1,abs(z-1.5+.3*cloud(x,y,6,37)))))
 C=np.clip(C*(1+.10*(rng.random(len(C))-.5))[:,None],0,1);V_=Q[T].reshape(-1,3);print('rock faces',len(T),'triangles');return V_,np.arange(len(V_)).reshape(-1,3),np.repeat(C,3,0)
_faces=[]
def part(k):
 """In three parts from west to east, so the game can leave out what's behind the camera."""
 def f():
  if not _faces:_faces[:]=faces()
  P,F,C=_faces;x=P[F][:,:,0].mean(1);q=np.quantile(x,[k/3,(k+1)/3]);F=F[(x>=q[0]-(k==0))&(x<q[1]+(k==2))];return sheet('Quay rocks',P[F.ravel()],np.arange(F.size).reshape(-1,3),C[F.ravel()],'stone')
 return f
for k in range(3):piece('Quay rocks %d'%(k+1))(part(k))
