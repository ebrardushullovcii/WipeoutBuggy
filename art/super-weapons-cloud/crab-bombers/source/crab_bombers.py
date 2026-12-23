# Crab bombers. The crab crew found out how to fly a seagull: hang a fry on a fishing rod in front of the beak. Fry by wire.
# The crabs jump out in the tail end of a bomb, and whoever they land next to gets a pit stop. He leaves on four wheels
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py',encoding='utf8').read());exec(open(SRC+'/crab.py',encoding='utf8').read())
# ------------------------------------------------------------------ the gull, 8.6 m from tip to tip. Origin in the middle of the body
BODY=[(1.95,.34,0,0),(1.88,.33,.26,.18),(1.55,.22,.66,.52),(1.05,.06,1.04,.92),(.40,-.06,1.24,1.15),(-.25,-.04,1.25,1.16),(-.80,.10,1.08,1.02),(-1.20,.34,.86,.86),(-1.50,.62,.72,.74),(-1.64,.74,0,0)]
def girth(y):
 # middle height, half width and half height of the body at y
 R_=[(-r[0],r[1:]) for r in BODY];return tuple(interp([(a,q[k]) for a,q in R_],-y) for k in range(3))
W1,W2,W3=V((1.0,-.05,.42)),V((2.45,-.05,.46)),V((3.45,0,.46));SEAT=T((0,.22,2.72),(0,0,0),.80)
ROD=[(1.20,.04,2.07),(1.12,-.79,2.62),(1.34,-2.1,3.80),(1.44,-3.4,4.66),(1.42,-4.05,4.70)];TIP=V(ROD[-1]);FRY=V((1.42,-4.05,3.22));LOAD=V((0,.10,-1.62));PROP=V((2.25,-1.62,.30))
# From 45 m on all you see of a gull is his face, so it is the biggest thing on him: wide, tall and flat. The fry hangs above and beside it and never hides an eye
NECK,FACE_=V((0,-1.12,.55)),V((1.46,1.12,1.44))
def bigger(p,t=1):p=V(p);return p.lerp(NECK+V([(a-b)*k for a,b,k in zip(p,NECK,FACE_)]),t)
HEAD=('head','jaw','tongue','brows')
def wing_edges(s):return -1.02+.06*sin(pi*s)+.50*s**2.4,.98-.42*s+.05*abs(sin(pi*s*7))
def bomber():
 root=empty('CrabBomber');h={'root':((0,0,0),None),'body':((0,0,0),'root'),'head':((0,-1.12,.55),'body'),'jaw':(bigger((0,-2.24,.84)),'head'),'tongue':(bigger((0,-2.40,.80)),'jaw'),'brows':(bigger((0,-2.5,1.7)),'head'),'bib':((0,-1.50,-.10),'body'),'tail':((0,1.70,.32),'body'),'feet':((0,.22,-.98),'body'),'load':(LOAD,'feet')}
 for s,q in((1,'L'),(-1,'R')):
  m=V((s,1,1));h['wing1_'+q]=(W1*m,'body');h['wing2_'+q]=(W2*m,'wing1_'+q);h['wing3_'+q]=(W3*m,'wing2_'+q);h['prop_'+q]=(PROP*m,'wing1_'+q)
  for k in('wing1_','wing2_','wing3_','prop_'):h[k+q]=(V([a*c for a,c in zip({'wing1_':W1,'wing2_':W2,'wing3_':W3,'prop_':PROP}[k],m)]),h[k+q][1])
 h.update(crab_bones('p_',SEAT,'body',False));h.update({'rod':(ROD[1],'p_claw_L'),'rod2':(ROD[2],'rod'),'line':(TIP,'rod2'),'fry':(FRY+Z*.80,'line'),'scarf1':((0,.95,2.62),'p_body'),'scarf2':((0,1.88,2.74),'scarf1')})
 rig=armature('CrabBomber_Rig',bone_table(h),root);b=B()
 # ---- body and head
 E_=[tuple(max(0,v) if i>1 else v for i,v in enumerate(p)) for p in zip(*[catmull([e[k] for e in BODY],2) for k in range(4)])]
 nk=lambda y:(lambda t:{'body':1-t,'head':t} if .01<t<.99 else {'head':1} if t>=.99 else {'body':1})(smoothstep(1.0,1.55,-y))
 b.loft([((0,y,z),X*a,Z*k) for y,z,a,k in E_],'feathers',24,ws=[nk(e[0]) for e in E_],uv=lambda u,v:(u,.02+.96*v))
 b.bone='head';b.ball((0,-1.72,1.08),(.82,.80,.78),'gull',22,13)
 for s in(-1,1):b.ball((s*.44,-2.02,.86),(.34,.36,.30),'gull',12,8)       # greedy cheeks
 for s in(-1,1):
  c=V((s*.355,-2.27,1.38));d=V((s*.24,-1,.06)).normalized();b.eye(c,(.385,.45),d,look=(.17-.10*s,.20),art='eye',n=22,flat=.62,rim=None,z=1.16);b.lathe([(.36,-.16),(.475,-.05),(.48,.03),(.40,.06)],'navy',22,aim(c,d)@T(s=(1,1.16,1)),cap=False);b.lid(c,(.41,.475),d,Z,'gulldk',.86,roll=-10*s,flat=.68,n=16)
  b.bone='brows';b.tube([(s*.09,-2.60,2.04),(s*.38,-2.58,2.03),(s*.78,-2.28,1.84)],[(.06,.08),(.09,.125),(.03,.04)],'navy',8,sm=3,ends=True);b.bone='head'
 for x,l,y in((-.13,.34,-1.60),(-.02,.52,-1.72),(.10,.42,-1.55),(.20,.26,-1.70)):b.tube([(x*.7,y,1.78),(x*1.5,y+.06,1.86+l*.6),(x*3.2,y+.24,1.84+l)],[.10,.075,.012],'gull',7,sm=2)
 # beak wide open. Ketchup on the tip from the last one
 b.ball((0,-2.34,.90),(.30,.24,.20),'mouth',12,7);b.tube([(0,-2.30,1.05),(0,-2.76,1.12),(0,-3.20,1.02),(0,-3.42,.74)],[(.36,.20),(.31,.18),(.20,.15),(.045,.05)],'beak',14,up=Z,sm=3)
 b.tube([(0,-3.04,1.17),(0,-3.27,1.03),(0,-3.45,.72)],[(.17,.07),(.17,.12),(.06,.06)],'ketchup',10,up=Z,sm=3,ends=True)
 for s in(-1,1):b.ball((s*.17,-2.72,1.255),(.05,.09,.035),'beakdk',7,4)
 b.bone='jaw';b.tube([(0,-2.26,.78),(0,-2.66,.62),(0,-3.08,.52)],[(.31,.09),(.26,.10),(.08,.05)],'beak',13,up=Z,sm=3);b.bone='tongue';b.tube([(0,-2.34,.84),(.02,-2.76,.70),(.08,-3.12,.66),(.17,-3.30,.42),(.20,-3.30,.20)],[(.16,.045),(.17,.05),(.165,.05),(.14,.045),(.05,.03)],'tongue',10,up=Z,sm=3,ends=True)
 b.ball((.21,-3.31,.05),(.050,.050,.085),'soap',7,6);b.ball((.21,-3.31,-.17),(.035,.035,.06),'soap',6,5)
 # checkered napkin, for the great day
 b.bone='body';b.tube([(1.17*sin(tau*i/26),-1.20-.24*cos(tau*i/26),.38-.98*cos(tau*i/26)) for i in range(26)],(.17,.15),'red',8,up=Y,closed=True)
 bw=lambda t:{'body':1-smoothstep(0,.5,t),'bib':smoothstep(0,.5,t)}
 cloth(b,[[(V((1.16*(1-t)**.8*(i/4-1),-1.52-.24*sin(pi*min(1,t+.16))*(1-.5*abs(i/4-1))+.34*abs(i/4-1)**2*(1-t)+.24*t,-.42-1.24*t+.46*abs(i/4-1)**2*(1-t))),bw(t)) for i in range(9)] for t in [j/7 for j in range(8)]],'checks','red',lambda u,v:(.03+.94*v,.97-.94*u),.035);b.bone='body'
 # ---- wings: thick at the shoulder, painted on both sides, three joints
 for s,q in((1,'L'),(-1,'R')):
  w1,w2,w3='wing1_'+q,'wing2_'+q,'wing3_'+q
  def ww(x):
   t,u=smoothstep(2.05,2.85,x),smoothstep(3.15,3.75,x);return {k:v for k,v in((w1,1-t),(w2,t*(1-u)),(w3,t*u)) if v>.002}
  S_=[i/12 for i in range(13)];m=8;v0,f0=len(b.v),len(b.f);G=[];lift=lambda x:.42+.05*smoothstep(1,2.4,x)
  for t in S_:
   x=.92+2.75*t;l,e=wing_edges(t);th=.20*(1-.62*t);g=[]
   for j in range(2*m):
    c=j/m if j<m else 2-j/m;z=th*(2.2*sqrt(c)*(1-c)**.85+.12*(1-c)) if 0<c<1 else 0;g.append(b.vt((s*x,l+(e-l)*c,lift(x)+(z if j<m else -z*.75)),ww(x)))
   G.append(g)
  for i in range(12):
   for j in range(2*m):
    k=(j+1)%(2*m);up_=j<m;c=lambda a:1-(a/m if a<=m else 2-a/m);u,v=S_[i],S_[i+1]
    b.fc([G[i][j],G[i+1][j],G[i+1][k],G[i][k]],'wingtop' if up_ else 'wingbot',[(a,.03+.94*cc) for a,cc in((u,c(j)),(v,c(j)),(v,c(j+1)),(u,c(j+1)))])
  b.fc(G[-1],'navy',None);b.fc(G[0][::-1],'gullgrey',None);b.close(v0,f0)
  b.bone=w1;b.ball((s*.98,-.05,.40),(.42,.92,.30),'gullgrey',14,8)        # shoulder
  for i in range(8):   # loose feathers behind the wing
   t=.06+.115*i;x=.92+2.75*t;b.bone=ww(x);e=wing_edges(t)[1];b.prism([(-.15,-.35),(.15,-.35),(.17,.14),(.10,.30),(0,.34),(-.10,.30),(-.17,.14)],.045,('gullgrey','gull')[i%2],'gulldk',.014,T((s*x,e,lift(x)-.05),(-7,0,-s*(3+14*t))))
  for i in range(6):   # and the fingers
   a=-22+21*i;l=1.12-.09*abs(i-1.5);b.bone=w3;p=V((s*3.42,-.40+.24*i,lift(3.6)-.012*i));b.prism([(-.10,0),(.10,0),(.155,l*.55),(.12,l*.88),(0,l),(-.12,l*.88),(-.155,l*.55)],.05,'navy' if i%2 else 'gulldk','ink',.015,Matrix.Translation(p)@rot('Z',-s*(90-a)))
  # engine: a tin can with a toy windmill
  b.bone=w1;c=PROP;b.tube([(s*c.x,-1.0,.40),(s*c.x,-.30,.36)],(.10,.16),'navy',8);tin(b,V((s*c.x,-.42,c.z-.06)),.265,.92)
  for y in(-.62,-1.12):b.ring((0,0,0),.275,.032,'gold',18,5,M=frame(X,Z,-Y,(s*c.x,y,c.z-.06)))
  b.bone='prop_'+q
  with b.on(Matrix.Translation((s*c.x,c.y,c.z-.06))@frame(X,Z,-Y)):
   b.tube([(0,0,-.32),(0,0,.12)],.05,'chrome',7);b.ball((0,0,.13),.13,'gold',10,6)
   for i in range(6):
    with b.on(rot('Z',60*i)):
     cc=('red','yellow','teal','cream','coral','blue')[i];v0,f0=len(b.v),len(b.f);R_=.92
     A_=[(0,.0,.05),(.10,R_*.55,.17),(0,R_,.02),(.44,R_*.78,-.02),(.30,R_*.30,-.04)];I_=[b.vt(p) for p in A_]+[b.vt((p[0],p[1],p[2]-.03)) for p in A_]
     for t in((0,1,4),(1,2,3),(1,3,4)):b.fc([I_[k] for k in t][::-1],cc,None);b.fc([I_[k+5] for k in t],'white',None)
     for x_,y_ in((0,1),(1,2),(2,3),(3,4),(4,0)):b.fc([I_[x_],I_[y_],I_[y_+5],I_[x_+5]],cc,None)
     for k in range(f0,len(b.f)):b.uv[k][1]=[(.3+.4*(q_%2),.35+.5*(q_//2)) for q_ in range(len(b.f[k]))]
 # ---- tail: real feathers and a cardboard rudder the crew made
 b.bone='tail'
 for i in range(5):a=(i-2)*17;b.prism([(-.15,-.1),(.15,-.1),(.24,.70),(.16,.96),(0,1.04),(-.16,.96),(-.24,.70)],.06,'gull' if i%2 else 'gullgrey','gulldk',.018,T((.10*(i-2),1.72,.30-.02*abs(i-2)),(6,0,-a)))
 b.prism([(1.15,.72),(1.42,1.62),(1.70,2.02),(2.25,2.14),(2.42,1.96),(2.36,.50),(1.9,.42)],.10,'cream','coral',.03,SIDE());[b.disc((s*.056,1.93,1.36),(s,0,0),.42,'five',22) for s in(-1,1)]
 for s in(-1,1):b.tube([(s*.06,1.28,.98),(s*.34,1.30,.62)],.035,'wood',6);b.tube([(s*.06,2.10,.80),(s*.30,1.98,.44)],.035,'wood',6)
 # ---- straps, and the cockpit: a carton of fries, long empty
 b.bone='body'
 for y in(-.42,.78):
  z,a,k=girth(y);b.tube([(a*1.02*sin(t),y,z-k*1.02*cos(t)) for t in(tau*i/30 for i in range(30))],(.11,.035),'leather',6,up=Y,closed=True)
  for s in(-1,1):t=radians(118);b.box((.30,.26,.07),'gold',.03,aim((s*a*1.04*sin(t),y,z-k*1.04*cos(t)),(s*sin(t),0,-cos(t)),Y),1)
 carton(b,V((0,.26,.72)),(.70,.62),(1.12,.98),(1.50,1.92),24)
 for s in(-1,1):decal(b,(s*1.05,.26,1.62),(s,0,-.24),1.76,.48,'frybywire')
 b.disc((0,1.20,1.86),(0,1,-.20),.32,'roundel',20,bulge=.02)
 for i,(x,y,l) in enumerate(((-.82,.74,.52),(-.62,.92,.36),(.74,.86,.46))):b.box((.17,.17,1.2),'fry',.02,T((x,y,2.10+l*.5),(-8,x*14,20*i)),1)
 # ---- the pilot, his rod and the fry
 crab(b,'p_',SEAT,'grin','spanner',legs=False,goggles=True,cap='pilot',look=(0,-.03),fine=.8)
 P_=catmull(ROD,4);b.tube(P_,[.080-.044*i/(len(P_)-1) for i in range(len(P_))],lambda i,j:'wood' if i>4 else 'navy',7,ws=[(lambda t:{'rod':1-t,'rod2':t} if .01<t<.99 else {'rod2' if t>.5 else 'rod':1})(smoothstep(.9,2.6,-p.y)) for p in P_]);b.bone='rod'
 q=V(ROD[1]);b.lathe([(.16,-.09),(.16,.09)],'gold',14,aim(q+V((.02,-.22,-.08)),X));b.lathe([(.05,.09),(.05,.18)],'chrome',7,aim(q+V((.02,-.22,-.08)),X));b.ball(q+V((.20,-.30,-.02)),.05,'coral',7,5)
 for i in(5,9,12):p=P_[i];b.bone='rod' if i<6 else 'rod2';b.ring(p-Z*.07,.05,.014,'chrome',9,4,M=I4)
 b.bone='line';b.tube([TIP,FRY+Z*.82],.030,'cream',5);b.ball(FRY+Z*1.16,.17,lambda i,j:'red' if i>3 else 'white',12,8)
 b.bone='fry'
 with b.on(at(FRY,rot('Y',14)@rot('Z',30)@Matrix.Scale(1.35,4))):
  b.box((.30,.30,1.22),'fry',.05,Matrix.Translation(FRY),2);b.ball(FRY-Z*.56,(.225,.225,.22),'ketchup',14,8);[b.tube([FRY+V((x,y,-.40)),FRY+V((x*1.04,y*1.04,-.10)),FRY+V((x*1.03,y*1.03,l))],[.075,.065,.045],'ketchup',7,ends=True) for x,y,l in((.13,-.13,.10),(-.13,-.10,.0),(.0,.15,.06))]
  b.ring((0,0,0),.215,.022,'rope',4,4,M=T(FRY+Z*.50,(0,0,45)))
 b.ring(FRY+Z*.86,.070,.018,'chrome',9,4,M=I4)
 # racing scarf
 sw=lambda y:(lambda t:{'scarf1':1-t,'scarf2':t})(smoothstep(1.57,2.22,y))
 cloth(b,[[(V(((i/4-.5)*(.56+.52*t),.90+1.95*t,2.74+.42*t+.07*sin(5*t+i))),sw(.90+1.95*t)) for i in range(5)] for t in [j/9 for j in range(10)]],'flag','coral',lambda u,v:(.02+.96*v,.02+.96*((u*2)%1.0001)),.04)
 # ---- feet round a trapeze, where the jumpers hang
 b.bone='feet'
 for s in(-1,1):
  b.tube([(s*.42,.24,-.92),(s*.44,.24,-1.20),(s*.42,.12,-1.46)],[.17,.10,.085],['gull','beak','beak'],9,sm=2);b.ring((s*.435,.24,-1.16),.13,.045,'gull',10,5,M=I4)
  for a in(-26,0,26):b.tube([V((s*.42,.12,-1.46)),V((s*.42+.16*sin(radians(a)),-.14,-1.50)),V((s*.42+.20*sin(radians(a)),-.12,-1.70)),V((s*.42+.18*sin(radians(a)),.06,-1.74))],[.070,.062,.052,.02],'beak',7,sm=2,ends=True)
 b.tube([(-.72,.08,-1.60),(.72,.08,-1.60)],.065,'wood',9);[b.ball((s*.74,.08,-1.60),.10,'gold',9,6) for s in(-1,1)]
 for i,w in enumerate(b.w):
  q=sum(v for k,v in w.items() if k in HEAD) if isinstance(w,dict) else w in HEAD
  if q:b.v[i]=bigger(b.v[i],q)
 o=b.make('CrabBomber_Mesh',rig=rig,sharp=50)
 # what the crew brings home: a bucket of tips, in stars
 b=B();b.bone='load';c=LOAD+V((0,0,-1.02))
 b.lathe([(0,-.62),(.44,-.62),(.47,-.58),(.58,.36),(.63,.40),(.63,.47),(.57,.47),(.55,.36),(.50,.22),(0,.22)],['cream','cream','cream','coral','coral','coral','navy','navy','navy'],20,T(c),cap=False);b.lathe([(.545,-.02),(.565,.16)],'coral',20,T(c),cap=False)
 patch(b,lambda u:((u-.5)*.84,c.z+.10),lambda u:((u-.5)*.80,c.z-.42),lambda x,z:c.y-sqrt(max(.01,(.47+.11*(z-c.z+.58)/.94)**2-x*x))-.012,'tips',10,3,side='navy',depth=.016)
 b.tube([c+V((.60,0,.40)),c+V((.40,0,.86)),LOAD+V((0,0,.05)),c+V((-.40,0,.86)),c+V((-.60,0,.40))],.035,'rope',6,sm=4);b.mat='glow';r_=random.Random(5)
 for i,(x,y,z,r,q) in enumerate(((0,-.26,.66,.36,8),(-.32,-.08,.62,.30,-24),(.32,-.06,.64,.31,20),(-.14,.14,.92,.32,-10),(.18,.16,.88,.30,26),(0,.36,.66,.32,0))):b.prism(star(r,.50),.16,'glowpurple','violet',.04,FRONT(c+V((x,y,z)))@rot('Z',q)@rot('X',-14+(40 if i==5 else 0)))
 b.make('CrabBomber_Tips',rig=rig,sharp=50);empty('Bomb_Hook',root,LOAD);bomber_clips(rig);return root
def tin(b,p,r,l,n=18):
 # tin can along -Y with its label the right way up on both sides
 v0,f0=len(b.v),len(b.f);G=[[b.vt((p.x+r*sin(tau*j/n),p.y-l*i,p.z+r*cos(tau*j/n))) for j in range(n)] for i in(0,1)]
 for j in range(n):
  k=(j+1)%n;t0,t1=j/(n/2),(j+1)/(n/2);east=j<n/2;t0,t1=(t0,t1) if east else (t0-1,t1-1);V_=lambda t:.03+.94*((1-t) if east else t);u=lambda i:1-i if east else i
  b.fc([G[0][j],G[0][k],G[1][k],G[1][j]],'splash',[(u(0),V_(t0)),(u(0),V_(t1)),(u(1),V_(t1)),(u(1),V_(t0))])
 b.close(v0,f0);b.fc([b.vt(b_) for b_ in [(p.x+r*.98*sin(tau*j/n),p.y-l,p.z+r*.98*cos(tau*j/n)) for j in range(n)]],'chrome',[(.5+.4*sin(tau*j/n),.5+.4*cos(tau*j/n)) for j in range(n)]);b.fc([b.vt(b_) for b_ in [(p.x+r*.98*sin(tau*j/n),p.y,p.z+r*.98*cos(tau*j/n)) for j in range(n)]][::-1],'steel',[(.5+.4*sin(tau*j/n),.5+.4*cos(tau*j/n)) for j in range(n)])
def carton(b,c,a0,a1,h,n=24,art='carton',front_=None,t=.045):
 """Open box of striped cardboard. a0, a1: half sizes at the bottom and the top. h: height in front (-Y) and at the back"""
 q=lambda v:copysign(abs(v)**.30,v);P0=[(q(sin(tau*(j+.5)/n)),q(-cos(tau*(j+.5)/n))) for j in range(n)];R_=4
 def pt(i,j,k=0):
  x,y=P0[j%n];s=i/R_;hh=h[0]+(h[1]-h[0])*smoothstep(-.7,.7,y);bow=.06*sin(pi*s);return V((c.x+x*(a0[0]+(a1[0]-a0[0])*s-k+0*bow),c.y+y*(a0[1]+(a1[1]-a0[1])*s-k),c.z+hh*s))
 for k,sw in((0,art),(t,'cream')):
  G=[[b.vt(pt(i,j,k)) for j in range(n)] for i in range(R_+1)]
  for i in range(R_):
   for j in range(n):
    F_=[G[i][j],G[i][(j+1)%n],G[i+1][(j+1)%n],G[i+1][j]];uv=[(j/n,.02+.96*i/R_),((j+1)/n,.02+.96*i/R_),((j+1)/n,.02+.96*(i+1)/R_),(j/n,.02+.96*(i+1)/R_)];b.fc(F_ if k==0 else F_[::-1],sw,uv if k==0 else uv[::-1])
 b.tube([(pt(R_,j)+pt(R_,j,t))/2 for j in range(n)],.034*(a1[0]/.94),'cream',5,up=Z,closed=True)
 f=[b.vt(pt(1.2,j,t)) for j in range(n)];b.fc(f,'frydk',[(.5+.4*P0[j][0],.5+.4*P0[j][1]) for j in range(n)]);f=[b.vt(pt(0,j)) for j in range(n)];b.fc(f[::-1],'cream',[(.5+.4*P0[j][0],.5+.4*P0[j][1]) for j in range(n)])
def bomber_pose(P,**k):
 """All joints of the bomber. P: rest points. w1, w2, w3: wings up in degrees, rod: the pilot steers, fry: how the fry swings (forward, sideways)"""
 g=dict(M=I4,w1=0,w2=0,w3=0,tw=0,prop=0,head=(0,0,0),reach=0,jaw=0,brow=0,bib=0,tail=(0,0),feet=0,rod=(0,0),bend=0,fry=(0,0),fs=1,tong=0,ts=1,pilot=I4,pe=(0,0),pl=(0,0,0),pr=(0,0,0),pj=0,cap=0,scarf=(0,0),load=0);g.update(k);D={'root':I4};M=g['M'];D['body']=M
 J=lambda n,p,R,o=(0,0,0):D.__setitem__(n,D[p]@at(P[n],R,o));h=g['head'];J('head','body',rot('Z',h[2])@rot('X',h[0])@rot('Y',h[1]),(0,-g['reach'],.15*g['reach']));J('jaw','head',rot('X',g['jaw']));J('tongue','jaw',rot('X',g['tong'])@Matrix.Scale(g['ts'],4));J('brows','head',I4,(0,0,g['brow']));J('bib','body',rot('X',g['bib']));J('tail','body',rot('X',g['tail'][0])@rot('Z',g['tail'][1]));J('feet','body',rot('X',g['feet']));J('load','feet',rot('X',g['load']))
 for s,q in((1,'L'),(-1,'R')):
  a=[x[0 if s>0 else 1] if isinstance(x,tuple) else x for x in(g['w1'],g['w2'],g['w3'])];J('wing1_'+q,'body',rot('Y',-s*a[0])@rot('X',g['tw']));J('wing2_'+q,'wing1_'+q,rot('Y',-s*a[1])@rot('X',g['tw']*.6+TILT));J('wing3_'+q,'wing2_'+q,rot('Y',-s*a[2]));J('prop_'+q,'wing1_'+q,rot('Y',s*g['prop']))
 crab_pose(D,'p_',SEAT,M@g['pilot'],eyes=g['pe'],l=g['pl'],r=g['pr'],jr=g['pj'],cap=g['cap'],legs=False)
 J('rod','p_claw_L',rot('X',g['rod'][0])@rot('Z',g['rod'][1]));J('rod2','rod',rot('X',g['bend'])@rot('Z',g['rod'][1]*.4))
 # the line hangs from wherever the tip of the rod is
 tip=D['rod2']@TIP;up_=M.to_3x3()@Z;D['line']=Matrix.Translation(tip)@rot('X',g['fry'][0])@rot('Y',g['fry'][1])@Matrix.Translation(-TIP);J('fry','line',rot('X',g['fry'][0]*.7)@rot('Y',g['fry'][1]*.7)@Matrix.Scale(max(.003,g['fs']),4))
 J('scarf1','p_body',rot('X',g['scarf'][0]));J('scarf2','scarf1',rot('X',g['scarf'][1])@rot('Z',g['scarf'][1]*.6));return D
TILT=-26      # the outer wings lean back, so the stripes underneath face whoever stands in front
FN=24
def fly(f):
 # two heavy flaps a second. He has never been this close to a fry in his life
 a=tau*(f-1)/FN;s,c=sin,cos
 return dict(M=Matrix.Translation(Z*(-.26*s(a)))@rot('X',2.5*s(a+.8)),w1=8+24*s(a),w2=2+20*s(a-.8),w3=4+24*s(a-1.5),tw=7*c(a),prop=360*2*(f-1)/FN,head=(-3-4*s(a+.8),0,5*s(a+.5)),jaw=7+7*s(2*a),brow=.05*s(2*a),bib=-10+9*s(a-1),tail=(8*s(a-1.2),4*s(a)),feet=6*s(a-.9),
  rod=(2.5*s(a+.5),3*s(a+.5)),bend=3*s(a-.4),fry=(7*s(a-1.1),9*s(a-.6)),pilot=at((0,.22,2.2),rot('X',4*s(a-.6)),(0,0,.035*s(2*a))),pe=(0,8*s(a+.5)),pl=(-4+3*s(a+.5),0,0),pr=(-58+9*s(2*a),0,14),pj=.5+.5*s(2*a),cap=4*s(a-1),scarf=(14+9*s(a-1.4),10*s(a-2.3)),load=-7*s(a-1.4))
def mixd(x,y,t):
 o={}
 for k in set(x)|set(y):
  p,q=x.get(k),y.get(k)
  if p is None or q is None:o[k]=p if q is None else q;continue
  o[k]=p.lerp(q,t) if isinstance(p,Matrix) else tuple(i+(j-i)*t for i,j in zip(p,q)) if isinstance(p,tuple) else p+(q-p)*t
 return o
def plus(d,**k):
 d=dict(d)
 for n,v in k.items():d[n]=(d[n]@v if isinstance(v,Matrix) else tuple(i+j for i,j in zip(d[n],v)) if isinstance(v,tuple) else d.get(n,1 if n in('fs','ts') else 0)+v)
 return d
def drop(f):
 # frame 8: feet open. Two crabs lighter, he shoots up, and the pilot nearly goes with them
 t=f-1;e=lambda *K:keys(t,K);d=fly(f)
 return plus(d,M=at((0,0,0),rot('X',e((0,0),(5,9),(12,-13),(18,4),(24,0))),(0,0,e((0,0),(6,-.45),(13,1.05),(19,-.12),(24,0)))),w1=e((0,0),(6,16),(12,-26),(19,6),(24,0)),w2=e((0,0),(6,8),(13,-14),(24,0)),feet=e((0,0),(5,-10),(8,26),(13,-14),(24,0)),pr=(e((0,0),(4,-30),(8,44),(13,20),(24,0)),0,0),
  pilot=at((0,.22,2.2),rot('X',e((0,0),(6,8),(13,-9),(24,0))),(0,0,e((0,0),(8,0),(14,.30),(19,-.04),(24,0)))),cap=e((0,0),(9,0),(14,-20),(20,4),(24,0)),head=(e((0,0),(5,8),(12,-12),(24,0)),0,0),bend=e((0,0),(8,-8),(14,14),(24,0)),fry=(e((0,0),(6,-10),(13,24),(19,-12),(24,0)),0),brow=e((0,0),(8,0),(12,.12),(24,0)))
def snack(f):
 # the way home. He stretches, he snaps, and for the first time in history a seagull gets the fry. Without it nobody is steering
 t=f-1;e=lambda *K:keys(t,K);d=fly(1+t%24)
 q=e((0,0),(6,.0),(14,1),(16,1),(24,0));bite=e((0,0),(10,16),(14,22),(16,-15),(20,-4),(22,-15),(25,-4),(28,-15),(31,-8),(48,-8));r_=smoothstep(28,48,t)
 return plus(d,reach=.52*q,head=(e((0,0),(8,10),(13,-13),(16,6),(24,-14),(30,0),(48,0)),0,0),jaw=bite,ts=-e((0,0),(14,0),(16,.8),(30,.8),(36,0),(48,0)),fs=-1 if t>=15 else 0,brow=e((0,0),(12,.14),(18,.02),(26,.16),(48,.16)),
  M=at((0,0,0),rot('X',e((0,0),(9,-6),(15,9),(24,-6),(34,-34),(48,-58)))@rot('Y',360*r_),(0,0,e((0,0),(24,.1),(30,-.6),(48,3.2)))),w1=e((0,0),(24,0),(34,22),(48,30)),rod=(e((0,0),(10,-6),(16,22),(20,-10),(26,0),(48,0)),e((0,0),(8,0),(14,-19),(17,-19),(24,0),(48,0))),bend=e((0,0),(10,0),(15,40),(19,-22),(25,6),(48,0)),
  pe=(e((0,0),(15,0),(18,14),(48,10)),0),pl=(e((0,0),(18,0),(26,-46),(48,-60)),0,0),pr=(e((0,0),(18,0),(26,-14),(48,-10)),0,0),cap=e((0,0),(16,0),(22,-26),(30,-8),(48,-20)),pilot=at((0,.22,2.2),rot('X',e((0,0),(16,0),(20,8),(26,-8),(48,-10))),(0,0,e((0,0),(16,0),(21,.22),(26,.04),(48,.05)))))
def bomber_clips(rig):
 P={b.name:b.head_local.copy() for b in rig.data.bones};go=lambda fn,end=None:(lambda f:move(rig,shrunk(bomber_pose(P,**fn(f)),end(f) if end else 1)))
 def shrunk(D,k):return D if k>=1 else {n:Matrix.Scale(max(.003,k),4)@m for n,m in D.items()}
 clip(rig,'Bomber_Fly',25,go(fly),1);clip(rig,'Bomber_Drop',25,go(drop),1);clip(rig,'Bomber_Snack',49,go(snack,lambda f:keys(f-1,[(0,1),(38,1),(48,.003)])),1);rest(rig)
# ------------------------------------------------------------------ the jumper: 2.4 m tall, 7 m of pit box. Origin on the ground under him
JM=T((0,0,.74),(0,0,0),.78);HAT=V((0,.20,1.22));NW=4;POLE=V((1.42,-1.40,.15))
WR=[V((1.15*cos(tau*(i+.5)/4),1.15*sin(tau*(i+.5)/4),.42)) for i in range(NW)]
def jumper():
 root=empty('CrabBomb');h={'root':((0,0,0),None),'ring':((0,0,0),'root'),'burst':((0,0,0),'root'),'sign':(JM@POLE,'root')};h.update(crab_bones('j_',JM,'root'));h['hat']=(HAT,'j_body')
 for i,p in enumerate(WR):h['wheel_%d'%(i+1)]=(p,'root')
 for i in range(3):h['nut_%d'%(i+1)]=((0,0,.3),'root')
 rig=armature('CrabBomb_Rig',bone_table(h),root);b=B();crab(b,'j_',JM,'mouthopen','spanner',cap='crew',fine=.8)
 b.bone='j_body';b.lathe([(.30,.34),(.31,.16),(.20,.10),(.20,.0),(0,.0)],['navy','navy','gold','gold'],6)          # a wheel nut for a nose
 # the tail end of a bomb, worn as a helmet
 b.bone='hat'
 with b.on(T(HAT,(-9,0,0))):
  b.lathe([(.50,-.02),(.55,.02),(.56,.20),(.53,.24),(.53,.30),(.50,.36),(.36,.72),(.26,1.02),(.25,1.22),(0,1.24)],['yellow','yellow','navy','coral','navy','teal','teal','teal','navy'],20,cap=False);b.lathe([(.50,-.02),(.44,.20),(0,.30)],'ink',16,cap=False)
  for i in range(4):b.prism([(.20,.62),(.34,.56),(.70,.86),(.74,1.36),(.24,1.18)],.075,('coral','cream')[i%2],'navy',.02,rot('Z',45+90*i)@SIDE())
  b.loft([((0,0,z),X*r,Y*r) for r,z in((.72,1.04),(.76,1.06),(.76,1.34),(.72,1.36),(.70,1.34),(.70,1.06))],['yellow','navy','yellow','yellow','ink'],20,cap=False,closed=True)
  b.disc((0,-.46,.52),(0,-1,.38),.20,'five',18,bulge=.03);b.ring((0,0,0),.11,.035,'chrome',12,5,M=FRONT((0,0,1.32)))
  for s in(-1,1):b.tube([(s*.50,.0,.0),(s*.66,-.02,-.30),(s*.62,-.10,-.52)],(.022,.06),'leather',6,sm=2)
 # what lands with him: a pit box, a splash of sand, four wheels, too many nuts
 b.bone='ring';n=8;q=6
 for k in range(n):
  a0=tau*(k-.5)/n;art='pitstop' if k%2==0 else 'pitring';A=[a0+tau/n*i/q for i in range(q+1)];pt=lambda r,a,z:(r*sin(a),-r*cos(a),z)
  grid(b,[[pt(r,a,z) for a in A] for r,z in((3.50,.05),(2.86,.07))],art,lambda u,v:(.005+.99*v,.02+.96*u),Z)
  grid(b,[[pt(r,a,z) for a in A] for r,z in((3.56,-.02),(3.50,.05))],'navy',lambda u,v:(v,u),Z);grid(b,[[pt(r,a,z) for a in A] for r,z in((2.86,.07),(2.80,-.02))],'navy',lambda u,v:(v,u),Z)
 b.bone='burst'
 for i in range(13):
  a=tau*i/13;l=1+.28*sin(i*2.3);o=V((sin(a),-cos(a),0));b.tube([o*.75+Z*-.05,o*(1.15*l)+Z*.50*l,o*(1.62*l)+Z*.95*l],[(.24,.10),(.20,.09),(.02,.02)],('yellow','cream','orange')[i%3],7,up=Z,sm=2)
 for i,p in enumerate(WR):b.bone='wheel_%d'%(i+1);wheel(b,Matrix.Translation(p)@frame(Y,Z,X),.42,.34,11)
 for i in range(6):b.bone='nut_%d'%(i%3+1);a=tau*(i/6)+.4;p=V((.62*sin(a),-.62*cos(a),.3));nut(b,aim(p,(sin(3*i),cos(2*i),.6)),.14)
 # the lollipop every pit crew has
 b.bone='sign';p=JM@POLE;b.lathe([(.055,-.55),(.055,1.02)],'hazard',9,T(p),uv=lambda u,v:(u*.4,v));b.lathe([(.62,-.05),(.655,-.03),(.655,.03),(.62,.05)],'chrome',28,frame(X,Z,-Y,p+Z*1.60),cap=False);[b.disc(p+V((0,s*.045,1.60)),(0,s,0),.63,'go',28) for s in(-1,1)]
 b.make('CrabBomb_Mesh',rig=rig,sharp=50);jumper_clips(rig);return root
def nut(b,M,r):
 with b.on(M):
  k=r*.55;o,i_=[[(q*cos(tau*i/6),q*sin(tau*i/6)) for i in range(6)] for q in(r,r*.5)]
  b.loft([((0,0,-k),X*r,Y*r),((0,0,k),X*r,Y*r),((0,0,k),X*r*.5,Y*r*.5),((0,0,-k),X*r*.5,Y*r*.5)],['gold','gold','brass','gold'],6,cap=False,closed=True,phase=.5)
def jumper_pose(P,**k):
 g=dict(W=I4,hat=I4,ring=.003,burst=.003,sign=(.003,0,0),wheels=None,nuts=None,crab={});g.update(k);D={'root':I4};crab_pose(D,'j_',JM,g['W'],**g['crab']);D['hat']=g['W']@g['hat'];D['ring']=sized((0,0,0),g['ring']);D['burst']=g['burst'] if isinstance(g['burst'],Matrix) else sized((0,0,0),g['burst'])
 for i in range(NW):D['wheel_%d'%(i+1)]=g['wheels'][i] if g['wheels'] else sized(P['wheel_%d'%(i+1)],0)
 for i in range(3):D['nut_%d'%(i+1)]=g['nuts'][i] if g['nuts'] else sized((0,0,.3),0)
 # the board stays upright, whatever the claw does
 z,y,r=g['sign'];c=JM@POLE;D['sign']=Matrix.Translation(D['j_claw_L']@c)@rot('Z',y)@rot('Y',r)@Matrix.Scale(max(.003,z),4)@Matrix.Translation(-c);return D
def fall(f,N=16):
 # knees up, one claw for balance, having the time of his life
 a=tau*(f-1)/N;s,c=sin,cos;C=V((0,0,.9))
 return dict(W=at(C,rot('Y',7*s(a))@rot('X',-6+5*c(a))),hat=at(HAT,rot('Z',9*s(a))@rot('X',3*s(2*a))),crab=dict(eyes=(-6+4*s(2*a),0),eyepop=.05+.03*s(2*a),l=(-62+24*s(2*a),0,20),r=(-66-24*s(2*a),0,-20),jl=14+12*s(4*a),jr=.5+.5*s(4*a),A=(26*s(2*a),.10),Bb=(-26*s(2*a),.10)))
def hang(f,N=48):
 # under the gull, waiting for his turn. He looks down. He should not have looked down
 a=tau*(f-1)/N;s=sin;d=max(0,s(a))**2;C=V((0,0,2.5));sh=.8*s(12*a)*d
 return dict(W=at(C,rot('Y',4*s(a)+sh)@rot('X',5*s(a+1))),hat=I4,crab=dict(eyes=(26*d,14*s(2*a)*(1-d)),l=(-30-34*d+6*s(4*a),0,-16*d),r=(-20+6*s(2*a),0,8),jl=8+5*s(4*a),jr=0,A=(7*s(2*a)+3*sh,0),Bb=(-7*s(2*a)-3*sh,0)))
def land(f):
 # 1: hit. 3 to 24: the helmet pops off. 7 to 31: four wheels and a whirl of spanners. 36: GO! 53: gone under
 t=f-1;e=lambda *K:keys(t,K);a=t*.9
 sq=e((0,.50),(3,1.26),(6,.90),(9,1.03),(12,1),(59,1));wd=1/sqrt(max(.3,sq));gone=e((0,1),(51,1),(54,1.10),(59,.003));dive=e((0,0),(51,0),(59,-.5))
 spin=e((0,0),(6,0),(30,1080),(34,1080),(59,1080));wh=smoothstep(6,10,t)*(1-smoothstep(28,33,t));up=smoothstep(32,37,t)*(1-smoothstep(50,54,t));hop=.20*abs(sin((t-36)*pi/7))*up
 W=Matrix.Translation((0,0,hop+dive+.10*wh))@rot('Z',spin)@rot('X',-7*wh)@scl(wd,wd,sq)@Matrix.Scale(gone,4)
 hz=4.6*(t-2)/22*(1-(t-2)/30)*4*.62 if t>2 else 0;hs=e((0,1),(19,1),(25,.003));hat=W.inverted()@Matrix.Translation((1.1*max(0,t-2)/22,.9*max(0,t-2)/22,max(0,hz)))@W@at(HAT+Z*.5,rot('X',22*max(0,t-2))@rot('Z',14*max(0,t-2))@Matrix.Scale(hs,4)) if t>2 else I4
 WH=[];NU=[]
 for i in range(NW):
  c=WR[i];o=V((c.x,c.y,0)).normalized();u=max(0,min(1,(t-3-i*.8)/24));R_=.35+(3.15-.35)*(1-(1-u)**1.7);z=.42+1.9*abs(sin(pi*min(1,u*1.0)*1.5))*(1-u)**.8;k=e((0,.003),(3+i*.8,.003),(7+i*.8,1.12),(11,1),(27,1),(33,.003))
  WH.append(Matrix.Translation(o*R_+Z*z)@rot('Z',degrees(atan2(o.y,o.x)))@rot('Y',540*u)@Matrix.Scale(k,4)@frame(V((0,1,0)),V((-1,0,0)),Z).inverted()@Matrix.Translation(-c))
 for i in range(3):u=max(0,min(1,(t-1-i*2)/17));k=(.003 if u<=0 or u>=1 else 1);NU.append(Matrix.Translation((0,0,8.0*u*(1-u)))@at((0,0,.3),rot('Z',160*u+120*i)@Matrix.Scale(max(.003,k*(1+1.5*u)),4)))
 bz=e((0,.35),(3,1.25),(7,1.45),(13,1.55));B_=scl(bz,bz,e((0,.5),(3,1.5),(6,1.25),(12,.003)));B_=B_ if t<12 else sized((0,0,0),0)
 return dict(W=W,hat=hat,ring=e((0,.08),(6,1.10),(9,.97),(12,1),(50,1),(58,.003)),burst=B_,sign=(e((0,.003),(31,.003),(36,1.16),(39,1),(51,1),(55,.003)),14*sin(t*.5)*up,8*sin(t*.9)*up),wheels=WH,nuts=NU,
  crab=dict(eyes=(e((0,26),(4,-22),(8,0),(59,0)),10*sin(t*.8)*up),eyepop=e((0,-.14),(3,.24),(7,0),(59,0)),cap=e((0,0),(3,14),(8,0),(59,0)),l=(e((0,30),(4,-50),(8,-4),(31,-4),(36,-74),(51,-74),(59,-60))+4*sin(a)*up,0,e((0,0),(8,26),(30,26),(36,0),(59,0))),r=(e((0,30),(4,-50),(8,-6),(31,-6),(37,-58),(51,-58),(59,-40))+14*sin(t*1.1)*up,0,e((0,0),(8,-30),(30,-30),(36,6),(59,6))),jl=6,jr=.5+.5*sin(t*2)*wh,
   A=(e((0,-30),(5,10),(9,0),(59,0))+10*sin(t*1.8)*(wh+.5*up),.0+.06*max(0,sin(t*1.8))*wh),Bb=(e((0,-30),(5,10),(9,0),(59,0))-10*sin(t*1.8)*(wh+.5*up),.06*max(0,-sin(t*1.8))*wh)))
def jumper_clips(rig):
 P={b.name:b.head_local.copy() for b in rig.data.bones};go=lambda fn:(lambda f:move(rig,jumper_pose(P,**fn(f))))
 clip(rig,'Bomb_Fall',17,go(fall),1);clip(rig,'Bomb_Land',60,go(land),1);clip(rig,'Bomb_Hang',49,go(hang),2);rest(rig)
# ------------------------------------------------------------------ car part: the airport. 0.6 m wide, 1.2 m tall, faces the player behind the car (+Y)
CHIEF=T((0,-.03,.865),(0,0,180),.165);DR=V((0,.0,.300));PLANE=V((0,.09,.335));PAD=CHIEF@V((1.42,-1.40,.15));SOCK=V((.225,-.13,1.26))
def mini(b):
 # the little one on the runway, everything but the pilot. Beak towards +Y, where he takes off
 with b.on(T(PLANE,(0,0,180),.106)):
  b.ball((0,.1,.62),(.80,1.15,.62),lambda i,j:'gullgrey' if i>4 and 3<j<9 else 'gull',12,8);b.ball((0,-1.0,1.22),(.62,.58,.58),'gull',12,8)
  for s in(-1,1):
   b.eye((s*.26,-1.40,1.42),(.27,.31),(s*.2,-1,.08),look=(-.18*s,-.05),n=12,flat=.6,rim='gullgrey');b.tube([(s*.08,-1.62,1.86),(s*.50,-1.42,1.78)],.055,'navy',5,ends=True)
   b.prism([(.55*s,-.55),(2.5*s,-.40),(2.75*s,.15),(2.4*s,.50),(.55*s,.75)],.12,'gull','gullgrey',.03,T((0,0,.72)));b.prism([(1.75*s,-.46),(2.1*s,-.43),(2.1*s,.56),(1.75*s,.62)],.14,'coral','coral',.02,T((0,0,.72)));b.tube([(s*.3,.1,.1),(s*.3,.05,-.02)],.10,'beak',5)
  b.tube([(0,-1.45,1.20),(0,-1.85,1.18),(0,-2.10,.95)],[(.26,.15),(.18,.13),(.03,.03)],'beak',8,up=Z,sm=2);b.ball((0,-2.05,1.04),(.10,.12,.10),'ketchup',6,4)
  b.prism([(.9,.8),(1.25,1.7),(1.7,1.7),(1.6,.55)],.10,'coral','cream',.02,SIDE());b.tube([(.35,.2,1.1),(.30,-1.2,2.3),(0,-2.6,2.5)],.045,'wood',5,sm=2);b.tube([(0,-2.6,2.5),(0,-2.6,1.75)],.022,'cream',4);b.box((.20,.20,.72),'fry',.03,T((0,-2.6,1.40),(0,12,0)),1);b.ball((-.06,-2.6,1.05),.15,'ketchup',7,4)
def tower():
 root=empty('CrabTower');root['socket']='flat';h={'root':((0,0,0),None),'chest':((0,0,.03),'root'),'drawer':(DR,'chest'),'plane':(PLANE,'drawer'),'low':((0,0,.13),'chest'),'carton':((0,-.03,.42),'chest'),'sock1':(SOCK,'chest'),'sock2':(SOCK+V((0,.17,-.01)),'sock1'),'lamp':((0,-.0,1.0),'chest')}
 h.update(crab_bones('c_',CHIEF,'carton',False));h['pad']=(PAD,'carton');rig=armature('CrabTower_Rig',bone_table(h),root);b=B();b.bone='root'
 b.box((.60,.40,.030),'navy',.010,T((0,0,.015)));[b.ball((x,y,.031),.017,'gold',6,3) for x in(-.26,.26) for y in(-.16,.16)]
 # the old toolbox. The drawer is the runway
 b.bone='chest'
 for s in(-1,1):b.box((.024,.33,.37),'red',.007,T((s*.250,0,.225)),1);b.disc((s*.2635,0,.215),(s,0,0),.095,'roundel',18);b.box((.05,.05,.40),'navy',.012,T((s*.250,-.15,.225)),1)
 b.box((.50,.022,.37),'red',.006,T((0,-.155,.225)),1);b.box((.55,.36,.030),'red',.010,T((0,0,.418)),1);b.box((.50,.33,.022),'navy',.006,T((0,0,.045)),1);b.box((.476,.30,.008),'ink',.002,T((0,0,.272)),1)
 for i in range(6):bulb(b,(-.235+.094*i,.183,.418),.013,'glowgold' if i%2 else 'glowred',7,4)
 decal(b,(0,-.170,.24),-Y,.40,.10,'pitcrew',t=.010,bev=.003)
 b.bone='low';b.box((.468,.020,.200),'coral',.007,T((0,.160,.158)),1);decal(b,(0,.174,.160),Y,.41,.115,'pitcrew',back='gold',t=.010,bev=.003);b.tube([(-.10,.178,.085),(-.09,.200,.085),(.09,.200,.085),(.10,.178,.085)],.008,'chrome',6,sm=2)
 b.bone='drawer';b.box((.462,.330,.018),'asphalt',.004,T((0,0,.314)),1);strip(b);b.box((.468,.018,.060),'coral',.006,T((0,.166,.294)),1);b.prism([(-.225,-.026),(.225,-.026),(.225,.026),(-.225,.026)],.008,'hazard','gold',.002,BACK((0,.178,.294)),art=('hazard',-.225,-.10,.225,.10))
 b.bone='plane';mini(b)
 # tower: another carton, this time with a warning
 b.bone='carton';carton(b,V((0,-.03,.432)),(.150,.115),(.205,.155),(.36,.30),20,t=.010);decal(b,(0,.120,.600),(0,1,-.11),.300,.290,'tower',back='cream',t=.012,bev=.003)
 for x,y,l,q in((-.165,-.12,.13,8),(-.12,-.15,.09,-6),(.15,-.13,.12,-10),(.175,-.06,.07,5)):b.box((.030,.030,.26),'fry',.005,T((x,y,.72+l*.5),(6,q,20)),1)
 crab(b,'c_',CHIEF,'grin','pincer',legs=False,cap='radio',fine=.72)
 b.bone='pad';c=PAD;b.tube([c-Z*.05,c+Z*.165],.012,'wood',7);b.lathe([(.122,-.008),(.129,.0),(.122,.008)],'chrome',22,BACK(c+Z*.275),cap=False);b.disc(c+V((0,.007,.275)),Y,.124,'wait',22);b.disc(c+V((0,-.007,.275)),-Y,.124,'go',22)
 # windsock, blown back by the drive
 b.bone='chest';b.tube([(SOCK.x,SOCK.y,.42),(SOCK.x,SOCK.y,1.30)],.011,'chrome',7);b.ball((SOCK.x,SOCK.y,1.31),.022,'gold',8,5);b.bone='sock1';L_=[(0,.062),(.08,.060),(.17,.052),(.26,.044),(.36,.034)]
 b.loft([(SOCK+V((0,.02+y,-.02*y)),X*r,Z*r) for y,r in L_],'sock',12,cap=False,ws=['sock1','sock1',{'sock1':.5,'sock2':.5},'sock2','sock2'],uv=lambda u,v:(v,u));b.loft([(SOCK+V((0,.02+y,-.02*y)),X*(r-.004),Z*(r-.004)) for y,r in L_[::-1]],'red',12,cap=False,ws=['sock2','sock2',{'sock1':.5,'sock2':.5},'sock1','sock1'],uv=lambda u,v:(.2+.6*u,.5),fix=False)
 b.ring((0,0,0),.063,.007,'chrome',14,5,M=FRONT(SOCK+V((0,.02,0))))
 b.make('CrabTower_Mesh',rig=rig,sharp=50)
 b=B()      # only for the places at the bumper and on the running board
 for x in(-.15,.15):b.tube([(x,.12,-.013),(x,-.40,-.013),(x,-.545,-.020)],.024,'steel',8,ends=True);b.ring((0,0,0),.066,.020,'chrome',14,6,M=frame(Y,Z,X,(x,-.60,-.020)))
 b.make('CrabTower_HitchArms',root,sharp=50);tower_clips(rig);return root
def strip(b):
 v0,f0=len(b.v),len(b.f);I=[b.vt(p) for p in((-.215,-.155,.3245),(.215,-.155,.3245),(.215,.155,.3245),(-.215,.155,.3245))];b.fc(I,'runway',[(0,1),(0,0),(1,0),(1,1)]);b.close(v0,f0,Z)
def tower_pose(P,**k):
 g=dict(ch=I4,out=0,low=0,plane=I4,ct=I4,pad=0,sock=(0,0,0,0),crab={},W=I4);g.update(k);D={'root':I4,'chest':g['ch']};C=g['ch'];D['drawer']=C@Matrix.Translation(Y*g['out']);D['low']=C@Matrix.Translation(Y*g['low']);D['plane']=D['drawer']@at(P['plane'],g['plane']);D['carton']=C@at(P['carton'],g['ct']);D['lamp']=C
 crab_pose(D,'c_',CHIEF,D['carton']@g['W'],legs=False,**g['crab']);D['pad']=Matrix.Translation(D['c_claw_L']@PAD)@rot('Z',g['pad'])@Matrix.Translation(-PAD);a,b_,c,d=g['sock'];D['sock1']=C@at(P['sock1'],rot('X',a)@rot('Z',b_));D['sock2']=D['sock1']@at(P['sock2'],rot('X',c)@rot('Z',d));return D
def sock(a):return (-10+7*sin(a),12*sin(a+1),-9+10*sin(2*a),14*sin(2*a+1))
def idle(f):
 # talks into his fry all day. The board says WAIT, and the next plane fidgets on the runway
 a=tau*(f-1)/72;s=sin;pk=max(0,s(a))**2;return dict(ct=rot('Y',1.2*s(2*a)),out=.245,sock=sock(2*a),plane=Matrix.Translation(Z*.012*abs(s(6*a))*pk)@rot('Z',7*s(3*a)*pk),pad=5*s(2*a),W=at((0,-.03,.865),rot('Z',14*s(a)),(0,0,.006*s(4*a))),
  crab=dict(eyes=(4*s(2*a),16*s(a+.4)),l=(-66+7*s(2*a),0,6),r=(-22+9*max(0,s(6*a)),0,18),jl=5+4*s(2*a),jr=10+9*max(0,s(6*a)),cap=3*s(3*a)))
def launch(f):
 # frame 6: the board turns to GO!. 9 to 16: off he goes, spawn the big one on 16. The drawer shuts, and the next one is rolled out
 t=f-1;e=lambda *K:keys(t,K);a=tau*t/32;q=e((0,.245),(15,.245),(20,0),(23,0),(29,.258),(32,.245));u=max(0,min(1,(t-8)/7));k=e((0,1),(12,1),(16,.003),(24,.003),(29,1.08),(32,1))
 return dict(ch=at((0,0,.03),rot('X',e((0,0),(5,4),(9,-3),(14,1),(20,0)))),out=q,plane=Matrix.Translation((0,.62*u*u,.52*u**2.2))@rot('X',26*u)@Matrix.Scale(k,4) if t<18 else Matrix.Scale(k,4),low=.03*e((0,0),(5,1),(12,0)),ct=rot('X',e((0,0),(5,-5),(10,4),(16,0)))@scl(1,1,e((0,1),(5,1.06),(9,.97),(14,1))),sock=tuple(x+y for x,y in zip(sock(a),(e((0,0),(11,0),(14,24),(22,0)),)*2+(0,0))),pad=e((0,0),(3,0),(7,190),(9,180),(24,180),(29,0)),
  W=at((0,-.03,.865),rot('Z',0),(0,0,.045*abs(sin(tau*t/16))*e((0,0),(4,1),(20,1),(26,0)))),crab=dict(eyes=(e((0,0),(5,10),(15,-16),(24,0),(32,0)),e((0,6.2),(8,0),(26,0),(32,6.2))),eyepop=e((0,0),(6,.10),(18,0)),l=(e((0,-66),(6,-92),(20,-88),(28,-66)),0,6),r=(e((0,-22),(6,-70),(20,-60),(28,-22))+12*sin(t*1.1)*e((0,0),(6,1),(20,1),(26,0)),0,18),jl=5,jr=10+8*abs(sin(t*.6))*e((0,0),(6,1),(20,1),(26,0)),cap=e((0,0),(6,8),(12,-6),(20,0))))
def tower_clips(rig):
 P={b.name:b.head_local.copy() for b in rig.data.bones};go=lambda fn:(lambda f:move(rig,tower_pose(P,**fn(f))))
 clip(rig,'Tower_Idle',73,go(idle),2);clip(rig,'Tower_Launch',33,go(launch),1);rest(rig)
LODS={'CrabBomber_Mesh':(.34,.12),'CrabBomber_Tips':(.34,.12),'CrabBomb_Mesh':(.32,.09),'CrabTower_Mesh':(.34,.11),'CrabTower_HitchArms':(.4,.2)}
def build_crab_bombers(layout=True):
 for n,fn,p in(('01 Gull bomber',bomber,(0,0,5)),('02 Jumper',jumper,(9,0,0)),('03 Airport on the car',tower,(14.5,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
