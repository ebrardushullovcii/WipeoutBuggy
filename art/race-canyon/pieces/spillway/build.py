"""The spillway under the last jump of Pipe Dream: concrete on both sides, water that runs, and a jury for everyone who ignores the writing on the wall.

  python build.py        writes spillway.blend and spillway-lods.blend next to this file

Metres, Z up. The origin is the middle of the jump's lip. +Y is the way the cars fly, +X is to their right. The far side is 20 m away and 6.8 m lower, the water 18 m below."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from race_kit import *
WET=-18.;HALF=36.                                                      # height of the water, half the length of the two walls
near=lambda z:float(np.interp(z,[-20,-18,-8,-2,0],[6.6,5.2,3.65,2.6,2.45]))         # the wall under the lip, just in front of the ground
far=lambda z:float(np.interp(z,[-20,-18,-7.4,-6.9],[14.2,15.1,16.9,16.95]))          # the wall under the far side
WATER,PALE,FOAM_='1583a4','4cc3d2','ecfbff';BROWN='8a5636'
rim=lambda u:float(np.interp(abs(u),[0,18,24,27,31,36],[-.42,-.5,-.95,-1.3,-1.15,-.1]))
def stone(top):
 def c(p):
  z=p[2];q=mix(CONCRETE,'dcdfd4',.55*noise3(p,.35));q=mix(q,'5d7078',.6*step(.52,.8,noise3((p[0]*.9+3,p[1]*.3,z*.07),1.5))*step(-17,top,z));q=mix(q,'4d8a63',.8*step(-14.6,-17.4,z+2.2*(noise3(p,.5)-.5)));return mix(q,'eef6ee',.75*exp(-((z+15.1+.5*(noise3(p,.4)-.5))/.22)**2))
 return c
orange=worn(ORANGE,.3,.6,.12);cream=worn(CREAM,.1,.7,.1);steel=worn(STEEL,.4,.6,.14)

def leaves_on(b,place,n,seed,s=(.4,.75)):drift(b,place,n,seed,s)

def walls():
 """Both walls, with their kerbs and the writing."""
 co,en,lv=Batch(1),Batch(2),Batch(3);du=1.5*(1,1.6,3,6)[level()];us=np.linspace(-HALF,HALF,int(2*HALF/du)+1);z2=np.linspace(-19.6,-7.15,(9,6,4,3)[level()])
 co.sheet(lambda u,v:V((u,far(v),v)),us,z2,stone(-7))
 rows=(12,8,5,3)[level()];co.sheet(lambda u,v:V((-u,near(-19.6+(rim(u)+19.6)*v),-19.6+(rim(u)+19.6)*v)),us,np.linspace(0,1,rows),stone(-1))
 # kerbs in the colours of the dam's road
 n=(36,24,12,6)[level()];w=2*HALF/n
 for i in range(n):
  u=-HALF+w*(i+.5);c=orange if i%2 else cream;en.box((u,18.35,-7.18),(w-.03,3.1,.36),c,None,.06);z=rim(u);r=degrees(atan2(rim(u+.5)-rim(u-.5),1));en.box((0,0,0),(w/cos(radians(r))-.02,1.25,.42),c,at(u,2.45,z)@rot('Y',-r),.06)
 for s in (-1,1):                                                       # ribs, and a pier at every end
  for u in ((19.3,27.6) if level()<3 else ()):
   P=[(s*u+i*.55,f(z)+d*e,z) for f,d,zs in ((far,-1,(-19.6,-7.6)),) for z in zs for e in (0,.75 if z<-10 else .45) for i in (-1,1)];co.add(P,[[2,3,7,6],[0,2,6,4],[1,5,7,3],[4,6,7,5]],stone(-7),False,None,.02,(s*u,far(-14)+.4,-14))
  co.box((s*(HALF+.9),17.,-13.1),(2.4,5.2,14.2),stone(-5.4),None,.12);en.box((s*(HALF+.9),17.,-5.85),(2.8,5.6,.4),cream,None,.08)
  co.box((s*(HALF+.9),3.1,-9.4),(2.4,5.,20.8),stone(2),None,.12);en.box((s*(HALF+.9),3.1,1.15),(2.8,5.4,.4),cream,None,.08)
  if s>0:leaves_on(lv,lambda q,s=s:V((s*(HALF+.9)+q.uniform(-1.1,1.1),17+q.uniform(-2.4,2.4),-5.62)),16,5)
 S=at(HALF+.9,1.6,4.6)@rot('Z',-8)@rot('X',90)                          # a sign for visitors from the desert, on the right before the jump
 for x in (-2.9,2.9):p=S@V((x,-1.6,-.25));en.box((p.x,p.y,1.7),(.36,.36,5.),steel,None,.05)
 en.box((0,0,-.12),(8.5,3.5,.26),dark(CORAL,.35),S,.05);T=panel(en,S@at(0,0,-.05),8.6,3.6,.34,'fff3dc',CORAL,.2)
 if level()<3:words(en,flat(T),'CAREFUL!',7.2,1.1,CORAL,0,.82,.08,level()<2,.01);words(en,flat(T),'REAL WATER',7.6,1.3,NAVY,0,-.7,.08,level()<2,.01)
 # the writing on the wall, for everyone who can read it too late. And for those who look back
 lean=(far(-18)-far(-7.4))/10.6;Z1=V((0,-lean,1)).normalized();F=face((0,far(-11.55)-.02,-11.55),X,Z1)
 quad(en,F,-18.2,18.2,-2.25,2.25,.03,worn(CORAL,.12,.5,.12));quad(en,F,-17.9,17.9,-1.95,1.95,.045,'fff3dc')
 words(en,flat(F),'NO JUMPING',34.,3.05,CORAL,0,0,.28 if level()<2 else .08,True,.006,edge=dark(CORAL,.35))
 lean=(near(-14)-near(-8))/6.;K=face((0,near(-6.6)+.03,-6.6),-X,V((0,-lean,1)));words(en,flat(K),'TOLD YOU SO',34,4.4,CREAM,0,0,.3 if level()<2 else .1,level()<2,.006,edge=CORAL)
 # two old drains, and what comes out of them
 for s in (-1,1):
  y=far(-12.2);M=at(s*23.4,y+.6,-12.2)@rot('X',90);en.lathe([(1.5,.3),(1.95,.35),(2.05,.7),(2.05,1.5),(1.9,1.7),(1.6,1.72),(1.5,1.4),(1.45,.2)],24,[ORANGE,light(ORANGE,.15),ORANGE,light(ORANGE,.3),dark(ORANGE,.3),NIGHT,NIGHT],M,False,(False,False));en.lathe([(1.5,.65),(1.5,.66)],24,'12303f',M,False,(False,True))
  if level()==0:
   for k in range(10):a=tau*k/10;en.lathe([(.12,0),(.12,.1),(.07,.14)],6,STEEL,M@at(1.78*cos(a),1.78*sin(a),1.68),False,(False,True))
 return {'concrete':co,'enamel':en,'leaves':lv}

def spout(b,u,y,z,r,foot,seed):
 """Water that jumps out of a drain."""
 n=seg(10,5);m=(12,8,5,4)[level()];T=np.linspace(0,1,m);q=Random(seed);P=[]
 for t in T:
  c=V((u,y-3.6*t,z-(z-foot)*t*t));w=r*(1.+.35*t);h=r*.62*(1+.2*t)
  for i in range(n):a=tau*i/n;P.append(c+V((w*cos(a)*(1+.07*sin(7*a+9*t)),-h*sin(a)*sin(atan2(2*(z-foot)*t,3.6)),h*sin(a)*cos(atan2(2*(z-foot)*t,3.6)))))
 b.add(P,[[j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i] for j in range(m-1) for i in range(n)],lambda p:mix(PALE,FOAM_,.7*step(.35,.7,noise3((p[0]*1.8,p[1]*.5,p[2]*.3),1.4))+.5*step(foot+2.5,foot,p[2])),True);b.add([tuple(p) for p in P[:n]],[list(range(n))[::-1]],PALE,False,None,0,tuple(sum(P[n:2*n],V())/n))
 for i in range((14,8,4,0)[level()]):a=q.uniform(0,tau);k=q.uniform(.35,.95);b.egg((u+cos(a)*r*1.5,y-3.6+sin(a)*r*1.2,foot+.1),(k,k,k*.7),8,5,FOAM_)

BAYS=[(58+10.8*i+1.1,58+10.8*(i+1)-1.1) for i in range(5)];SILL=-3.
curve=[(6.6,-1.55),(7.6,-1.62),(8.7,-2.1),(9.6,-3.2),(10.3,-5.2),(10.9,-8.2),(11.5,-11.8),(12.2,-15.2),(13.1,-18.05)]
def falls():
 """Five sheets of water, one from every gate. They keep the place and the name of the plain one."""
 b=Batch(9);C=curve if level()<2 else curve[::2];C=C if C[-1]==curve[-1] else C+[curve[-1]]
 for k,(a,e) in enumerate(BAYS):
  us=np.linspace(0,1,(15,9,5,3)[level()]);n=len(us)
  P=[V((a+(e-a)*u,y+.22*sin(u*17+k)*min(j/3,1)+.12*sin(u*41+j),z)) for j,(y,z) in enumerate(C) for u in us]
  b.add(P,[[j*n+i,j*n+n+i,j*n+n+i+1,j*n+i+1][::-1] for j in range(len(C)-1) for i in range(n-1)],lambda p:mix(mix('2ba0b8',PALE,step(-1.6,-7,p[2])),FOAM_,min(1,.8*step(.45,.72,noise3((p[0]*1.5,3.,p[2]*.13),1.2))+.95*step(-14.6,-17.6,p[2]+1.4*noise3((p[0],0,0),.9)))),True,None,0)
 return {'falls':b}

def river():
 """The water below, with streaks, foam where it hits something, and the first leaves of autumn."""
 b=Batch(8);nu,na=(116,58,29,10)[level()],(30,16,9,5)[level()];us=np.linspace(-111.9,118,nu+1);ys=np.linspace(-13.4,39.4,na+1) if level()>2 else np.concatenate([[-13.4,1.],np.linspace(4.6,22,na-3),[28.,39.4]])
 def c(p):
  u,y=p[0],p[1];edge=min(y-near(WET),far(WET)-y) if abs(u)<HALF+3 else 9;n=noise3((u*.11+4,y*1.15+.6*sin(u*.12),0),1.);f=.6*step(.7,.84,n)+.8*step(1.1,.1,edge+1.1*(noise3((u*.5,y,1),1)-.5))
  if 57<u<114:f+=step(7.5,.5,abs(y-14)+3*(noise3((u*.5,y*.5,2),1)-.5))
  for s in (-1,1):f+=.9*step(5,.8,hypot(u-s*23.4,y-12.2)+1.5*(noise3((u,y,3),.9)-.5))
  for x,z in TEETH:f+=.8*step(1.3,.4,abs(z-y))*step(-7,-1,u-x)*step(.5,0,u-x)
  return mix(mix(WATER,PALE,.55*step(.3,.7,noise3((u*.07,y*.35,5),1.))),FOAM_,min(f,1)*(1,1,.35,.2)[level()])
 P=[V((u,y,WET)) for y in ys for u in us];n=len(us);b.add(P,[[j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i] for j in range(len(ys)-1) for i in range(n-1)],c,False,None,0);return {'river':b}
TEETH=[(u,y) for u,o in ((42.,0),(47.5,1.7)) for y in np.arange(7.6+o,20,3.4)]

def weir():
 """Where the water comes from: five gates in a block of concrete that the bank has swallowed."""
 co,en,ru,lv,lamp=Batch(11),Batch(12),Batch(13),Batch(14),Batch(15);u0,u1=57.,113.;st=stone(3);F=6.6;B=-3.4;H=3.3
 def wallface(x0,x1,z0,z1,nx,nz):co.sheet(lambda u,v:V((u,F,v)) ,np.linspace(x1,x0,nx+1),np.linspace(z0,z1,nz+1),st)
 k=(1,1,2,4)[level()];wallface(u0,u1,-19.6,SILL,28//k,8//k);wallface(u0,u1,1.6,H,14//k,1)
 for x0,x1 in [(u0,BAYS[0][0])]+[(BAYS[i][1],BAYS[i+1][0]) for i in range(4)]+[(BAYS[4][1],u1)]:wallface(x0,x1,SILL,1.6,1,2)
 co.add([(u0,F,z) for z in (-19.6,H)]+[(u0,B,z) for z in (-19.6,H)]+[(u1,F,z) for z in (-19.6,H)]+[(u1,B,z) for z in (-19.6,H)],[[0,1,3,2],[4,6,7,5],[2,3,7,6],[1,5,7,3]],st,False,None,.02,((u0+u1)/2,F-2,-6))
 for a,e in BAYS:                                                       # dark inside
  P=[(x,y,z) for y in (F,F-2.6) for x,z in ((a,SILL),(e,SILL),(e,1.6),(a,1.6))];co.add(P,[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],[NIGHT,'2a4a58','35505c','24404d','35505c'],False,None,.02,None if False else None)
 for i in range(6):                                                     # piers with rounded noses
  u=58+10.8*i;m=seg(8,3);O=[(u-1.05,F-.1)]+[(u-1.05*cos(t),10.2+1.05*sin(t)) for t in np.linspace(0,pi,m)]+[(u+1.05,F-.1)];n=len(O);zs=[-19.6,-16.,-12,-7,-2,3.0] if level()<2 else [-19.6,3.0];P=[(x,y+(0 if q==0 else 0)+max(-2-z,0)*.14*(y>F),z) for z in zs for q,(x,y) in enumerate(O)]
  co.add(P,[[r*n+q,r*n+q+1,r*n+n+q+1,r*n+n+q][::-1] for r in range(len(zs)-1) for q in range(n-1)]+[[(len(zs)-1)*n+q for q in range(n)][::-1]],st,False,None,.02)
  en.box((u,8.,3.9),(2.5,7.2,1.8),orange if i%2 else cream,None,.1);co.box((u,8.6,6.4),(1.5,1.6,3.4),st,None,.1)
 en.box(((u0+u1)/2,8.6,8.3),(u1-u0+1.5,2.6,.5),steel,None,.08)          # the bridge that carries the winches
 for k_,(a,e) in enumerate(BAYS):
  m=(a+e)/2;g=2.4+(.5,.0,.9,.2,.6)[k_];G=face((m,10.15,g+1.35),-X,Z);en.box((m,9.95,g+1.35),(e-a-.15,.4,2.7),dark(STEEL,.05),None,.05)
  if level()<3:
   for i in range(4):x=-(e-a)/2+1.1+(e-a-2.2)*i/3;en.add([(x-.95,-1.2,.03),(x-.15,-1.2,.03),(x+.95,1.2,.03),(x+.15,1.2,.03)],[[0,1,2,3]],YELLOW if i%1==0 else CREAM,False,G,.01)
  for s in (-1,1):ru.tube([(m+s*2.6,9.6,g+2.6),(m+s*2.6,9.6,9.1)],.09,5,'8fa3ab');
  if level()<3:
   ru.lathe([(.55,-3.1),(.7,-3.1),(.7,-2.8),(.34,-2.8),(.34,2.8),(.7,2.8),(.7,3.1),(.55,3.1)],12,[RUST,ORANGE,RUST],at(m,8.8,9.25)@rot('Y',90),False,(True,True));wheel(en,at(m,10.0,9.35)@rot('X',-90),.75,CORAL,GOLD,.1)
 if level()<3:
  for y in (7.5,9.7):
   en.tube([(u0,y,9.65),(u1,y,9.65)],.07,5,CREAM)
   for u in np.linspace(u0,u1,15 if level()==0 else 8):en.box((u,y,9.05),(.12,.12,1.2),CREAM,None,.01)
 for x,y in TEETH:                                                      # blocks that slow the water down
  P=[(x-1.1,y-.85,-19.5),(x+.9,y-.85,-19.5),(x+.9,y+.85,-19.5),(x-1.1,y+.85,-19.5),(x-.3,y-.75,-16.7),(x+.8,y-.75,-16.7),(x+.8,y+.75,-16.7),(x-.3,y+.75,-16.7)];co.add(P,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],lambda p:mix('4d8a63',CONCRETE,step(-18.4,-17.2,p[2])),False,None,.03,(x,y,-18))
 drift(lv,lambda q:V((q.uniform(u0+1,u1-1),q.uniform(B+.3,4),H+.04)),70,9,(.5,.9))
 return {'concrete':co,'enamel':en,'rusty':ru,'leaves':lv}

def beaver(b,M,hat,mood,seed):
 """One of the three. mood: 1 is happy, -1 is not."""
 fur=lambda p:mix(BROWN,'5e3826',.45*noise3(p,3.));T=lambda *a:M@at(*a);e=lambda c,r,n,m,col,Q=M:b.egg(c,r,n,m,col,Q)
 e((0,.1,.75),(.72,.62,.85),14,8,fur);e((0,-.28,.62),(.52,.36,.62),12,6,'c99a6c');H=T(0,-.12,1.85)@rot('X',4 if mood>0 else 9);e((0,0,0),(.6,.54,.52),14,8,fur,H)
 for s in (-1,1):
  e((s*.2,-.47,-.14),(.25,.2,.18),9,5,'c99a6c',H);e((s*.5,.1,.36),(.15,.1,.16),7,4,'5e3826',H)
  if level()<2:e((s*.21,-.43,.16),(.13,.1,.15),8,5,WHITE,H);e((s*.2,-.52,.15),(.065,.05,.08),6,4,NIGHT,H);b.box((s*.21,-.5,.34),(.27,.07,.07),'4a2a1c',H@at(s*.21,-.5,.34)@rot('Y',(-s*20) if mood<0 else s*12)@at(-s*.21,.5,-.34),.015)
 e((0,-.66,.0),(.13,.1,.1),8,5,NIGHT,H)
 if level()<3:
  for s in (-1,1):b.box((s*.085,-.6,-.34),(.155,.07,.26),'fffbe8',H,.02)
 n=seg(16,8);b.lathe([(.8,.24),(.8,.3),(.6,.32),(.58,.5),(.44,.72),(.2,.83),(0.02,.85)],n,[dark(hat,.15),light(hat,.2),hat,hat,hat,light(hat,.1)],H@at(0,.02,0)@rot('X',-6),True,(True,False));b.box((0,.02,.74),(.14,.9,.16),light(hat,.3),H@rot('X',-6),.04)
 b.add([(-.3,.55,.15),(.3,.55,.15),(.42,1.3,.1),(.2,1.7,.12),(-.2,1.7,.12),(-.42,1.3,.1)]+[(-.3,.55,.3),(.3,.55,.3),(.42,1.3,.24),(.2,1.7,.24),(-.2,1.7,.24),(-.42,1.3,.24)],[[6,7,8,9,10,11],[5,4,3,2,1,0]]+[[i,(i+1)%6,6+(i+1)%6,6+i] for i in range(6)],'4a3530',False,M,.03)
def judges():
 """TEN. NINE. And one who has read the wall."""
 b,ti,lv=Batch(21),Batch(22),Batch(23)
 for k,(x,t,hat,c) in enumerate(((-2.6,'10',YELLOW,TEAL),(0,'9',ORANGE,TEAL),(2.6,'NO',CREAM,CORAL))):
  M=JUDGE@at(x,.3,3.2);beaver(b,M@Matrix.Scale(1.12,4),hat,(1,1,-1)[k],k)
  hand=V((.75,-.75,2.0));b.tube([M@V((.62,-.1,1.25)),M@V((.95,-.45,1.35)),M@hand],[.17,.15,.13],7,BROWN);b.tube([M@V((-.62,-.1,1.25)),M@V((-.8,-.55,1.0)),M@V((-.5,-.9,.95))],[.17,.15,.13],7,BROWN)
  ti.tube([M@(hand+V((0,-.05,-.35))),M@(hand+V((0,-.05,.9)))],.07,6,WOOD);P=M@at(.75,-.86,3.35)@rot('X',90)@rot('Z',(6,-5,8)[k]);b.lathe([(1.0,-.05),(1.08,0),(1.0,.05)],22,[c,c],P,False,(True,False));b.lathe([(.98,.05),(.98,.06)],22,'fff6e2',P,False,(False,True))
  words(b,flat(P@at(0,0,.06)),t,1.35,1.05,c,0,0,.03,tol=.01)
 F=JUDGE@at(0,-1.66,3.15)@rot('X',90);b.box((0,0,.03),(7.6,1.3,.1),dark(NAVY,.3),F,.02);T=panel(b,F,7.7,1.35,.14,NAVY,GOLD,.1)
 if level()<3:words(b,flat(T),'DAM JURY',5.2,.95,CREAM,0,0,.05,level()<2,.012);[leaf(b,T@at(s,0,.03)@rot('Z',20),.75,ORANGE) for s in (-3.2,3.2)]
 if level()<2:                                                          # what juries need: mugs, and something to chew
  for x,c in ((-3.6,CORAL),(1.35,TEAL)):b.lathe([(.16,0),(.18,.36)],10,c,JUDGE@at(x,-1.15,3.92),False,(False,True))
  for i in range(3):ti.tube([JUDGE@V((-1.7+.3*i,-1.4,4.0)),JUDGE@V((-.9+.2*i,-1.05,4.0+.05*i))],.09,6,[light(WOOD,.2),'7a4b35'][i%2])
 roof=lambda u,v:JUDGE@V((u,v,7.95+.0*u))
 return {'enamel':b,'timber':ti,'leaves':lv}
JUDGE=at(43.,32.,-10.7)@rot('Z',-52)@Matrix.Scale(1.2,4)
def stand():
 """What a car hits: the timber stand of the jury. Trestle is one of the words that make a thing solid."""
 t=Batch(24);w=[WOOD,light(WOOD,.12),dark(WOOD,.12)]
 for x in (-3.7,0,3.7):
  for y in (-1.3,1.5):t.box((x,y,-.1),(.5,.5,5.4),w[int(x+y)%3],JUDGE,.05)
 for y in (-1.3,1.5):t.box((0,y,1.9),(8.2,.3,.45),w[2],JUDGE,.04)
 n=(9,6,4,2)[level()]
 for i in range(n):t.box((-4.2+8.4*(i+.5)/n,.32,2.6),(8.4/n-.04,3.4,.25),w[i%3],JUDGE,.03)
 t.box((0,-1.35,3.3),(8.3,.35,1.2),w[0],JUDGE,.05);t.box((0,-1.25,3.86),(8.6,.95,.16),w[1],JUDGE,.04)
 for s in (-1,1):
  t.box((s*4.0,.4,3.3),(.3,3.2,1.1),w[2],JUDGE,.04)
  if level()<2:a,e=V((s*3.6,-1.62,-1.6)),V((s*.2,-1.62,1.7));t.tube([JUDGE@a,JUDGE@e],.13,5,w[1])
 return {'timber':t}
def drains():
 """The two spouts, and a duck that took the short way from the dam."""
 w,b=Batch(26),Batch(27)
 for s in (-1,1):spout(w,s*23.4,far(-12.2)-.9,-12.6,1.32,WET,s+4)
 y=far(-12.2)-1.1;M=at(-23.4,y,-12.75)@Matrix.Scale(1.05,4);duck(b,M,10,None,False,30,50);b.torus(1.0,.28,24,8,[CORAL,CREAM]*4,M@at(0,.05,.55));return {'river':w,'enamel':b}
MODELS={'Timber face 3':walls,'Spillway • curtain 2':falls,'River • spillway':river,'Spillway • weir':weir,'Spillway • drains':drains,'Spillway jury • trestle':stand,'Spillway • jury':judges}
def flow(name,me):
 """The same two sets of coordinates as the game's own falls: UVMap is metres across and down, Part runs from 0 to 1 over each sheet."""
 if 'curtain' not in name:return
 z=[-q[1] for q in curve];way=np.concatenate([[0],np.cumsum([hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(curve,curve[1:])])])
 for layer in ('UVMap','Part'):
  uv=me.uv_layers.new(name=layer)
  for l in me.loops:
   p=me.vertices[l.vertex_index].co;a,e=min(BAYS,key=lambda q:abs(p.x-sum(q)/2));d=float(np.interp(-p.z,z,way));uv.data[l.index].uv=(p.x-a,1-d) if layer=='UVMap' else ((p.x-a)/(e-a),1-d/way[-1])
if __name__=='__main__':save(FOLDER,'spillway',MODELS,('Spillway jury • trestle',),flow)
