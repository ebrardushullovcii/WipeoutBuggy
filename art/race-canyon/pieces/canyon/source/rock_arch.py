"""The rock arch: the road goes under it and comes back over it.

  python source/rock_arch.py          writes rock-arch.blend

It follows the race's route, so run it again when that has moved. World coordinates, origin at 0.
 Rock arch • bridge   layered rock. Its top is the plain one's, its sides and its underside never come closer to the road than the plain one's
 Rock arch • rim      the raised edge, the plain one's strip
 Rock arch • trim     kerb stones, sign, lifebuoys, layers along the sides, rocks at the foot of the cliffs. Only to look at"""
from common import *
sys.path.insert(1,os.path.join(ART,'map-redwater','look'))
from rocks import stack
A=R.ARCH;O_=R.over
def pt(v,u,z):x,y,_=R.cross(O_+v,u);return V((float(x),float(y),z))
def top_(v,u):return float(R.surface(O_+v,np.clip(u,-10.6,10.6)))-.45
def bottom(v):k=min(1,abs(v)/27.);return float(R.grade(O_+v))-2.1-5.*k**4
ROWS=[(0.,.0,'ffcb86'),(.16,.0,'e97a40'),(.2,.34,'d95f37'),(.42,.22,'8b3036'),(.5,.42,'8b3036'),(.54,.06,'f6aa66'),(.72,.02,'ef8d4f'),(.76,.4,'c64c31'),(1.,.5,None)]   # share of the height, how far in, colour below it
def bridge():
 p=Part(51);b=p.stone;r=Random(3);n=59;xs=np.linspace(-A,A,n);nu=9;rings=[]
 def lumps(v,u):return .5+.5*sin(v*.9+u*1.3)*sin(v*.37-u*.8+1)
 for i,v in enumerate(xs):
  ring=[(u,top_(v,u)) for u in (-12.8,-10.6,-9.1,-7.6,0,7.6,9.1,10.6,12.8)];lo=bottom(v);h=top_(v,12.8)-lo
  def side(k):
   o=[];tz=top_(v,k*12.8);hh=tz-lo
   for f,q,c in ROWS[1:]:
    w=q*(.75+.25*min(hh/3,1.5))+.13*(1+sin(v*1.1+f*9+k))*(q>.03)+.1*r.random()*(q>.03);o.append((k*(12.8-1.2*f-w),tz-hh*f*(1-.0)+(.22 if f==1. else 0)))
   return o
  R_=side(1);L_=side(-1);U=np.linspace(R_[-1][0],L_[-1][0],nu+2)[1:-1]
  under=[(u,lo+.08+(.5+.35*min(1,abs(v)/27))*lumps(v,u)*r.uniform(.7,1.)) for u in U]
  rings.append([pt(v,u,z) for u,z in ring+R_+under+L_[::-1]])
 m=len(rings[0]);ns=len(ROWS)-1;cr=[c for _,_,c in ROWS[:-1]]
 for i,(P,Q) in enumerate(zip(rings,rings[1:])):
  for j in range(m):
   k=(j+1)%m
   if j<8:c='e08a50'
   elif j<8+ns:c=cr[j-8]
   elif j<8+ns+nu+1:c=mix('a8402c','c8573a',.5+.5*sin(i*.8+j*1.9))
   else:c=cr[m-1-j]
   b.add([P[j],Q[j],Q[k],P[k]],[[3,2,1,0]],mix(c,'d8683f',.12),False,None,.07)
 b.add(rings[0],[list(range(m))[::-1]],'8b3036',False,None,0);b.add(rings[-1],[list(range(m))],'8b3036',False,None,0);return p
def rim():
 """The raised edge that cars feel: the plain one's strip, without a step anywhere."""
 p=Part(52);av=np.linspace(-A,A,60)
 for a0,a1 in zip(av,av[1:]):
  for k in (-1,1):
   P=[pt(v,k*u,float(R.surface(O_+v,k*10.6))+(.05 if u<11 else -.9)) for v,u in ((a0,10.9),(a1,10.9),(a1,12.6),(a0,12.6))];p.stone.add(P[::-1] if k>0 else P,[[0,1,2,3]],'8b3a36',False,None,.02)
 return p
def stones(p):
 """Kerb stones, 3 m long and 5 cm thick, on the solid rim. Cars only feel the smooth rim below."""
 b=p.enamel
 for k in (-1,1):
  for j in range(-15,16):
   v0,v1=j*3+.07,j*3+2.93
   if v0<-A or v1>A:continue
   def q(v,s,d):                                                       # s: across, 0 inside to 1 outside; d: down from the plane
    u=10.9+1.7*s;return pt(v,k*u,float(R.surface(O_+v,k*10.6))+.05-.95*s-d)
   vs=[v0,v0+.12,(v0+v1)/2,v1-.12,v1];ss=[0,.07,.93,1];P=[q(v,s,.03 if (a in(0,4) or c in(0,3)) else -.05) for a,v in enumerate(vs) for c,s in enumerate(ss)]+[q(v,s,.62) for v in vs for s in (0,1)]
   mid=q((v0+v1)/2,.5,.3);F_=[[a*4+c,a*4+4+c,a*4+5+c,a*4+1+c] for a in range(4) for c in range(3)];F_+=[[a*4,a*4+4,20+a*2+2,20+a*2] for a in range(4)]+[[a*4+3,a*4+7,20+a*2+3,20+a*2+1] for a in range(4)]+[[0,1,2,3,21,20],[16,17,18,19,29,28]]
   col=FOAM if j%2 else CORAL;cs=[mix(col,'ffffff',.28) if (a in(0,3) or c!=1) else col for a in range(4) for c in range(3)]+[mix(col,NIGHT,.12)]*10
   b.add(P,F_,cs,False,None,.03,mid)
def trim():
 p=Part(53);b=p.enamel;h=heading(R.under);car=V((cos(h),sin(h),0));t=heading(O_);right=V((sin(t),-cos(t),0));k=1 if right.dot(car)<0 else -1
 look=right*k;M=Matrix((Z.cross(look),-look,Z)).transposed().to_4x4();M=Matrix((-Z.cross(-look),-look,Z)).transposed().to_4x4()
 if M.to_3x3().determinant()<0:M=Matrix((Z.cross(look),-look,Z)).transposed().to_4x4()
 M.translation=pt(0,k*14.1,float(R.grade(O_))-1.05);sl=(float(R.grade(O_+4))-float(R.grade(O_-4)))/8;M=M@rot('Y',-degrees(atan(sl))*(1 if (M.to_3x3()@X).dot(V((cos(t),sin(t),0)))>0 else -1))
 b.box((0,0,0),(10.6,.26,1.95),FOAM,M,.07);K=M@at(0,-.135,0)@F;flat(b,rect(5.16,.84),DEEP,K);letters(b,'MAX. HEIGHT:',1,FOAM,K@at(-2.2,.0,.02),None,5.1,.013);letters(b,'1 WHALE',1,GOLD,K@at(2.75,.0,.02),None,3.9,.013)
 for s in (-1,1):
  hoop(b,.72,.2,M@at(s*6.9,-.02,.0)@F,[RED,FOAM],16,7);p.brass.box((s*4.3,.02,1.05),(.3,.5,.36),BRASS[2],M,.04)
# the layers of the arch itself: broken slabs that hang down along both sides and get deeper towards the cliffs
 r=Random(21)
 for s in (-1,1):
  for row,(v0,th,out_) in enumerate(((0,1.7,.95),(9.5,1.35,.5),(16.5,2.0,1.),(22.5,1.5,.55),(26.,2.2,.9))):
   drop=.55+sum((1.7,1.35,2.0,1.5,2.2)[:row]);c=('f08c4e','ffc27c','e06a3e','f7b070','cf5636')[row]
   for side in (-1,1):
    v=v0+r.uniform(-.8,.8)*(row>0)
    while v<36:
     l=r.uniform(4.2,8.5);a,b_=side*v,side*(v+l);o=out_+r.uniform(-.22,.28);m=(a+b_)/2;zt=lambda q:float(R.grade(O_+q))-drop
     P=[];
     for q,e in ((a,.16),(a+side*.3,0),(b_-side*.3,0),(b_,.16)):
      for u,z in ((11.4,0),(12.8+o-.3-e,0),(12.8+o-e,-.22),(12.8+o-.06-e,-th+.25),(12.8+o-.42-e,-th),(11.4,-th)):P.append(pt(q,s*u,zt(q)+z+r.uniform(-.12,.12)))
     F_=[[i*6+j,i*6+6+j,i*6+6+(j+1)%6,i*6+(j+1)%6] for i in range(3) for j in range(6)]+[list(range(6)),list(range(18,24))];hi,lo=mix(c,'ffe2ae',.38),mix(c,'4f1f33',.42)
     p.stone.add(P,F_,[(hi,hi,c,lo,lo,c)[j] for i in range(3) for j in range(6)]+[mix(c,lo,.4)]*2,False,None,.06,pt(m,s*12.3,zt(m)-th/2));v+=l+r.uniform(-.05,.12)
 stones(p)
 # rocks that lean against the cliffs, where the arch grows out of the ground. Never on a road
 from numpy import hypot as hy
 a=np.arange(-30,R.L,1.);rx,ry,_=R.line(a);r=Random(12);done=0
 for v,u,s in ((-28,15.4,3.4),(-34,17,2.6),(28,15.4,3.5),(34,17.2,2.6),(-28,-15.4,3.3),(-34,-17,2.7),(28,-15.4,3.4),(34,-17,2.6),(-24.5,14.8,1.9),(24.5,-14.8,2.)):
  q=pt(v,u,0);d=hy(rx-q.x,ry-q.y);other=abs(a-(O_+v))>60
  if d[other].min()<16+s:print('no rock at',v,u,'- too close to the road below');continue
  zz=[ground(q.x+s*1.3*cos(c),q.y+s*1.3*sin(c)) for c in np.arange(0,6.3,.5)];lo,hi=min(zz),float(R.grade(O_+v))-1.2
  if hi-lo<1.2:continue
  B0=Batch(60+done);m=max(4,round((hi-lo+1.5)/2.1));stack(B0,[(s*(1.22-.5*i/m)*r.uniform(.9,1.1),(hi-lo+1.5)/m*r.uniform(.8,1.2)) for i in range(m)],9,70+done,0,0,0,(r.uniform(-.3,.3),r.uniform(-.3,.3)),.9,done*3)
  b2=p.stone;n=len(b2.v);b2.v+=[Matrix.Translation(V((q.x,q.y,lo-1.5)))@w for w in B0.v];b2.f+=[tuple(n+i for i in f) for f in B0.f];b2.c+=B0.c;b2.sm+=B0.sm;done+=1
 print(done,'rocks at the feet');return p
if __name__=='__main__':
 M=fresh('Rock arch')
 o=[bridge().save('Rock arch • bridge',M,1,collection='04'),rim().save('Rock arch • rim',M,1,collection='04'),trim().save('Rock arch • trim',M,0,collection='07')];lighter(o[2],.4);store('rock-arch.blend')
