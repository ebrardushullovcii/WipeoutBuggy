# The dam's rubber surfer, leader and gear for tough surfers, on the crowd's own body. d is the distance, 0 near to 3 far.
# What the clips touch keeps its place from ../../new-enemies/source/people.py: rings, plug, pump, sign pole, the thing in the leader's right hand, and the rack under the chest.
def sausage(b,p,q,r,sw,d,k=1.0):
 # one piece of a balloon animal, pinched at both ends
 p,q=V(p),V(q);v=q-p;P,R_=(((0,.12,.3,.5,.7,.88,1),(.30,.74,.96,1,.96,.74,.30)),((0,.2,.5,.8,1),(.34,.86,1,.86,.34)),((0,.5,1),(.55,1,.55)),((0,.5,1),(.55,1.05,.55)))[d];b.tube([p+v*t for t in P],[r*x*k for x in R_],sw,(11,7,5,4)[d],cap=d<3,ends=False)
def inward(b,make):
 # the inside of something hollow: the same shape, seen from within
 f0=len(b.f);make()
 for k in range(f0,len(b.f)):
  b.f[k].reverse()
  if b.uv[k][1]:b.uv[k][1]=b.uv[k][1][::-1]
def twisted(b,c,R,r,sw,n,m,links,sq=.94,tilt=0,ph=0):
 # a ring made of long balloons: thin where they are twisted together
 b.on(T(c,(tilt,0,0)));b.tube([(R*cos(tau*i/n+ph),R*sq*sin(tau*i/n+ph),0) for i in range(n)],[r*(1-.42*max(0,1-abs(((i*links/n+.5)%1)-.5)*n/links*1.0)) for i in range(n)] if n>links else r,sw,m,up=Z,closed=True);b.M=b.stack.pop()
# ---------------------------------------------------------------- rubber surfer: came straight from a birthday party
DOG=dict(at=V((0,-.045,1.815)),turn=-32,k=1.10)
def dog(b,d):
 # a balloon dog, standing across his head, so that you see it from the side when he comes at you
 b.on(T(DOG['at'],(0,0,DOG['turn']),DOG['k']));s='dog'
 for x in(-.215,.215):
  for y in((-.085,.085) if d<3 else (0,)):sausage(b,(x*1.10,y*1.25,0),(x*.92,y*.7,.285),.074 if d<3 else .10,s,d)
 sausage(b,(-.27,0,.345),(.27,0,.345),.112,s,d);sausage(b,(.235,0,.375),(.300,0,.655),.090,s,d);sausage(b,(.225,0,.725),(.600,0,.690),.100,s,d)
 for y in((-1,1) if d<3 else (0,)):sausage(b,(.265,y*.055,.735),(.175,y*.150,1.03),.078 if d<3 else .11,s,d)
 sausage(b,(-.255,0,.385),(-.375,0,.735),.062,s,d)
 if d<3:b.ball((-.392,0,.775),(.070,.070,.070),'pink',(10,7,5)[d],(7,5,3)[d]);b.ball((.612,0,.695),(.040,.040,.040),'pink',(9,6,4)[d],(6,4,3)[d])
 if d<2:
  # a ribbon round the neck, because it is a present
  b.ring((.262,0,.52),.085,.020,'pink',n_(14,d,7),n_(6,d,4),M=I4);[b.tube([(.262,-.09,.52),(.255,-.15,.52+z),(.25,-.20,.52+z*.7)],[(.012,.012),(.045,.016),(.050,.010)],'pink',n_(6,d,4),up=X) for z in(.075,-.075)]
 b.M=b.stack.pop()
def rubber_dam(d):
 b=B();b.bone='pelvis';links=(7,6,5,5)
 for i,(z,y,R,r,sw,bn) in enumerate(RINGS):b.bone=bn;n=((35,30,30,25),(14,12,12,10),(9,9,8,8),(6,6,6,5))[d][i];twisted(b,(0,y,z),R,r*1.06,sw,n,(10,7,4,3)[d],links[i] if d<2 else 99,ph=.3*i)
 b.bone='pelvis'
 if d<3:p=V((.20,-.475,.70));dr=V((.42,-1,.12)).normalized();b.lathe([(.040,-.01),(.034,.028),(.030,.052),(.044,.056),(.046,.082),(.030,.092),(0,.092)],['ringb','ringb','ringb','yellow','yellow','yellow'],n_(12,d,5),aim(p,dr))
 if d==0:
  for p,dr,s in((V((-.27,-.455,.50)),V((-.52,-1,.05)),.13),(V((.30,.27,.94)),V((.9,.8,.1)),.10)):b.prism([(-s/2,-s*.36),(s/2,-s*.36),(s/2,s*.36),(-s/2,s*.36)],.012,'patch','cream',.004,aim(p,dr)@T(r=(0,0,24)),art=('patch',-s/2,-s*.36,s/2,s*.36))
 # a balloon crown over a rubber cap, the dog on top of it, and a red nose for the party
 b.bone='head';H=V((0,-.062,1.61));b.ball(H+V((0,.015,.02)),(.308,.301,.300),'cap',n_(20,d,6),n_(11,d,4),z0=.47 if d<3 else .5);twisted(b,(0,-.055,1.795),.272,.082,'pink',(24,12,8,6)[d],(9,6,4,3)[d],6 if d<2 else 99,1,-7);dog(b,d)
 if d<3:b.ball((0,-.398,1.478),(.070,.066,.066),'nose',n_(14,d,6),n_(9,d,4))
 # a balloon pump instead of a board. He always leaks a bit
 b.bone='board';M=aim(staff(-.80),LEAN,-Y);b.on(M);b.lathe([(.075,.0),(.075,.03),(.058,.045),(.058,.98),(.066,1.0),(.066,1.04),(.030,1.05)],['dark','dark','pink','dark','dark','dark'],n_(16,d,5)) if d<2 else b.lathe([(.065,0),(.065,1.03)],'pink',(5,3)[d-2])
 if d<3:b.lathe([(.0595,.38),(.0595,.62)],'yellow',n_(16,d,5),cap=False);b.box((.30,.10,.022),'dark',.008 if d==0 else 0,T((0,0,.012)),1)
 b.tube([(0,0,1.02),(0,0,1.36)],.017,'steel',n_(8,d,4) if d<3 else 3);b.tube([(-.165,0,1.37),(.165,0,1.37)],.030,'dark',n_(10,d,4) if d<3 else 3,ends=d<2)
 if d<2:b.tube([(.06,0,.10),(.16,-.02,.06),(.20,-.03,.30),(.15,-.05,.55),(.09,-.05,.62)],.014,'rubber',6,sm=2 if d==0 else 0,ends=True)
 b.M=b.stack.pop();g=b.make('g',None,rig=ARM,sharp=60)
 return one('surfer-rubber_LOD%d'%d,[body('luna','look1',('hair','root','gloss','deck','rail','fin','hat','band'),d),g])
# ---------------------------------------------------------------- the leader: made himself mayor of the drowned town
def crown(b,d):
 # the chandelier of the town hall, with a piece of its chain
 b.on(T((0,-.075,1.850),(-6,0,4)));R_=.305;b.ring((0,0,0),R_,(.036,.050),'gold',(24,14,8,6)[d],(7,5,3,3)[d]);N=6 if d<3 else 4
 if d<3:b.lathe([(.055,.36),(.085,.40),(.050,.45),(.030,.52),(.052,.555),(0,.60)],'gold',n_(12,d,5))
 else:b.lathe([(.09,.36),(0,.60)],'gold',4,cap=False)
 for k in range(N):
  a=tau*(k+.5)/N;o=V((sin(a),-cos(a),0))
  if d<3:b.tube([o*R_,o*(R_*.98)+Z*.20,o*(R_*.62)+Z*.36,o*.05+Z*.42],(.020,.020,.024)[d],'gold',(5,3,3)[d],sm=2 if d==0 else 0,cap=False)
  c=o*(R_+.055);r=(.040,.042,.046,.07)[d]
  if d<2:b.lathe([(.020,-.035),(.062,.0),(.066,.018),(.030,.020)],'gold',(9,5)[d],T(c+Z*.02))
  b.lathe([(r,.02),(r*.95,.24)],'candle',(8,5,3,3)[d],T(c),cap=False);b.lathe([(r*.35,.235),(r*1.05,.285),(r*.62,.345),(0,.42)],'flame',(7,4,3)[d],T(c),cap=False) if d<3 else b.lathe([(r,.24),(0,.44)],'flame',3,T(c),cap=False)
 if d<2:
  for k in range(5):a=tau*(k+1)/6;o=V((sin(a),-cos(a),0))*(R_+.012);b.lathe([(0,-.155),(.032,-.105),(.010,-.040),(.010,-.02)],'crystal',n_(6,d,4),T(o),cap=False)
 if d==0:b.ring((0,0,0),.036,.011,'gold',8,4,M=T((.01,0,.635),(90,0,20)));b.ring((0,0,0),.036,.011,'gold',8,4,M=T((.045,0,.685),(70,50,-30)));b.ring((0,0,0),.036,.011,'gold',8,4,M=T((.10,0,.70),(20,60,10)))
 b.M=b.stack.pop()
def bronze_hand(b,d):
 # the founder of the town had a statue. It used to point at the lake
 b.bone='hand.R';b.on(T((-.480,-.420,1.270),(-14,-8,-14)));m='bronze'
 if d==3:b.box((.29,.15,.30),m,0,T((-.01,0,.08)),1);b.box((.115,.11,.42),m,0,T((.075,0,.43)),1);b.M=b.stack.pop();return
 b.lathe([(.098,-.20),(.112,-.185),(.128,-.17),(.128,-.115),(.105,-.105),(.100,-.02)],[m,'bronzedk','gold','bronzedk',m],n_(14,d,6));b.box((.285,.155,.255),m,.050 if d<2 else 0,T((-.012,0,.085)),2 if d==0 else 1)
 b.tube([(.085,.0,.17),(.088,.0,.36),(.086,-.004,.545)],[.062,.057,.050],m,n_(11,d,5),ends=True,sm=1)
 if d<2:b.prism([(-.024,-.034),(.024,-.034),(.026,.012),(.0,.036),(-.026,.012)],.012,'gold','gold',.003,frame(X,Z,-Y)@T((.086,.555,.047)))
 for k,x in enumerate((.018,-.047,-.110)):
  if d<2:b.tube([(x,.02,.19),(x,-.050,.222-.008*k),(x,-.112,.170-.008*k),(x,-.105,.075)],[.038,.040,.038,.034],m,(8,4)[d],sm=2 if d==0 else 0,ends=d==0)
 if d==2:b.box((.19,.09,.13),m,0,T((-.047,-.09,.15)),1)
 b.tube([(.13,-.03,.02),(.135,-.10,.075),(.055,-.150,.115),(-.015,-.158,.120)],[.045,.047,.043,.036],m,n_(9,d,4),sm=2 if d==0 else 0,ends=d<2);b.M=b.stack.pop()
def leader_dam(d):
 b=B();b.bone='head';crown(b,d)
 # velvet epaulettes made of curtains, and the plug of the lake on its chain. So that is where it went
 for s,n in((-1,'R'),(1,'L')):
  b.bone='clavicle.'+n;M=T((s*.235,-.045,1.265),(0,s*16,0));b.box((.245,.225,.062),'velvet',.022 if d<2 else 0,M@T((0,0,.016)),2 if d==0 else 1)
  if d==0:
   for k in range(7):a=radians(-88+176*k/6);p=M@V((s*(.095+.045*cos(a)),.112*sin(a),-.004));b.tube([p,p+V((s*.018*cos(a),.018*sin(a),-.035)),p+V((s*.026*cos(a),.026*sin(a),-.105))],[.013,.016,.021],'gold',5,ends=False)
  elif d<3:b.box((.075,.21,.09),'gold',0,M@T((s*.118,0,-.050)),1)
 b.bone='chest'
 if d<3:
  P_=[(.0,.115,1.255),(.135,.07,1.275),(.185,-.075,1.235),(.125,-.205,1.115),(0,-.248,1.005),(-.125,-.205,1.115),(-.185,-.075,1.235),(-.135,.07,1.275)];b.tube(P_,(.026,.030,.036)[d],'gold',(6,4,3)[d],closed=True,sm=(3,1,0)[d],up=Y)
  c=V((0,-.262,.925));b.lathe([(0,-.022),(.088,-.022),(.100,-.010),(.100,.012),(.080,.026)],['rubber','rubber','gold','gold'],n_(18,d,7),aim(c,(0,-1,.12)),cap=False);b.disc(c+V((0,-.026,.003)),(0,-1,.12),.084,'plug',n_(18,d,7))
 bronze_hand(b,d)
 # his sign, in the frame of the best painting in the town hall
 b.bone='board';b.tube([staff(-.78),staff(2.02)],.022 if d<3 else .032,'gold',n_(8,d,3),ends=d<2);t=staff(1.66);w,h=.96,.64;b.on(Matrix.Translation(t+V((0,-.030,0)))@T(r=(0,3,0)));f=.046
 b.prism([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],.030 if d<3 else .05,'sign','gold',0,frame(X,Z,-Y),art=('sign',-w/2,-h/2,w/2,h/2))
 if d<3:
  for s in(-1,1):b.box((w+f*2.2,.070,f*1.5),'gold',.014 if d<2 else 0,T((0,0,s*h/2)),1);b.box((f*1.5,.066,h+f),'gold',.014 if d<2 else 0,T((s*w/2,0,0)),1)
 if d<2:
  for s in(-1,1):
   for q in(-1,1):b.ball((s*w/2,0,q*h/2),(.062,.050,.062),'gold',(9,5)[d],(6,3)[d])
  b.ball((0,0,h/2+.050),(.115,.040,.070),'gold',n_(12,d,6),n_(7,d,4));b.ball((0,-.032,h/2+.052),(.036,.026,.036),'red',n_(8,d,5),n_(6,d,4))
 b.M=b.stack.pop()
 # the chest sits on a cushion on the town hall's best chair, and the chair is tied to him
 b.bone='chest'
 if d<3:
  for s in(-1,1):b.tube([(s*.21,.13,.80),(s*.22,.19,1.25),(s*.30,.34,1.565)],.024,'wood',n_(7,d,4),sm=1,ends=d<2);b.tube([(s*.22,.17,.95),(s*.34,.86,1.545)],.019,'wood',n_(6,d,3));b.tube([(s*.150,.110,.90),(s*.170,-.105,1.02),(s*.150,-.115,1.17),(s*.150,.06,1.265),(s*.18,.17,1.24)],[(.026,.010)]*5,'velvet',n_(5,d,3),up=Y,sm=1 if d<2 else 0)
  b.box((.88,.56,.050),'velvet',.018 if d<2 else 0,T((0,.60,1.570)),1)
  if d<2:
   for s in(-1,1):
    for y in(.34,.86):b.ball((s*.44,y,1.570),(.034,.034,.034),'gold',n_(8,d,5),n_(6,d,4))
   for s in(-1,1):b.tube([(s*.17,.875,1.555),(s*.19,.895,1.47)],.007,'rope',4)
   b.on(T((0,.90,1.315),(4,0,0)));b.prism([(-.27,-.17),(.27,-.16),(.265,.175),(-.265,.165)],.014,'help','paper',.004 if d==0 else 0,frame(-X,Z,Y)@T(r=(0,0,-4)),art=('help',-.27,-.17,.27,.17));b.M=b.stack.pop()
 g=b.make('g',None,rig=ARM,sharp=50)
 return one('surfer-leader_LOD%d'%d,[body('finn','look2',('deck','rail','fin'),d),g])
# ---------------------------------------------------------------- toughness you can see. Neon yellow means tough, like on the other two maps: one thing sticks up at step 1, two at step 2
# dustbins: height of the rim, radius, height, how far back, sideways tilt. Everybody's hat has to fit inside, except for the rooster
BINS=dict(kip=(1.745,.385,.60,-.060,4),coco=(1.900,.385,.48,-.010,-6),finn=(1.765,.415,.44,-.055,-3),luna=(1.760,.415,.44,-.060,-4),bo=(1.780,.405,.44,-.055,6),june=(1.800,.372,.40,-.045,5))
def duster(b,P,d,l=.80,r=.200):
 # a feather duster, so tall and so thick that you can count them from far away
 P=[V(p) for p in P];q=catmull(P,(3,2,1,1)[d]) if d<3 else [P[0],P[-1]];m=len(q);b.tube(q,(.030,.032,.036,.045)[d],[('navy' if (i*7//m)%2 else 'neon') for i in range(m)] if d<2 else 'navy',(8,5,4,3)[d],up=X);v=(P[-1]-P[-2]).normalized();e=P[-1]-v*.03;M=aim(e,v,Y)
 if d<2:b.lathe([(.040,-.05),(.055,-.03),(.055,.03),(.040,.05)],'navy',n_(10,d,6),M)
 # the plume: one soft shape with rows of painted feathers on it, and some tips that stick out, so its outline is fluffy too
 b.on(M);pr=[(.05,-.01),(r*.62,l*.01),(r*1.02,l*.10),(r*1.20,l*.27),(r*1.17,l*.45),(r*1.02,l*.62),(r*.86,l*.78),(r*.60,l*.93),(r*.28,l*1.01),(0,l*1.03)]
 pr=pr if d<2 else [pr[i] for i in((0,2,3,5,7,9) if d==2 else (0,3,6,9))];N=(12,8,6,4)[d]
 b.loft([((0,0,z),X*k,Y*k) for k,z in pr],'plume',N,cap=d==3,uv=lambda u,v:(u,min(.995,.01+.98*v)))
 if d<2:
  for z,k,n,ph in((.10,1.00,(6,4)[d],0),(.36,1.16,(5,3)[d],.5),(.62,1.00,(5,3)[d],.1),(.86,.74,(4,0)[d],.6)):
   for i in range(n):a=tau*(i+ph)/n;u=V((sin(a),-cos(a),0));c=u*(r*k)+Z*(l*z);b.tube([c-u*.05+Z*.055,c+u*(.036+.012*(i%2))+Z*.012,c+u*(.066+.022*(i%2))-Z*(.040+.02*(i%3))],[(.062,.026),(.046,.018),(.002,.002)],'neon',4 if d==0 else 3,up=u,cap=False)
 b.M=b.stack.pop()
def pillow(b,M,w,h,t,d):
 # a sofa cushion with buttons, w wide, h high, t thick, looking along +Z of M
 k=.86;b.prism([(-w/2*k,-h/2),(w/2*k,-h/2),(w/2,-h/2*k),(w/2,h/2*k),(w/2*k,h/2),(-w/2*k,h/2),(-w/2,h/2*k),(-w/2,-h/2*k)] if d<2 else [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],t,'cushion','neon',t*.36 if d<2 else 0,M,art=('cushion',-w/2,-h/2,w/2,h/2)) if d<3 else b.box((w,h,t),'neon',0,M,1)
def armour(b,d):
 # one cushion tied to each upper arm
 for s,n in((-1,'R'),(1,'L')):
  S_,E_=ARM.data.bones['upperarm.'+n].head_local,ARM.data.bones['upperarm.'+n].tail_local;b.bone='upperarm.'+n;v=(E_-S_).normalized();c=S_.lerp(E_,.42);o=(X*s-v*(X*s).dot(v)).normalized();M=Matrix.Translation(c+o*.105)@frame(v.cross(o)*1,v*1,o).to_3x3().to_4x4();pillow(b,M,.30,.29,.125,d)
  if d<2:M=aim(c,v,Y);b.tube([M@V((.088*cos(tau*i/n),.088*sin(tau*i/n),0)) for n in((12,7)[d],) for i in range(n)],[(.012,.024)]*(12,7)[d],'navy',4,up=v,closed=True)
def tough_dam(step,look,d):
 b=B();armour(b,d);b.bone='chest'
 if step==1:
  duster(b,[(.05,.215,.90),(.085,.330,1.30),(.115,.425,1.75),(.130,.450,2.12)],d,.88,.215)
  # one more cushion on the belly, tied on with a curtain cord
  b.bone='spine';pillow(b,T((0,-.262,.985),(6,0,0))@frame(X,Z,-Y),.40,.37,.120,d)
  if d<3:
   b.bone='chest'
   for s in(-1,1):b.tube([(s*.13,-.245,1.13),(s*.155,-.120,1.262),(s*.130,.075,1.215),(s*.045,.150,1.03)],[(.020,.008)]*4,'navy',4,sm=2 if d==0 else 0,up=Y)
 else:
  for s in(-1,1):duster(b,[(s*.06,.215,.90),(s*.13,.330,1.30),(s*.235,.425,1.80),(s*.330,.440,2.14)],d,.86,.205)
  # the lid of the bin is the breastplate
  b.bone='chest';M=aim(V((0,-.250,1.035)),V((0,-1,.10)));r=.232
  if d<3:
   b.lathe([(0,-.020),(r*.96,-.030),(r*1.05,-.026),(r*1.05,.004),(r*.97,.010)],['bindk','rib','rib','rib'],n_(22,d,8),M,cap=False);b.disc(M@V((0,0,.008)),V((0,-1,.10)),r*.98,'lid',n_(22,d,8),bulge=.045)
   if d<2:b.tube([M@V((-.075,0,.030)),M@V((-.062,0,.088)),M@V((.062,0,.088)),M@V((.075,0,.030))],.015,'bindk',n_(8,d,4),sm=2 if d==0 else 0);[b.tube([(s*.135,-.232,1.195),(s*.150,-.09,1.268),(s*.130,.09,1.20)],[(.020,.007)]*3,'navy',4,sm=2-d,up=Y) for s in(-1,1)]
  else:b.lathe([(r*1.02,-.02),(0,.06)],'bin',6,M,cap=False)
  # books for shin guards
  for k,(s,n) in enumerate(((-1,'R'),(1,'L'))):
   K,F=ARM.data.bones['calf.'+n].head_local,ARM.data.bones['calf.'+n].tail_local;b.bone='calf.'+n;v=(F-K).normalized();o=(-Y-v*(-Y).dot(v)).normalized();c=K.lerp(F,.33)+o*.108;x=o.cross(v)*1;M=Matrix.Translation(c)@frame(-v.cross(o)*-1 if 0 else (-v).cross(o),-v,o).to_3x3().to_4x4();w,h=.190,.270
   if d<3:
    b.prism([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],.014,'cover%d'%(k+1),'book%d'%(k+1),0,M@T((0,0,.026)),art=('cover%d'%(k+1),-w/2,-h/2,w/2,h/2))
    if d<2:b.box((w*.92,h*.94,.044),'page',0,M@T((0,0,-.002)),1);b.box((w,h,.012),'book%d'%(k+1),0,M@T((0,0,-.028)),1);b.box((.016,h,.062),'book%d'%(k+1),0,M@T((-w/2,0,0)),1)
   else:b.box((w,h,.05),'book%d'%(k+1),0,M,1)
   if d<2:
    for t in(.18,.50):c=K.lerp(F,t);b.tube([c+V((.078*sin(a),-.080*cos(a),0)) for a in(tau*i/10 for i in range(10))],[(.013,.006)]*10,'navy',4,up=Z,closed=True)
  # the bin, and a face that means it
  b.bone='head';z,r,h,y,tl=BINS[look];M=T((0,y,z),(-8,tl,0));b.on(M);rib=[(r*(1.0-.12*t)+.012*(j%2),h*t) for j,t in enumerate((.10,.20,.24,.34,.38,.48,.52,.62,.66,.76,.80,.90))]
  if d==0:b.lathe([(r*.97,.010),(r*1.05,.0),(r*1.07,.022),(r*1.05,.044),(r*1.0,.048)]+[(r*(1-.12*t)+k,h*t) for t,k in((.20,0),(.23,.015),(.28,.015),(.31,0),(.46,0),(.49,.015),(.54,.015),(.57,0),(.72,0),(.75,.015),(.80,.015),(.83,0),(.96,0))]+[(r*.87,h),(r*.80,h),(r*.78,h*.965),(0,h*.965)],['bin','rib','rib','rib']+['bin','bin','rib','bin']*3+['bin']*8,18,cap=False)
  if d==1:b.lathe([(r*.97,.010),(r*1.07,.0),(r*1.05,.044),(r,.05),(r*.95,h*.42),(r*.97,h*.47),(r*.94,h*.52),(r*.88,h),(0,h)],['bin','rib','rib','bin','rib','rib','bin','bin'],12,cap=False)
  if d==2:b.lathe([(r*1.06,0),(r*.97,h*.3),(r*.88,h),(0,h)],'bin',8,cap=False)
  if d==3:b.lathe([(r*1.05,0),(r*.88,h),(0,h)],'bin',6,cap=False)
  if d<2:inward(b,lambda:b.lathe([(r*.97,.010),(r*.90,h*.6),(0,h*.72)],'bindk',(14,9)[d],cap=False))
  if d<3:
   for s in(-1,1):b.tube([(s*r*.93,-.085,h*.62),(s*(r+.060),-.075,h*.60),(s*(r+.070),.075,h*.60),(s*r*.93,.085,h*.62)],.019 if d<2 else .024,'bindk',n_(8,d,3),sm=2-min(d,2),ends=False)
  b.M=b.stack.pop()
  if d<3:
   for s in(-1,1):b.tube([hp(s*x,y_,v) for x,y_,v in((.055,-1.02,.655),(.26,-1.05,.715),(.50,-.965,.805),(.76,-.74,.875))],[(.030,.022),(.046,.028),(.044,.026),(.010,.010)],'brow',n_(9,d,4),up=Z,sm=2 if d==0 else 0)
  if d<2:
   for s in(-1,1):
    for k in(0,1):b.tube([hp(s*.50,-.90-.02*k,.370-.075*k),hp(s*.66,-.795,.395-.075*k),hp(s*.80,-.640,.425-.075*k)],[(.013,.006),(.015,.007),(.011,.005)],'zinc',5,up=Z,sm=1)
 return b.make('tough%d%s_LOD%d'%(step,'-'+look if step==2 else '',d),None,rig=ARM,sharp=50)
def loose_dam():
 # what floats in the whirlpool when Gurgle has washed it off. The names are the coast's, so the game finds the right piece on every map
 out=[];b=B();r,h=.40,.44;b.on(T((0,0,-h/2)));b.lathe([(r*.97,.01),(r*1.07,0),(r*1.05,.044),(r,.05),(r*.95,h*.42),(r*.97,h*.47),(r*.94,h*.52),(r*.88,h),(0,h)],['bin','rib','rib','bin','rib','rib','bin','bin'],14,cap=False);inward(b,lambda:b.lathe([(r*.97,.01),(r*.86,h*.9),(0,h*.93)],'bindk',14,cap=False))
 for s in(-1,1):b.tube([(s*r*.93,-.085,h*.62),(s*(r+.060),-.075,h*.60),(s*(r+.070),.075,h*.60),(s*r*.93,.085,h*.62)],.019,'bindk',5,sm=1)
 b.M=b.stack.pop();out.append(b.make('loose_pot',None));b=B();duster(b,[(-.80,0,0),(-.55,0,0),(-.25,0,0),(.02,0,0)],1,.80,.205);out.append(b.make('loose_noodle',None))
 b=B();pillow(b,I4,.32,.31,.13,1);out.append(b.make('loose_wing',None));b=B();r=.232;b.lathe([(0,-.024),(r*.96,-.024),(r*1.05,-.020),(r*1.05,.004),(r*.97,.010)],['bindk','rib','rib','rib'],14,cap=False);b.disc((0,0,.008),Z,r*.98,'lid',14,bulge=.045);b.tube([(-.075,0,.030),(-.062,0,.088),(.062,0,.088),(.075,0,.030)],.015,'bindk',5);out.append(b.make('loose_grate',None));return out
