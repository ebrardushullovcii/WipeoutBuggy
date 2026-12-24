# The effect icons that weapons-and-items doesn't have: nine, and the five of docs/more-effects.md. Rule of the family: weapons have eyes, effects are things with a gag and never do.
# ONLY="lucky magnet" PX=320 SPP=8 blender -b -t 3 -P effects.py
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/common.py').read())
begin();tint('skin','e08a55',.45);tint('skindk','b5623a',.5);tint('lemon','ffe14a',.35);tint('pink','ff6fae',.4);tint('leaf','7ad03a',.5);tint('wurst','c4472a',.3);tint('crayon','58c030',.8);tint('bun','f0a24a',.55);tint('crumb','ffe2a0',.8);tint('cactus','4fb544',.5)
def plaster(b,M,l=.62,w=.21,t=.035,c='skin'):
 # sticking plaster: rounded strip, pad and air holes
 with b.on(M):
  o=[(l/2-w/2+w/2*cos(a),w/2*sin(a)) for a in [radians(-90+18*i) for i in range(11)]];o+=[(-x,-y) for x,y in o];m=b.mat;b.mat=c
  b.prism(o,t,'cream',None,.012);b.box((w*1.05,w*.86,t*.6),'white',.012,T((0,0,t*.5)));b.mat='paint'
  for sx in(-1,1):
   for i in(0,1):
    for j in(-1,1):b.lathe([(.013,0),(.013,.006)],'orange',6,T((sx*(l*.29+i*.07),j*w*.2,t/2)))
  b.mat=m
def burst(n,r,q,seed=1,sq=1):
 g=random.Random(seed);return [((r*g.uniform(.86,1.12) if i%2==0 else r*q*g.uniform(.92,1.08))*sin(i*pi/n),sq*(r*g.uniform(.86,1.12) if i%2==0 else r*q)*cos(i*pi/n)) for i in range(2*n)]
def fx_longer(b):
 # an hourglass that can't run out: someone put a clothespin on its neck
 with b.at(r=(0,-10,0)):
  prof=[(.10,-.0),(.11,.10),(.20,.21),(.40,.36),(.52,.54),(.54,.70),(.50,.86),(.46,.92)]
  for s in(-1,1):
   sand=(lambda i,j:'glass' if i>5 else 'yellow') if s>0 else (lambda i,j:'yellow' if i>5 else 'glass')
   P=[(r,z) for r,z in prof];b.mat='paint';b.lathe([(r,s*z) for r,z in P],sand,28)
   b.lathe([(.60,s*.90),(.69,s*.93),(.70,s*1.03),(.66,s*1.10),(.0,s*1.11)],['navy','coral','coral','coral'],30);b.lathe([(.705,s*.955),(.725,s*.97),(.725,s*1.0),(.705,s*1.015)],'cream',30,cap=False)
   b.tube([(-.34,-.36,s*.44),(-.40,-.385,s*.58),(-.385,-.38,s*.74)],[.015,.045,.02],'white',7,sm=3)
  for a in(20,160,215):b.lathe([(.062,-.92),(.05,-.6),(.075,0),(.05,.6),(.062,.92)],'coral',10,T((.60*cos(radians(a)),.60*sin(radians(a)),0)))
  # clothespin, rolled so both its legs show
  with b.on(T((.02,-.02,0),(0,-6,0))@T(r=(52,0,0))):
   for s in(-1,1):
    with b.at((0,0,0),(0,0,0)):
     L=[(-.30,.05),(-.22,.11),(-.12,.09),(.0,.095),(.12,.09),(.24,.08),(.62,.10),(1.34,.40),(1.40,.52),(1.32,.58),(.62,.31),(.0,.30),(-.26,.24)]
     b.prism([(x,s*z) for x,z in L],.40,'mint','teal',.035,frame(X,Z,-Y))
   b.ring((.50,0,0),.135,.05,'chrome',20,8,M=T((0,-.20,0))@T((.50,0,0))@T(r=(90,0,0))@T((-.50,0,0)));b.ring((.50,0,0),.135,.05,'chrome',20,8,M=T((0,.20,0))@T((.50,0,0))@T(r=(90,0,0))@T((-.50,0,0)))
   for s in(-1,1):b.tube([(.50,-.22,s*.13),(.30,-.235,s*.24),(.18,-.235,s*.33),(.18,.235,s*.33)],.042,'chrome',7,sm=2)
def fx_bounce(b):
 # a flip-flop with far too much suspension
 n=74;turns=3.4;b.tube([(.52*cos(tau*turns*i/(n-1)),.52*sin(tau*turns*i/(n-1)),-1.06+1.10*i/(n-1)) for i in range(n)],.105,'coral',10,up=Z,ends=True)
 b.lathe([(.62,-1.28),(.70,-1.23),(.70,-1.14),(.60,-1.09),(0,-1.09)],['navy','navy','slate','slate'],26)
 out=[(-1.12,.0),(-1.05,.26),(-.82,.38),(-.50,.37),(-.12,.33),(.28,.42),(.66,.52),(.98,.46),(1.17,.22),(1.20,-.04),(1.08,-.30),(.80,-.44),(.44,-.42),(.05,-.33),(-.40,-.34),(-.80,-.36),(-1.04,-.24)]
 out=[(p.x,p.y*1.12) for p in catmull(out,4,True)]
 with b.on(T((.02,0,.40),(0,-20,0))@T(r=(56,0,0))@T(r=(0,0,-3))):
  b.prism(out,.17,'teal','teal',.05);b.prism(out,.12,'cream','cream',.04,T((0,0,.12)));b.prism([(x*.97,y*.95) for x,y in out],.13,'yellow','orange',.045,T((0,0,.225)))
  b.prism([(p.x*.92,p.y*.96) for p in catmull([(-.86,0),(-.72,.2),(-.4,.17),(0,.12),(.36,.26),(.62,.24),(.66,-.02),(.52,-.22),(.2,-.24),(-.2,-.17),(-.7,-.2)],4,True)],.02,'orange',None,.006,T((0,0,.292)))
  for x,y,r in((.84,.33,.115),(.96,.13,.08),(.97,-.05,.07),(.91,-.20,.062),(.81,-.33,.056)):b.lathe([(r,.28),(r*.96,.302),(0,.303)],'orange',14,T((x,y,0)))
  for s in(-1,1):b.tube([(.62,.07,.30),(.52,.08+s*.05,.42),(.26,.06+s*.24,.47),(-.10,s*.40,.42),(-.30,s*.44,.24)],[(.05,.06),(.045,.085),(.04,.095),(.04,.10),(.04,.10)],'navy',10,up=Z,sm=4,ends=True)
  b.ball((.62,.07,.40),(.10,.10,.09),'navy',12,7)
 for s in(-1,1):
  for x,z,l,a in((.92,-.62,.34,28),(1.0,-.92,.36,6)):q=V((s*x,0,z));b.tube([q,q+V((s*l*cos(radians(a)),0,l*sin(radians(a))))],[.035,.075],'cream',9,ends=True)
def fx_crit(b):
 # hit so hard that the dentures left without their owner
 b.prism(burst(11,1.30,.62,4),.10,'red','red',.03,FRONT((0,.55,0)));b.prism(burst(11,1.02,.62,4),.10,'yellow','orange',.03,FRONT((0,.44,0)));b.prism(burst(11,.72,.62,4),.10,'cream','yellow',.03,FRONT((0,.34,0)))
 def jaw(M,s,miss=()):
  with b.on(M):
   arc=lambda t,r,ry:(r*sin(t),-ry*cos(t))
   A=[radians(-104+16*i) for i in range(14)]
   b.tube([(*arc(a,.66,.74),s*.14) for a in A],[(.15,.17)]*14,'gum',10,up=Z,sm=2,ends=True)
   b.tube([(*arc(a,.70,.78),s*.03) for a in A],[(.10,.09)]*14,'gum',8,up=Z,sm=1,ends=True)
   if s>0:b.ball((0,.05,.17),(.60,.62,.13),'gum',18,8)
   else:b.ball((0,-.05,-.13),(.42,.44,.10),'tongue',16,8)
   X_=[-88,-66,-46,-28,-10,10,28,46,66,88];Wd=[.15,.145,.125,.115,.125,.125,.115,.125,.145,.15]
   for i,(a,w) in enumerate(zip(X_,Wd)):
    if i in miss:continue
    t=radians(a);p=arc(t,.735,.82);h=.30 if abs(a)<30 else .25;c='gold' if (s>0 and i==6) else 'tooth'
    with b.on(T((*p,0),(0,0,a))):b.loft([((0,0,s*.06),X*w*.80,Y*.075),((0,0,-s*.05),X*w,Y*.095),((0,-.01,-s*h*.75),X*w*.98,Y*.08),((0,0,-s*h),X*w*.72,Y*.045)],c,14,k=.55)
 with b.at((0,-.1,.03),(0,-13,0)):
  jaw(T((0,0,.26),(-15,0,0)),1,(3,));jaw(T((0,.0,-.30),(20,0,0)),-1)
 with b.at((-.78,-.55,1.02),(10,-38,10),1.35):b.loft([((0,0,.17),X*.10,Y*.07),((0,0,.02),X*.125,Y*.09),((0,0,-.15),X*.12,Y*.08),((0,0,-.19),X*.08,Y*.045)],'tooth',14,k=.55)
 for q,p in(((-.60,-.5,.70),(-.42,-.5,.42)),((-.44,-.5,.78),(-.30,-.5,.52))):b.tube([q,p],[.045,.012],'white',7,ends=True)
def heart(r,n=9):
 # heart-shaped leaf, tip at the origin, pointing up
 P=[(0,0),(.16,.16),(.34,.36),(.47,.60),(.46,.82),(.32,.96),(.14,.95),(0,.82)];P=P+[(-x,y) for x,y in P[-2:0:-1]];P=[(p.x*r,p.y*r) for p in catmull(P,3,True)];return P
def fx_lucky(b):
 # three lucky leaves, and one that is cardboard, crayon and a plaster
 for a in(135,45,-45):
  with b.on(FRONT((0,0,.12))@T(r=(0,0,a))@T((0,.10,0))):
   b.mat='leaf';b.prism(heart(1.0),.20,'cream','cream',.085);b.mat='paint'
   b.tube([(0,.10,.10),(0,.42,.115),(0,.70,.105)],[.05,.035,.0],'lime',6,sm=2)
   for s in(-1,1):b.tube([(0,.34,.11),(s*.14,.52,.11),(s*.24,.66,.10)],[.03,.024,0],'lime',6,sm=2)
 b.mat='leaf';b.tube([(0,0,.12),(-.03,0,-.28),(-.12,0,-.66),(-.30,0,-1.06)],[.075,.075,.085,.11],'cream',10,sm=4,ends=True);b.ball((0,-.06,.12),(.15,.12,.15),'cream',14,8);b.mat='paint'
 a=-128
 with b.on(FRONT((.10,-.10,.02))@T(r=(0,0,a))@T((0,.12,0))):
  b.prism(heart(1.06),.10,'bamboo','cocolt',.015);b.prism([(x*.86,y*.86+.07) for x,y in heart(1.06)],.02,'cream',None,.004,T((0,0,.055)));b.mat='crayon'
  g=random.Random(3);Z_=[]
  for i in range(10):
   y=.24+.072*i;w=min(.41,.74*y)*(1 if i<8 else .86);Z_+=[(-w*g.uniform(.85,1.05),y,.075),(w*g.uniform(.85,1.05),y+.04,.075)]
  b.tube(Z_,.040,'cream',5,ends=True);b.mat='paint'
 plaster(b,FRONT((.17,-.26,-.03))@T(r=(0,0,-128+90-14)),.66,.23,.04);plaster(b,FRONT((.17,-.30,-.03))@T(r=(0,0,-128+14)),.66,.23,.04)
def fx_magnet(b):
 # the island's strongest magnet: a surfer who dived into dry sand
 U_=[(-.62,.92),(-.65,.70),(-.68,.38),(-.63,.04),(-.42,-.28),(0,-.41),(.42,-.28),(.63,.04),(.68,.38),(.65,.70),(.62,.92)]
 b.tube([(x,-.03*(1-abs(x)),z) for x,z in U_],[.235,.24,.25,.27,.30,.31,.30,.27,.25,.24,.235],'red',16,up=Y,sm=4)
 for s in(-1,1):b.ball((s*.21,-.13,-.36),(.26,.24,.27),'red',16,9)
 for s in(-1,1):
  # steel-capped boots, soles up, toes out: the poles of the magnet
  b.lathe([(.265,.78),(.30,.80),(.30,.90),(.27,.93)],'cream',20,T((s*.62,-.02,0)))
  with b.on(T((s*.60,-.02,0),(0,s*3,s*74))):
   b.loft([((0,.0,.90),X*.26,Y*.26),((0,.0,1.06),X*.275,Y*.29),((0,-.05,1.20),X*.285,Y*.37),((0,-.13,1.34),X*.29,Y*.47)],'chrome',20,k=.88);b.ball((0,-.42,1.24),(.28,.27,.22),'chrome',16,9)
   b.loft([((0,-.17,1.33),X*.33,Y*.55),((0,-.17,1.45),X*.33,Y*.55)],'navy',22,k=.72)
   for y,l,w in((.18,.17,.30),(-.38,.31,.31)):b.loft([((0,y,1.44),X*w,Y*l),((0,y,1.55),X*w*.96,Y*l*.95)],'navy',18,k=.6)
   for k in range(3):
    for q in(-1,1):b.tube([(q*.20,-.27-.045*k,1.02+.085*k),(0,-.36-.055*k,1.05+.085*k)],.028,'cream',6,ends=True)
 b.lathe([(.36,-.76),(.41,-.64),(.37,-.52)],'yellow',18,T(s=(1,.8,1)));b.mat='skin';b.lathe([(.44,-1.1),(.42,-.9),(.37,-.72)],'cream',18,T(s=(1,.8,1)));b.mat='paint'
 b.ball((0,0,-1.17),(1.05,.72,.27),'bamboo',26,9)
 g=random.Random(4)
 for i in range(14):a=g.uniform(0,tau);b.ball((.80*cos(a),-.35-.25*abs(sin(a)),-1.12+.14*sin(a*3)),g.uniform(.05,.10),'bamboo',8,5)
 b.mat='glow'
 for x,z,s_,a in((0,1.16,.27,8),(0,.46,.30,-14),(-1.24,.40,.33,-20),(1.26,.24,.37,18)):puffstar(b,s_,s_*.42,M=FRONT((x,-.30,z))@T(r=(0,0,a)))
 b.mat='paint'
def fx_tank(b):
 # a fuel can served as a cocktail, filled well past sensible
 rows=[(-1.0,.60,.30),(-.95,.70,.36),(-.60,.84,.47),(-.15,.90,.52),(.30,.84,.48),(.58,.70,.38),(.66,.58,.30)]
 b.loft([((0,0,z),X*w,Y*d) for z,w,d in rows],'coral',28,k=.42)
 for s in(1,):
  for z0 in(-.52,-.10):
   b.prism([(-.44,z0),(0,z0+.34),(.44,z0),(.44,z0+.24),(0,z0+.58),(-.44,z0+.24)],.30,'cream','yellow',.03,FRONT((0,-.40,-.02)))
 for y in(-.16,.0,.16):b.tube([(-.50,y,.62),(-.44,y,.86),(-.05,y,.88),(.02,y,.62)],.058,'navy',9,sm=4)
 for x in(-.62,.62):b.ball((x,-.26,-.86),.05,'chrome',8,5)
 # neck, straw, lemon and umbrella
 with b.at((.40,0,.62),(0,16,0)):
  b.lathe([(.20,-.08),(.20,.10),(.25,.12),(.25,.24),(.20,.26)],['navy','navy','yellow','yellow'],20)
  n=16;pts=[(0,0,.1),(.0,0,.62),(.04,0,.92),(.18,0,1.04),(.62,0,1.12)];q=catmull(pts,4);b.tube(q,.085,[('red' if (i//2)%2 else 'white') for i in range(len(q))],12)
 with b.on(T((.78,-.34,.52),(0,18,0))@FRONT()):
  b.lathe([(.36,-.05),(.36,.05)],'yellow',26);b.lathe([(.31,.05),(.31,.065),(0,.066)],'cream',26);b.mat='lemon'
  for i in range(8):
   a0=tau*i/8+.07;a1=tau*(i+1)/8-.07;b.prism([(.05*cos((a0+a1)/2),.05*sin((a0+a1)/2)),(.27*cos(a0),.27*sin(a0)),(.285*cos((a0+a1)/2),.285*sin((a0+a1)/2)),(.27*cos(a1),.27*sin(a1))],.03,'cream',None,.006,T((0,0,.08)))
  b.mat='paint'
 with b.at((-.62,-.12,.70),(8,-30,0)):
  b.tube([(0,0,-.2),(0,0,.95)],.03,'bamboo',8);n=10
  def U2(i,j):return ('pink','lemon')[j//2%2]
  v=[(.62,.44),(.60,.47),(.34,.68),(.0,.80)]
  for j in range(n):
   b.mat='pink' if j%2 else 'lemon';a0,a1=tau*j/n,tau*(j+1)/n;v0,f0=len(b.v),len(b.f);G=[[b.vt((r*cos(a),r*sin(a),z)) for a in(a0,a1)] for r,z in((.64,.42),(.36,.66),(.02,.80))]
   for i in(0,1):b.fc([G[i][0],G[i][1],G[i+1][1],G[i+1][0]],'cream')
   b.close(v0,f0,Z);v0,f0=len(b.v),len(b.f);m=b.vt((0,0,.62));e=[b.vt((.64*cos(a),.64*sin(a),.42)) for a in(a0,a1)];b.fc([m,e[1],e[0]],'cream');b.close(v0,f0,-Z)
  b.mat='paint';b.ball((0,0,.82),.05,'navy',8,5)
def fx_armor(b):
 # one surfer tried. The shield remembers him
 W=lambda y:.92*(1 if y>-.05 else max(0,1-((-.05-y)/1.16)**2.0)**.62)*(1+.05*max(0,y))
 caps=[((0,.44),(0,.50),.235),((0,.16),(0,.30),.09),((-.10,.10),(.10,.10),.12),((0,.10),(0,-.16),.175),((-.10,-.26),(.10,-.26),.13),((-.12,.16),(-.42,.34),.085),((-.42,.34),(-.56,.62),.075),((.12,.16),(.44,.24),.085),((.44,.24),(.68,.46),.075),((-.09,-.22),(-.36,-.42),.105),((-.36,-.42),(-.40,-.70),.09),((.09,-.22),(.30,-.46),.105),((.30,-.46),(.22,-.74),.09),
  ((-.56,.62),(-.66,.70),.04),((-.56,.62),(-.55,.76),.04),((-.56,.62),(-.45,.70),.035),((.68,.46),(.80,.50),.04),((.68,.46),(.74,.60),.04),((.68,.46),(.63,.60),.035),((-.40,-.70),(-.54,-.74),.06),((.22,-.74),(.36,-.80),.06),
  ((-.12,.66),(-.24,.79),.045),((-.02,.70),(-.05,.87),.045),((.10,.68),(.17,.82),.045),((-.23,.46),(-.27,.46),.05),((.23,.46),(.27,.46),.05)]
 def sd(x,y):
  m=9
  for (ax,ay),(bx,by),r in caps:
   dx,dy=bx-ax,by-ay;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)));m=min(m,hypot(x-ax-t*dx,y-ay-t*dy)-r)
  return m
 N,M_=230,270;y0,y1=-1.20,1.02;top=lambda u:.0+.10*(1-abs(u))**1.0+.0*u
 with b.on(FRONT()):
  v0,f0=len(b.v),len(b.f);G=[];D=[]
  for i in range(M_+1):
   t=i/M_;y=y0+(y1-y0)*t;g=[];d=[]
   for j in range(N+1):
    u=2*j/N-1;yy=y+(.12*(1-abs(u)**1.5))*max(0,(y-.4)/.6);x=u*max(.004,W(y));e=sd(x,yy);z=.30*(1-u*u)*(.55+.45*min(1,(y-y0)/.8))-.17*smoothstep(.03,-.05,e)+.05*max(0,1-abs(e-.05)/.06);g.append(b.vt((x,yy,z)));d.append(e)
   G.append(g);D.append(d)
  for i in range(M_):
   for j in range(N):
    e=(D[i][j]+D[i+1][j+1])/2;x=(b.v[G[i][j]].x if False else (2*(j+.5)/N-1));c='navy' if e<-.012 else ('white' if abs(e-.045)<.022 else 'yellow');b.fc([G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],c)
  b.close(v0,f0,-Y)
  E_=[b.stack[-1].inverted()@V((0,0,0))]
  rim=[(max(.004,W(y0+(y1-y0)*i/40)),y0+(y1-y0)*i/40) for i in range(41)];tp=[(W(y1)*(1-2*i/16),y1+.12*(1-abs(1-2*i/16)**1.5)) for i in range(1,16)];path=rim+tp+[(-x,y) for x,y in rim[::-1]]
  path=path[1:-1];b.tube([(x,y,.02) for x,y in path],(.10),'chrome',10,up=Z,closed=True)
  for i in range(0,len(path),7):x,y=path[i];b.ball((x,y,.10),.05,'navy',8,5)
  b.prism(path,.10,'slate','slate',.0,T((0,0,-.10)))
 plaster(b,FRONT((.52,-.30,-.40))@T(r=(0,0,38))@T(r=(0,18,0)),.50,.18,.04)
def fx_chain(b):
 # barbecue on a fuse: one goes off, they all go off
 J=[V((.98,0,.98)),V((-.92,0,.62)),V((.92,0,-.24)),V((-.80,0,-.88))]
 for k in range(3):
  p,q=J[k],J[k+1];d=(q-p).normalized();u=V((d.z,0,-d.x));u=u if u.z>0 else -u;L=(q-p).length;bow=(.10,-.10,.08)[k];a,c=p+d*.13,q-d*.13
  pt=lambda t:a.lerp(c,t)+u*bow*4*t*(1-t)
  b.mat='wurst';b.tube([pt(t) for t in(0,.07,.22,.5,.78,.93,1)],[.10,.23,.325,.345,.325,.23,.10],'cream',18,up=Y,sm=4,ends=True);b.mat='paint'
  for t in(.24,.42,.60,.78):
   m=pt(t);R=.345;b.tube([m+d*(.12*cos(w))*1.0-Y*R*.985*sin(w)+u*R*cos(w)*1.0 for w in[radians(x) for x in(28,50,75,100,125,150)]],[.012,.04,.046,.046,.04,.012],'brown',7,up=Y,sm=2)
  b.tube([pt(t)-Y*.25+u*.235 for t in(.10,.18,.30)],[.012,.035,.012],'white',6,sm=2)
 for k in(1,2):
  j=J[k];s=-1 if k==1 else 1;b.ball(j,(.13,.13,.13),'cream',12,7);b.ring((0,0,0),.10,.045,'cream',14,6,M=T(j)@T(r=(0,90,0)))
  for z in(-.18,.16):b.tube([j,j+V((s*.16,-.06,z*.7)),j+V((s*.26,-.06,z*1.5))],[.04,.035,.04],'rope',8,sm=3,ends=True)
 e=J[3];b.ball(e,(.12,.12,.12),'cream',12,7);b.tube([e,e+V((-.18,-.06,-.10)),e+V((-.28,-.06,.06))],[.04,.035,.04],'rope',8,sm=3,ends=True)
 p=J[0]+V((.0,-.12,.10));b.prism(burst(10,.74,.56,7),.10,'red','red',.02,FRONT(p+Y*.10));b.mat='glow';b.prism(burst(10,.55,.55,7),.10,'glowgold','orange',.02,FRONT(p));b.prism(burst(9,.29,.5,5),.10,'white','white',.01,FRONT(p-Y*.09));b.mat='paint'
def fx_last(b):
 # the health ring from the driving screen, nearly gone and in the best shape of its life
 R=.74;r=.29;gap=(-84,-14);A=[gap[1]+(360-(gap[1]-gap[0]))*i/64 for i in range(65)]
 b.tube([(R*cos(radians(a)),0,R*sin(radians(a))) for a in A],r,['red' if int((a+22+360)//45)%2 else 'white' for a in A],18,up=Y)
 for a,s,c in((A[-1],1,'white'),(A[0],-1,'red')):
  # bitten ends
  p=V((R*cos(radians(a)),0,R*sin(radians(a))));d=V((-sin(radians(a)),0,cos(radians(a))))*s;b.lathe([(r*.93,-.03),(r*.8,.03),(0,.0)],'ink',14,aim(p,d,Y));w=d.cross(Y)
  for i in range(7):t=tau*i/7+.4;u=Y*cos(t)+w*sin(t);b.loft([(p+u*r*.88-d*.03,d.cross(u)*.13,u*.055),(p+u*r*.98+d*(.12+.08*(i%2)),d.cross(u)*.012,u*.012)],c,8)
 b.mat='skin'
 for s in(-1,1):
  sh=V((s*.88,.04,.36));el=V((s*1.38,-.08,.46));fi=V((s*1.10,-.16,1.24))
  b.ball(sh+V((s*.02,0,.03)),(.30,.27,.29),'cream',18,10)
  b.tube([sh,sh.lerp(el,.35)+Z*.08,sh.lerp(el,.66)+Z*.10,el],[(.24,.24),(.27,.33),(.25,.31),(.19,.19)],'cream',16,up=Z,sm=4,ends=True)
  b.tube([el,el.lerp(fi,.30)+X*s*.06,el.lerp(fi,.68)+X*s*.02,fi],[(.20,.20),(.24,.25),(.18,.18),(.135,.14)],'cream',16,up=Y,sm=4,ends=True)
  h=fi+V((s*-.03,-.01,.19));b.ball(h,(.24,.22,.215),'cream',16,9,k=.8)
  for i in range(4):b.tube([h+V((s*.04,-.21,.155-.10*i)),h+V((s*-.20,-.15,.155-.10*i))],.064,'cream',8,ends=True)
  b.tube([h+V((s*.20,-.16,-.02)),h+V((s*.05,-.27,.02)),h+V((s*-.06,-.27,.05))],[.065,.07,.06],'cream',8,sm=2,ends=True)
  b.mat='paint';b.ring((0,0,0),.165,.062,'yellow',18,7,M=aim(el.lerp(fi,.90),fi-el));b.mat='skin'
 b.mat='paint'
 B0=[52+7*i for i in range(12)];b.tube([(R*cos(radians(a)),0,R*sin(radians(a))) for a in B0],r*1.09,'yellow',18,up=Y)
 k=V((R*cos(radians(49)),-.16,R*sin(radians(49))+.20));b.ball(k,(.13,.12,.13),'orange',12,7)
 for q,w in((((0,0,0),(.12,0,.26),(.10,0,.52),(.26,0,.70)),.13),(((0,0,0),(.24,0,.14),(.36,0,.36),(.58,0,.40)),.12)):b.tube([k+V(x)*.82 for x in q],[(.05,.06),(.03,w),(.03,w*1.1),(.02,w*1.2)],'yellow',8,up=X,sm=4)
 M=T((-.50,-.265,-.50))@FRONT();plaster(b,M@T(r=(0,0,-46)),.62,.20,.05);plaster(b,M@T((0,0,.03),(0,0,40)),.62,.20,.05)
 b.tube([(.70,-.275,.30),(.60,-.285,.18),(.74,-.28,.08),(.64,-.27,-.04)],.024,'ink',5)
# ---- five more, for docs/more-effects.md
def letters(b,t,size,M,c,h=.05,off=.006):
 # words in the game's own font, raised by h
 f=bpy.data.fonts.load(ART+'/screens/fonts/BowlbyOne-Regular.ttf',check_existing=True);q=bpy.data.curves.new('t','FONT');q.body=t;q.font=f;q.size=size;q.align_x='CENTER';q.align_y='CENTER';q.extrude=h/2;q.offset=off;q.resolution_u=4
 o=bpy.data.objects.new('t',q);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();m=o.to_mesh()
 cx,cy=[(min(v.co[k] for v in m.vertices)+max(v.co[k] for v in m.vertices))/2 for k in(0,1)]
 with b.on(M):
  k=len(b.v);[b.vt((v.co.x-cx,v.co.y-cy,v.co.z)) for v in m.vertices]
  for p in m.polygons:b.fc([k+i for i in p.vertices],c,[(.5,.5)]*len(p.vertices))
 o.to_mesh_clear();bpy.data.objects.remove(o)
def drop(b,p,r,c='aqua'):b.lathe([(0,2.5*r),(.16*r,1.9*r),(.55*r,1.0*r),(.92*r,.25*r),(1.0*r,-.15*r),(.82*r,-.68*r),(.42*r,-.96*r),(0,-1.04*r)],c,14,T(p))
def sock(b,M,a,c,heel,L=1.0,n=16):
 # flat knitted tube: cuff, leg, heel, foot along +X. M puts the top of the cuff at the origin
 P=[(0,0,0),(0,0,-.17),(.0,0,-.40),(.0,0,-.64),(.03,0,-.84),(.15,0,-1.01),(.35,0,-1.07),(.55,0,-1.07),(.70,0,-1.05)]
 W=[(.27,.17),(.255,.16),(.245,.16),(.25,.17),(.29,.20),(.31,.21),(.27,.20),(.275,.20),(.24,.17)]
 m=6;p=catmull(P,m);r=[(q.y,q.x) for q in catmull([V((*w,0)) for w in W],m)];N=len(p)
 def col(i,j=0):
  if i<5:return a
  if m*4-1<=i<m*5+1:return heel
  if i>=N-6:return heel
  return (a,c)[(i//4)%2]
 with b.on(M):
  b.tube([(q[0]*L,q[1],q[2]*L) for q in p],r,[col(i) for i in range(N)],n,up=X,ends=True)
  b.tube([(0,0,.03),(0,0,-.17)],[(.20,.30),(.19,.29)],a,n,up=X);b.lathe([(.235,.031),(.0,.034)],'ink',n,T(s=(1.05,.62,1)))
def fx_socks(b):
 # they were barefoot. Now they aren't
 line=lambda x:.98-.10*(1-(x/1.25)**2)
 b.tube([(x,.05,line(x)) for x in(-1.25,-.8,-.4,0,.4,.8,1.25)],.045,'rope',9,sm=3,ends=True)
 sock(b,T((-.16,.02,.93),(0,14,0),(-1.02,1.02,1.02)),'red','white','yellow');sock(b,T((.18,-.26,.92),(0,-12,0),1.02),'teal','cream','coral')
 # one peg for both
 with b.on(T((.02,-.46,.98),(0,5,0),1.22)):
  for s in(-1,1):b.prism([(s*.02,-.42),(s*.13,-.40),(s*.15,-.1),(s*.17,.18),(s*.24,.44),(s*.12,.47),(s*.05,.14),(s*.02,.0)],.17,'bamboo','wood',.02,FRONT())
  b.ring((0,0,.02),.085,.032,'chrome',18,7,M=frame(X,Z,-Y,(0,-.03,0)));b.tube([(-.17,-.10,.02),(0,-.115,.06),(.17,-.10,.02)],.026,'chrome',7,sm=2,ends=True)
 for x,y,z,r in((-1.04,-.02,-.50,.11),(-.60,-.05,-.62,.135),(-.24,-.05,-.52,.08),(.40,-.30,-.62,.13),(1.00,-.30,-.46,.11),(.74,-.30,-.70,.08)):drop(b,(x,y,z),r)
 # the puddle, with a rubber ring for whoever lives in it
 o=[(1.16*cos(t)*(1+.09*sin(3*t+.6)+.05*sin(5*t)),.62*sin(t)*(1+.10*sin(2*t+1))) for t in[tau*i/52 for i in range(52)]]
 b.prism(o,.06,'blue','blue',.028,T((0,-.10,-1.04)));b.prism([(x*.80,y*.76) for x,y in o],.02,'foam','foam',.008,T((0,-.10,-1.008)));b.prism([(x*.73,y*.68) for x,y in o],.024,'aqua','aqua',.008,T((0,-.10,-1.002)))
 with b.on(T((-.18,-.24,-.93),(16,-10,0))):
  n=32;b.tube([(.235*cos(tau*i/n),.235*sin(tau*i/n),0) for i in range(n)],.095,['red' if (i//4)%2 else 'white' for i in range(n)],12,up=Z,closed=True)
def fx_grudge(b):
 # it writes everything down, and presses rather hard
 with b.on(T((-.10,0,.04),(0,-7,0))):
  F=FRONT()
  rr=lambda w,h,r,n=5:[(sx*(w-r)+r*cos(a),sy*(h-r)+r*sin(a)) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in[radians(a0+90*i/n) for i in range(n+1)]]
  b.prism(rr(.90,1.12,.12),.10,'navy','navy',.03,F@T((0,-.02,-.20)))
  for i in range(4):b.prism(rr(.83-.004*i,1.04-.006*i,.05),.05,'cream' if i%2 else 'white','cream',.012,F@T((.012*(i%2),-.03,-.12+.055*i),(0,0,(.8,-.7,.5,0)[i])))
  b.prism(rr(.84,.13,.05),.03,'coral','coral',.01,F@T((0,.86,.075)))
  for i in range(7):
   x=-.66+.22*i;b.ball((x,-.095,.90),(.05,.02,.05),'ink',10,6);b.tube([(x,-.10,.90),(x,-.21,1.00),(x,-.13,1.22),(x,.14,1.24),(x,.24,1.08)],.036,'chrome',8,sm=4,ends=True)
  g=random.Random(5);z=-.10
  def stroke(p,q,w=.042):
   P=[V((*p,0)).lerp(V((*q,0)),t)+V((g.uniform(-.012,.012),g.uniform(-.012,.012),0)) for t in(0,.33,.66,1)];b.tube([(a.x,z-.012,a.y) for a in P],[w*.7,w,w*1.05,w*.55],'red',7,sm=2,ends=True)
  for gx,gy,n in((-.42,.44,5),(.36,.44,5),(-.42,-.14,5),(.36,-.14,5)):
   for i in range(min(n,4)):x=gx-.21+.14*i;stroke((x+.015,gy+.20),(x-.015,gy-.20))
   if n>4:stroke((gx-.33,gy-.13),(gx+.33,gy+.13))
  # the last stroke went right through the paper
  stroke((-.60,-.86),(-.30,-.78),.05);A=V((-.34,-.79));E=V((.42,-.60));d=E-A;n_=V((-d.y,d.x)).normalized();q=[0,.02,.055,.035,.07,.045,.075,.04,.06,.03,0];m=len(q)-1;up_=[A+d*i/m+n_*q[i] for i in range(m+1)];lo_=[A+d*i/m-n_*q[m-i]*.8 for i in range(m+1)]
  b.prism([tuple(p) for p in up_+lo_[::-1]],.02,'ink',None,0,F@T((0,0,.078)))
  for i,l in((3,.16),(6,.13)):
   # the paper curls up along it
   a,c=up_[i-2],up_[i+2];m_=(a+c)/2;w=V(((c-a).x/2,0,(c-a).y/2));e=m_+n_*l;b.loft([(V((m_.x,z-.01,m_.y)),w,Y*.008),(V((m_.lerp(e,.6).x,z-.09,m_.lerp(e,.6).y)),w*.8,Y*.010),(V((e.x,z-.13,e.y)),w*.35,Y*.006)],'white',8)
 # the pencil has been through a lot too
 def pencil(M,a,z1,tip):
  with b.on(M):
   b.lathe([(.125,a),(.125,z1)],'yellow',6)
   if tip:b.lathe([(.125,a),(.05,a-.26)],'bamboo',12,cap=False);b.lathe([(.052,a-.25),(.012,a-.39),(0,a-.40)],'red',12)
   else:b.lathe([(.133,z1-.04),(.133,z1+.12)],'chrome',14);b.lathe([(.122,z1+.12),(.122,z1+.25),(.08,z1+.31),(0,z1+.32)],'coral',14)
 J=T((.86,-.42,-.18));pencil(J@T(r=(6,27,0)),-.46,0,True);pencil(J@T(r=(0,44,0)),0,.62,False)
 for M,zs in((J@T(r=(6,27,0)),(-.36,-.25)),(J@T(r=(0,44,0)),(.34,.47,.56))):
  # tooth marks
  for q in zs:
   for a in(-70,-105,-140):
    with b.on(M@T((0,0,q))@T(r=(0,0,a))):b.ball((.112,0,0),(.026,.034,.042),'wood',8,5)
 with b.on(J@T((-.01,-.13,.02),(3,35,0))@FRONT()@T(r=(0,0,-24))):plaster(b,I4,.66,.25,.05)
 with b.on(J@T((-.02,-.17,.02),(3,35,0))@FRONT()@T(r=(0,0,38))):plaster(b,I4,.66,.25,.05)
def fx_show(b):
 # the best score in history, and a trophy that knows it
 with b.on(T((.02,-.06,.10),(0,7,0))):
  b.tube([(0,0,-.75),(0,0,.58)],.075,'bamboo',12,ends=True)
  rr=lambda w,h,r,n=6:[(sx*(w-r)+r*cos(a),sy*(h-r)+r*sin(a)) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in[radians(a0+90*i/n) for i in range(n+1)]]
  M=FRONT((0,-.06,.88));b.prism(rr(.74,.50,.14),.13,'coral','coral',.045,M);b.prism(rr(.64,.40,.09),.05,'cream','cream',.015,M@T((0,0,.06)));letters(b,'6.5',.74,M@T((0,0,.10)),'navy',.05,.012)
 with b.on(T((0,.06,-.02))):
  b.lathe([(.40,-1.18),(.44,-1.14),(.44,-.99),(.38,-.95),(0,-.95)],['navy']*4,30);b.lathe([(.32,-.955),(.24,-.90),(.10,-.80),(.09,-.72),(.15,-.67),(.09,-.62),(.12,-.56),(.38,-.46),(.60,-.26),(.70,.02),(.71,.16),(.755,.19),(.755,.245),(.70,.25),(.66,.18),(.60,-.10),(.0,-.30)],['chrome']*9+['gold']*4+['slate']*3,40)
  for s in(-1,1):b.tube([(s*.66,0,.08),(s*.94,0,.16),(s*1.08,0,-.04),(s*.96,0,-.28),(s*.72,0,-.33),(s*.50,0,-.36)],[.06,.062,.07,.062,.055,.05],'gold',11,up=Y,sm=5,ends=True)
  b.prism([(sin(i*pi/5)*(.19 if i%2==0 else .085),cos(i*pi/5)*(.19 if i%2==0 else .085)) for i in range(10)],.07,'gold','gold',.015,FRONT((0,-.625,-.13))@T(r=(-18,0,0)))
  b.prism([(-.24,-.055),(.24,-.055),(.24,.055),(-.24,.055)],.03,'gold','gold',.01,FRONT((0,-.445,-1.065)))
 for p,r in(((-.98,-.3,.62),.13),((1.02,-.3,.50),.10),((-.92,-.3,.26),.07)):
  b.mat='glow';b.prism([(r*(1.35 if i%2==0 else .34)*sin(i*pi/4),r*(1.35 if i%2==0 else .34)*cos(i*pi/4)) for i in range(8)],.05,'glowgold','orange',.0,FRONT(p));b.mat='paint'
def fx_snacks(b):
 # lunch, with a tool in it, because it repairs the car
 with b.on(T((0,0,-.10),(0,-26,0),(.86,1.12,1.12))@T(r=(24,0,0))):
  # the bun: two soft halves, open at the top, resting on each other below
  for s in(-1,1):b.mat='bun';b.loft([((x,s*.30,-.10+.05*(x/1.1)**2),Y*.33*q,Z*.40*q) for x,q in((-1.16,.0),(-1.13,.34),(-1.02,.66),(-.80,.88),(-.4,.99),(0,1.02),(.4,.99),(.80,.88),(1.02,.66),(1.13,.34),(1.16,.0))],'cream',20,k=.86);b.mat='paint'
  for s in(-1,1):b.mat='crumb';b.loft([((x,s*.13,.09+.05*(x/1.1)**2),Y*.15*q,Z*.15*q) for x,q in((-1.03,.2),(-.9,.8),(0,1),(.9,.8),(1.03,.2))],'cream',12);b.mat='paint'
  P=[(-1.40,0,.36),(-1.0,0,.25),(-.5,0,.20),(0,0,.19),(.5,0,.20),(1.0,0,.25),(1.40,0,.36)];b.mat='wurst';b.tube(P,[.20,.245,.25,.25,.25,.245,.20],'cream',18,up=Z,sm=4,ends=True);b.mat='paint'
  for s in(-1,1):b.ball((s*1.60,0,.45),.06,'wood',9,6)
  z=lambda x:.445+.05*(x/1.0)**2+.03;n=9;b.tube([(-1.0+2.0*i/(n-1),(-.13 if i%2 else .13),z(-1.0+2.0*i/(n-1))) for i in range(n)],.062,'yellow',9,up=Z,sm=5,ends=True)
 # a wrench instead of a cocktail stick
 with b.on(T((.26,-.10,.24),(4,14,0),1.62)):
  b.prism([(-.062,-.10),(.062,-.10),(.055,.42),(-.055,.42)],.09,'chrome','steel',.02,FRONT());a0=[radians(a) for a in range(128,413,15)];o=[(.21*cos(a),.60+.21*sin(a)) for a in a0]+[(.105,.70),(.085,.585),(-.085,.585),(-.105,.70)]
  b.prism(o,.12,'chrome','steel',.02,FRONT());b.ring((0,0,.12),.085,.03,'coral',16,7)
def fx_cactus(b):
 # it only wants a hug. Nobody ever hugs it twice
 C=V((0,0,.22));R_=(.66,.62,.70);n=11
 def flute(c,r,k,M=I4,rows=15,m=66):
  # ribbed ball
  with b.on(M@T(c)):
   b.mat='cactus';W=[]
   for i in range(rows+1):t=-pi/2+pi*i/rows;W.append(((0,0,r[2]*sin(t)),X*r[0]*max(0,cos(t)),Y*r[1]*max(0,cos(t))))
   def rib(i,a,d):q=1+.075*cos(k*atan2(a,-d))*min(1,W[i][1].length/r[0]*1.6);return a*q,d*q
   b.loft(W,'cream',m,ring=rib);b.mat='paint'
 flute(C,R_,n)
 def spine(p,d,l=.17,w=.026):b.tube([p-d*.03,p+d*l*.5,p+d*l],[w,w*.7,w*.1],'cream',6)
 for i in range(n):
  a=-pi/2+tau*i/n
  for e in(-38,-8,22,50):
   d=V((cos(a)*cos(radians(e)),sin(a)*cos(radians(e)),sin(radians(e))))
   if d.y>.45 or (i==1 and e==22):continue
   p=C+V((d.x*R_[0],d.y*R_[1],d.z*R_[2]))*1.06;spine(p,(d+V((0,0,.12))).normalized())
 # the arms, as wide as they go
 for s in(-1,1):
  P=[(s*.52,-.04,.10),(s*.84,-.10,.08),(s*1.08,-.16,.24),(s*1.20,-.20,.52),(s*1.24,-.22,.80)];b.mat='cactus';b.tube(P,[.15,.175,.195,.20,.165],'cream',16,up=Y,sm=5,ends=True);b.mat='paint'
  for p,d in(((s*1.0,-.30,.06),(s*.3,-.7,-.55)),((s*1.27,-.30,.30),(s*.9,-.4,-.2)),((s*1.13,-.39,.45),(-s*.1,-1,.1)),((s*1.40,-.24,.60),(s*1,-.1,.1)),((s*1.05,-.24,.68),(-s*.9,-.2,.2)),((s*1.24,-.40,.80),(0,-.8,.6)),((s*1.30,-.22,.98),(s*.2,0,1)),((s*.78,-.25,.10),(0,-1,.1)),((s*.96,-.12,.34),(-s*.5,-.2,.8))):spine(V(p),V(d).normalized(),.15,.024)
 # flower
 with b.on(T((-.16,-.10,.92),(14,-16,0))):
  b.mat='pink'
  for i in range(6):
   with b.on(T(r=(0,0,60*i))):b.loft([((.04,0,.0),Y*.04,Z*.03),((.16,0,.06),Y*.11,Z*.035),((.29,0,.09),Y*.10,Z*.03),((.36,0,.08),Y*.02,Z*.01)],'cream',10)
  b.mat='paint';b.ball((0,0,.06),(.10,.10,.07),'yellow',12,7)
 # the pot
 b.lathe([(.44,-1.12),(.48,-1.10),(.50,-1.02),(.506,-1.00),(.605,-.585),(.61,-.56),(.62,-.50)],['coral','coral','coral','cream','coral','coral'],36);b.lathe([(.68,-.56),(.72,-.53),(.72,-.32),(.68,-.29),(.60,-.29),(.56,-.38),(0,-.38)],['coral','coral','coral','coral','coral','brown'],36)
 k=len(b.v);letters(b,'HUGS',.40,FRONT((0,0,-.79)),'navy',.05,.012)
 for i in range(k,len(b.v)):p=b.v[i];q=.60+(p.z+.79)*.238-p.y;b.v[i]=V((q*sin(p.x/.56),-q*cos(p.x/.56),p.z))
 # the only spine that ever bent
 a=-pi/2+tau/n*1;d=V((cos(a)*cos(radians(20)),sin(a)*cos(radians(20)),sin(radians(20))));p=C+V((d.x*R_[0],d.y*R_[1],d.z*R_[2]))*1.0
 b.tube([p,p+d*.15,p+d*.24+V((.10,0,-.06)),p+d*.23+V((.20,0,-.16))],[.036,.03,.024,.004],'cream',7,sm=3)
 plaster(b,aim(p+d*.155,V((.25,-1,.25)),V((.45,0,1))),.56,.21,.045)
FXN={'longer-lasting':(fx_longer,(4,12)),'bounce':(fx_bounce,(6,8)),'critical-hits':(fx_crit,(-4,4)),'lucky':(fx_lucky,(-6,6)),'magnet':(fx_magnet,(4,10)),'big-tank':(fx_tank,(12,10)),'armor':(fx_armor,(-14,5)),'chain-reaction':(fx_chain,(0,6)),'last-stand':(fx_last,(0,5)),
 'wet-socks':(fx_socks,(0,14)),'grudge':(fx_grudge,(-8,8)),'show-off':(fx_show,(-10,10)),'snacks':(fx_snacks,(-14,24)),'cactus-hug':(fx_cactus,(-6,9))}
stage()
for n in (os.getenv('ONLY') or ' '.join(FXN)).split():
 f,v=FXN[n];b=B();f(b);o=b.make('FX_'+n,col=bpy.context.scene.collection);snap(n,view(*v),points([o]));bpy.data.objects.remove(o,do_unlink=True)
