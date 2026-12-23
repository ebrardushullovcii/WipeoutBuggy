# Black hole drain. The whole beach is a bathtub, and somebody pulled the plug. Something lives down there, and it burps.
# On the car a walrus is trying to have a bath. Every drain on the beach takes his water with it.
SET=4
from regions4 import R as REG
def chain_(b,P,r=.045,sw='chrome',step=None):
 for p in P:b.ball(p,r,sw,7,5)
# The hole is real: a funnel that goes 0.66 m below the ground, a chrome ring, and a throat below that. The ground is never cut, hole.py says how the game shows it.
MOUTH=2.1;RIM=.20;DEEP=-.66;END=-1.95   # radius and height of the edge where the water drops, height of the ring, end of the throat
WATER=[(.86,DEEP),(1.02,-.55),(1.25,-.36),(1.5,-.17),(1.8,.04),(MOUTH,RIM),(2.45,.275),(2.9,.325),(3.3,.35),(3.65,.35),(3.95,.27),(4.2,.10),(4.42,-.14),(4.75,-.75)]
def zz(r):return interp([(0,-1.75),(.55,-1.15)]+WATER,r)
def slope(r):return atan2(zz(r+.12)-zz(r-.12),.24)
def drain():
 root=empty('Drain');b=B();n=48;G=[]
 # the painted picture gets darker faster than the funnel gets narrower, because no shadow falls into it in the game
 def U(p):
  r=hypot(p.x,p.y);q=min(4.3,r if r>MOUTH else .42+(r-.86)*(MOUTH-.42)/(MOUTH-.86))/max(r,1e-6);return(.5+p.x*q/8.7,.5+p.y*q/8.7)
 for r,z in WATER:
  g=[];w=smoothstep(MOUTH,3.1,r)
  for i in range(n):
   t=tau*i/n;l=1+.17*w*sin(3*t-r*1.7)*(r/4)*(r<4.3);rr=r*(1+.035*w*sin(5*t+r));g.append(b.vt((rr*cos(t),rr*sin(t),z*l)))
  G.append(g)
 for A,C in zip(G,G[1:]):
  for i in range(n):j=(i+1)%n;q=[A[i],C[i],C[j],A[j]];b.fc(q,'vortex',[U(b.v[k]) for k in q])
 b.close(0,0,Z)
 # foam arms winding in and down to the ring, and foam on the lip
 for k in range(5):
  P=[];q=[]
  for i in range(21):t=i/20;r=3.75-2.87*t**.9;a=tau*k/5-3.0*t;P.append((r*cos(a),r*sin(a),zz(r)+.05-.02*t));w=.20*(1-t)**.8+.05;q.append((w,w*.55))
  q[-1]=(0,0);b.tube(P,q,'foam',7,up=Z)
  for i in range(3):a=tau*k/5+.22+.23*i;r=3.72+.10*sin(i*3.);b.ball((r*cos(a),r*sin(a),.35),(.26-.04*i,.26-.04*i,.13),'foam',8,5)
 vx=b.make('Drain_Water',root,sharp=70)
 # the ring, and the throat below it with stars on its wall. Whatever lives there has bent the grate open. Its origin is the ring
 b=B();b.lathe([(.60,-.16),(.60,.02),(.66,.08),(.82,.06),(.90,-.04),(.90,-.10)],'chrome',32,cap=False)
 T_=[(.62,-.10),(.60,-.45),(.55,-.95),(.50,END-DEEP)];v0,f0=len(b.v),len(b.f);m=24;H=[[b.vt((r*cos(tau*i/m),r*sin(tau*i/m),z)) for i in range(m)] for r,z in T_];S_=(.105,.075,.045,.02)
 for a in range(3):
  for i in range(m):
   j=(i+1)%m;uv=lambda k,i:(.5+S_[k]*cos(tau*i/m),.5+S_[k]*sin(tau*i/m));q=[(a,i),(a,j),(a+1,j),(a+1,i)];b.fc([H[k][x] for k,x in q],'vortex',[uv(k,x) for k,x in q])
 c=b.vt((0,0,END-DEEP));[b.fc([c,H[3][i],H[3][(i+1)%m]],'ink') for i in range(m)]
 # all of it is seen from inside
 for k in range(f0,len(b.f)):
  q=[b.v[i] for i in b.f[k]];mid=sum(q,V((0,0,0)))/len(q);no=(q[1]-q[0]).cross(q[2]-q[0])
  if no.dot(V((0,0,-.9))-mid)<0:b.f[k].reverse();b.uv[k][1]=b.uv[k][1][::-1] if b.uv[k][1] else None
 for k in range(f0,len(b.f)):b.uv[k][1]=b.uv[k][1] or [(.5,.1)]*len(b.f[k])
 for i in range(6):a=tau*i/6+.26;h=.06*sin(i*2.6);b.tube([(r*cos(a+t),r*sin(a+t),z) for r,z,t in((.64,.03,0),(.52,.02,.0),(.45,-.08,.05),(.44,-.24-h,.10+h))],[.040,.040,.038,.034],'chrome',7,sm=2,ends=True)
 hole=b.make('Drain_Hole',root)
 b=B();b.ball((0,.05,-.27),(.40,.38,.30),'ink',14,8)
 for s in(-1,1):c=V((s*.205,-.10,.06));b.eye(c,(.178,.190),(s*.10,-.42,1),up=Y,look=(0,.0),art='eye',n=16,flat=.42,rim='space')
 ey=b.make('Drain_Eyes',root)
 # the plug, with its chain
 b=B();b.lathe([(.0,0),(.50,0),(.56,.05),(.66,.36),(.70,.38),(.70,.46),(.64,.50),(.20,.50),(.18,.56),(0,.57)],['rubber','rubber','rubber','rubber','rubber','rubber','rubber','chrome','chrome'],28);b.ring((0,0,0),.12,.032,'chrome',14,6,M=T((0,0,.66),(90,0,0)));b.disc((0,0,.572),Z,.0001,'ink',3) if 0 else 0
 for i in range(3):b.lathe([(.30+.12*i,.499),(.315+.12*i,.512),(.33+.12*i,.499)],'grey',24,cap=False)
 pl=b.make('Drain_Plug',root)
 b=B();P=[V((0,0,.76))+V((.10*i,.05*sin(i*.9),.012*i+.10*sin(i*.55))) for i in range(12)];chain_(b,P,.050);ch=b.make('Drain_Chain',pl)
 # things people lose
 junk=[]
 def duck(b):b.ball((0,0,.16),(.22,.27,.16),'yellow',10,7);b.ball((0,-.15,.37),.145,'yellow',10,7);b.ball((0,-.30,.35),(.075,.08,.03),'orange',8,4);[b.ball((s*.065,-.26,.41),.026,'ink',5,4) for s in(-1,1)];b.prism([(-.06,0),(.06,0),(0,.16)],.05,'yellow','yellow',.01,SIDE((0,.26,.22)))
 def flop(b):o=[(.15*sin(t)*(1.12 if cos(t)>0 else .92),.36*cos(t)) for t in(tau*i/16 for i in range(16))];b.prism(o,.08,'coral','cream',.018,T((0,0,.08)));[b.tube([(0,.18,.11),(s*.09,.08,.20),(s*.14,-.06,.11)],.026,'teal',6,sm=2) for s in(-1,1)]
 def bucket(b):
  with b.at((0,0,.16),(68,0,20)):b.lathe([(.15,-.18),(.21,.16),(.235,.17),(.235,.21),(.20,.20),(.14,-.14),(0,-.14)],['aqua','yellow','yellow','yellow','blue','blue'],16);b.tube([(-.22,0,.18),(-.17,0,.38),(.17,0,.38),(.22,0,.18)],.018,'cream',6,sm=3)
 def board(b):b.prism([(.23*sin(t)*(abs(cos(t))**.0),.80*cos(t)) for t in(tau*i/22 for i in range(22))],.07,'orange','cream',.02,T((0,0,.10)));b.box((.05,1.3,.012),'teal',.003,T((0,0,.138)),1)
 for nm,fn,r,a in(('Duck',duck,2.5,20),('FlipFlop',flop,1.75,150),('Bucket',bucket,3.05,235),('Board',board,3.2,110)):
  b=B();fn(b);o=b.make('Drain_'+nm,root);junk.append((o,r,radians(a)))
 b=B()
 for s in(-1,1):b.loft([((s*x,0,z),X*r,Y*.17) for z,x,r in((.30,.13,.20),(.18,.14,.19),(.02,.18,.19),(-.12,.20,.205))],'teal',12,cap=False);b.ring((0,0,0),.205,.022,'cream',12,5,M=T((s*.20,0,-.12),s=(1,.83,1)))
 b.ring((0,0,0),.325,.035,'coral',18,6,M=T((0,0,.31),s=(1,.54,1)));[b.ball((x,-.175,z),(.05,.02,.05),'yellow',7,4) for x,z in((-.17,.12),(.15,.16),(.20,-.02))];sh=b.make('Drain_Shorts',root)
 b=B();q=random.Random(2)
 for i in range(14):a=i*2.4;r=.10+.40*sqrt(i/14);k=q.uniform(.12,.22);b.ball((r*cos(a),r*sin(a),.12+.25*q.random()),(k,k,k*.9),'mint' if i%3==0 else 'foam',8,5)
 pf=b.make('Drain_Burp',root);parts=[vx,hole,ey,pl,sh,pf]+[j[0] for j in junk]
 for o in parts:o.rotation_mode='XYZ'
 # sits on the edge of the opening: its X is the radius of the hole, its Z the height, in every frame
 mo=empty('Drain_Mouth',root,(MOUTH,0,RIM));parts.append(mo);last={}
 PS=V((4.95,-1.6,.42))
 def base():
  for o in parts:o.scale=(1,1,1);o.rotation_euler=(0,0,0);o.location=(0,0,0)
  sh.scale=pf.scale=(.001,)*3;pl.location=PS;pl.rotation_euler=(radians(78),0,radians(64));sink(1,1)
 def sink(k,h):
  # the water at size k and height h. The ring goes down with it, and the opening is as wide as the water leaves it
  u=smoothstep(.45,1,k);w=.85+.15*u;vx.scale=(k,k,h);hole.scale=(w,w,1);hole.location=(0,0,(DEEP*h-.05)*u+.05);mo.location=(max(MOUTH*k,.74*w),0,max(.03,RIM*h))
 def swirl_(ang,k=1,pull=0):
  vx.rotation_euler.z=ang
  for i,(o,r,a) in enumerate(junk):
   rr=r*(1-pull)+.05;w=a+ang*(1 if i%2 else 2);o.location=(rr*cos(w)*k,rr*sin(w)*k,(zz(rr)+.03+.05*sin(ang*4+i))*min(1,k+.1));e=(Matrix.Rotation(slope(max(.9,rr)),3,V((sin(w),-cos(w),0)))@Euler((radians(9*sin(ang*3+i)),radians(-9),w+ang*2+i)).to_matrix());last[i]=o.rotation_euler=e.to_euler('XYZ',last[i]) if i in last else e.to_euler('XYZ');s=max(.001,min(1,k)*(1-pull*.55));o.scale=(s,)*3
 def eyes(f_):
  # peeks, looks around, blinks
  a=f_;ey.location=(.05*sin(a),.03*sin(2*a+1),DEEP+.05+.07*sin(a+2));bl=1 if (sin(3*a+.4)<.97) else .12;ey.scale=(1,1,1);ey.rotation_euler=(radians(5*sin(2*a+1)),radians(9*sin(a)),0)
 def open_(f):
  # plop: the plug leaves on frame 4, the swirl is full size on frame 19
  t=f-1;base();k=ease([(0,.10),(4,.12),(12,.86),(16,1.05),(18,1)],t);sink(k,ease([(0,.05),(5,.4),(13,1.3),(18,1)],t));swirl_(tau*.75*(1-t/18)**2,k);h=ease([(0,.02),(3,.10),(9,2.9),(16,PS.z),(18,PS.z)],t) if t<9 else 2.9+(PS.z-2.9)*((t-9)/7)**2 if t<16 else PS.z+.10*sin(pi*(t-16)/2)
  u=smoothstep(3,16,t);pl.location=(PS.x*u,PS.y*u,h);pl.rotation_euler=(radians(78*u+360*u),0,radians(64*u));q=ease([(0,1),(3,1.12),(6,.94),(9,1)],t);pl.scale=(1/q**.5,1/q**.5,q) if t<9 else (1,1,1);e=ease([(0,.001),(9,.001),(14,1.15),(18,1)],t);ey.scale=(e,)*3;ey.location=(0,0,hole.location.z+.05)
 def loop(f):base();a=tau*(f-1)/48;swirl_(-a);eyes(a)
 def gulp(f):loop(f);ey.location=(0,0,END-.8)     # the same water, so the game can change over on any frame. Nobody in the way of the feet
 def close_(f):
  # the last things go down, a burp, somebody's shorts, and the plug drops back in on frame 31
  t=f-1;base();k=ease([(0,1),(12,.42),(17,.16),(36,.14)],t);sink(k,max(.03,ease([(0,1),(14,.35),(20,.10),(36,.05)],t)));swirl_(-tau*.9*t/18 if t<18 else -tau*.9,1 if t<1 else max(.02,1-t/15),min(.97,t/13))
  e=ease([(0,1),(14,1),(17,1.28),(21,1.1),(27,1),(29,.001),(36,.001)],t);ey.scale=(e,)*3;ey.location=(0,0,hole.location.z+.05);hole.scale=[x*(1+.10*sin(pi*max(0,min(1,(t-15)/5)))) for x in hole.scale[:2]]+[1]
  g=ease([(0,.001),(15,.001),(18,1.25),(24,.7),(28,.001),(36,.001)],t);pf.scale=(g,)*3;pf.location=(0,0,ease([(0,-.6),(15,-.6),(28,1.7),(36,1.7)],t));u=max(0,min(1,(t-16)/18));sh.scale=(1 if 16<=t<34 else .001,)*3 if t<33 else (max(.001,1-(t-33)/3),)*3;sh.location=(-2.6*u,-1.2*u,-.4+12*u*(1-u)+.55*u);sh.rotation_euler=(radians(300*u),radians(140*u),radians(200*u))
  v=smoothstep(17,29,t);z=PS.z+(2.6-PS.z)*sin(pi*.5*smoothstep(15,24,t)) if t<25 else max(.05,2.6-2.55*((t-25)/5)**2);pl.location=(PS.x*(1-v),PS.y*(1-v),z);pl.rotation_euler=(radians(78*(1-v)+360*v),0,radians(64*(1-v)));q=ease([(0,1),(30,1),(31,.72),(33,1.10),(36,1)],t);pl.scale=(1/q**.5,1/q**.5,q)
 clip(parts,'Drain_Open',19,open_,1);last.clear();clip(parts,'Drain_Close',37,close_,1);last.clear();clip(parts,'Drain_Gulp',49,gulp,1);linear('Drain_Gulp');last.clear();clip(parts,'Drain_Swirl',49,loop,1);linear('Drain_Swirl');return root
def tub():
 cb=empty('Tub');cb['socket']='flat';b=B();b.box((.80,.46,.030),'navy',.010,T((0,0,.015)));[b.ball((x,y,.031),.018,'gold',6,3) for x in(-.35,.35) for y in(-.19,.19)]
 # long side towards +Y. Feet, shell, rolled rim
 for x in(-.27,.27):
  for y in(-.135,.135):b.tube([(x,y,.15),(x*1.13,y*1.18,.09),(x*1.17,y*1.22,.050)],[.034,.027,.033],'gold',8,sm=2,ends=True);b.ball((x*1.17,y*1.24,.045),(.036,.042,.020),'gold',8,4)
 el=lambda x,y,z:((0,0,z),X*x,Y*y);b.loft([el(.24,.11,.115),el(.31,.155,.15),el(.355,.185,.25),el(.375,.200,.375)],['cream','cream','cream'],30,k=.86);b.loft([el(.352,.178,.385),el(.332,.165,.25),el(.28,.135,.17),el(.05,.05,.155)],'white',30,k=.86,cap=False)
 rim=[V((.376*copysign(abs(cos(t))**.86,cos(t)),.201*copysign(abs(sin(t))**.86,sin(t)),.385)) for t in(tau*i/32 for i in range(32))];b.tube(rim,.024,'white',8,up=Z,closed=True);b.lathe([(.076,-.004),(.076,.006)],'navy',18,aim((0,.193,.262),(0,1,-.10)));b.disc((0,.2015,.262),(0,1,-.10),.070,'five',18)
 # taps at one end, plug chain over the edge with a big ring to pull
 b.tube([(.36,0,.37),(.40,0,.47),(.33,0,.53),(.26,0,.50)],[.022,.022,.022,.026],'gold',9,sm=3);[b.tube([(.385,y,.40),(.385,y*1.5,.40)],.016,'gold',6) or b.ball((.385,y*1.65,.40),.026,'red' if y>0 else 'blue',7,5) for y in(-.05,.05)]
 P=[(-.10,.12,.34),(-.10,.17,.41),(-.10,.215,.415),(-.10,.235,.34),(-.10,.238,.26),(-.10,.236,.19)];chain_(b,catmull(P,4),.0125);b.make('Tub_Bath',cb);hitch_arms().make('Tub_HitchArms',cb);bumper_arms(-1).make('Tub_BumperArms',cb)
 b=B();b.ring((0,0,0),.034,.009,'gold',14,5,M=BACK((0,0,-.034)));rg=b.make('Tub_Ring',cb);rg.location=(-.10,.236,.185)
 b=B();b.loft([el(.340,.170,0),el(.335,.166,.012),el(.05,.03,.020)],['swirl','swirl'],28,k=.86);q=random.Random(4)
 for i in range(22):a=i*2.4;r=sqrt((i+.5)/22);b.ball((.30*r*cos(a),.145*r*sin(a),.022),(q.uniform(.028,.055),)*2+(q.uniform(.022,.040),),'foam',8,5)
 wt=b.make('Tub_Water',cb);wt.location=(0,0,.335)
 # the walrus
 bones={'root':((0,0,.18),(0,0,.25),None),'body':((-.05,0,.20),(-.05,0,.42),'root'),'head':((-.05,.0,.52),(-.05,.0,.72),'body'),'cap':((-.05,-.01,.76),(-.05,-.01,.86),'head'),'arm.L':((.09,.03,.46),(.20,.08,.52),'body'),'arm.R':((-.19,.03,.46),(-.30,.08,.44),'body')};cx=-.05
 rig=armature('Walrus_Rig',bones,cb);b=B();b.bone='body'
 with b.at((cx,0,0)):
  b.lathe([(0,.17),(.13,.18),(.165,.26),(.170,.36),(.150,.47),(.115,.54)],'walrus',18,T(s=(1,.88,1)));b.ball((0,.075,.36),(.115,.085,.14),'walruslt',12,8);b.bone='head';hz=.635
  b.ball((0,0,hz),(.158,.145,.142),'walrus',18,11);b.ball((0,.03,hz-.085),(.135,.125,.07),'walrus',12,7)
  # +Y is his front. Two whisker cushions, nose, tusks
  for s in(-1,1):
   b.ball((s*.056,.128,hz-.045),(.074,.062,.056),'walruslt',12,8);b.tube([(s*.050,.150,hz-.085),(s*.054,.168,hz-.150),(s*.048,.160,hz-.205)],[.020,.016,.003],'tooth',8,sm=2)
   for i in range(4):b.tube([(s*(.075+.012*i),.172-.012*i,hz-.040-.012*(i%2)),(s*(.135+.014*i),.192-.02*i,hz-.060-.02*i)],[.0045,.002],'brown',4)
   e=V((s*.064,.112,hz+.052));d_=V((s*.30,1,.10)).normalized();b.eye(e,(.043,.049),d_,look=(0,-.22),art='eye',n=16,flat=.6,rim='walrusdk');b.tube([(s*.022,.150,hz+.112),(s*.070,.152,hz+.128),(s*.115,.120,hz+.108)],[(.009,.013),(.013,.018),(.005,.005)],'walrusdk',7,sm=2,ends=True)
  b.ball((0,.180,hz-.008),(.030,.020,.021),'nose' if 'nose' in REG else 'ink',9,6)
  b.bone='cap';b.ball((0,-.012,hz+.085),(.160,.150,.105),'dots',18,8,z0=.46,uv=lambda u,v:((u*2)%1.0 if 0<u<1 else 0,v));b.ring((0,0,0),1,.0,'pink',3,3) if 0 else b.tube([((.158+.012*sin(9*t))*cos(t),-.012+(.148+.012*sin(9*t))*sin(t),hz+.078+.012*cos(9*t)) for t in(tau*i/45 for i in range(45))],.017,'pink',6,up=Z,closed=True);b.tube([(0,-.012,hz+.185),(-.03,-.012,hz+.215),(.03,-.012,hz+.215),(0,-.012,hz+.185)],.013,'aqua',6,sm=3)
  # brush in one flipper, soap in the other
  for s,n in((1,'arm.L'),(-1,'arm.R')):
   b.bone=n;b.tube([(s*.135,.02,.455),(s*.215,.07,.440),(s*.255,.115,.500 if s>0 else .455)],[(.045,.035),(.042,.028),(.050,.018)],'walrus',9,sm=2,ends=True)
  b.bone='arm.L';b.tube([(.255,.115,.44),(.262,.108,.60),(.235,.085,.76)],.013,'wood',7,sm=2,ends=True);b.box((.052,.036,.11),'wood',.012,T((.222,.076,.80),(10,-14,0)),1);[b.box((.040,.026,.026),'cream',.005,T((.200+.004*j,.066,.765+.032*j),(10,-14,0)),1) for j in range(3)]
  b.bone='arm.R';b.box((.075,.030,.050),'pink',.014,T((-.262,.128,.468),(0,18,0)),2);[b.ball((-.262+.03*x,.135,.50+.012*abs(x)),.018,'foam',6,4) for x in(-1,0,1)]
 b.make('Tub_Walrus',None,rig=rig,sharp=60);W0=.335;HD=V((cx,0,.53));A={1:V((cx+.135,.02,.455)),-1:V((cx-.135,.02,.455))}
 def P_(bd=(0,0,0),dz=0,hd=(0,0,0),cp=(0,0,0),al=(0,0,0),ar=(0,0,0)):
  D={'root':I4};D['body']=about((cx,0,.20),E3(*bd),Z*dz);D['head']=D['body']@about(HD,E3(*hd));D['cap']=D['head']@about((cx,-.012,.72),E3(*cp));D['arm.L']=D['body']@about(A[1],E3(*al));D['arm.R']=D['body']@about(A[-1],E3(*ar));return D
 def scrub(f):
  # humming
  a=tau*(f-1)/48;q=sin(4*a);return P_((0,5*sin(a),4*sin(a)),.006*sin(2*a),(-6+3*sin(2*a),7*sin(a),12*sin(a+.5)),(0,4*sin(2*a),0),(-14+16*q,-16,-8+5*q),(8*sin(2*a),6*sin(2*a),0))
 def scrub_o(f):a=tau*(f-1)/48;wt.location=(0,0,W0+.004*sin(3*a));wt.rotation_euler=(radians(1.4*sin(2*a)),radians(1.4*sin(a)),0);wt.scale=(1,1,1);rg.rotation_euler=(0,radians(6*sin(2*a)),0);rg.location.z=.185
 def out(f):
  # the ring jerks, the water goes round and down, he looks, he sulks, and it is filled again by the last frame
  t=f-1;dn=smoothstep(10,17,t)*(1-smoothstep(34,42,t));sh=sin(t*2.7)*smoothstep(17,20,t)*(1-smoothstep(32,37,t));s0=1-smoothstep(4,9,t)+smoothstep(42,47,t);b0=scrub(1)
  return P_((3*dn,2*sh,2*sh),-.012*dn,(-6*s0-24*dn,4*sh,3*sh),(0,3*sh,0),(-14*s0+30*dn,-16*s0+10*dn,-8*s0+34*dn+4*sh),(26*dn,-8*dn,-34*dn-4*sh))
 def out_o(f):
  t=f-1;l=ease([(0,0),(3,0),(16,1),(30,1),(46,0),(48,0)],t);z=W0-.165*l;k=1-.34*l;wt.scale=(max(.05,k),max(.05,k),1);wt.location=(0,0,z);wt.rotation_euler=(0,0,0) if t<3 or t>=46 else (0,0,0);wt.rotation_euler=(radians(5*sin(t*1.7)*(3<t<16)),radians(5*cos(t*1.7)*(3<t<16)),0);rg.location.z=.185-.05*ease([(0,0),(2,1.3),(4,0),(6,.6),(9,0),(48,0)],t);rg.rotation_euler=(0,radians(20*sin(t*1.8)*max(0,1-t/12)),0)
 for nm,N,fd,fo in(('Tub_Drain',49,out,out_o),('Tub_Scrub',49,scrub,scrub_o)):absclip(rig,nm,N,fd);clip([wt,rg],nm,N,fo,1)
 return cb
SPOTS={'Tub':[((0,2.42,.50),0,'Rear bumper'),((0,-1.02,1.045),180,'Hood, middle'),((0,-2.30,.60),180,'Front bumper')]}
INSPECT={'Drain':(0,0,0),'Tub':(6.6,0,0)}
FILE='black-hole-drain';LOOPS=('Drain_Swirl','Drain_Gulp','Tub_Scrub');LIMIT={}
def build():
 collection('Black hole drain');return [drain(),tub()]
def icon_scene():
 # the eyes in the drain, straight from above, with the plug beside it
 play('Drain_Swirl');bpy.context.scene.frame_set(1);O=bpy.data.objects;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();out=[]
 def take(n,M):o=O[n];me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(M@o.matrix_world);q=bpy.data.objects.new('icon '+n,me);COL.objects.link(q);out.append(q)
 take('Drain_Water',T(s=(.52,.52,.52)));take('Drain_Hole',T((0,0,.02),(0,0,30),1.70));take('Drain_Eyes',T((0,.06,.24),(0,0,0),2.35));O['Drain_Plug'].rotation_euler=(0,0,0);O['Drain_Plug'].location=(0,0,0);O['Drain_Plug'].animation_data_clear();bpy.context.view_layer.update()
 for n in('Drain_Plug','Drain_Chain'):take(n,T((1.60,-1.25,.45),(52,18,30),.95))
 take('Drain_Duck',T((-1.25,.72,.12),(0,0,-20),1.35) if 0 else T((-1.45,.95,.15),(0,0,150),1.6)@O['Drain_Duck'].matrix_world.inverted());show(out);return out,0,58
