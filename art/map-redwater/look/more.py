"""The pieces for the rest of the map: arches, kickers, the mine's roof, tower squares, and landmarks for the other corners.
Arches, roof and kickers keep the layout's exact driving surface (span and cone in source/pieces.py)."""
from brush import *
from ground import LAYERS
from town import SEA,SEA2,DEEP,FOAM,WOOD,NIGHT,ring
from harbour import RED,GOLD,umbrella,post
LAY=[c for _,c in LAYERS]
def span(b,length,width,reach,rise,top_paint,side_paint,under,n=26,bands=5,rough=.0,seed=3):
 """The layout's slab: local X is the way through underneath, Y runs over the top. Only the upright sides get chips.
 top_paint(stripe, y, x): stripe is the middle of the rectangle across, so a stripe keeps its edge. x and y are the corner's own, so the colour runs smoothly."""
 r=Random(seed);a=length/2;st=np.linspace(-width/2-reach,width/2+reach,n+1)
 base=np.linspace(-width/2-reach,width/2+reach,13)
 def at_(v):
  # straight between the layout's 13 sections, so the surface is the same to the millimetre
  j=min(max(int(np.searchsorted(base,v,'right'))-1,0),11);f=(v-base[j])/(base[j+1]-base[j])
  def sec(q):k=min(1,abs(q)/(width/2));t=(rise+.35)*(1-min(1,abs(q)/(width/2+reach))**2)-.35;return t,t-1.7-2.6*k**4
  p,q=sec(base[j]),sec(base[j+1]);return p[0]*(1-f)+q[0]*f,p[1]*(1-f)+q[1]*f
 T=[at_(v) for v in st];chip=[[[r.uniform(0,rough) for _ in range(bands+1)] for _ in st] for _ in (0,1)]
 for i in range(n):
  y0,y1=st[i],st[i+1];(t0,l0),(t1,l1)=T[i],T[i+1]
  xs=[-a+1.7+(2*a-3.4)*k/6 for k in range(7)]
  for k in range(6):
   P=[(xs[k],y0,t0),(xs[k+1],y0,t0),(xs[k+1],y1,t1),(xs[k],y1,t1)];b.add(P,[[0,1,2,3]],lambda p,m=(xs[k]+xs[k+1])/2:top_paint(m,p.y,p.x),False,None,.02)
  for s in (0,1):
   e=1 if s else -1
   sh=[(e*(a-1.7),y0,t0),(e*a,y0,t0-.9),(e*a,y1,t1-.9),(e*(a-1.7),y1,t1)];b.add(sh if s else sh[::-1],[[0,1,2,3]],lambda p,m=e*a:top_paint(m,p.y,m),False,None,.02)
   for k in range(bands):
    def pt(j,y,t,l,q):z=(t-.9)+(l-t+.9)*q/bands;c=0 if q in (0,bands) or j in (0,n) else chip[s][j][q];return (e*(a-c),y,z)
    P=[pt(i,y0,t0,l0,k+1),pt(i+1,y1,t1,l1,k+1),pt(i+1,y1,t1,l1,k),pt(i,y0,t0,l0,k)];b.add(P if s else P[::-1],[[0,1,2],[0,2,3]],side_paint(P[0][2],k,s),False,None,.05)
  b.add([(-a,y1,l1),(a,y1,l1),(a,y0,l0),(-a,y0,l0)],[[0,1,2,3]],under,False)
 for i,y in ((0,st[0]),(n,st[-1])):
  t,l=T[i];P=[(-a,y,l),(a,y,l),(a,y,t-.9),(a-1.7,y,t),(-a+1.7,y,t),(-a,y,t-.9)];b.add(P if i==0 else P[::-1],[list(range(6))],mix(LAY[0],'5b2233',.3),False)
def arch(w):
 """Natural arch. Layers in its sides, a worn driving line over its back."""
 b=Batch(w);l=14 if w==46 else 13
 def top(stripe,y,x):c='f3b57c' if abs(stripe)<2.6 else 'e8915a';return mix(c,'ffd9a0',.25+.2*sin(y*.9+x))
 span(b,l,w,6.5,1.1,top,lambda z,k,s:mix(LAY[(k*3+1)%10],'d8683f',.25),mix(LAY[0],'5b2233',.35),30,5,.55,w);return b
def lanes(l=68,w=24):
 """The mine's roof is a swimming lane, 60 m long. World record: nobody has managed a stroke."""
 b=Batch(9)
 def side(z,k,s):return [WOOD[0],WOOD[2],WOOD[1],mix(WOOD[2],'5b2233',.3),WOOD[0]][k]
 # painted across: the tiles are the strips of the slab itself, so nothing sticks out
 st=np.linspace(-w/2-4.2,w/2+4.2,25)
 def top(x,y):
  if abs(y)>w/2+2.2 or abs(x)>l/2-3:return FOAM
  lane=abs((y+w/2+2.2)/((w+4.4)/6)%1-.0);return FOAM if lane<.09 else mix(SEA2,DEEP,min(max((x+l/2)/l,0),1))
 a=l/2;base=np.linspace(-w/2-4.2,w/2+4.2,13);rise=.5
 def sec(q):k=min(1,abs(q)/(w/2));t=(rise+.35)*(1-min(1,abs(q)/(w/2+4.2))**2)-.35;return t,t-1.7-2.6*k**4
 def at_(v):j=min(max(int(np.searchsorted(base,v,'right'))-1,0),11);f=(v-base[j])/(base[j+1]-base[j]);p,q=sec(base[j]),sec(base[j+1]);return p[0]*(1-f)+q[0]*f,p[1]*(1-f)+q[1]*f
 X_=np.linspace(-a+1.7,a-1.7,41)
 for i in range(24):
  y0,y1=st[i],st[i+1];(t0,l0),(t1,l1)=at_(y0),at_(y1)
  for k in range(40):b.add([(X_[k],y0,t0),(X_[k+1],y0,t0),(X_[k+1],y1,t1),(X_[k],y1,t1)],[[0,1,2,3]],top((X_[k]+X_[k+1])/2,(y0+y1)/2) if i%4 else (RED if k%2 else FOAM),False,None,.015)
  for e in (-1,1):
   q=[(e*(a-1.7),y0,t0),(e*a,y0,t0-.9),(e*a,y1,t1-.9),(e*(a-1.7),y1,t1)];b.add(q if e>0 else q[::-1],[[0,1,2,3]],FOAM,False)
   for k in range(3):
    z=lambda t,l_,m:t-.9+(l_-t+.9)*m/3;P=[(e*a,y0,z(t0,l0,k+1)),(e*a,y1,z(t1,l1,k+1)),(e*a,y1,z(t1,l1,k)),(e*a,y0,z(t0,l0,k))];b.add(P if e>0 else P[::-1],[[0,1,2,3]],WOOD[(k+i)%3],False)
  b.add([(-a,y1,l1),(a,y1,l1),(a,y0,l0),(-a,y0,l0)],[[0,1,2,3]],WOOD[i%3],False)
 for y,i in ((st[0],0),(st[-1],1)):
  t,l_=at_(y);P=[(-a,y,l_),(a,y,l_),(a,y,t-.9),(a-1.7,y,t),(-a+1.7,y,t),(-a,y,t-.9)];b.add(P if not i else P[::-1],[list(range(6))],WOOD[2],False)
 return b
def plug():
 """A bath plug, 24 m across. Pulling it has been forbidden since the last time. The layout's tailings cone, to the millimetre."""
 b=Batch(11);prof=[(13.5,-.75),(12,-.02),(10.9,.2),(9.8,.5),(8.7,.88),(7.6,1.33),(6.5,1.84),(5.6,2.28),(4.2,2.28)];n=36;p=lambda r,z,i:(r*cos(tau*i/n),r*sin(tau*i/n),z)
 for i in range(n):
  for j,((r,z),(q,w)) in enumerate(zip(prof,prof[1:])):
   tile=(i//2+j)%2;c=(DEEP if tile else SEA) if j<2 else RED if j==2 else (FOAM if tile else SEA2) if j<6 else 'e2b04a' if j==6 else 'f6d27a'
   b.add([p(r,z,i),p(r,z,i+1),p(q,w,i+1),p(q,w,i)],[[0,1,2,3]],c,False,None,.02)
 b.add([p(4.2,2.28,i) for i in range(n)],[list(range(n))],'d9483a',False)
 R=lambda r0,r1,z,c:b.add([p(r0,z,i) for i in range(n)]+[p(r1,z,i) for i in range(n)],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],c,False,None,0)
 R(3.9,3.5,2.295,FOAM);b.text('DO NOT',1.15,FOAM,at(0,.75,2.31),.0);b.text('PULL',1.5,FOAM,at(0,-.85,2.31),.0);return b
def berth(hue,inset):
 """Tower square: a planked berth with a painted border. Exactly 8 x 8 m and flat."""
 b=Batch(12);n=8
 for i in range(n):b.add([(-4+i,-4,.07),(-3+i,-4,.07),(-3+i,4,.07),(-4+i,4,.07)],[[0,1,2,3]],mix(WOOD[(i*3)%3],'f3c894',.3),False,None,.05)
 for k in range(4):
  M=rot('Z',90*k);b.add([(-4,-4,.078),(4,-4,.078),(3.3,-3.3,.078),(-3.3,-3.3,.078)],[[0,1,2,3]],hue,False,M);b.add([(-4,-4,-.2),(4,-4,-.2),(4,-4,.078),(-4,-4,.078)],[[0,1,2,3]],mix(hue,'5b2233',.3),False,M)
  b.add([(-3.1,-3.1,.082),(-1.9,-3.1,.082),(-3.1,-1.9,.082)],[[0,1,2]],inset,False,M)
 q=20;b.add([(1.25*cos(tau*i/q),1.25*sin(tau*i/q),.082) for i in range(q)],[list(range(q))],inset,False);b.add([(.85*cos(tau*i/q),.85*sin(tau*i/q),.088) for i in range(q)],[list(range(q))],mix(WOOD[1],'f3c894',.4),False);return b
def quay(corners):
 """The ground plate under linked berths: pale stone with a rope of red and cream round it."""
 b=Batch(13);P=[(x,y,0.) for x,y in corners];n=len(P);b.add(P,[list(range(n))],'efc795',False);m=lambda p,k:(p[0]*k,p[1]*k,.006)
 for i in range(n):
  a,c=V(P[i]),V(P[(i+1)%n]);L=max(2,int((c-a).length/1.3))
  for k in range(L):u,v=a.lerp(c,k/L),a.lerp(c,(k+1)/L);b.add([(u.x,u.y,.006),(v.x,v.y,.006),m(v,.955),m(u,.955)],[[0,1,2,3]],RED if k%2 else FOAM,False,None,.02)
 return b
def whale(L=34.):
 """It waited for the tide longest of all. You drive through its ribs."""
 b=Batch(14);bone=lambda p:mix('d9b98d','fff3d6',min(max(p.z/5,0),1));N=11
 spine=[(-L/2+L*i/24,0,5.6+1.5*sin(pi*min(i/15,1))*(1 if i<15 else 1)-max(0,i-13)*.52) for i in range(25)];b.tube(spine,[.5-.013*i for i in range(25)],8,bone)
 for i in range(1,24,2):x,y,z=spine[i];b.box((x,0,z+.35),(.55,.35,1.1),'fbe9c6',None,.08)
 for i in range(N):
  x=-L/2+5.2+i*1.75;j=int((x+L/2)/L*24);z=spine[j][2];w=(3.4+3.6*sin(pi*(i+1.6)/(N+1.6)))
  for s in (-1,1):b.tube([(x+.25*sin(t),s*w*sin(t)*(1.0 if t<1.6 else 1-.10*(t-1.6)),z*.5+z*.5*cos(t)-(.9 if t>2.4 else 0)) for t in np.linspace(.08,2.55,9)],[.34,.36,.36,.34,.32,.3,.27,.24,.2],7,bone)
 S=[(-L/2-5.6,.35,.5),(-L/2-4.6,1.4,1.1),(-L/2-2.4,2.3,2.1),(-L/2-.2,2.2,2.9),(-L/2+1.7,1.3,2.2),(-L/2+2.4,.5,1.)];n=12  # the skull: long jaw, big eye holes
 P=[(x,w*cos(tau*k/n),2.7+h*(sin(tau*k/n) if sin(tau*k/n)>0 else .55*sin(tau*k/n))) for x,w,h in S for k in range(n)];F=[[a*n+k,a*n+(k+1)%n,a*n+n+(k+1)%n,a*n+n+k] for a in range(5) for k in range(n)];b.add(P,F+[list(range(n)),list(range(5*n,6*n))],bone,True,None,.02,(-L/2-1.6,0,2.9))
 for s in (-1,1):
  b.lathe([(.62,-.05),(.62,.1)],12,'5b2f3a',at(-L/2-.4,s*2.28,3.2)@rot('X',-90*s),False);b.tube([(-L/2-6.2,s*.5,.7),(-L/2-3.4,s*1.7,.75),(-L/2-.6,s*2.1,1.1),(-L/2+.8,s*2.,2.1)],[.2,.34,.36,.3],7,bone)
  b.tube([spine[-1],(L/2+1.6,s*1.4,1.5),(L/2+2.5,s*3.3,1.9)],[.26,.3,.12],6,bone);b.tube([(-L/2+4.6,s*3.5,1.9),(-L/2+6.4,s*5.8,.5),(-L/2+8.4,s*7.,.1)],[.4,.34,.16],7,bone)
 b.shade(-.5,1.2,.78);return b
def duck():
 """Three storeys of rubber duck. It never gave up."""
 b=Batch(15);Y1,Y2='f6a81f','ffd84a';y=lambda lo,hi:lambda p:mix(Y1,Y2,min(max((p.z-lo)/(hi-lo),0),1))
 def egg(c,r,col,sq=1.,n=20,h=10,M=None):
  T=at(*c)@(M or Matrix.Rotation(0,4,'Z'));b.add([(r[0]*sin(pi*j/h)*cos(tau*i/n),r[1]*sin(pi*j/h)*sin(tau*i/n),-r[2]*cos(pi*j/h)) for j in range(h+1) for i in range(n)],[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(h) for i in range(n)],col,True,T,0.,(0,0,0))
 egg((0,0,2.3),(4.3,3.2,2.9),lambda p:mix(Y1,Y2,min(max((p.z+2.6)/4.4,0),1)));egg((2.5,0,6.3),(2.15,2.05,2.05),lambda p:mix(Y1,Y2,min(max((p.z+2)/3.,0),1)));egg((-3.9,0,3.7),(1.6,1.2,.9),Y2,M=rot('Y',38))
 for s in (-1,1):egg((-.5,s*2.75,2.9),(2.3,.75,1.45),Y2,M=rot('Y',10));egg((3.95,s*.95,6.9),(.42,.42,.52),NIGHT,n=12,h=8);egg((4.2,s*1.02,7.08),(.15,.15,.17),'ffffff',n=8,h=5)
 egg((4.75,0,5.95),(1.25,1.0,.34),'f2622e',M=rot('Y',8));egg((4.55,0,5.6),(.95,.8,.28),'cf4a22',M=rot('Y',14));ring(b,(0,0,0),3.4,.42,at(.4,0,.55));return b
def sandcastle():
 """Everybody has time here."""
 b=Batch(16);S='f0c07c';c=lambda p:mix('d9985a','ffe0a0',min(max(p.z/6,0),1))
 def tower(x,y,r,h):
  b.lathe([(r*1.12,-.8),(r,h*.5),(r*.94,h),(r*1.12,h+.15),(r*1.12,h+.6)],12,c,at(x,y),False)
  for i in range(6):t=tau*i/6;b.box((x+r*.95*cos(t),y+r*.95*sin(t),h+.85),(.55,.55,.55),'ffdf9e',None,.08)
 for x,y,r,h in ((0,0,2.3,6.4),(4.2,-3.4,1.35,3.6),(4.2,3.4,1.35,3.9),(-4.2,3.4,1.35,3.5),(-4.2,-3.4,1.35,3.8)):tower(x,y,r,h)
 for x,y,w,d in ((0,-3.6,7,1.),(0,3.6,7,1.),(-4.4,0,1.,5.6),(4.4,0,1.,5.6)):b.box((x,y,.9),(w,d,3.),c,None,.16)
 b.lathe([(2.4,6.9),(.12,9.4)],12,SEA,None,False);b.tube([(0,0,9.2),(0,0,11.6)],.07,6,WOOD[1]);b.add([(0,0,11.5),(1.9,0,11.05),(0,0,10.5)]+[(0,.03,11.5),(1.9,.03,11.05),(0,.03,10.5)],[[0,2,1],[3,4,5]],RED,False)
 for i in range(5):t=tau*i/5+.4;b.lathe([(.32,0),(.26,.12),(.0,.2)],7,'ffe9d2',at(2.3*cos(t),2.3*sin(t),3.+.5*sin(i*2))@rot('Z',degrees(t))@rot('Y',90),False)
 M=at(7.2,-4.6,.1)@rot('Z',30);b.lathe([(.95,0),(1.35,2.1),(1.5,2.15),(1.5,2.4)],14,[RED,FOAM,FOAM],M,False,(True,False));b.lathe([(1.5,2.4),(1.25,2.1),(.85,.2),(.02,.15)],14,[FOAM,mix(RED,'3a1a2a',.4),mix(RED,'3a1a2a',.6)],M,False,(False,False));b.shade(-.5,1.5,.8);return b
def buoy(k):
 """Marks the shipping lane. Red to port, blue to starboard, sand everywhere."""
 b=Batch(17+k);c=(RED,SEA)[k];M=rot('X',(9,-7)[k])@rot('Y',(-6,8)[k]);b.lathe([(.55,-.5),(1.05,.0),(1.1,.55),(.8,.8),(.42,2.5),(.3,2.6)],12,[c,c,FOAM,c,FOAM],M,False);b.lathe([(.12,2.5),(.12,3.1),(.34,3.15),(.34,3.55),(.0,3.75)],8,[NIGHT,GOLD,GOLD,GOLD],M,False);return b
def hut(k):
 """Beach hut, 2.4 x 2.4 m, for getting changed before the swim that never comes."""
 b=Batch(20+k);c=(RED,SEA,GOLD)[k]
 for i in range(6):b.box((-1.+.4*i,0,1.1),(.4,2.4,2.6),c if i%2 else FOAM,None,.03)
 for s in (-1,1):b.add([(s*1.5,-1.5,2.25),(0,-1.5,3.5),(0,1.5,3.5),(s*1.5,1.5,2.25)]+[(s*1.5,-1.5,2.1),(0,-1.5,3.35),(0,1.5,3.35),(s*1.5,1.5,2.1)],[[0,1,2,3],[4,5,6,7],[0,1,5,4],[3,2,6,7],[0,3,7,4]],mix(c,'5b2233',.12),False,None,.02,(0,0,2.8))
 b.add([(-1.2,-1.21,2.4),(1.2,-1.21,2.4),(0,-1.21,3.4)],[[0,1,2]],FOAM,False);b.add([(-1.2,1.21,2.4),(1.2,1.21,2.4),(0,1.21,3.4)],[[2,1,0]],FOAM,False);b.box((0,-1.24,.95),(.95,.08,1.9),mix(c,'10283c',.3),None,.03);ring(b,(0,0,0),.3,.08,at(0,-1.3,2.75)@rot('X',90));return b
def flag():
 b=Batch(25);post(b,0,0,5.2,FOAM,.13)
 for i in range(5):b.lathe([(.16,0),(.16,.5)],8,RED if i%2 else FOAM,at(0,0,.2+.95*i),False)
 P=[(0,0,5.1),(1.,.15,5.),(2.,-.1,4.9),(2.,-.1,3.8),(1.,.15,3.9),(0,0,3.9)];b.add(P+[(x,y+.03,z) for x,y,z in P],[[5,4,1,0],[4,3,2,1],[6,7,10,11],[7,8,9,10]],[SEA,RED,SEA,RED],False);return b
def make(stone,paint,wood,clay):
 out={}
 def add(n,b,m):out[n]=b.save(n,m)
 add('Rock arch 46',arch(46),stone);add('Rock arch 42',arch(42),stone);add('Mine roof',lanes(),paint);add('Tailings cone',plug(),paint);add('Berth',berth(GOLD,'c9583a'),wood);add('Berth linked',berth(SEA2,DEEP),wood)
 add('Whale skeleton',whale(),clay);add('Rubber duck',duck(),paint);add('Sandcastle',sandcastle(),clay);add('Harbour flag',flag(),paint)
 for k in range(2):add('Drum buoy %d'%k,buoy(k),paint)
 for k in range(3):add('Drum beach hut %d'%k,hut(k),paint)
 return out
