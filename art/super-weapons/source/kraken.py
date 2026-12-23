# Kraken: "walk the dog" is a yo-yo trick. Giant octopus arms come out of the ground and play yo-yo with giant dachshunds on anchor chains.
# He flies out curled up like a wheel, lands, gallops through the crowd with surfers on his long back, and gets reeled in again.
ATLAS='Super2'
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))
def ev(k):return Matrix.Scale(max(.002,k),4)
NA=8;AL=1.45;NS=6;SL=1.05;GY=-10.          # arm bones and their length, spine bones and their length, middle of the hit
RB_=.62                                    # how thick the dog is
def spine_y(i):return (NS/2-i-.5)*SL       # rest position of spine bone i, from tail (+Y) to chest (-Y)
def dog_mesh(b,k=1.,O=V((0,0,0)),pre='dog_',far=False):
 """A dachshund far too long for his own good, nose along -Y. O: middle of his body"""
 M=Matrix.Translation(O)@Matrix.Scale(k,4)
 def bw(y):
  q=NS/2-y/SL-.5;i=max(0,min(NS-1,int(floor(q))));f=max(0,min(1,q-i));j=min(NS-1,i+1);return {pre+'s%d'%(i+1):1-f,pre+'s%d'%(j+1):f} if f>.02 and i!=j else {pre+'s%d'%(i+1):1}
 H=-NS/2*SL                              # front end of the spine
 with b.on(M):
  E_=[(3.42,0,0,-.02),(3.38,.26,.26,-.02),(3.18,.50,.50,-.02),(2.80,.62,.63,-.03),(2.2,.62,.62,-.05),(1.4,.585,.59,-.07),(.5,.57,.575,-.08),(-.4,.57,.575,-.08),(-1.3,.585,.595,-.06),(-2.1,.63,.65,-.02),(-2.7,.68,.72,.03),(-3.10,.66,.70,.12),(-3.42,.52,.56,.26),(-3.66,.36,.40,.42)]
  E_=[tuple(max(0,v) if i in(1,2) else v for i,v in enumerate(p)) for p in [tuple(c) for c in zip(*[catmull([e[k] for e in E_],2) for k in range(4)])]]     # more rings, so he rolls up round
  b.loft([((0,y,z),X*r,Z*q) for y,r,q,z in E_],'coat2',18,ws=[bw(e[0]) for e in E_],uv=lambda u,v:(u,v))
  # harness: two straps, a seam along the back, his number, and the ring for the chain
  for y,r in((2.55,.645),(-2.25,.675)):b.bone=bw(y);b.ring((0,0,0),(r,r*1.02),.095,'coral',22,6,M=FRONT((0,y,-.04)))
  ST=[(0,y,.585) for y in(2.55,1.6,.7,-.2,-1.1,-1.9,-2.25)];b.tube(ST,[(.15,.055)]*7,'coral',6,up=Z,ws=[bw(p[1]) for p in ST])
  b.bone=bw(2.55);b.ring((0,0,0),.24,.07,'chrome',14,6,M=SIDE((0,2.55,.80)))
  for s in(-1,1):b.bone=bw(-2.25);b.lathe([(.44,-.05),(.44,.05)],'coral',18,aim((s*.60,-2.25,-.05),(s,0,.10)));b.disc((s*.665,-2.25,-.045),(s,0,.10),.385,'face05',18)
  # head, bigger than it needs to be
  b.bone=pre+'head';h=V((0,H-.62,.62))
  with b.on(Matrix.Translation(h)):
   b.loft([((0,y,z),X*a,Z*q) for y,z,a,q in((.50,-.10,0,0),(.42,-.08,.44,.42),(.08,.02,.78,.72),(-.36,-.02,.76,.66),(-.76,-.16,.54,.45),(-1.22,-.27,.40,.31),(-1.62,-.30,.34,.26),(-1.84,-.30,.20,.17),(-1.90,-.30,0,0))],lambda i,j:'dogtan' if j in(0,1,14,15) or i>4 else 'dog',16)
   b.ball((0,-1.86,-.18),(.25,.19,.20),'nose',12,7)
   for s in(-1,1):
    c=V((s*.40,-.46,.36));d=V((s*.32,-1,.24)).normalized();b.eye(c,(.35,.40),d,look=(-.11*s,-.02),art='eye',n=18,flat=.62,rim='nose')
    b.tube([(s*.10,-.80,.66),(s*.38,-.84,.82),(s*.76,-.52,.90)],[(.055,.08),(.09,.12),(.035,.035)],'dogdk',7,sm=2,ends=True)
    for y,x in((-.98,.42),(-1.34,.355),(-1.62,.29)):b.lathe([(.065,0),(0,.20)],'tooth',5,aim((s*x,y,-.47),(0,0,-1)))
    n=pre+('ear_L' if s>0 else 'ear_R');b.bone=n;b.tube([(s*.60,.10,.40),(s*.98,.26,.22),(s*1.26,.44,-.30),(s*1.30,.52,-.86)],[(.15,.17),(.19,.37),(.17,.50),(.06,.14)],'dogdk',9,up=Y,sm=2,ends=True);b.bone=pre+'head'
   # steel cap and harpoon tip of his little brother
   b.ball((0,.06,.24),(.83,.80,.70),'steel',18,6,z0=.52);b.ring((0,.06,.28),(.845,.815),.075,'gold',20,6)
   ax=V((0,-1,.22)).normalized();q=V((0,-.24,.86));b.lathe([(.24,-.24),(.25,.0),(.19,.10),(.17,.72),(.30,.75),(0,1.55)],['gold','gold','steel','chrome','chrome'],12,aim(q,ax))
   for s in(-1,1):b.tube([q+ax*1.0+X*s*.16,q+ax*.66+X*s*.42,q+ax*.36+X*s*.50],[.10,.085,0],'chrome',6,sm=2)
   b.tube([(-.82,.0,.10),(-.66,-.04,-.42),(0,-.06,-.74),(.66,-.04,-.42),(.82,.0,.10)],(.09,.03) and [(.045,.10)]*5,'brown',6,sm=2,up=Y)
   b.bone=pre+'jaw';b.loft([((0,y,z),X*a,Z*q) for y,z,a,q in((-.30,-.42,0,0),(-.38,-.44,.40,.15),(-.85,-.52,.37,.14),(-1.30,-.55,.29,.11),(-1.58,-.54,.18,.08),(-1.64,-.54,0,0))],lambda i,j:'mouth' if j in(5,6,7,8) else 'dogtan',14)
   b.bone=pre+'tongue';b.tube([(.02,-.90,-.40),(.10,-1.35,-.38),(.34,-1.66,-.52),(.62,-1.62,-.86),(.70,-1.48,-1.14)],[(.17,.05),(.21,.055),(.22,.055),(.22,.05),(.10,.03)],'tongue',9,up=Z,sm=2,ends=True)
  # short legs, big paws
  for n,y in(('leg_F',-2.45),('leg_B',2.62)):
   for s in(-1,1):
    b.bone=pre+n+('L' if s>0 else 'R');b.tube([(s*.44,y,-.30),(s*.52,y-.02,-.72),(s*.52,y-.08,-1.02)],[.30,.23,.20],'dog',9,sm=2);b.ball((s*.52,y-.17,-1.12),(.27,.37,.18),'dogtan',10,5);[b.ball((s*.52+x,y-.48,-1.14),(.085,.10,.085),'dogtan',6,3) for x in(-.16,0,.16)]
  b.bone=pre+'tail';b.tube([(0,3.22,.18),(0,3.75,.42),(0,4.25,.82),(0,4.50,1.35)],[.20,.16,.11,.04],'dogdk',8,sm=2,ends=True)
def dog_bones(k,O,par,pre='dog_'):
 q=lambda p:V(O)+V(p)*k;h=V((0,-NS/2*SL-.62,.62));d={pre+'s%d'%(i+1):(q((0,spine_y(i),0)),par) for i in range(NS)}
 d.update({pre+'head':(q((0,-3.30,.30)),pre+'s6'),pre+'jaw':(q(h+V((0,-.30,-.40))),pre+'head'),pre+'tongue':(q(h+V((0,-.92,-.40))),pre+'jaw'),pre+'ear_L':(q(h+V((.60,.10,.40))),pre+'head'),pre+'ear_R':(q(h+V((-.60,.10,.40))),pre+'head'),pre+'tail':(q((0,3.25,.2)),pre+'s1')})
 for n,y,s_ in(('leg_F',-2.45,'s6'),('leg_B',2.62,'s1')):
  for s,t in((1,'L'),(-1,'R')):d[pre+n+t]=(q((s*.44,y,-.30)),pre+s_)
 return d
def dog_pose(D,B,O,k,C,curl=0,spin=0,wave=(0,0),yaw=0,roll=0,head=(0,0,0),jaw=0,tong=0,ear=(0,0),lf=(0,0),lb=(0,0),tail=(0,0),tuck=0,size=1,pre='dog_'):
 """C: where his middle is. curl 0 straight, 1 a closed wheel with the belly inside. spin rolls the wheel along -Y"""
 th=[(i-(NS-1)/2)*61*curl+wave[0]*sin(wave[1]+i*1.05) for i in range(NS)];P=[V((0,0,0))]
 for i in range(1,NS):
  a=radians((th[i-1]+th[i])/2);P.append(P[-1]+V((0,-cos(a),-sin(a)))*SL)
 m=sum(P,V((0,0,0)))/NS;W=Matrix.Translation(C)@rot('Z',yaw)@rot('Y',roll)@rot('X',spin)@Matrix.Scale(k*size,4);IK=(Matrix.Translation(O)@Matrix.Scale(k,4)).inverted();S={}
 for i in range(NS):S[i]=W@Matrix.Translation(P[i]-m)@rot('X',th[i])@Matrix.Translation(V((0,-spine_y(i),0)))@IK;D[pre+'s%d'%(i+1)]=S[i]
 f,r_=S[NS-1],S[0];g=lambda n:B[n][0];hd=f@at(g(pre+'head'),rot('X',head[0]+38*curl)@rot('Y',head[1])@rot('Z',head[2]));D[pre+'head']=hd;D[pre+'jaw']=hd@at(g(pre+'jaw'),rot('X',jaw));D[pre+'tongue']=D[pre+'jaw']@at(g(pre+'tongue'),rot('X',tong)@rot('Z',tong*.6))
 for s,n in((1,'ear_L'),(-1,'ear_R')):D[pre+n]=hd@at(g(pre+n),rot('Y',s*ear[0])@rot('X',ear[1]))
 for n,b_,q in(('leg_F',f,lf),('leg_B',r_,lb)):
  for t,j in(('L',0),('R',1)):D[pre+n+t]=b_@at(g(pre+n+t),rot('X',q[j])@Matrix.Scale(1-.45*tuck,4))
 D[pre+'tail']=r_@at(g(pre+'tail'),rot('Z',tail[1])@rot('X',tail[0]));return S
def ring_at(S,O,k):return S[0]@(V(O)+V((0,2.55,.98))*k)
def link(b,p,flat,r=1.):
 with b.on(T(p,(0,0,0) if flat else (0,90,0),r)):b.tube([(.062*cos(t),.040*copysign(1,sin(t))*(abs(sin(t))>.01)+.085*sin(t),0) for t in(tau*i/10 for i in range(10))],.026,'steel',5,up=Z,closed=True)
def suckers(b,P_,rr,up,n0,every,ws):
 for i in range(n0,len(P_)-2,every):
  t=(P_[i+1]-P_[i-1]).normalized();u=(up-t*up.dot(t)).normalized();s=t.cross(u);r=rr[i]
  for sd in(-1,1):d=(u*.86+s*sd*.50).normalized();c=P_[i]+d*r*.96;b.bone=ws[i];b.lathe([(r*.27,-r*.05),(r*.30,r*.08),(r*.17,r*.11),(0,r*.02)],['sucker','sucker','octodk'],8,aim(c,d))
def kraken_arm():
 root=empty('KrakenArm');DO=V((6.,0,2.));HL=NA*AL;CH=9.     # at rest the dog stands beside the arm
 bn={'root':((0,0,0),None),'pool':((0,0,0),'root')}
 for i in range(NA):bn['arm_%d'%(i+1)]=((0,0,i*AL),'root' if i==0 else 'arm_%d'%i)
 for i in range(3):bn['chain_%d'%(i+1)]=((-3,-i*3.,0),'root')
 bn['dog']=(DO,'root');bn.update(dog_bones(1.,DO,'dog'))
 for i,y in enumerate((-1.55,-.30,.95)):bn['seat_%d'%(i+1)]=(DO+V((0,y,.62)),'dog_s%d'%(max(1,min(NS,round(NS/2-y/SL+.5)))))
 rig=armature('KrakenArm_Rig',bone_table(bn),root);b=B();N=34
 def w(z):
  q=max(0,min(NA-1e-4,z/AL));i=int(q);f=q-i;e=.30
  if f<e and i>0:t=.5+.5*f/e;return {'arm_%d'%(i+1):t,'arm_%d'%i:1-t}
  if f>1-e and i<NA-1:t=.5+.5*(1-f)/e;return {'arm_%d'%(i+1):t,'arm_%d'%(i+2):1-t}
  return {'arm_%d'%(i+1):1}
 P_=[V((0,0,-.6+(HL+.55)*i/N)) for i in range(N+1)];rr=[1.02*(1-.72*(i/N)**.85) for i in range(N+1)];W_=[w(p.z) for p in P_]
 b.tube(P_,[(r,r*.94) for r in rr],'spots2',14,up=Y,ws=W_,uv=lambda u,v:(u,.02+.96*abs((v*2.6)%2-1)));suckers(b,P_,rr,-Y,3,2,W_)
 # the tip curls round a ring, like a finger in a yo-yo string
 b.bone='arm_%d'%NA;b.tube([(.10*sin(t*.5),-.46*sin(t),HL+.30+.46-.46*cos(t)) for t in(5.6*i/14 for i in range(15))],[.29-.012*i for i in range(15)],'octo',9,ends=True);b.ring((0,0,0),.40,.10,'gold',18,6,M=SIDE((0,-.46,HL+.42)))
 for i in range(3):
  b.bone='chain_%d'%(i+1)
  for j in range(7):link(b,(-3,-i*3.-(j+.5)*3./7,0),j%2==0,3.05)
 dog_mesh(b,1.,DO)
 # where it comes out: a pool of seawater with foam and a few stones
 b.bone='pool';b.lathe([(2.15,.02),(1.9,.13),(0,.16)],['aqua','waterdk'],26,cap=False);q=random.Random(4)
 for i in range(17):a=tau*i/17;r=2.05+.16*sin(i*2.3);s=.26+.16*abs(sin(i*1.7));b.ball((r*cos(a),r*sin(a),.08),(s*1.2,s*1.2,s),'foam',8,5)
 for i in range(7):a=tau*i/7+.4;s=q.uniform(.35,.62);b.box((s,s*1.3,s*.8),'grey',s*.2,T((2.75*cos(a),2.75*sin(a),s*.2),(q.uniform(-20,20),q.uniform(-20,20),degrees(a))),1)
 b.make('KrakenArm_Mesh',rig=rig,sharp=55)
 def arm(D,A,z0,k=1,side=0,dx=0):
  p=V((dx,0,z0))
  for i in range(NA):R_=rot('Y',side*(i+1)/NA)@rot('X',A[i]);D['arm_%d'%(i+1)]=Matrix.Translation(p)@R_@Matrix.Scale(k,4)@Matrix.Translation(V((0,0,-i*AL)));p=p+(R_@V((0,0,AL)))*k
  return D['arm_%d'%NA]@V((0,-.46,HL+.02))
 def chain(D,a,c):
  d=c-a;L=max(.05,d.length);q=V((0,-1,0)).rotation_difference(d.normalized()).to_matrix().to_4x4();k=max(.34,min(1.15,L/CH))
  for i in range(3):D['chain_%d'%(i+1)]=Matrix.Translation(a+d*(i/3))@q@(Matrix.Scale(k if L>.6 else .02,4))@Matrix.Translation(V((3,i*3.,0)))
 mix=lambda a,b_,t:[x+(y-x)*t for x,y in zip(a,b_)]
 CURLED=[-4,-14,-30,-52,-80,-112,-150,-190];UP=[0,-3,-4,-2,4,14,30,52];BACK=[-3,-10,-18,-27,-36,-44,-50,-52];HIT=[3,9,19,32,48,66,86,106];LEAN=[2,5,11,20,32,48,68,92];YANK=[-2,-7,-13,-19,-24,-24,-16,2];BOW=[6,16,30,48,70,96,126,160]
 GS=1.28;GZ=1.34*GS;RW=2.02*GS                      # height of his middle when he runs, and as a wheel
 def trick(f):
  # 1 to 8 up, 15 lands, 15 to 36 the dog walks, 36 to 43 reeled in, 48 a bow, 60 gone
  t=f-1;D={'root':I4};pk=keys(t,[(0,.05),(4,1.15),(8,1),(50,1),(59,.004)]);D['pool']=scl(pk,pk,max(.01,pk))
  A=mix(CURLED,UP,smoothstep(0,6,t));A=mix(A,BACK,smoothstep(4,9,t));A=mix(A,HIT,max(0,min(1,(t-9)/5))**1.6 if t<14 else 1);A=mix(A,LEAN,smoothstep(16,22,t));A=mix(A,YANK,smoothstep(33,38,t));A=mix(A,UP,smoothstep(40,45,t));A=mix(A,BOW,smoothstep(44,51,t));A=mix(A,CURLED,smoothstep(52,59,t))
  A=[a+(2.5*sin(t*.55-i*.6) if 15<t<34 else 0) for i,a in enumerate(A)];z0=keys(t,[(0,-HL-1.2),(6,.55),(8,-.05),(50,-.05),(59,-HL-1.6)]);tip=arm(D,A,z0,1,side=6*sin(t*.16))
  # the dog: held at the tip, thrown, landed, walked, reeled in
  land=V((0,GY+3.0,RW));go=lambda u:V((.55*sin(u*7),GY+3.0-7.0*u,GZ))
  h0=tip+V((0,-1.3,-1.5));spin=0;ks=dict(curl=1,tuck=1);bark=0
  if t<9:C=h0;spin=-70*smoothstep(0,9,t);size=keys(t,[(0,.004),(6,.8),(9,.95)])
  elif t<14:u=(t-9)/5;C=h0.lerp(land,u)+Z*2.6*u*(1-u);spin=-70+430*u;size=.95+(GS-.95)*u
  elif t<35:
   u=(t-14)/21;c=1-smoothstep(0,3.5,t-14);C=go(u);a=tau*(t-14)/7;hop=.42*abs(sin(a/2))*(1-c);C=C+Z*(hop+(RW-GZ)*c);spin=0;size=GS
   ks=dict(curl=c,tuck=c,wave=(13*(1-c),a),head=(-10*(1-c)+7*sin(a+1),5*sin(a*.5),8*sin(a*.5+1)),jaw=16+9*sin(a),tong=18*sin(a),ear=(-34*abs(sin(a/2+.6)),26*sin(a)),lf=(48*sin(a),48*sin(a+.7)),lb=(-48*sin(a),-48*sin(a+.7)),tail=(18*sin(a),42*sin(a*2)),yaw=5*sin(u*7+1.4))
  elif t<43:
   u=smoothstep(35,43,t);c=smoothstep(35,38,t);C=go(1).lerp(h0,u)+Z*(3.2*u*(1-u)+(RW-GZ)*c*(1-u));spin=-620*u;size=GS-(GS-.95)*u;ks=dict(curl=c,tuck=c,jaw=30*(1-c),ear=(-60*(1-c),0))
  else:C=h0;spin=-620+keys(t,[(43,0),(47,90),(51,-30),(59,-30)]);size=keys(t,[(43,.95),(48,.95),(58,.004)])
  D['dog']=I4;S=dog_pose(D,bn,DO,1.,C,spin=spin,size=size,**ks)
  D['dog']=Matrix.Translation(C-DO);chain(D,tip,ring_at(S,DO,1.));
  for i in range(3):n='seat_%d'%(i+1);D[n]=D[bn[n][1]]
  return D
 clip(rig,'Kraken_WalkTheDog',61,lambda f:move(rig,trick(f)),1);rest(rig);return root
# ------------------------------------------------------------------ car part: he reads on the roof of the kennel, and one arm does the trick without him
def kennel():
 root=empty('KrakenKennel');KR=.86;up_=V((0,.02,.345));RM=Matrix.Translation(up_)@Matrix.Scale(KR,4);bo=borrow_rig('more-weapons','giant-octopus.blend','Octopus_Rig')
 hd=V((.262,-.165,.80));PO=V((.36,-.335,.50));PK=.052
 bn={'root':((0,0,0),None),'chain':((-1,0,0),'root'),'yarm':((.10,.02,.58),'root'),'yhand':(hd,'yarm'),'pup':(PO,'root')}
 for n,(p,pa) in bo.items():
  if n!='root':bn['oct_'+n]=(RM@p,'oct_'+pa if pa and pa!='root' else 'root')
 bn.update(dog_bones(PK,PO,'pup','pup_'));rig=armature('KrakenKennel_Rig',bone_table(bn),root);b=B();b.bone='root'
 b.box((.50,.52,.030),'navy',.010,T((0,0,.015)));[b.ball((x,y,.031),.017,'gold',6,3) for x in(-.21,.21) for y in(-.22,.22)]
 # flat-roofed kennel with a round door, the roof is his terrace
 for i in range(3):b.box((.44,.44,.082),'wood' if i%2 else 'bamboo',.012,T((0,.01,.075+.084*i)),1)
 b.box((.54,.55,.030),'coral',.012,T((0,.01,.330)),1);b.box((.55,.56,.014),'cream',.005,T((0,.01,.312)),1)
 b.lathe([(.118,0),(.118,.012),(.098,.016)],['coral','coral'],20,FRONT((-.075,-.206,.165)));b.disc((-.075,-.2235,.165),-Y,.100,'mouthdk',20)
 b.prism([(-.115,-.030),(.115,-.030),(.115,.030),(-.115,.030)],.014,'coral','gold',.003,FRONT((0,-.272,.330))@T(r=(0,0,0)),art=('walkies',-.115,-.030,.115,.030))
 for s in(-1,1):b.disc((s*.2275,.01,.165),(s,0,0),.075,'face05',16)
 # a second one cannot wait for his turn
 b.on(Matrix.Translation((-.075,-.175,.150))@Matrix.Scale(.092,4)@Matrix.Translation((0,2.95,-.25)));v0,f0=len(b.v),len(b.f);b.M=b.stack.pop()
 b.on(Matrix.Translation((-.075,-.215,.155))@Matrix.Scale(.085,4));hb=B()
 dog_mesh(hb,1.,V((0,0,0)));keep={i for i in range(len(hb.v)) if hb.w[i]=='dog_head' or hb.w[i] in('dog_jaw','dog_tongue','dog_ear_L','dog_ear_R')};mp={}
 for i in sorted(keep):mp[i]=b.vt(hb.v[i]-V((0,-3.2,.55)),'root')
 for f_,u_,m_ in zip(hb.f,hb.uv,hb.mi):
  if all(i in keep for i in f_):b.f.append([mp[i] for i in f_]);b.uv.append(list(u_));b.mi.append(m_)
 b.M=b.stack.pop()
 # the arm that does the work
 PA=catmull([V((.085,.03,.575)),V((.20,.02,.60)),V((.285,-.05,.69)),V((.290,-.13,.79)),hd],3);n=len(PA);b.tube(PA,[.046-.024*i/(n-1) for i in range(n)],'octo',9,ends=True,ws=[{'yarm':1-smoothstep(.55,.85,i/(n-1)),'yhand':smoothstep(.55,.85,i/(n-1))} if .55<i/(n-1)<.85 else 'yarm' if i/(n-1)<=.55 else 'yhand' for i in range(n)]);b.bone='yhand';b.ring((0,0,0),.024,.008,'gold',12,5,M=SIDE(tuple(hd+V((0,-.012,-.022)))))
 b.bone='chain'
 for j in range(8):link(b,(-1,-(j+.5)/8*.30,0),j%2==0,.215)
 dog_mesh(b,PK,PO,'pup_');parts=[b.make('kennel',rig=rig,sharp=50)]
 got=borrow('more-weapons','giant-octopus.blend',['Octopus_Mesh','Octopus_Chair'],'W3');nx,ny,nw,nh=REG['news'];tx,ty,tw,th=REG['news2']
 for nm in('Octopus_Mesh','Octopus_Chair'):
  o=got[nm];o.data.transform(RM)
  if nm=='Octopus_Mesh':
   for v in o.vertex_groups:v.name='oct_'+v.name if v.name!='root' else 'root'
   for l in o.data.uv_layers[0].data:   # today's paper
    x,y=l.uv[0]*4096,(1-l.uv[1])*4096
    if nx<=x<=nx+nw and ny<=y<=ny+nh:l.uv=((tx+(x-nx)/nw*tw)/4096,1-(ty+(y-ny)/nh*th)/4096)
  else:g=o.vertex_groups.new(name='root');g.add(range(len(o.data.vertices)),1,'REPLACE')
  o.parent=rig;m=o.modifiers.new('Rig','ARMATURE');m.object=rig;parts.append(o)
 join(parts,'KrakenKennel_Mesh');h_=B()     # only for its place on the rear bumper, where nothing holds it up
 for s in(-1,1):h_.tube([(s*.19,-.14,.0),(s*.19,.22,-.005),(s*.19,.36,.02),(s*.19,.48,.03)],.034,'gold',8,sm=2,ends=True);h_.box((.10,.05,.12),'navy',.012,T((s*.19,.47,.03)));h_.ball((s*.19,.10,-.035),.022,'chrome',6,4)
 h_.tube([(-.19,.20,-.005),(.19,.20,-.005)],.026,'navy',7);h_.make('KrakenKennel_HitchArms',root,sharp=50);BP={n:RM@p for n,(p,_) in bo.items()}
 def octo(D,a,br=0,jolt=0):
  Bd=at(BP['body'],rot('X',-3*jolt)@Matrix.Scale(1+.012*(.5-.5*cos(2*a)),4));D['oct_body']=Bd;H=Bd@at(BP['head'],rot('X',3+1.5*sin(a))@rot('Z',7*sin(a)));D['oct_head']=H;D['oct_brow.L']=H@Matrix.Translation(Z*.018*max(0,sin(2*a-1))**3);D['oct_brow.R']=H@Matrix.Translation(Z*(.003*sin(a)+.026*br))
  pp=V((0,-.205,.25));D['oct_paper']=at(RM@pp,rot('X',2*sin(a)+3*jolt)@rot('Z',2.5*sin(a+1)))
  for n in('arm.L','arm.R'):D['oct_'+n]=at(BP[n],rot('X',1.5*sin(a))@rot('Z',1.5*sin(a+1)))
  D['oct_drink']=at(BP['drink'],rot('Y',3*sin(a)+9*jolt));D['oct_foot']=at(BP['foot'],rot('X',9*max(0,sin(6*a))));return D
 def yoyo(D,ln,spin,up,sw=0):
  # ln: length of the chain
  D['yarm']=at(bn['yarm'][0],rot('X',up*.5));D['yhand']=D['yarm']@at(bn['yhand'][0],rot('X',up));h=D['yhand']@(hd+V((0,-.012,-.030)));c=h+V((sw*ln,0,-ln-.085));D['pup']=Matrix.Translation(c-PO);S=dog_pose(D,bn,PO,PK,c,curl=1,tuck=1,spin=spin,pre='pup_');d=(c+Z*.03)-h;q=V((0,-1,0)).rotation_difference(d.normalized()).to_matrix().to_4x4();D['chain']=Matrix.Translation(h)@q@Matrix.Scale(max(.12,d.length/.30),4)@Matrix.Translation(V((1,0,0)));return D
 def idle(f):
  a=tau*(f-1)/72;u=((f-1)/36)%1;s=.5-.5*cos(tau*u);return yoyo(octo({'root':I4},a),.05+.20*s,-720*u,-7*cos(tau*u),.05*sin(a))
 def fire(f):
  # three quick ones and a proper throw. He turns no page and lifts one brow
  t=f-1;a=0;p=keys(t,[(0,0),(5,1),(8,0),(13,1),(16,0),(22,1),(29,0)]);return yoyo(octo({'root':I4},a,br=smoothstep(3,8,t)*(1-smoothstep(22,28,t)),jolt=.8*sin(t*1.3)*(1-t/29)),.05+.21*p,-90*t if t<29 else -2610+0,-7+22*(p-.5)*(1 if 0<t<29 else 0)+11*(1 if 0<t<29 else 0)*0,.10*sin(t*.7)*(1-t/29))
 clip(rig,'KrakenKennel_Read',73,lambda f:move(rig,idle(f)),2);clip(rig,'KrakenKennel_Throw',30,lambda f:move(rig,fire(f)),1);rest(rig);return root
KEEP=('dog_head','dog_jaw','oct_head','oct_paper');LODS={'KrakenArm_Mesh':(.32,.10),'KrakenKennel_Mesh':(.30,.10)}
def build_kraken(layout=True):
 for n,fn,p in(('01 Kraken arm walking the dog',kraken_arm,(0,0,0)),('02 Reading on the kennel',kennel,(-6,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
