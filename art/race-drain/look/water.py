"""The flood: the road's water, the pools below the jumps, the stream beside the start and the whirlpool round the drain.

All of it is one paint, 'Flood • moving water'. It needs two layers of coordinates: UVMap in metres, to the right and along the way the water runs,
and Foam: how white the water is, and how many metres a second it drifts to the left. The game's water moves along the second number of UVMap,
so it follows every bend. Round the drain that number has to be a multiple of 32 after one turn, or there's a seam."""
from drain_kit import *
J0,J1,J2,J3=R.J
def bumps(a,u,q,r):
 """White water on the standing waves: a crest that breaks, and what runs off behind it."""
 f=0*a
 for p,_ in R.crests:
  d=a-p-1.1*np.sin(u*.8+p);f=np.maximum(f,.95*ease(-2.2,-.4,d)*ease(4.5,.6,d)*ease(1.3,.9,abs(u)/r));f=np.maximum(f,.42*ease(-1,2,d)*ease(17,3,d)*(.6+.4*q))
 for p,v in R.roofs:
  dx=np.maximum(abs(u-v)-4,0);dy=np.maximum(abs(a-p)-5,0);d=np.hypot(dx,dy);f=np.maximum(f,.95*ease(1.5,.2,d))
  l=a-p-4;f=np.maximum(f,.62*ease(-1,1,l)*ease(26,4,l)*ease(1.5,.3,abs(abs(u-v)-3.6-.16*l)))                       # its wake
 for p,*_ ,g in R.jumps[:2]:l=a-p-g;f=np.maximum(f,ease(-1,0,l)*ease(30,2,l+5*q));f=np.maximum(f,.5*ease(46,14,l)*ease(-1,1,l)*(q>.1))
 for p in (J1,J2):f=np.maximum(f,.55*ease(p-34,p-19,a)*(a<p+1))
 for p in R.bridges[1:2]:
  for k in (-1,1):
   for x in (16.5,25.5):f=np.maximum(f,.9*ease(2.4,.8,np.hypot(u-k*x,a-p)))
 return f
def flood(a0,a1,n):
 """The river itself, a sheet from bank to bank. Where the ground drops away it dives into it."""
 a=np.linspace(a0,a1,ceil(a1-a0)+1)[:,None];near=np.maximum(ease(95,70,abs(a-R.over)),ease(95,70,abs(a-R.under)));sh=np.asarray(R.shoulder(a));W=sh+1.5+6.5*(1-near)*ease(a0,a0+12,a)*ease(a1,a1-12,a)
 e=ease(54,47,abs(a-R.over));W=W+(10.25-W)*e                              # on the aqueduct it stays between the rims
 t=np.linspace(-1,1,73)[None];u=W*t;edge=np.clip(u,-sh-.5,sh+.5);x,y,_=R.cross(a+0*u,u);z=R.surface(a+0*u,edge)+.05;out=abs(u)>sh+.6;g=ht(x,y);z=np.where(out&(g<z-.9),g-.4,z)
 depth=z-g;r=np.asarray(R.racing(a))+0*u;q=cloud(x,y,9,3);A=a+0*u;f=bumps(A,u,q,r)
 f=np.maximum(f,np.where(abs(u)>sh-2,ease(.75,.12,depth+.18*q)*.95,0));f=np.maximum(f,.3*ease(.5,1.2,q))
 bend=np.abs(R.line(a+14)[2]-R.line(a-14)[2])/28;f=np.maximum(f,.5*ease(.006,.015,bend)*ease(r,r+5,abs(u))*(q>-.2))
 C=paints(TIDE,(DEEP,.75*ease(r-2,r+7,abs(u))+.25*ease(.2,1.4,cloud(x,y,26,5))),('49b9bd',.55*ease(.3,1.3,cloud(x,y,17,7))))
 for p,_ in R.crests:C+=(.7*ease(9,1,abs(A-p+2))*ease(1.3,.9,abs(u)/r))[...,None]*(rgb(SUNNY)-C)
 P=np.stack([x,y,z],-1);return lambda:sheet(n,P.reshape(-1,3),grid(*z.shape),C.reshape(-1,3),'water',np.stack([u,A],-1).reshape(-1,2),np.stack([f,0*f],-1).reshape(-1,2))
WATER={}
for a0,a1 in R.sand:
 if R.FLOOD[0]-.1<=a0 and a1<=R.FLOOD[1]:n='Flood • %04d'%a0;WATER[n]=('02',flood(a0,a1,n))
def wings(i):
 """Beside the timber ramps in the river the water runs on to the edge, and over it."""
 n='Runout %d • sand'%(i+1);p=R.J[i];rows=np.linspace(p-20,p,41)[:,None];Ps=[];Fs=[];Cs=[];Us=[];Fo=[];k=0
 for s in (-1,1):
  u=s*np.linspace(14.9,27,13)[None]+0*rows;A=rows+0*u;x,y,_=R.cross(A,u);z=R.ramp_z(i,A,u)+.05;q=cloud(x,y,9,3);f=np.maximum(.55*ease(p-20,p-3,A),.95*ease(p-2.5,p-.3,A));f=np.maximum(f,.8*ease(16.4,15.1,abs(u)))
  Ps.append(np.stack([x,y,z],-1).reshape(-1,3));F=grid(*z.shape);Fs.append((F if s>0 else F[:,::-1])+k);k+=z.size;Cs.append(paints(TIDE,(SUNNY,.8*ease(p-9,p,A)),(DEEP,.4*ease(.2,1.2,q))).reshape(-1,3));Us.append(np.stack([u,A],-1).reshape(-1,2));Fo.append(np.stack([f+.15*q,0*f],-1).reshape(-1,2))
 return lambda:sheet(n,np.vstack(Ps),np.vstack(Fs),np.vstack(Cs),'water',np.vstack(Us),np.vstack(Fo))
for i in (1,2):WATER['Runout %d • sand'%(i+1)]=('02',wings(i))
def pool(i,z,side):
 """The water in a gap: white where it lands."""
 n=('Pool • weir','Pool • waterfall')[i];p,*_,gap=R.jumps[i];u=np.linspace(-side,side,60)[None];t=np.linspace(-1,1,26)[:,None];w=gap/2+3+np.maximum(abs(u)-40,0)*.1;l=gap/2+w*t;x0,y0,h=(float(v) for v in R.line(p+gap/2));L=l-gap/2
 x=x0+np.cos(h)*L+np.sin(h)*u;y=y0+np.sin(h)*L-np.cos(h)*u;zz=0*x+z;q=cloud(x,y,9,3);U=u+0*x
 land=(9.,8.)[i];f=ease(land+6,land-3,l+2*q)*(ease(27,24,abs(U)) if i else 1)+.9*ease(gap-2.5,gap-.6,l)
 if i==0:f=f*np.max([ease(7,3.6,abs(U-c)) for c in (-9.5,0,9.5)]+[ease(4,1,abs(U+35)),0*U+.25,ease(gap-2.5,gap-.6,l)],0)
 C=paints(DEEP,(TIDE,.5+.4*q),(SUNNY,.6*np.clip(f,0,1)));return n,lambda:sheet(n,np.stack([x,y,zz],-1).reshape(-1,3),grid(*x.shape),C.reshape(-1,3),'water',np.stack([U*.8,l+0*x],-1).reshape(-1,2),np.stack([np.clip(f,0,1),0*f],-1).reshape(-1,2))
POOL=[float(R.grade(J0+18))-4.6,float(R.grade(J1+24))-9.]
for i in (0,1):n,f=pool(i,POOL[i],38);WATER[n]=('08',f)
def stream():
 n='Stream • beside the start';c0,hw,_,dw=STREAM;a=np.arange(-58,J0+1.1,1.)[:,None];w=hw+(-dw+STREAM[2])/.55+.8;u=c0+w*np.linspace(-1,1,19)[None];x,y,_=R.line(a);t=R.line(a)[2];x=x+np.sin(t)*u;y=y-np.cos(t)*u;z=R.grade(a)+0*u-dw;q=cloud(x,y,8,3)
 f=np.maximum(ease(.9,.1,z-ht(x,y)+.2*q)*.95,.45*ease(.2,1.1,q));f=np.maximum(f,ease(J0-6,J0,a+0*u));C=paints(TIDE,(DEEP,.6*ease(-.5,1,cloud(x,y,14,5))),(SUNNY,.5*ease(.3,1.1,q)))
 return sheet(n,np.stack([x,y,z],-1).reshape(-1,3),grid(*z.shape),C.reshape(-1,3),'water',np.stack([u+0*x,a+0*x],-1).reshape(-1,2),np.stack([f,0*f],-1).reshape(-1,2))
WATER['Stream • beside the start']=('08',stream)
def swirl():
 """Water that goes round and round, and in. Three white arms wind into the hole."""
 n='Whirlpool • swirl';X0,Y0,rad=R.DRAIN;r=np.r_[np.linspace(4.2,12,14)[:-1],np.linspace(12,rad-15.2,30)][:,None];t=np.linspace(0,2*pi,241)[None];x,y=X0+r*np.cos(t),Y0+r*np.sin(t);g=ht(x,y);arm=np.sin(3*t+13*np.log(r));q=cloud(x,y,9,3)
 lift=ease(rad-15.2,rad-19,r)*ease(4,9,r);z=g+.35+lift*(.34*arm+.1);z=np.where(r<9,z-ease(9,4.2,r)*1.4,z)
 f=np.clip(.9*ease(.35,.95,arm+.25*q)+.9*ease(7.5,5,r)+.3*ease(.2,1.2,q),0,1);C=paints(TIDE,(DEEP,ease(26,7,r)),(SUNNY,.55*ease(-.2,.7,arm)*ease(6,16,r)),('0d4358',ease(9,4.5,r)))
 P=np.stack([x,y,z],-1).reshape(-1,3);return sheet(n,P,grid(*x.shape)[:,::-1],C.reshape(-1,3),'water',np.stack([r+0*x,t/(2*pi)*128+0*x],-1).reshape(-1,2),np.stack([f,0*f-1.6],-1).reshape(-1,2))
WATER['Whirlpool • swirl']=('08',swirl)
def curtain(p,u0,u1,z0,z1,far,cols=8):
 """A plain sheet that falls from z0 to z1 and moves `far` metres along the road meanwhile. The game's import turns it into its own falling water."""
 def f():
  T=np.linspace(0,1,25)[:,None];u=np.linspace(u0,u1,cols)[None]+0*T;t=yaw(p);b=[on(p,v) for v in u[0]];x=np.array([[q.x for q in b]])-sin(t)*far*T**.6;y=np.array([[q.y for q in b]])+cos(t)*far*T**.6;z=z0+(z1-z0)*T*T+0*u
  return sheet('fall',np.stack([x,y,z],-1).reshape(-1,3),grid(*x.shape),paints('dff3f7',(TIDE,.5+.5*np.sin(u*1.9))).reshape(-1,3),'falls')
 return f
WATER['Stream • curtain 3']=('03',curtain(J0+1.,STREAM[0]-6.6,STREAM[0]+6.6,float(R.grade(J0))-2.75,POOL[0]+.05,4.5))
