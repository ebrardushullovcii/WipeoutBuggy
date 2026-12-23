"""The Fish Ladder: out of order, please use the stairs. You drive up the dry steps and fly off the top. The fish have found a real ladder.

  python build.py        writes fish-ladder.blend and fish-ladder-lods.blend next to this file

Metres, Z up, front is -Y: the high wall with the sign and the queue. The steps come up from +Y. The origin is on the ground in the middle."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from kit import *
LINE=5.;TOP=5.15;FOOT,CREST,FRONT=8.8,-7.2,-7.9;LEFT,LANE,RIGHT=-4.,3.1,4.   # the old lake; the steps and the wall in front; the lane and the strip for the fish beside it
N=25;RUN=(FOOT-CREST)/(N-1);RISE=TOP/N;WALL=1.;SUMMIT=-5.7                 # the wall beside the lane is 1 m high and ends before the summit
LX=3.56                                                              # the ladder stands beside the lane, so nobody flies into it
RED='d9361f';PINK='e8688a';BLUE='5b86c9'
def tips(y):return min(TOP,max(0,(FOOT-y)/RUN*RISE+RISE))                 # a line over the front edges of all steps
wet=lambda c,strong=.6,rust=.25:drowned(worn(c,rust,.9,.14),LINE,strong)

def sheet(b,out,put,us,vs,col):
 """A grid of faces that looks towards out."""
 us,vs=list(us),list(vs);a,p,q=(V(put(*k)) for k in ((us[0],vs[0]),(us[1],vs[0]),(us[0],vs[1])));b.sheet(put,us if (p-a).cross(q-a).dot(V(out))>0 else us[::-1],vs,col)
def steps(c,b):
 xs=np.linspace(LEFT,LANE,(8,5,3,2)[level()]);k=(1,1,2,5)[level()];tread=wet(CONCRETE,.62);riser=wet(dark(CONCRETE,.12),.75);edge=wet(YELLOW,.42,.1)
 for i in range(0,N,k):
  y=FOOT-i*RUN;z0,z1=i*RISE,min(N,i+k)*RISE;y1=y-k*RUN if i+k<N else FRONT
  sheet(c,Y,lambda x,t:V((x,y,z0+(z1-z0)*t)),xs,[1.,0.],riser);sheet(c,Z,lambda x,t:V((x,y+(y1-y)*t,z1)),xs,[0.,1.],lambda p,y=y:mix(tread(p),'31473f',.3*step(y-RUN*.45,y-RUN,p[1])) if p[1]>CREST else tread(p))
  if level()<2:                                                         # worn yellow edges
   for a,e in zip(xs,xs[1:]):b.add([(a,y+.012,z1-.075),(e,y+.012,z1-.075),(e,y+.012,z1+.008),(a,y+.012,z1+.008),(e,y-.11,z1+.008),(a,y-.11,z1+.008)],[[0,1,2,3],[3,2,4,5]],edge,False,None,.02,(0,y-.2,z1-.3))
 A=[(LEFT,FOOT+.75,-.12),(RIGHT,FOOT+.75,-.12),(RIGHT,FOOT,.13),(LEFT,FOOT,.13)];c.add(A,[[0,1,2,3]],wet(dark(CONCRETE,.1),.7),False,None,0,(0,FOOT,-9))      # a lip, so that wheels roll onto the first step

def block(y):                                                          # the wall beside the lane goes down in big steps of its own
 i=floor((FOOT-.9-y)/(RUN*3));return tips(FOOT-.9-(i+.5)*RUN*3)+WALL
def walls(c,b):
 q=wet(CONCRETE,.8);m=(5,3,2,1)[level()]
 k=(1,1,2,5)[level()]                                                   # left: follows every step
 for i in range(0,N,k):
  y=FOOT-i*RUN;e=y-k*RUN if i+k<N else FRONT;z=min(N,i+k)*RISE;h=[-1.5]+[g for g in ((1.,2.2,3.5,4.6) if level()<2 else ()) if g<z-.3]+[z];sheet(c,-X,lambda y,z:V((LEFT,y,z)),[y,e],h,q)
 E=[FOOT-.9-i*RUN*3 for i in range(9)];E=[y for y in E if y>SUMMIT]+[SUMMIT]                                                 # right: the wall in blocks, with caps
 for a,e in zip(E,E[1:]):
  z=block((a+e)/2);lo=tips(a)-RISE-.1
  sheet(c,X,lambda y,t:V((RIGHT,y,-1.5+(z+1.5)*t)),[e,(a+e)/2,a] if level()<2 else [e,a],np.linspace(0,1,m+1),q);sheet(c,-X,lambda y,t:V((LANE,y,lo+(z-lo)*t)),[a,e],[0,1],q)
  sheet(c,Z,lambda y,t:V((LANE+(RIGHT-LANE)*t,y,z)),[a,e],[0,1],q);c.add([(LANE,a,lo),(RIGHT,a,lo),(RIGHT,a,z),(LANE,a,z)],[[0,1,2,3]],q,False,None,.02,(3.5,a-1,z));b.box((3.55,(a+e)/2,z+.03),(1.0,a-e+.05,.12),wet(ORANGE,.45,.2),None,.03)
 sheet(c,-X,lambda y,t:V((LANE,y,TOP-1.2+1.2*t)),[SUMMIT,CREST],[0,1],q);z=block(E[-2]-.1);c.add([(LANE,SUMMIT,TOP),(RIGHT,SUMMIT,TOP),(RIGHT,SUMMIT,z),(LANE,SUMMIT,z)],[[0,1,2,3]],q,False,None,.02,(3.5,SUMMIT+1,TOP))
 sheet(c,X,lambda y,t:V((RIGHT,y,-1.5+(TOP+1.5)*t)),[FRONT,SUMMIT],np.linspace(0,1,m+1),q);sheet(c,Z,lambda y,x:V((x,y,TOP)),[FRONT,SUMMIT],[LANE,RIGHT],q)
 c.add([(LANE,FOOT-.9,-.2),(RIGHT,FOOT-.9,-.2),(RIGHT,FOOT,-.2),(LANE,FOOT,-.2)],[[0,1,2,3]],q,False,None,0,(3,8,-9));c.box((3.55,FOOT-.48,.0),(.9,.96,.36),q,None,.03)
 sheet(c,-Y,lambda x,t:V((x,FRONT,-1.5+(TOP+1.5)*t)),np.linspace(LEFT,RIGHT,(10,6,3,2)[level()]),np.linspace(0,1,m+2),q)               # the high wall
 b.box((0,FRONT-.03,TOP-.1),(RIGHT-LEFT+.1,.2,.24),wet(ORANGE,.0,.25),None,.03)
 if level()<3:
  for s,y,w in ((LEFT,-7.62,.42),(LEFT,-.07,.3),(LEFT,4.75,.42),(RIGHT,-7.62,.42),(RIGHT,-5.55,.3),(RIGHT,4.1,.42)):      # ribs on the long sides, between the words
   h=min(tips(y),TOP)-.35;c.box((s+(.03 if s>0 else -.03),y,h/2-.4),(.14,w,h+.8),wet(light(CONCRETE,.12),.75),None,.04)
 # what the fish ladder is called, in letters as high as the wall lets them
 if level()<3:
  hi=lambda y:tips(y)-RISE-.5
  words(b,lambda u,v,d:V((LEFT-d,-1.55-u,.5+(hi(-1.55-u)-.5)*(v+.5))),'FISH LADDER',11.4,1.,wet(CREAM,.33,.15),0,0,.045,True,.006,stretch=True)
  words(b,lambda u,v,d:V((RIGHT+d,-1.9+u,.5+(hi(-1.9+u)-.1)*(v+.5))),'NO SWIMMING',10.6,1.,wet(CREAM,.33,.15),0,0,.045,True,.006,stretch=True)

def growth(b):
 """Mussels, starfish and weed that waited for the lake to come back."""
 if level()>1:return
 q=Random(8)
 for i in range((22,11)[level()]):
  s=q.choice((-1,1));y=q.uniform(-7,5);h=tips(y)-RISE;u=q.uniform(.1,.42) if q.random()<.7 else h-.3
  if h<.8:continue
  M=at((LEFT if s<0 else RIGHT),y,min(u,h-.2))@rot('Y',90*s);mussels(b,M,q.choice((4,6,8)),.12,i)
 for i in range(6):x=q.uniform(-3.8,2.2);mussels(b,at(x,FRONT,q.uniform(.1,1.7))@rot('X',90),5,.12,50+i)
 for y,z,s in ((-5.4,.35,-1),(2.6,.35,-1),(-6.6,2.3,1),(3.3,.3,1)):starfish(b,at(LEFT if s<0 else RIGHT,y,z)@rot('Y',90*s)@rot('Z',20),.24,('ff8a5c',PINK)[y>0])
 starfish(b,at(-3.75,FRONT,1.75)@rot('X',90)@rot('Z',9),.2,PINK)
 for i in range(9):s=(-1,1)[i%2];y=-7+i*1.35;h=tips(y)-RISE-.1;weed(b,(LEFT if s<0 else RIGHT,y,h if s<0 else h+.2),(s,0,0),3,.55,i)
 for x in (-3.88,):weed(b,(x,FRONT,4.6),(0,-1,0),3,.8,int(x*9))

# ---- The fish. They stand upright, look along -Y and are about 1.3 m tall with their helmets
def fin(b,M,shape,th,col,edge=None):b.slab(shape,-th/2,th/2,col,M,edge)
def helmet(b,l,H,col,k=1.,lamp=True):
 """A climbing helmet. H: the middle of its rim."""
 n=seg(13);r=.31*k;P=[(r*1.02*cos(tau*i/n)*sin(a),r*1.12*sin(tau*i/n)*sin(a),r*.92*cos(a)) for a in (pi/2,pi/3,pi/6) for i in range(n)]+[(0,0,r*.92)]
 b.add(P,[[j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i] for j in (0,1) for i in range(n)]+[[2*n+i,2*n+(i+1)%n,3*n] for i in range(n)],col,True,H,0,(0,0,-.1))
 if level()<3:b.lathe([(r*1.13,-.035),(r*1.17,0),(r*1.08,.035)],14,dark(col,.25),H@Matrix.Diagonal((.94,1.02,1,1)),False,(False,False));
 b.add([(r*1.0*cos(tau*i/n),r*1.1*sin(tau*i/n),-.034) for i in range(n)],[list(range(n))],dark(col,.6),False,H,0,(0,0,1))
 if level()<2:
  for x in ((-.45,0,.45) if level()==0 else (0,)):b.tube([H@V((x*r,r*1.09*cos(a)*sqrt(1-x*x*.8),r*.93*sin(a)*sqrt(1-x*x*.8)+.012)) for a in np.linspace(.25,pi-.25,5)],.024*k,3,light(col,.35))
 if lamp and level()<3:b.lathe([(.07*k,-.02),(.085*k,.05)],8,NIGHT,H@at(0,-r*1.0,.13*k)@rot('X',78),False,(True,False));l.egg((0,-r*1.0-.05*k,.14*k),(.065*k,.03*k,.065*k),8,5,'fff2b8',H)
def rod(b,M,P,r,col):b.tube([M@V(p) for p in P],r,6,col)
def eye(b,H,s,x,y,z,r,look,lid,tilt,skin):
 """A big eye with a lid. look: where the pupil goes, lid: 0 wide open, 1 nearly shut."""
 E=H@at(s*x,y,z)@rot('Z',s*24);b.egg((0,0,0),(r,r*.72,r*1.06),9,6,WHITE,E);b.egg((look[0]*r*.4,-r*.6,look[1]*r*.4),(r*.42,r*.2,r*.46),7,3 if level()<3 else 2,NIGHT,E)
 if level()<1:b.egg((look[0]*r*.4+r*.14,-r*.79,look[1]*r*.4+r*.17),(r*.12,r*.05,r*.12),5,3,WHITE,E)
 if lid and level()<2:
  m=seg(10);a1=pi*(.2+.36*lid);L=E@rot('Y',s*tilt)@rot('X',22);P=[(r*1.1*sin(a1*j/3)*cos(tau*i/m),r*.86*sin(a1*j/3)*sin(tau*i/m),r*1.16*cos(a1*j/3)) for j in range(1,4) for i in range(m)]+[(0,0,r*1.16)]
  b.add(P,[[j*m+i,(j+1)*m+i,(j+1)*m+(i+1)%m,j*m+(i+1)%m] for j in (0,1) for i in range(m)]+[[3*m,i,(i+1)%m] for i in range(m)],dark(skin,.16),True,L,0,(0,0,0))
def fish(b,l,M,col,hat,arms,mood='bored',k=1.,belly=CREAM,look=(0,0),lid=.5,tilt=0,bend=0,lamp=True,stripes=None):
 """arms: for each side the points of an arm from the shoulder on, in the fish's own space."""
 M=M@Matrix.Diagonal((k,k,k,1));back=dark(col,.22)
 def skin(p):
  q=M.inverted()@V(p);c=mix(col,back,step(-.02,.3,q.y));c=mix(belly,c,step(-.23,-.12,q.y+.55*abs(q.x)*(q.z<.8)+.4*step(.62,.86,q.z)))
  return mix(c,stripes,.9*step(.35,.6,sin(q.z*21))*step(-.2,.0,q.y)) if stripes else c
 # body and tail in one: it stands on its tail
 T=[(.16,.07,.07,.1),(.2,.12,.11,.05),(.34,.21,.2,.0),(.55,.3,.29,-.03),(.76,.335,.32,-.03),(.95,.32,.3,-.02),(1.1,.25,.24,.0),(1.19,.12,.12,.01)];T=[q for i,q in enumerate(T) if i!=1 and i!=6] if level()==1 else T if level()<1 else T[::2]+[T[-1]] if level()<3 else [T[0],T[2],T[4],T[7]];n=seg(14,5)
 P=[(rx*cos(tau*i/n)+bend*(z-.3),ry*sin(tau*i/n)+y,z) for z,rx,ry,y in T for i in range(n)];m=len(T);b.add(P,[[j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i] for j in range(m-1) for i in range(n)]+[[(m-1)*n+i for i in range(n)]],skin,True,M,0,(0,0,.6))
 e=dark(col,.12);tip=mix(col,YELLOW,.35)
 fin(b,M@at(0,.06,.03)@rot('X',72),[(-.05,.18),(-.36,-.02),(-.4,-.17),(-.16,-.13),(0,-.05),(.16,-.13),(.4,-.17),(.36,-.02),(.05,.18)],.07,tip,e)
 if level()<3:fin(b,M@at(bend*.4,.2,.72)@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))),[(.0,-.3),(.16,-.32),(.3,-.1),(.31,.16),(.16,.3),(.0,.28)],.06,tip,e)
 H=M@at(bend*.66,0,.93)
 for s in (-1,1):eye(b,H,s,.185,-.2,.02,.135,(look[0]*1.,look[1]),lid,tilt,col)
 if level()<2:                                                          # thick lips
  open_=mood=='scared';A=np.linspace(-1,1,(6,4)[level()]);drop={'bored':-.045,'grin':.07,'scared':0,'tired':-.02}[mood]
  if open_:b.torus(.08,.034,10,6,PINK,H@at(0,-.35,-.2)@rot('X',84));b.egg((0,-.335,-.2),(.075,.03,.075),8,4,'4a1420',H)
  else:
   for d in (.0,-.05):b.tube([H@V((.17*a,-.335+.07*a*a,-.2+d+drop*a*a*(1 if d==0 else .6))) for a in A],.032,5,PINK if col!=PINK else 'c94a6e')
   if mood=='tired':b.slab([(-.05,0),(-.05,-.12),(0,-.16),(.05,-.12),(.05,0)],-.02,.02,'ff9db0',H@at(.03,-.36,-.24)@rot('X',80))
 for s,A in zip((-1,1),arms):
  if level()>2:break
  rod(b,M,[(s*.25,-.02,.62)]+[tuple(p) for p in A],[.075]+[.065]*(len(A)-1)+[.05],mix(col,back,.3));h=V(A[-1]);v=(h-V(A[-2] if len(A)>1 else (s*.25,-.02,.62))).normalized()
  fin(b,M@Matrix.Translation(h)@v.to_track_quat('Y','Z').to_matrix().to_4x4(),[(-.05,-.06),(.05,-.06),(.12,.1),(.08,.2),(0,.17),(-.08,.2),(-.12,.1)],.06,tip,e)
 helmet(b,l,M@at(bend*.8,.02,1.09)@rot('Y',bend*50),hat,1.,lamp)
 if level()<2:                                                          # the climbing belt
  b.lathe([(.345,-.035),(.35,.035)],14,NIGHT,M@at(bend*.3,-.03,.6)@Matrix.Diagonal((.93,.92,1,1)),False,(False,False));b.torus(.05,.016,8,4,YELLOW,M@at(bend*.3,-.35,.6)@rot('X',90))
def bones(b,l,M):
 """Has been waiting for a while. Still next."""
 B='f2ead2';b.tube([M@V((0,.02,z)) for z in (.1,.75)],.035,5,B)
 for z,w in ((.28,.15),(.4,.21),(.52,.25),(.64,.23)):
  if level()<3:b.tube([M@V(p) for p in ((-w,-.12,z-.05),(-w*.8,-.0,z+.02),(0,.03,z+.03),(w*.8,.0,z+.02),(w,-.12,z-.05))],.024,4 if level()<1 else 3,B)
 fin(b,M@at(0,.06,.03)@rot('X',72),[(-.04,.12),(-.36,-.02),(-.4,-.17),(-.22,-.1),(-.12,-.16),(0,-.05),(.12,-.16),(.22,-.1),(.4,-.17),(.36,-.02),(.04,.12)],.05,B)
 H=M@at(0,0,.92);b.egg((0,0,-.0),(.29,.27,.23),12,8,B,H);b.egg((0,-.09,-.17),(.2,.2,.1),10,5,dark(B,.08),H)
 for s in (-1,1):b.egg((s*.135,-.2,.0),(.095,.075,.1),8,5,'33302c',H)
 if level()<2:
  for i in range(5):b.box((-.12+i*.06,-.275+.012*abs(i-2)**2,-.165),(.035,.03,.07),WHITE,H,.006)
  for s,P in ((1,[(.2,0,.64),(.33,-.14,.5),(.2,-.33,.52)]),(-1,[(-.2,0,.64),(-.36,-.05,.45),(-.33,-.12,.26)])):b.tube([M@V(p) for p in P],.022,4,B)
 helmet(b,l,M@at(.02,.02,1.07)@rot('Y',9),ORANGE,.98)
def card(b,M,text,w=.34,h=.3):
 S=panel(b,M,w,h,.03,WHITE,STEEL,.025)
 if level()<2:words(b,flat(S),text,w*.7,h*.62,RED,0,0,.012,tol=.03)

def front(b,t,l):
 F=face((0,FRONT,0),X,Z);S=panel(b,F@at(-.62,3.36,.02),6.3,2.42,.16,worn(CREAM,.12,.8,.1),ORANGE,.13);f=flat(S)
 if level()<3:
  words(b,f,'OUT OF ORDER',5.75,.98,RED,0,.5,.08,True,.006);words(b,f,'PLEASE USE THE STAIRS',5.7,.48,NIGHT,0,-.42,.04,tol=.007)
  if level()<2:words(b,f,'THEY ARE ROUND THE BACK',3.3,.19,TEAL,0,-.88,.025,tol=.02)
 for x in (-3.2,1.95):b.tube([V((x,FRONT-.18,4.5)),V((x,FRONT-.18,TOP-.02))],.04,5,NIGHT)
 # the real ladder
 a,e=V((LX,FRONT-.85,-.05)),V((LX,FRONT-.12,TOP+.95));up=(e-a).normalized();n=(13,13,9,4)[level()];wd=.42
 for s in (-1,1):t.tube([a+X*s*wd,e+X*s*wd],.065,6,worn(YELLOW,.35,1.6,.1))
 for i in range(n):p=a.lerp(e,(i+.6)/n);t.tube([p-X*wd,p+X*wd],.045,5,light(WOOD,.2),None,False,False)
 on=lambda z,out=.42:a.lerp(e,z/(TOP+.95))+V((0,-out,0))
 C=[]
 def climber(z,x,turn,**k):p=on(z);M=at(LX+x,p.y,p.z)@rot('Z',turn);C.append(M@V((0,-.1,.6)));fish(b,l,M,**k)
 climber(.42,.05,-28,col=TEAL,hat=YELLOW,arms=([(-.42,.1,.78),(-.45,.33,1.0)],[(.42,.1,.85),(.32,.38,1.12)]),mood='scared',look=(0,.8),lid=0)
 climber(1.92,-.06,34,col=ORANGE,hat=TEAL,arms=([(-.42,.1,.8),(-.32,.38,1.1)],[(.45,.02,.6),(.52,-.05,.36)]),mood='tired',look=(0,-.5),lid=.75,tilt=-8,stripes=CREAM)
 climber(3.42,.04,-24,col=PINK,hat=CREAM,arms=([(-.42,.12,.86),(-.38,.36,1.15)],[(.42,.12,.8),(.34,.36,1.02)]),mood='grin',look=(.2,.8),lid=.3,tilt=12)
 # the queue
 G=lambda x,d,turn:at(x+.45,FRONT-d,-.02)@rot('Z',turn)
 bones(b,l,G(1.62,.62,14));card(b,G(1.62,.62,14)@at(.17,-.4,.52)@rot('X',80),'4')
 fish(b,l,G(.45,.6,-10),YELLOW,RED,([(-.4,-.12,.45),(-.27,-.33,.4)],[(.4,-.12,.45),(.27,-.33,.4)]),'bored',look=(.7,0),lid=.6,belly=WHITE);card(b,G(.45,.6,-10)@at(0,-.4,.5)@rot('X',80),'5')
 fish(b,l,G(-.62,.58,16),BLUE,ORANGE,([(-.42,-.05,.42),(-.34,-.1,.22)],[(.42,-.12,.55),(.36,-.3,.62)]),'tired',look=(-.5,-.4),lid=.85,tilt=6,bend=.12,stripes='3f62a0');card(b,G(-.62,.58,16)@at(.34,-.4,.86)@rot('X',80),'6')
 fish(b,l,G(-1.62,.62,-6),'8cc152','fff1d8',([(-.4,-.1,.5),(-.26,-.33,.62)],[(.4,-.1,.5),(.26,-.33,.62)]),'scared',.62,look=(0,.9),lid=0);card(b,G(-1.62,.62,-6)@at(0,-.27,.38)@rot('X',80),'907',.36,.22)
 # now serving
 S=panel(b,F@at(-3.02,1.3,.02),1.55,1.25,.1,NIGHT,YELLOW,.07);f=flat(S)
 if level()<3:words(b,f,'NOW',1.1,.2,CREAM,0,.4,.02,tol=.016);words(b,f,'SERVING',1.2,.22,CREAM,0,.14,.02,tol=.016);words(l,f,'3',.6,.46,'ff6a3c',0,-.29,.03,tol=.02)
 # one rope for all of them, and a flag on the summit
 if level()<3:
  q=[on(.1,.5)+V((-.9,0,0))]+C+[V((3.4,FRONT+.5,TOP+.05))]
  for p,r in zip(q[1:],q[2:]):b.tube([p.lerp(r,u)+V((.24*sin(pi*u),-.13*sin(pi*u),-.1*sin(pi*u))) for u in np.linspace(0,1,(6,4,3)[level()])],.028,5,RED)
 x,y=3.78,FRONT+.75;b.tube([V((x,y,TOP)),V((x,y,6.28))],.035,5,CREAM);R=[(0,.0),(.42,-.03),(.84,.02)]
 for s in (1,-1):b.add([(x+.04*sin(4*u)+.012*s,y+u*.95,6.24-h+d) for h in (0,.52) for u,d in R],[[0,1,4,3],[1,2,5,4]],RED,False,None,.02,(x-s,y+.4,6))
 if level()<3:
  for s in (1,-1):words(b,lambda u,v,d,s=s:V((x+.04*sin(4*(.42+u*s))+s*(.03+d),y+(.42+u*s)*.95,5.985+v)),'SUMMIT',.72,.2,CREAM,0,0,.006,tol=.03)
def beside(b,t,l):
 """At the foot, and halfway up the wall."""
 y=FOOT-.42;b.tube([V((3.55,y,.1)),V((3.55,y,1.5))],.06,6,STEEL);S=panel(b,face((3.62,y+.07,1.85),-X,Z),1.02,1.1,.08,CREAM,RED,.05);f=flat(S)
 if level()<3:words(b,f,'OUT OF',.8,.2,RED,0,.33,.02,tol=.016);words(b,f,'ORDER',.8,.24,RED,0,.07,.02,tol=.016);words(b,f,'USE THE STAIRS',.84,.12,NIGHT,0,-.19,.015,tol=.028)
 b.add([(-u,v,.004) for u,v in ((.34,-.3),(.34,-.4),(-.1,-.4),(-.1,-.46),(-.36,-.35),(-.1,-.24),(-.1,-.3))],[[0,6,2,1],[5,4,3]],NIGHT,False,S,0,(0,0,-1))
 yy=1.45;z=block(yy)+.09;M=at(3.78,yy,z)@rot('Z',-78)                    # the one who took the stairs and needs a break
 fish(b,l,M@at(0,.0,-.12)@rot('X',-6),'c46ad0',YELLOW,([(-.38,-.12,.42),(-.3,-.28,.3)],[(.42,-.06,.5),(.36,-.3,.62)]),'tired',look=(0,-.6),lid=.8,tilt=-10,belly='fbe3f4')
 S=panel(b,M@at(0,-.42,.34)@rot('X',80),.86,.36,.03,CREAM,NIGHT,.025)
 if level()<2:words(b,flat(S),'ARE WE THERE YET?',.76,.17,NIGHT,0,0,.01,tol=.03)

def ladder():
 c,b,t,l=(Batch(i) for i in (1,2,3,4));steps(c,b);walls(c,b);growth(b);front(b,t,l);beside(b,t,l);return {'concrete':c,'enamel':b,'timber':t,'lamp':l}
def solid():
 b=Batch();LEVEL[0]=3;d=.06;s=RISE/RUN;foot=FOOT+(RISE-d)/s;deep=foot+1.5/s;top=TOP-.0        # one flat ramp just under the edges of the steps
 y1=FOOT-(TOP-RISE+d)/s;Y_=[deep,y1,FRONT];Z_=[-1.5,TOP,TOP];P=[V((x,y,z)) for y,z in zip(Y_,Z_) for x in (LEFT-.03,LANE+.05)]+[V((x,FRONT,-1.5)) for x in (LEFT-.03,LANE+.05)]
 b.add(P,[[0,1,3,2],[2,3,5,4]],CONCRETE,False,None,0,(0,0,-30));b.add(P,[[4,5,7,6]],CONCRETE,False,None,0,(0,0,0));b.add(P,[[0,1,7,6]],CONCRETE,False,None,0,(0,0,9))
 for k in (0,1):b.add(P,[[k,2+k,4+k,6+k]],CONCRETE,False,None,0,(0,-4,1))
 def prism(x0,x1,S):                                                   # an outline in the plane of Y and Z, pulled along X
  n=len(S);E=[V((y,z)) for y,z in S];Q=[V((x,y,z)) for x in (x0,x1) for y,z in S];m=sum(Q,V())/len(Q)
  _,_,T,*_=delaunay_2d_cdt(E,[],[list(range(n))],1,1e-6)
  for k,x in ((0,x0-1),(1,x1+1)):b.add(Q,[[k*n+i for i in f] for f in T],CONCRETE,False,None,0,(m.x,m.y,m.z))
  for i in range(n):
   j=(i+1)%n;u=E[j]-E[i];o=V((u.y,-u.x));b.add(Q,[[i,j,n+j,n+i]],CONCRETE,False,None,0,(m.x,*((E[i]+E[j])/2-o)))
 prism(LANE,RIGHT+.05,[(FRONT,-1.5),(FOOT,-1.5),(FOOT,2.4),(FOOT-.9,2.4),(1.8,3.55),(SUMMIT,6.),(FRONT,6.3)])         # the strip with the fish
 prism(-1.5,2.45,[(FRONT-.95,-1.5),(FRONT,-1.5),(FRONT,2.),(FRONT-.95,1.2)]);prism(LANE,RIGHT+.05,[(FRONT-1.3,-1.5),(FRONT,-1.5),(FRONT,6.1),(FRONT-.75,5.)])           # the queue, and the ones on the ladder
 LEVEL[0]=0;return b
if __name__=='__main__':deliver(FOLDER,'fish-ladder',{'Fish Ladder':ladder},{'Fish Ladder Solid':solid()})
