"""The Redwater Regatta: a grandstand, a start arch and eight rowing boats on wheels, postponed since 1911. Metres, Z up.

  blender -b --factory-startup --python-exit-code 1 -P build.py          writes regatta.blend next to this file

'Regatta stand' faces -Y. 'Regatta start' goes over the track, cars drive through along X. 'Regatta boat 1' to 'Regatta boat 8' are the
starting grid, bow along +X, one mesh each, so every boat can sit on its own piece of ground. ' • trim' is only to look at."""
import bpy,sys,os,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True
_s=importlib.util.spec_from_file_location('lock',os.path.join(HERE,'../harbour-lock/build.py'));lock=importlib.util.module_from_spec(_s);sys.modules['lock']=lock;_s.loader.exec_module(lock)
from brush import *
from town import SEA,SEA2,DEEP,FOAM,WOOD,NIGHT,TILE
from harbour import BRASS,RED,GOLD
from lock import DUSK,face,plate,mark,words,buoy,save
STRAW='f0cf7a';BONE='fff3d6';SAND='efc48c';GREEN='3f8f5f'
FRONT=rot('X',90);BACK=rot('Z',180)@rot('X',90)                       # walls that look along -Y and +Y: first to the right, then up, then out
def block(b,p,d,col,M=None,skip='',top=None):
 """A plain box: middle, size. skip: sides nobody sees, as in 'zy' for the bottom and the -Y side. Capitals are the + sides."""
 x,y,z=(q/2 for q in d);P=[(p[0]+i*x,p[1]+j*y,p[2]+k*z) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 F=dict(z=[3,2,1,0],Z=[4,5,6,7],y=[0,1,5,4],X=[1,2,6,5],Y=[2,3,7,6],x=[3,0,4,7]);K=[k for k in F if k not in skip]
 b.add(P,[F[k] for k in K],[(top or mix(col,'ffffff',.14)) if k=='Z' else col for k in K],False,M,.02)
def disc(b,M,r,n,h,col,edge=None):
 """A round plate without a back, on a wall."""
 P=[(r*cos(tau*i/n),r*sin(tau*i/n),z) for z in (0,h) for i in range(n)];b.add(P,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i for i in range(n)]],[edge or col]*n+[col],False,M,.0)
def prism(b,M,pts,h,col,edge=None):
 """A flat shape in the XY plane of M, seen from both sides, h thick."""
 if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
 n=len(pts);b.add([(x,y,z) for z in (-h/2,h/2) for x,y in pts],[list(range(n))[::-1],[n+i for i in range(n)]]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],[col]*2+[edge or mix(col,'ffffff',.2)]*n,False,M,.01)
def handle(b,a,c,r):
 """Closes the near end of an oar that was made as a tube from a to c, with four sides."""
 t=(c-a).normalized();s=t.orthogonal().normalized();u=t.cross(s);b.add([a+(s*cos(tau*k/4)+u*sin(tau*k/4))*r for k in range(4)],[[3,2,1,0]],'f3d3a0')
def pennant(b,M,w,h,col):
 """A small flag that hangs from a string, both sides."""
 P=[(-w/2,0,0),(w/2,0,0),(0,-h,.03)];b.add(P,[[2,1,0]],col,False,M);b.add([(x,y,z-.012) for x,y,z in P],[[0,1,2]],mix(col,DUSK,.15),False,M)
def bent(b,k,M,f):
 """Moves everything added since point k: f gets and returns a point of M."""
 I=M.inverted()
 for i in range(k,len(b.v)):b.v[i]=M@V(f(I@b.v[i]))

# ---- The grandstand: 18 x 7 m, faces -Y
W=8.8;ROWS=4;DEEP_=1.35;RISE=.72;Z0=1.6;Y0=-2.2                        # half its width, rows of seats, how deep and high each is, where the first one lies
tread=lambda i:Z0+RISE*i
roof=lambda y:6.42-.08*y                                               # its underside, a little higher at the front
AISLE=.8;PITCH=1.55;SEATS=[s*(AISLE+.72+PITCH*k) for k in range(5) for s in (-1,1)]
WHO=(1,AISLE+.72);TAKEN=(1,-AISLE-.72-PITCH)                           # where he sits, and the seat a cactus has taken: row, x
def stand():
 w,p=Batch(1),Batch(2)
 prof=[(-3.3,-3.),(-3.3,1.95),(-3.08,1.95),(-3.08,1.05),(Y0,1.05)]     # parapet, walkway, then the steps
 for i in range(ROWS):prof+=[(Y0+DEEP_*i,tread(i)),(min(Y0+DEEP_*(i+1),3.2),tread(i))]
 prof+=[(3.2,roof(3.2)),(3.4,roof(3.4)),(3.4,-3.)];n=5;xs=[-W+2*W*i/n for i in range(n+1)]
 for j in range(len(prof)-1):
  (y0,z0),(y1,z1)=prof[j],prof[j+1];up=abs(y1-y0)<1e-6;b=p if up and 3<j<4+2*ROWS else w
  if j==len(prof)-2:n=11;xs=[-W+2*W*i/n for i in range(n+1)]            # the back, seen from the town
  for i in range(n):
   c=mix(DEEP,SEA,.35+.1*(i%2)) if b is p else mix(WOOD[(i*7+j*5)%3],DUSK,.0 if not up else .12)
   b.add([(xs[i],y0,z0),(xs[i+1],y0,z0),(xs[i+1],y1,z1),(xs[i],y1,z1)],[[0,1,2,3]],c,False,None,.04)
 cut=[-3.3,-3.08,-2.64,-2.2,-1.52,-.85,-.17,.5,1.18,1.85,2.52,3.2,3.4]  # upright planks at both ends, cut off along the steps
 for s in (-1,1):
  for k,(a,c) in enumerate(zip(cut,cut[1:])):
   m=(a+c)/2;h=1.95 if m<-3.08 else 1.05 if m<Y0 else roof(m) if m>3.2 else tread(int((m-Y0)/DEEP_));q=[(s*W,a,-3.),(s*W,c,-3.),(s*W,c,roof(c) if m>3.2 else h),(s*W,a,roof(a) if m>3.2 else h)];w.add(q,[[0,1,2,3][::s]],mix(WOOD[(k*7)%3],FOAM,.06),False,None,.05)
 for x in (-8.55,-3.85,3.85,8.55):
  P=[(-.15,-.15),(.15,-.15),(.15,.15),(-.15,.15)]
  for z0,z1,c in ((1.95,2.6,SEA),(2.6,3.0,FOAM),(3.0,roof(-3.18)+.02,WOOD[1])):p.add([(x+a,-3.18+c_,z) for z in (z0,z1) for a,c_ in P],[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)],c)
 m=18;a,c=-3.5,3.5;hx=9.                                              # the roof: a striped awning, 16 cm thick
 for i in range(m):
  x0,x1=-hx+i,-hx+i+1;col=(RED,FOAM)[i%2];P=[(x,y,roof(y)+t) for t in (0,.16) for x,y in ((x0,a),(x1,a),(x1,c),(x0,c))]
  p.add(P,[[3,2,1,0],[4,5,6,7],[0,1,5,4],[2,3,7,6]]+([[3,0,4,7]] if i==0 else [])+([[1,2,6,5]] if i==m-1 else []),[mix(col,DUSK,.28)]+[col]*4)
 w.shade(-.3,1.2,.78);return {'cedar':w,'enamel':p}
def seat(b,x,i,col,up=False):
 """Row i. up: folded away."""
 M=at(x,Y0+DEEP_*i+.74,tread(i));w=.6;P=[(-w,.42),(w,.42),(w,.92),(w-.2,1.1),(-w+.2,1.1),(-w,.92)]
 b.add([(u,.02+.16*(v-.42)+t,v) for t in (0,.1) for u,v in P],[list(range(6)),[6+q for q in range(6)][::-1]]+[[q,6+q,6+(q+1)%6,(q+1)%6] for q in range(1,6)],[col]*2+[mix(col,'ffffff',.25)]*5,False,M,.02)
 if up:block(b,(0,-.06,.72),(1.06,.12,.52),mix(col,DUSK,.1),M@rot('X',-8),'Y')
 else:block(b,(0,-.24,.45),(1.12,.54,.12),col,M,'Y')
def bone(b,p,q,r,M,n=5):
 """Thin in the middle, a knob at each end."""
 p,q=V(p),V(q);b.tube([p,p.lerp(q,.16),p.lerp(q,.84),q],[r*1.75,r,r,r*1.75],n,BONE,M)
def skull(b,M):
 """Looks along -Y. One surface for skull and jaw; everything in the face is painted onto it."""
 E=[((0,0,0),(.235,.262,.232)),((0,-.092,-.175),(.142,.152,.168))]
 def hit(d):
  t=0
  for c,r in E:
   o=V([-c[i]/r[i] for i in range(3)]);e=V([d[i]/r[i] for i in range(3)]);A,B,C=e.dot(e),o.dot(e),o.dot(o)-1;D=B*B-A*C
   if D>0:t=max(t,(-B+sqrt(D))/A)
  return t
 ray=lambda a,e:V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
 n,m=14,9;P=[]
 for j in range(1,m):
  for i in range(n):d=ray(tau*i/n,-pi/2+pi*j/m);P.append(d*hit(d))
 P+=[V((0,0,-1))*hit(V((0,0,-1))),V((0,0,1))*hit(V((0,0,1)))];k=n*(m-1)
 b.add(P,[[j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i] for j in range(m-2) for i in range(n)]+[[k,(i+1)%n,i] for i in range(n)]+[[k-n+i,k-n+(i+1)%n,k+1] for i in range(n)],lambda p:mix('e3c79b',BONE,min(max((p.z+.36)/.3,0),1)),True,M,0)
 def paint(Q,col,h):
  """Q: outline in the face, right and up, in metres."""
  A=[]
  for u,v in Q:d=V((u,-.24,v)).normalized();A.append(d*(hit(d)+h))
  c=sum(A,V())/len(A);d=c.normalized();A.append(d*max(hit(d)+h,c.length));N=len(Q);b.add(A,[[i,(i+1)%N,N] for i in range(N)],col,False,M,0)
 for s in (-1,1):
  c=(s*.093,.0);R=[(c[0]+.072*cos(tau*i/10),c[1]+.078*sin(tau*i/10)) for i in range(10)];paint(R,'2b1a26',.006)
  O=[(c[0]+.094*cos(tau*i/10),c[1]+.1*sin(tau*i/10)) for i in range(10)];A=[]                  # a raised rim, so the eye lies deep
  for Q,h in ((O,.0),([((p[0]*.45+q[0]*.55),(p[1]*.45+q[1]*.55)) for p,q in zip(O,R)],.026),(R,.004)):
   for u,v in Q:d=V((u,-.24,v)).normalized();A.append(d*(hit(d)+h))
  b.add(A,[[r*10+i,r*10+(i+1)%10,r*10+10+(i+1)%10,r*10+10+i] for r in (0,1) for i in range(10)],[BONE]*10+['d9b98c']*10,True,M,0)
  lid=[(c[0]+.076*cos(t),c[1]+.082*sin(t)) for t in [radians(8+164*i/6) for i in range(7)]]+[(c[0]+.025*q,c[1]+.011) for q in (-1,1)];paint(lid,'e8cfa2',.014)       # half asleep
  e=(c[0]-.012,c[1]-.028);paint([(e[0]+.019*cos(tau*i/6),e[1]+.019*sin(tau*i/6)) for i in range(6)],'ffffff',.016)
  paint([(s*.006,-.075),(s*.036,-.125),(s*.008,-.112)][::s],'2b1a26',.008)
 paint([(-.105,-.165),(-.05,-.178),(.05,-.178),(.105,-.165),(.1,-.262),(.05,-.285),(-.05,-.285),(-.1,-.262)][::-1],'4a2a30',.007)
 for i in range(6):
  u=-.09+.03*i+.0015;w=.027;o=lambda x:.22*x*x
  for v0,v1 in ((-.176,-.219),(-.227,-.268)):paint([(u,v1+o(u)*3),(u+w,v1+o(u+w)*3),(u+w,v0+o(u+w)),(u,v0+o(u))],'fffaf0',.012)
 H=M@at(.02,.02,.125)@rot('X',-7)@rot('Y',9)                            # the straw hat
 b.lathe([(.24,-.01),(.37,-.004),(.375,.026),(.235,.034)],12,[mix(STRAW,DUSK,.3),STRAW,mix(STRAW,'ffffff',.2)],H,False,(True,False));b.lathe([(.232,.03),(.226,.1),(.216,.185)],12,[RED,STRAW],H,False,(False,True))
def fan(b,x,i):
 """He has been here since 1911, elbow on his knee, and he brought a flag."""
 k=1.28;M=at(x,Y0+DEEP_*i+.42,tread(i)+.51)@Matrix.Scale(k,4);T=lambda *q:V(q)
 b.lathe([(.07,.0),(.17,.05),(.19,.15),(.09,.2)],8,[BONE],M@at(0,.05,0),True,(False,True),0,.62)
 S=[T(0,.06,.16),T(0,.075,.27),T(0,.07,.38),T(0,.045,.49),T(0,.005,.6),T(0,-.05,.71),T(0,-.12,.8)];b.tube([S[q//2] if q%2==0 else S[q//2].lerp(S[q//2+1],.5) for q in range(9)]+S[5:],[.052,.03]*4+[.052,.05,.04],4,BONE,M,False,False)
 for j in range(4):                                                    # ribs
  c=S[2].lerp(S[5],j/3.2);w=(.15,.19,.2,.17)[j]
  for s in (-1,1):b.tube([c+T(s*w*sin(a),.03-(.115)*(1-cos(a)),-.03-.028*(1-cos(a))) for a in [radians(q) for q in (8,65,120,172)]],.023,3,BONE,M,True,False)
 block(b,(0,-.19,.50),(.065,.035,.24),BONE,M)
 shR,shL=T(-.25,-.05,.7),T(.25,-.05,.7);b.tube([shR,T(-.1,-.12,.735),T(.1,-.12,.735),shL],.026,5,BONE,M)
 knR,knL=T(-.2,-.5,.12),T(.19,-.5,.12);elR=knR+T(-.03,.04,.1);wrR=T(-.2,-.37,.66);elL=T(.43,-.16,.44);wrL=T(.53,-.38,.62)
 for p,q in ((shR,elR),(elR,wrR),(shL,elL),(elL,wrL)):bone(b,p,q,.026,M)
 for s,kn in ((-1,knR),(1,knL)):
  bone(b,(s*.11,.03,.09),kn,.033,M);bone(b,kn,(kn.x,-.47,-.16),.03,M)
  B=M@at(kn.x,-.47,0);b.lathe([(.075,-.385),(.07,-.24),(.095,-.12),(.1,-.09),(.07,-.09)],7,[SEA,SEA,FOAM,NIGHT],B,False,(False,True))    # rubber boots, just in case
  b.add([(u*.075,-.02,-.395) for u in (-1,1)]+[(u*.085,-.2,-.395) for u in (-1,1)]+[(u*.05,-.255,-.395) for u in (-1,1)]+[(u*.07,-.04,-.25) for u in (-1,1)]+[(u*.065,-.19,-.31) for u in (-1,1)]+[(u*.04,-.24,-.34) for u in (-1,1)],[[0,2,8,6],[2,4,10,8],[1,7,9,3],[3,9,11,5],[6,8,9,7],[8,10,11,9],[4,5,11,10]],SEA,False,B)
  block(b,(0,-.12,-.392),(.18,.29,.035),FOAM,B,'z')
 C=M@at(-.035,-.235,1.02)@rot('Y',-11)@rot('X',2)@rot('Z',-9);skull(b,C)
 H=M@at(*wrR)@rot('Y',14);block(b,(0,-.005,.045),(.085,.05,.1),BONE,H)       # the hand on his cheek
 for q in range(4):b.tube([(-.033+.023*q,-.008,.09),(-.030+.023*q,-.034,.145),(-.020+.022*q,-.026,.19-.008*abs(q-1.5))],.013,3,BONE,H)
 pole=wrL+T(.05,-.03,.05);G=M@at(*pole)@rot('Y',4);b.tube([(0,0,-1.),(0,0,1.23)],.02,6,WOOD[1],G,False);b.lathe([(.0,1.31),(.042,1.27),(.042,1.24),(.0,1.21)][::-1],7,GOLD,G,False,(False,False))
 block(b,(-.045,.0,0),(.05,.075,.1),BONE,G)
 for q in range(4):b.tube([(-.035,-.035,-.036+.024*q),(.012,-.04,-.036+.024*q),(.036,-.006,-.036+.024*q),(.012,.028,-.036+.024*q)],.013,3,BONE,G)
 # the flag
 F=G@at(.02,0,.86)@rot('X',90);L,h=1.25,.7;wave=lambda p:(p.x,p.y-.10*(p.x/L)**2,p.z+.085*sin(p.x*5.2)*min(1,p.x*2.4));n=9;kk=len(b.v)
 U=[L*q/n for q in range(n+1)];P=[(u,v,0) for u in U for v in (-h/2,-h/2+.11,h/2-.11,h/2)]
 for sg in (1,-1):b.add([(x_,y_,sg*.006) for x_,y_,_ in P],[[4*q+r,4*q+4+r,4*q+5+r,4*q+1+r][::sg] for q in range(n) for r in range(3)],[(RED,FOAM,RED)[r] for q in range(n) for r in range(3)],False,F,.01)
 words(b,F@at(0,0,.014),[('SOON!',DEEP)],1.02,.36,L/2,0,.0,False,.03);words(b,F@rot('Y',180)@at(0,0,.014),[('SOON!',DEEP)],1.02,.36,-L/2,0,.0,False,.03);bent(b,kk,F,wave)
 N=M@at(0,-.12,.79)@rot('X',22);m=9                                     # his scarf
 b.add([((.115+.05*cos(tau*j/5))*cos(tau*i/m),(.1+.05*cos(tau*j/5))*sin(tau*i/m),.045*sin(tau*j/5)) for i in range(m) for j in range(5)],[[i*5+j,((i+1)%m)*5+j,((i+1)%m)*5+(j+1)%5,i*5+(j+1)%5] for i in range(m) for j in range(5)],[(RED,GOLD)[i%2] for i in range(m) for j in range(5)],True,N)
 for q in range(4):block(b,(.075+.006*q,-.125-.012*q,-.075-.088*q),(.105,.035,.088),(RED,GOLD)[q%2],N@rot('X',-20),'zZ' if q<3 else 'Z')
def stand_trim():
 w,p,br=Batch(11),Batch(12),Batch(13)
 r=Random(5)
 for i in range(ROWS):
  for x in SEATS:                                                      # the seats are painted like a breaking wave
   if (i,x)==(WHO[0]-1,WHO[1]):continue                                # this one broke, so there's room for his boots
   t=i-(1.2+1.1*sin(x*.62+.5));col=SEA if t<-.5 else FOAM if t<.5 else GOLD
   seat(p,x,i,mix(col,DUSK,r.uniform(0,.07)),r.random()<.16 and (i,x) not in (WHO,TAKEN) and not (i==WHO[0] and 2<x<4))
  for s in (-1,1):block(p,(s*(AISLE+.72+PITCH*2),Y0+DEEP_*i+.66,tread(i)+.2),(7.2,.12,.42),NIGHT,None,'zY')
  if i<ROWS:block(w,(0,Y0+DEEP_*i-.27,tread(i)-RISE*.75),(1.5,.54,RISE*.5),WOOD[(i*2)%3],None,'zY')
 fan(p,WHO[1],WHO[0])
 M=at(WHO[1]+PITCH,Y0+DEEP_*WHO[0]+.66,tread(WHO[0])+.52)@rot('X',90-14)          # he kept a place for somebody
 plate(p,M,0,.32,1.02,.5,.05,FOAM,0,.02);words(p,M@at(0,0,.05),[('RESERVED',RED)],.88,.25,0,.32,.015,False,.05)
 i,x=TAKEN;C=at(x,Y0+DEEP_*i+.42,tread(i)+.46);n=8                                       # this seat is taken as well
 p.lathe([(.2,0),(.36,.16),(.4,.36),(.3,.58),(.1,.68)],n,[GREEN,mix(GREEN,SEA2,.25)]*2,C,False)
 for q in range(6):t=tau*q/6;p.add([(.05*cos(t),.05*sin(t),.66),(.17*cos(t-.35),.17*sin(t-.35),.76),(.2*cos(t+.12),.2*sin(t+.12),.79),(.12*cos(t+.55),.12*sin(t+.55),.72)],[[0,1,2,3]],'ff8fae',False,C);p.add([(.05*cos(t),.05*sin(t),.65),(.17*cos(t-.35),.17*sin(t-.35),.75),(.2*cos(t+.12),.2*sin(t+.12),.78),(.12*cos(t+.55),.12*sin(t+.55),.71)],[[3,2,1,0]],'e06a92',False,C)
 # the parapet
 F=at(0,-3.3,0)@FRONT;k=22;top=lambda u:.52+.13*sin(u*tau/3.52);U=[-W+2*W*q/k for q in range(k+1)]
 p.ribbon([(u,-.6,.03) for u in U],[(u,top(u)-.13,.03) for u in U],SEA,F);p.ribbon([(u,top(u)-.13,.03) for u in U],[(u,top(u),.03) for u in U],FOAM,F)
 plate(p,F,4.45,1.24,8.3,1.02,.08,DEEP,0,.03);words(p,F@at(0,0,.08),[('UNTIL FURTHER ',FOAM),('NOTICE',GOLD)],7.8,.62,4.45,1.24,.05,False,.045)
 G=F@at(-4.35,1.33,.1)@rot('Z',2.6);plate(p,G,0,0,8.1,1.42,.1,FOAM,-.1,.04);plate(p,G,0,0,7.8,1.14,.03,RED,.1);words(p,G@at(0,0,.13),[('POSTPONED',FOAM)],7.3,.84,0,0,.04,False,.035)
 for u in (-3.92,3.92):
  for v in (-.56,.56):mark(br,G@at(u,v)@rot('Z',45),0,0,.13,.13,.125,BRASS[1])
 block(w,(0,-3.19,2.),(2*W+.1,.36,.1),WOOD[1],None)
 # the roof
 for q in range(18):
  c=(RED,FOAM)[q%2];u=-8.5+q;a=roof(-3.5)+.14;P=[(u-.5,a),(u-.5,a-.45),(u,a-.72),(u+.5,a-.45),(u+.5,a)];p.add([(x_,-3.53,z_) for x_,z_ in P],[[0,1,2,3,4]],c);p.add([(x_,-3.515,z_) for x_,z_ in P],[[4,3,2,1,0]],mix(c,DUSK,.3))
 S=at(0,-3.3,0)@FRONT;p.box((0,-3.16,7.33),(15.6,.24,1.34),FOAM,None,.06);plate(p,S,0,7.33,15.2,1.0,.02,DEEP,0);words(p,S@at(0,0,.02),[('REDWATER ',FOAM),('REGATTA',GOLD)],14.3,.8,0,7.33,.04,False,.035)
 for x in (-6,-2,2,6):w.tube([(x,-3.05,7.75),(x,-1.7,roof(-1.7)+.12)],.07,4,WOOD[2])
 for s in (-1,1):
  p.lathe([(.07,6.8),(.05,9.1)],5,FOAM,at(s*8.3,-3.1),False,(False,False));br.lathe([(.0,9.05),(.12,9.18),(.0,9.31)],6,BRASS[1],at(s*8.3,-3.1),False,(False,False));prism(p,at(s*8.3,-3.1,8.72)@FRONT,[(.05,-.3),(1.25,-.02),(.05,.28)],.03,RED if s<0 else GOLD)
 for a,c in ((-8.4,-4.),(-3.7,3.7),(4.,8.4)):                     # bunting between the posts
  n=6;R=[(a+(c-a)*q/n,-3.22,5.92-.42*4*(q/n)*(1-q/n)) for q in range(n+1)];w.tube(R,.018,3,FOAM,None,False,False)
  for q in range(n):u=V(R[q]).lerp(V(R[q+1]),.5);pennant(p,at(*u)@FRONT,.5,.55,(SEA,GOLD,RED,FOAM)[q%4])
 # what you see from the sides and from behind
 M=face(-1,-W,.55);plate(p,M,0,1.45,3.7,1.35,.08,FOAM,0,.03);words(p,M@at(0,0,.08),[('SOLD OUT',RED)],3.2,.74,0,1.45,.03,False,.035)
 buoy(p,face(1,W+.1,.9,1.5),.66,.15)
 U=U[::2];M=at(0,3.4,0)@BACK;plate(p,M,0,4.1,9.2,1.7,.1,FOAM,0,.04);words(p,M@at(0,0,.1),[('WRONG ',NIGHT),('SIDE',RED)],8.4,1.2,0,4.1,.05,False,.035)
 p.ribbon([(u,-.6,.03) for u in U],[(u,top(u)+.27,.03) for u in U],SEA,M);p.ribbon([(u,top(u)+.27,.03) for u in U],[(u,top(u)+.42,.03) for u in U],FOAM,M)
 # sand has moved in
 c=Batch(14)
 def heap(x,y,z,a,e,h):n=6;c.add([(x+a*cos(tau*i/n)*q,y+e*sin(tau*i/n)*q,z+t) for q,t in ((1,-.02),(.55,h*.7)) for i in range(n)]+[(x+.1*a,y,z+h)],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i,n+(i+1)%n,2*n] for i in range(n)],SAND,True,None,.02)
 heap(7.4,-2.62,1.05,1.3,.42,.62);heap(-7.6,-1.75,tread(0),1.1,.42,.4)
 return {'enamel':p,'cedar':w,'brass':br,'clay':c}

# ---- The start: a racing boat for eight, held up by two oarlocks. Free below: 22 m wide, 7 m high
POST=11.75;KEEL=7.28
def shell(t):
 """Half width, keel and rim of the long boat at t, -1 to 1."""
 return .62*max(1-abs(t)**2.6,0)**.8+.035,KEEL+.42*abs(t)**5,8.42+.38*abs(t)**4
def start():
 w,p,br=Batch(21),Batch(22),Batch(23);st=[-1,-.93,-.8,-.55,-.2,.2,.55,.8,.93,1];L=13.5
 q=[(-1,1),(-.97,.62),(-.62,.18),(0,0),(.62,.18),(.97,.62),(1,1)];P=[]
 for t in st:
  h,a,c=shell(t);P+=[(u*h,L*t,a+(c-a)*v) for u,v in q]
 m=7;band=[FOAM,RED,mix(RED,DUSK,.15),mix(RED,DUSK,.15),RED,FOAM];F=[[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j] for i in range(len(st)-1) for j in range(m-1)]
 p.add(P,F,[band[j] for i in range(len(st)-1) for j in range(m-1)],False,None,.02,(0,0,8.2));p.add(P,[[i*m,i*m+m-1,(i+1)*m+m-1,(i+1)*m] for i in range(len(st)-1)],[WOOD[i%3] for i in range(len(st)-1)],False,None,.03,(0,0,-90))
 e=(len(st)-1)*m;p.add(P,[list(range(m)),[e+j for j in range(m)]],GOLD,False,None,0,(0,0,8))
 for s in (-1,1):
  y=s*POST;n=8;R=[(.34,-4.),(.34,1.),(.34,2.4),(.32,3.8),(.32,5.2),(.3,6.5)];p.lathe(R,n,[WOOD[1],RED,FOAM,RED,FOAM],at(0,y),False,(True,False))
  br.lathe([(.44,6.45),(.44,6.8),(.3,6.92)],n,[BRASS[0],BRASS[1]],at(0,y),False)
  U=[(.62*sin(radians(a))*1.0,y,7.62-.66*cos(radians(a))) for a in (-95,-45,0,45,95)];U=[(U[0][0]*1.06,y,8.7)]+U+[(U[-1][0]*1.06,y,8.7)];br.tube(U,[.13]+[.16]*5+[.13],5,BRASS[1],None,True)
 return {'enamel':p,'brass':br}
def start_trim():
 p,w=Batch(31),Batch(32)
 for s in (-1,1):
  M=face(s,s*.7,0);plate(p,M,0,8.3,14.6,2.1,.12,FOAM,-.0,.05);plate(p,face(-s,s*.7),0,8.3,14.6,2.1,.02,WOOD[1]);plate(p,M,0,8.3,14.2,1.72,.02,DEEP,.12)
  T=M@at(0,0,.14);words(p,T,[('START IN ',FOAM),('5',GOLD),(' MINUTES',FOAM)],11.2,.78,0,8.68,.04,False,.035);words(p,T,[('SINCE 1911',GOLD)],6.,.56,0,7.85,.05,False,.035)
  for e in (-1,1):                                                    # the finish flag's little brother
   for i in range(2):
    for j in range(4):
     if (i+j)%2==0:mark(p,T,e*(6.3+.43*i),7.655+.43*j,.43,.43,.006,FOAM)
 for i in range(8):                                                    # oars up: they salute the winner
  y=(-9.1+2.6*i);lean=(y/9.1)*7;M=at(0,y,7.9)@rot('X',-lean);c=(RED,GOLD,SEA,FOAM)[i%4]
  w.tube([(0,0,0),(0,0,3.3)],.08,4,'f3d3a0',M,False,False);B=M@at(0,0,3.2)@rot('Z',90)@rot('X',90);A=[(-.06,0),(.06,0),(.3,.5),(.34,1.35),(.2,1.55),(-.2,1.55),(-.34,1.35),(-.3,.5)];prism(p,B,A,.09,c)
  for z in (.075,-.075):mark(p,B@(at(0,0,0) if z>0 else rot('Y',180)),0,1.02,.62,.2,.06,FOAM if c!=FOAM else RED)
 for e in (-1,1):buoy(p,at(0,e*(POST+.17),6.02 if e<0 else 5.98)@rot('X',9*e)@rot('Y',6),.6,.14)                # two good throws
 return {'enamel':p,'cedar':w}

# ---- The grid
BOATS=[('DRY RUN',RED,FOAM,GOLD),('NO HURRY',SEA,GOLD,RED),('SUNK COST',GOLD,DEEP,SEA),('OAR ELSE',DEEP,FOAM,RED),('FLAT OUT','f08a3c',FOAM,DEEP),('BUOY RACER',FOAM,RED,SEA),('SEA YOU',SEA2,FOAM,RED),('LOST',WOOD[1],GOLD,SEA)]
def boat(k):
 """Boat k, 1 to 8. Bow along +X, wheels on the ground, 5 m long."""
 name,hull,rim,hub=BOATS[k-1];b=Batch(40+k);flat=k==5;ink=NIGHT if hull in (FOAM,GOLD,SEA2) else FOAM
 st=[-1,-.62,-.15,.35,.76,1.];hw=lambda t:1.*(1-max(t,0)**2.6)**.72*(1-.2*max(-t,0)**2)+.035;kl=lambda t:.52+.5*max(t,0)**3;tp=lambda t:1.42+.42*max(t,0)**2+.14*max(-t,0)**2;L=2.5
 def sec(t,g,lift,pts):
  h=hw(t)*g;a,c=kl(t)+lift,tp(t);return [(L*t+.18*max(t,0)**2*v,u*h,a+(c-a)*v) for u,v in pts]
 O=[(-1,1),(-.97,.68),(-.8,.3),(0,0),(.8,.3),(.97,.68),(1,1)];I=[(-1,1),(-.72,.12),(.72,.12),(1,1)];A=[q for t in st for q in sec(t,1.,0,O)];B=[(q[0]+(.08 if t<-.99 else 0),*q[1:]) for t in st for q in sec(t,.88 if t<1 else .3,.12+.16*max(t,0),[(u*(1-.35*max(t,0)) if 0<v<1 else u,v) for u,v in I])];n=len(st)
 b.add(A,[[i*7+j,i*7+7+j,i*7+8+j,i*7+j+1] for i in range(n-1) for j in range(6)],[(rim,hull,mix(hull,DUSK,.16),mix(hull,DUSK,.16),hull,rim)[j] for i in range(n-1) for j in range(6)],False,None,.02,(0,0,1.25))
 inn=mix('f0c890',WOOD[1],.3);b.add(B,[[i*4+j,i*4+4+j,i*4+5+j,i*4+j+1] for i in range(n-1) for j in range(3)],[(inn,mix(inn,DUSK,.25),inn)[j] for i in range(n-1) for j in range(3)],False)
 Q=[A[i*7+j] for i in range(n) for j in (0,6)]+[B[i*4+j] for i in range(n) for j in (0,3)];m=2*n;hi=mix(rim,'ffffff',.3)
 b.add(Q,[[2*i,m+2*i,m+2*i+2,2*i+2][::-1] for i in range(n-1)]+[[2*i+1,2*i+3,m+2*i+3,m+2*i+1][::-1] for i in range(n-1)]+[[0,1,m+1,m]],hi,False,None,.02,(0,0,-90))
 e=(n-1)*7;b.add(A,[list(range(7)),[e+j for j in range(7)]],hull,False,None,.02,(0,0,1.2));e=(n-1)*4;b.add(B,[[0,1,2,3],[e+3,e+2,e+1,e]],inn)
 for x in (-1.15,.35):block(b,(x,0,1.18),(.42,1.72 if x<0 else 1.68,.09),WOOD[1],None,'zyY')
 tyre='3a2f3f';buoys=k==6
 for x,r,w in ((-1.5,.64,.44),(1.42,.45,.32)):                          # big wheels at the back, small ones in front
  front=len(b.v);y0=.98 if x<0 else .84;b.tube([(x,-y0,r),(x,y0,r)],.07,4,NIGHT,None,False,False)
  if x>0:block(b,(x,0,.56),(.3,.34,.3),NIGHT,None,'zZ')
  for s in (-1,1):
   m=10 if x<0 else 8;ro=flat and x<0 and s<0;W=at(x,s*y0,r)@rot('X',-90*s);prof=[(r*.5,w*.76),(r*.97,w*.6),(r,.0)];kk=len(b.v);N=len(prof)
   P=[(q*cos(tau*i/m+.3),q*sin(tau*i/m+.3),z) for q,z in prof for i in range(m)];F=[[j*m+i,j*m+m+i,j*m+m+(i+1)%m,j*m+(i+1)%m] for j in range(N-1) for i in range(m)];col=[((RED,FOAM)[(i//2)%2] if buoys else tyre if j else mix(tyre,'8a7a86',.25)) for j in range(N-1) for i in range(m)]
   b.add(P,F+[list(range(m)),[(N-1)*m+i for i in range(m)][::-1]],col+[hub,NIGHT],False,W,.02);mark(b,W@at(0,0,w*.76)@rot('Z',45),0,0,r*.3,r*.3,.03,BRASS[1])
   if ro:airless=range(kk,len(b.v))
  if x>0:steer=range(front,len(b.v))
 for s in (-1,1):                                                      # its number
  kk=len(b.v);col=FOAM if hull!=FOAM else RED;N=[(.37*cos(tau*i/12),.37*sin(tau*i/12),0) for i in range(12)];b.add(N,[[0,1,2,3,4,5,6],[6,7,8,9,10,11,0]],col)
  words(b,at(0,0,0),[(str(k),NIGHT if hull!=FOAM else FOAM)],.47,.47,0,0,.03,False,.035)
  for i in range(kk,len(b.v)):                                         # follows the bend of the hull
   u,v,h=b.v[i];x=.12+u;t=x/L;a,c=kl(t),tp(t);q=(1.09+v-a)/(c-a);y=float(np.interp(q,(0,.3,.68,1),(0,.8,.97,1.)))*hw(t)+.014+h;b.v[i]=V((x if s<0 else .24-x,s*y,1.09+v))
 if k!=4:
  for s in (-1,1):                                                     # oars, folded back like wings
   a,c=V((.1,s*.35,1.38)),V((-1.35,s*1.95,1.95));b.tube([a,c],.045,4,'f3d3a0',None,False,False);handle(b,a,c,.045);d=(c-a).normalized();u=d.cross(Z).normalized();N=u.cross(d);M=Matrix((N,d,-u)).transposed().to_4x4();M.translation=c;prism(b,M,[(-.07,-.05),(.07,-.05),(.2,.72),(-.2,.72)],.05,rim)
 # a racing wing with its name, to read from behind
 for y in (-.62,.62):block(b,(-2.33,y,1.8),(.12,.07,.9),NIGHT,None,'zZ')
 wing=at(-2.42,0,2.42)@rot('Y',14);block(b,(0,0,0),(.09,2.3,.56),hull,wing,'yY');w=face(-1)
 words(b,wing@at(-.045,0,0)@w,[(name,ink)],2.08,.36,0,0,.014,False,.04)
 for s in (-1,1):block(b,(0,s*1.17,.0),(.5,.05,.74),rim,wing)
 # and what happened to it while it waited
 if k==1:                                                              # a sail, mended
  b.tube([(.35,0,1.1),(.35,0,4.3)],.06,5,WOOD[1],None,False);S=[(.28,1.75),(-1.5,1.9),(-.55,3.1),(.28,4.2)];prism(b,FRONT,S,.03,FOAM);
  for s in (-1,1):plate(b,FRONT@(at(0,0,0) if s>0 else rot('Y',180))@at(-.35*s,2.45,.018)@rot('Z',9),0,0,.52,.46,.012,RED)
 elif k==2:                                                            # a cactus moved in
  G=at(-.4,0,.75);b.lathe([(.2,0),(.25,.6),(.24,1.5),(.12,1.76)],8,[GREEN,mix(GREEN,SEA2,.2)],G,False)
  for s,z,h in ((-1,.8,.62),(1,1.05,.5)):b.tube([(0,s*.15,z),(0,s*.5,z+.02),(0,s*.56,z+h)],[.12,.13,.09],6,GREEN,G,False)
  disc(b,G@at(0,0,1.76),.13,6,.08,'ff8fae')
 elif k==3:                                                            # planks over the hole, and a bucket
  for s in (-1,1):
   for q,t in ((-.18,24),(.16,-18)):plate(b,at(-1.0 if s<0 else -.7,s*(hw(-.3)*.94),1.02+q*.4)@rot('Z',0 if s<0 else 180)@rot('X',90-12)@rot('Z',t),0,0,.95,.17,.05,WOOD[0 if q<0 else 2])
  C=at(-.4,.1,.66);b.lathe([(.22,0),(.32,.5),(.27,.5),(.2,.08)],9,[RED,FOAM,mix(RED,DUSK,.4)],C,False,(False,True))
 elif k==4:                                                            # better armed than the others
  for s in (-1,1):
   for q in range(3):
    a,c=V((.7-.62*q,s*.3,1.3)),V((.45-.62*q,s*(1.35-.0*q),2.75));b.tube([a,c],.05,4,'f3d3a0',None,False,False);handle(b,a,c,.05);d=(c-a).normalized();u=X;N=u.cross(d).normalized();u=d.cross(N);M=Matrix((u,d,N)).transposed().to_4x4();M.translation=c;prism(b,M,[(-.07,-.05),(.07,-.05),(.21,.78),(-.21,.78)],.05,RED)
 elif k==6:                                                            # the loudest boat without an engine
  for s in (-1,1):b.tube([(-1.3,s*.42,1.3),(-1.9,s*.42,1.5),(-2.75,s*.42,1.72)],[.1,.1,.15],7,BRASS[1],None,False,True);disc(b,at(-2.755,s*.42,1.72)@rot('Y',-90-14),.115,7,.012,NIGHT)
 elif k==7:                                                            # took a parasol and stayed
  b.tube([(-.35,0,.8),(-.35,0,3.35)],.05,5,FOAM,None,False,False);n=8;G=at(-.35,0,3.2)@rot('Y',-9);P=[(0,0,.42)]+[(1.35*cos(tau*i/n),1.35*sin(tau*i/n),-.05) for i in range(n)];b.add(P,[[0,1+i,1+(i+1)%n] for i in range(n)],[(RED,FOAM)[i%2] for i in range(n)],False,G);b.add([(x,y,z-.012) for x,y,z in P],[[1+(i+1)%n,1+i,0] for i in range(n)],[mix((RED,FOAM)[i%2],DUSK,.35) for i in range(n)],False,G)
 elif k==8:                                                            # a map, held upside down by a stone
  M=at(-.45,0,1.36)@rot('Z',-70);plate(b,M,0,0,1.25,.9,.02,FOAM);block(b,(-.45,0,1.29),(1.0,1.1,.12),WOOD[2])
  for u,v,t,l in ((-.36,-.2,30,.34),(-.1,.0,50,.32),(.12,.12,-20,.3)):mark(b,M@at(u,v,0)@rot('Z',t),0,0,l*.62,.05,.028,RED)
  for t in (45,-45):mark(b,M@at(.38,.12,0)@rot('Z',t),0,0,.28,.07,.032 if t>0 else .036,RED)
 if flat:
  T=at(0,.98)@rot('X',7.5)@at(0,-.98)                                    # one tyre has no air left, so the boat leans over it
  for i,q in enumerate(b.v):
   if i not in steer:b.v[i]=T@q
  for i in airless:
   q=b.v[i];f=max(0,(.16-q.z)/.42);q.x=-1.5+(q.x+1.5)*(1+.9*f);q.y-=.32*f*(1 if q.y<-1.05 else -.2);q.z=max(q.z,.0)
 b.shade(.2,1.0,.86);return {'enamel':b}
def grid():
 """Where they wait, seen from the middle of the start: beside the track, noses in, 22 m free between them. Number 8 looks the other way."""
 out=[]
 for k in range(8):s=1 if k%2==0 else -1;out.append((-8.-6.4*(k//2)-(3.2 if s<0 else 0),s*13.6,(-s*26)%360 if k!=7 else (180-26)))
 return out
STAND=(8.,20.5)                                                        # just past the start, so no boat hides its signs
if __name__=='__main__':
 s=bpy.context.scene;s.name='Regatta';s.unit_settings.system='METRIC'
 for n,f,h in (('Regatta stand',stand,1),('Regatta stand • trim',stand_trim,0),('Regatta start',start,1),('Regatta start • trim',start_trim,0)):
  o=save(n,f(),h);o.location=(*STAND,0) if 'stand' in n else (0,0,0)
 for k,(x,y,t) in enumerate(grid(),1):o=save('Regatta boat %d'%k,boat(k),0);o.location=(x,y,0);o.rotation_euler.z=radians(t);o['boat']=BOATS[k-1][0]
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 bpy.ops.outliner.orphans_purge(do_recursive=True);tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons);T={o.name:tri(o.data) for o in s.objects};print('TRIANGLES',T,sum(T.values()))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'regatta.blend'),compress=True)
