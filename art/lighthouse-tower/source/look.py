"""Quick look at the tower without Blender, in seconds: python look.py out.png "S,L S,L" [views] [poses]   SS=2 for smooth edges, SIZE=600,800
A tiny stand-in for bpy and mathutils builds the same meshes, and NumPy draws them. Needs NumPy and Pillow."""
import sys,types,math,os
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
class Vector:
 __slots__='v'
 def __init__(s,v=(0,0,0)):s.v=tuple(map(float,v))
 def __getitem__(s,i):return s.v[i]
 def __iter__(s):return iter(s.v)
 def __len__(s):return len(s.v)
 x=property(lambda s:s.v[0],lambda s,q:setattr(s,'v',(q,)+s.v[1:]));y=property(lambda s:s.v[1],lambda s,q:setattr(s,'v',(s.v[0],q)+s.v[2:]));z=property(lambda s:s.v[2],lambda s,q:setattr(s,'v',s.v[:2]+(q,)))
 def __add__(s,o):return Vector([a+b for a,b in zip(s.v,o.v)])
 def __sub__(s,o):return Vector([a-b for a,b in zip(s.v,o.v)])
 def __mul__(s,k):return Vector([a*k for a in s.v])
 __rmul__=__mul__
 def __truediv__(s,k):return Vector([a/k for a in s.v])
 def __neg__(s):return Vector([-a for a in s.v])
 def dot(s,o):return sum(a*b for a,b in zip(s.v,o.v))
 def cross(s,o):a,b,c=s.v;d,e,f=o.v;return Vector((b*f-c*e,c*d-a*f,a*e-b*d))
 length=property(lambda s:math.sqrt(sum(a*a for a in s.v)))
 def normalized(s):l=s.length;return s/l if l else s
 def lerp(s,o,t):return s*(1-t)+o*t
 def copy(s):return Vector(s.v)
class Matrix:
 def __init__(s,m=None):s.m=np.eye(4) if m is None else np.array(m,float)
 @staticmethod
 def Rotation(a,n,ax):
  u=np.array({'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[ax] if isinstance(ax,str) else tuple(ax),float);u/=np.linalg.norm(u);K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);m=np.eye(n);m[:3,:3]=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K;return Matrix(m)
 @staticmethod
 def Translation(v):m=np.eye(4);m[:3,3]=tuple(v);return Matrix(m)
 @staticmethod
 def Diagonal(v):return Matrix(np.diag(tuple(v)))
 def to_4x4(s):m=np.eye(4);m[:3,:3]=s.m[:3,:3];return Matrix(m)
 def __matmul__(s,o):
  if isinstance(o,Vector):return Vector(s.m[:3,:3]@np.array(o.v)+(s.m[:3,3] if len(s.m)==4 else 0))
  return Matrix(s.m@o.m)
class Stub(types.ModuleType):
 def __getattr__(s,k):
  if k.startswith('__'):raise AttributeError(k)
  return Stub(k)
 def __call__(s,*a,**k):return Stub('r')
sys.modules['bpy']=Stub('bpy');mu=types.ModuleType('mathutils');mu.Vector=Vector;mu.Matrix=Matrix;sys.modules['mathutils']=mu
import kit
class Ob:
 def __init__(s,name,origin,parent):s.name=name;s.origin=np.array(tuple(origin));s.parent=parent;s.kids=[];s.V=np.zeros((0,3));s.tris=0;s.rotation_euler=(0,0,0);s.rot=(0,0,0);s.move=(0,0,0);s.scale=(1,1,1)
 def world(s):
  r=[Matrix.Rotation(math.radians(a),4,x).m for a,x in zip(s.rot,'XYZ')];m=np.eye(4);m[:3,3]=s.origin-(s.parent.origin if s.parent else 0)+np.array(s.move);q=[Matrix.Rotation(a,4,x).m for a,x in zip(s.rotation_euler,'XYZ')];m=m@q[2]@q[1]@q[0]@r[2]@r[1]@r[0]@np.diag((*s.scale,1));return s.parent.world()@m if s.parent else m
def finish(name,origin,parent=None,mats=None,angle=50):
 G=kit.G;o=Ob(name,origin,parent)
 if G.fs:
  o.V=np.array([v.v for v in G.vs])-o.origin;T=[];U=[];S=[];M=[];k=0
  for f,sm,mi in zip(G.fs,G.sm,G.mi):
   uv=G.uvs[k:k+len(f)];k+=len(f)
   for i in range(1,len(f)-1):T.append((f[0],f[i],f[i+1]));U.append((uv[0],uv[i],uv[i+1]));S.append(sm);M.append(mi)
  o.T=np.array(T);o.U=np.array(U,float);o.S=np.array(S);o.M=np.array(M);o.tris=len(T)
  a=o.V[o.T];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);ln=np.linalg.norm(fn,axis=1,keepdims=True);unit=fn/np.maximum(ln,1e-12)
  key=np.unique(np.round(o.V,4),axis=0,return_inverse=True)[1].ravel()[o.T];vn=np.zeros((key.max()+1,3))
  for c in range(3):np.add.at(vn,key[:,c],fn)
  vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12);n=vn[key];far=(n*unit[:,None]).sum(2)<math.cos(math.radians(angle));n=np.where((far|~o.S[:,None])[...,None],unit[:,None],n);o.N=n
 return o
kit.finish=finish;kit.materials=lambda:None
_tex=None
def texture():
 global _tex
 if _tex is None:
  p=os.path.join(HERE,'Glare_Color.png')
  if os.path.exists(p) and not kit.FLAT:_tex=np.array(Image.open(p).convert('RGB').resize((2048,2048)),float)/255
  else:
   _tex=np.zeros((kit.GRID,kit.GRID,3))
   for i,n in enumerate(kit.NAMES):_tex[i//kit.GRID,i%kit.GRID]=[int(kit.PAL[n][j:j+2],16)/255 for j in(0,2,4)]
 return _tex
def draw(obs,eye,target,lens=50,size=(1000,1000),ss=int(os.getenv('SS','1')),ortho=None,sky=(.66,.83,.95),sand=(.88,.78,.6),path=None):
 'z-buffer picture of a list of objects, or (object, 4x4 matrix) pairs'
 W,H=size[0]*ss,size[1]*ss;e=np.array(eye,float);f=np.array(target,float)-e;f/=np.linalg.norm(f);r=np.cross(f,(0,0,1));r/=np.linalg.norm(r);u=np.cross(r,f)
 P=[];N=[];U=[];M=[]
 for o in obs:
  o,m=(o if isinstance(o,tuple) else (o,o.world()))
  if not o.tris:continue
  P.append((o.V@m[:3,:3].T+m[:3,3])[o.T]);nm=np.linalg.inv(m[:3,:3]).T;n=o.N@nm.T;N.append(n/np.linalg.norm(n,axis=2,keepdims=True));U.append(o.U);M.append(o.M)
 P=np.concatenate(P);N=np.concatenate(N);U=np.concatenate(U);M=np.concatenate(M);q=P-e;z=q@f;k=lens/36*W;zz=np.maximum(z,.05)
 if ortho:k=W/ortho;zz=np.ones_like(z)
 sx=W/2+k*(q@r)/zz;sy=H/2-k*(q@u)/zz;ok=(z>.1).all(1)
 zb=np.full(W*H,1e9);col=np.zeros((W*H,3))
 # floor and sky
 yy,xx=np.mgrid[0:H,0:W];d=f+((xx+.5-W/2)/k)[...,None]*r-((yy+.5-H/2)/k)[...,None]*u
 if ortho:col[:]=sky
 else:
  t=np.where(d[...,2]<-1e-4,-e[2]/np.minimum(d[...,2],-1e-4),1e9);col[:]=np.where((t<400)[...,None],np.array(sand),np.array(sky)).reshape(-1,3);zb[:]=np.where(t<400,t,1e9).ravel()
 L=np.array((-.45,-.62,.64));L/=np.linalg.norm(L);tx=texture();th,tw=tx.shape[:2];glassy=[]
 def raster(sel,write):
  X=sx[sel];Yy=sy[sel];x0=np.clip(np.floor(X.min(1)),0,W).astype(int);x1=np.clip(np.ceil(X.max(1)),0,W).astype(int);y0=np.clip(np.floor(Yy.min(1)),0,H).astype(int);y1=np.clip(np.ceil(Yy.max(1)),0,H).astype(int)
  w=np.maximum(x1-x0,0);h=np.maximum(y1-y0,0);cnt=w*h;area=(X[:,1]-X[:,0])*(Yy[:,2]-Yy[:,0])-(X[:,2]-X[:,0])*(Yy[:,1]-Yy[:,0]);cnt=np.where(np.abs(area)<1e-9,0,cnt)
  i0=0;cs=np.cumsum(cnt)
  while i0<len(sel):
   base=cs[i0-1] if i0 else 0;i1=max(i0+1,int(np.searchsorted(cs,base+6_000_000)));ii=np.arange(i0,i1);c=cnt[ii];t=np.repeat(ii,c)
   if len(t):
    o=np.arange(len(t))-np.repeat(np.cumsum(c)-c,c);px=x0[t]+o%w[t];py=y0[t]+o//w[t];fx=px+.5;fy=py+.5
    a1=((fx-X[t,0])*(Yy[t,2]-Yy[t,0])-(X[t,2]-X[t,0])*(fy-Yy[t,0]))/area[t];a2=((X[t,1]-X[t,0])*(fy-Yy[t,0])-(fx-X[t,0])*(Yy[t,1]-Yy[t,0]))/area[t];a0=1-a1-a2
    g=(a0>=-1e-6)&(a1>=-1e-6)&(a2>=-1e-6);t=t[g];b=np.stack([a0[g],a1[g],a2[g]],1);pid=py[g]*W+px[g];zi=zz[sel[t]]
    if ortho:dep=(b*z[sel[t]]).sum(1);bp=b
    else:bw=b/zi;dep=1/bw.sum(1);bp=bw*dep[:,None]
    write(sel[t],bp,pid,dep)
   i0=i1
 back=((P[:,0]-e)*np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])).sum(1)>0
 def solid(t,b,pid,dep):
  o=np.lexsort((dep,pid));pid=pid[o];first=np.r_[True,pid[1:]!=pid[:-1]];o=o[first];pid=pid[first];dep=dep[o];g=dep<zb[pid];o=o[g];pid=pid[g];zb[pid]=dep[g];t=t[o];b=b[o]
  uv=(U[t]*b[...,None]).sum(1);c=tx[np.clip(((1-uv[:,1])*th).astype(int),0,th-1),np.clip((uv[:,0]*tw).astype(int),0,tw-1)];n=(N[t]*b[...,None]).sum(1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);dif=np.clip(n@L,0,1);am=.42+.16*n[:,2]
  hv=L-f;hv=hv/np.linalg.norm(hv);sp=np.clip(n@hv,0,1)**40*.35;s=c*(am+.72*dif)[:,None]+sp[:,None];gl=np.isin(M[t],list(kit.GLOW)) if kit.FLAT else M[t]==1;s=np.where(gl[:,None],np.minimum(1,c*1.12+.04),s)
  bk=back[t];s=np.where(bk[:,None],np.array((1,0,1)) if os.getenv('BACK') else s*.6,s);col[pid]=np.clip(s,0,1)
 clear=M>=(len(kit.NAMES) if kit.FLAT else 2);raster(np.nonzero(ok&~clear)[0],solid)
 def see(t,b,pid,dep):
  g=(dep<zb[pid])&~back[t];pid=pid[g];m=M[t[g]];hit=np.zeros(W*H);np.maximum.at(hit,pid,np.where(m==3,.3,.22));c=np.array((1,.8,.25)) if (m==3).any() else np.array((.85,.97,1));col[:]=col*(1-hit[:,None])+c*hit[:,None]
 for k_ in(2,3) if not kit.FLAT else(len(kit.NAMES),):
  q_=np.nonzero(ok&(M==k_))[0]
  if len(q_):raster(q_,see)
 im=Image.fromarray((np.clip(col,0,1).reshape(H,W,3)*255).astype('uint8')).resize(size,Image.Resampling.BOX)
 if path:im.save(path)
 return im
if __name__=='__main__':
 from PIL import ImageDraw
 src=open(HERE+'/build.py',encoding='utf8').read().split("if 'save' in sys.argv")[0];ns={'__name__':'look','__file__':HERE+'/build.py'};exec(compile(src,'build.py','exec'),ns);P=ns['P']
 import tiers,moves
 out=sys.argv[1];mixes=[tuple(map(int,x.split(','))) for x in sys.argv[2].split()];view=sys.argv[3] if len(sys.argv)>3 else 'front';poses=(sys.argv[4] if len(sys.argv)>4 else 'rest').split(',')
 V_=dict(front=((-11,-44,6),(0,0,12.6),58),all=((-11,-52,6),(0,0,12.8),50),far=((-3,-60,4),(0,0,12),62),face=((-4,-14,15),(0,0,14),40),faceup=((-3,-13,8),(0,-.5,13.6),42),side=((36,-2,9),(0,0,11),46),back=((16,32,14),(0,0,11),46),base=((-6,-12,4.5),(0,0,3.4),42),baser=((8,-11,4.5),(0,0,3.4),42),mid=((-6,-17,9),(0,0,8.6),44),top=((-12,-22,31),(0,0,14),50),seat=((0,-60,2),(0,0,13),50),star=((-1.5,-8,7.5),(0,-1,7.2),62),nose=((-3.5,-8,13.6),(0,-2.4,12.6),50),gull=((-4.6,-10,11),(-4.6,-3,10.2),50),hat=((-5,-16,21),(0,0,21.4),42))
 S=tuple(map(int,os.getenv('SIZE','620,900').split(',')));tiles=[];rows=int(os.getenv('ROWS','1'))
 for v in view.split(','):
  for m,pose in[(m,q) for m in mixes for q in poses]:
   moves.pose(P,m,pose);im=draw([P[n] for n in moves.shown(m,pose)],*V_[v],size=S);d=ImageDraw.Draw(im);d.text((8,6),f'S{m[0]} L{m[1]}  {sum(P[n].tris for n in tiers.visible(*m) if n in P):,} {v} {pose}',fill=(20,30,50));tiles.append(im)
 c=math.ceil(len(tiles)/rows);sheet=Image.new('RGB',(S[0]*c,S[1]*rows))
 for i,t in enumerate(tiles):sheet.paste(t,(i%c*S[0],i//c*S[1]))
 sheet.save(out)
