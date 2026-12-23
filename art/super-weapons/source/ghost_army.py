# Ghost army: a ghost says BOO, a baby says BOO-HOO. Six giant ghost babies in haunted baby buggies, each under a blankie that is too short.
# The baby inside is the one from the roof tower for each of the player's own towers. It is not in this file: put Baby_<tower> on the bone 'seat'
ATLAS='Super3'
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))
G=1.3                                      # everything is drawn at the size of a real pram for a very big baby, then grown
SEAT=V((0,.15,1.55));BABY=5.6              # where the baby sits and how much bigger than on the roof
def hold(x):return max(.002,x)
# ------------------------------------------------------------------ the blankie, used big on the road and small on the car
def blankie(b,reg,bones,arms=True,n=48,rag=5):
 """A dome with folds and a wavy hem. bones: names for top, front, back, left, right"""
 tp,fr,bk,lf,rt=bones;R_=[]
 PR=((5.25,.05),(5.19,.48),(4.95,.90),(4.45,1.16),(3.85,1.29),(3.40,1.40),(3.08,1.56),(2.92,1.68))
 def w(x,y,z):
  t=max(0,min(1,(4.0-z)/1.05))**1.2;q=x*x+y*y or 1;W={lf if x>0 else rt:t*x*x/q,(bk if y>0 else fr):t*y*y/q};W[tp]=1-sum(W.values());return W
 for z,r in PR:
  k=max(0,(4.2-z)/1.2);R_.append([(r*(1+.13*k*sin(9*a))*cos(a),r*1.05*(1+.13*k*sin(9*a))*sin(a)-.12,z+.10*k*sin(rag*a+1)) for a in [tau*i/n for i in range(n)]])
 v0,f0=len(b.v),len(b.f);ids=[[b.vt(p,w(*p)) for p in r] for r in R_];m=len(R_)
 for i in range(m-1):
  for j in range(n):
   u=(3*j/n)%1;u1=u+3/n;a,c=1-i/(m-1),1-(i+1)/(m-1);b.fc([ids[i][j],ids[i+1][j],ids[i+1][(j+1)%n],ids[i][(j+1)%n]],reg,[(u,a),(u,c),(u1,c),(u1,a)])
 b.fc(ids[0],reg,[(.5+.02*cos(tau*j/n),.98) for j in range(n)]);b.close(v0,f0,None)
 # the inside, only as far up as you can see
 v0,f0=len(b.v),len(b.f);ins=[[b.vt((p[0]*.965,(p[1]+.12)*.965-.12,p[2]+.01),w(*p)) for p in r] for r in R_[3:]]
 for i in range(len(ins)-1):
  for j in range(0,n):b.fc([ins[i][j],ins[i][(j+1)%n],ins[i+1][(j+1)%n],ins[i+1][j]],'cloth',[(.5,.12)]*4)
 if arms:
  for s,nm in((1,'arm_L'),(-1,'arm_R')):b.bone=nm;b.tube([(s*.95,-.35,3.80),(s*1.42,-.62,3.62),(s*1.72,-.98,3.40),(s*1.80,-1.22,3.22)],[(.34,.30),(.33,.28),(.27,.23),(.17,.15)],reg,12,sm=2,ends=True,uv=lambda u,v:((u*2)%1 if u<1 else 1,.35+.5*v))
def fy(x,z):
 # front of the dome at height z
 T_=((5.19,.48),(4.95,.90),(4.45,1.16),(3.85,1.29),(3.40,1.40),(3.08,1.56));r=1.2
 for (a,p),(c,q) in zip(T_,T_[1:]):
  if c<=z<=a:r=p+(q-p)*(a-z)/(a-c)
 return -.12-1.05*sqrt(max(0,r*r-x*x))
def face(b,eyes,mouth,paci,tears=None,n=16):
 # two holes cut by hand, a mouth for the pacifier. The eyes in the dark are headlights, like on every ghost car
 for s,nm in((1,eyes[0]),(-1,eyes[1])):
  b.bone=nm;x,z=s*.47,4.28;c=V((x,fy(x,z)+.02,z));d=V((s*.38,-1,.12)).normalized();k=1 if s>0 else .92
  b.disc(c+d*.045,d,(.34*k,.44*k),'xblack',n+2,bulge=.05);c2=c+d*.10+V((-.02*s,0,-.04));b.mat='glow';b.disc(c2,d,(.185*k,.225*k),'glowgold',n,bulge=.045);b.mat='paint';b.disc(c2+d*.045+V((-.03*s,0,0)),d,(.085*k,.12*k),'ink',10,bulge=.02);b.ball(c2+d*.06+V((-.09,0,.11)),(.055,.03,.065),'white',8,5)
  for q in range(8):a=tau*q/8+.3;u=d.orthogonal().normalized();X_=Z.cross(d).normalized();Y_=d.cross(X_).normalized();p=c+d*.035+X_*(.40*k*cos(a))+Y_*(.50*k*sin(a));b.tube([p,p+X_*(.13*cos(a+.3))+Y_*(.13*sin(a+.3))-d*.075],.018,'steel',4)
 b.bone=mouth;z=3.60;c=V((0,fy(0,z),z));d=V((0,-1,.24)).normalized();b.disc(c+d*.05,d,(.27,.22),'xblack',n+2,bulge=.04);b.ball(c+d*.085+V((0,0,-.10)),(.15,.05,.085),'tongue',10,5)
 if paci:b.bone=paci;pacifier(b,c+d*.12,1.)
 if tears:
  for s,nm in((1,tears[0]),(-1,tears[1])):
   b.bone=nm;o=V((s*.55,fy(.5,4.2)-.10,4.20));P=[o+V((s*(1.9*t),-1.0*t,1.55*t-3.6*t*t)) for t in(0,.16,.34,.52,.70,.86,1.0)];b.tube(P,[.07,.16,.20,.18,.15,.10,.03],'tears',8,sm=1 if n<14 else 2)
   for t,r in((1.10,.17),(1.22,.12),(.62,.10),(.95,.13)):p=o+V((s*(1.9*t+.1),-1.0*t+.22*(t<1),1.55*t-3.6*t*t+.34*(t<1)));b.ball(p,(r,r,r*1.35),'tears',7,5)
def pacifier(b,c,k,c1='coral',c2='yellow'):
 with b.on(Matrix.Translation(c)@Matrix.Scale(k,4)):
  b.lathe([(0,-.05),(.36,-.045),(.42,0),(.36,.05),(0,.075)],c1,20,aim((0,0,0),(0,-1,0)))
  for s in(-1,1):b.ball((s*.23,-.055,0),(.06,.03,.10),'xblack',8,5)
  b.ball((0,-.10,0),(.15,.09,.15),c2,12,7);b.ring((0,0,0),.215,.058,c2,16,7,M=frame(Y,Z,X,(0,-.33,0)));b.ball((0,.16,0),(.13,.18,.12),'cream',10,6)
# ------------------------------------------------------------------ baby buggy: a pram that thinks it is an off-road car
WH={'FL':(.98,-1.12,.60),'FR':(-.98,-1.12,.60),'BL':(1.02,1.12,.74),'BR':(-1.02,1.12,.74)}
def wheel(b,c,s,r,n=18):
 M=aim(c,(s,0,0));w=.21
 b.lathe([(r*.56,-w),(r*.86,-w*1.05),(r*.985,-w*.72),(r,0),(r*.985,w*.72),(r*.86,w*1.05),(r*.56,w)],'rubber',n,M,cap=False)
 for i in range(n//2*2):
  a=tau*i/(n//2*2);q=.55 if i%2 else -.55;b.box((.10*r/.6,.20,.085),'rubber',0,M@rot('Z',degrees(a))@Matrix.Translation((r*1.01,0,q*w))@rot('X',90),1)
 b.lathe([(r*.58,-w*.7),(r*.58,w*.7),(r*.50,w*.8),(r*.40,w*.45),(.10,w*.55),(.09,w*1.05),(0,w*1.1)],['gold','gold','orange','ink','orange','chrome','chrome'],n,M)
 for i in range(5):a=tau*i/5;b.box((r*.42,.075,.06),'orange',0,M@rot('Z',degrees(a))@Matrix.Translation((r*.31,0,w*.62)),1)
def pram(b):
 b.bone='pram';ov=lambda w,l,z,y=0:((0,y,z),X*w,Y*l)
 b.loft([ov(.42,.80,.98),ov(.72,1.12,1.06),ov(.92,1.42,1.36),ov(1.02,1.58,1.72)],'yellow',26,k=.86);b.loft([ov(1.025,1.585,1.70),ov(1.05,1.61,1.76),ov(1.055,1.62,1.90)],'coral',26,k=.86,cap=False)
 b.tube([(1.075*copysign(abs(cos(t))**.86,cos(t)),1.64*copysign(abs(sin(t))**.86,sin(t)),1.95) for t in [tau*i/30 for i in range(30)]],.085,'ink',7,up=Z,closed=True)
 b.loft([ov(1.0,1.56,1.93),ov(.90,1.44,1.70),ov(.60,1.0,1.60)],'maroon',22,k=.86)
 for s in(-1,1):
  b.disc((s*1.0,.05,1.50),(s,0,-.30),.32,'five',18,bulge=.02);b.tube([(s*.99,-.95,1.52),(s*1.03,-.45,1.56)],[(.02,.05),(.02,.09)],'aqua',5);b.tube([(s*1.03,.50,1.56),(s*1.0,1.02,1.52)],[(.02,.09),(.02,.05)],'aqua',5)
  # headlights, axles on leaf springs
  b.lathe([(.05,-.16),(.19,-.05),(.22,.06),(.20,.10)],'chrome',14,aim((s*.50,-1.55,1.42),(s*.12,-1,0)));b.mat='glow';b.disc((s*.512,-1.655,1.42),(s*.12,-1,0),.185,'glowgold',14,bulge=.05);b.mat='paint'
  b.tube([(s*.55,-1.35,.86),(s*.55,-.75,.72),(s*.55,0,.98),(s*.55,.75,.80),(s*.55,1.35,.98)],[(.035,.05)]*5,'steel',6,sm=2)
 b.tube([(-.92,-1.12,.60),(.92,-1.12,.60)],.06,'chrome',8);b.tube([(-.95,1.12,.74),(.95,1.12,.74)],.06,'chrome',8)
 for y,z in((-1.12,.60),(1.12,.74)):b.ball((0,y,z),(.17,.15,.15),'ink',10,6)
 b.box((.74,.05,.30),'ink',.02,T((0,-1.60,1.12)),1);b.prism([(-.34,-.125),(.34,-.125),(.34,.125),(-.34,.125)],.02,'cream','cream',.0,FRONT((0,-1.635,1.12)),art=('boo',-.34,-.16,.34,.16),back=False)
 # a handle nobody is holding
 for s in(-1,1):b.tube([(s*.74,1.42,1.45),(s*.76,1.95,2.10),(s*.76,2.35,2.72)],[.055,.055,.055],'chrome',8,sm=2)
 b.tube([(-.86,2.38,2.78),(.86,2.38,2.78)],.115,'ink',10,ends=True);[b.ring((0,0,0),.118,.035,'coral',12,5,M=SIDE((x,2.38,2.78))@rot('Y',0)@Matrix.Identity(4)) for x in()]
 # folding hood, half down
 b.bone='hood';A_=[14,40,66,92]
 def rib(d,q=1.):a=radians(d);return [V((1.06*q*cos(t),.95+1.02*q*sin(t)*cos(a),1.98+1.60*q*sin(t)*sin(a))) for t in [pi*j/12 for j in range(13)]]
 for k,(a,c_) in enumerate(zip(A_,A_[1:])):
  v0,f0=len(b.v),len(b.f);L=[[b.vt(p) for p in rib(a+(c_-a)*u,1-.05*sin(pi*u))] for u in(0,.5,1)]
  for i in range(2):
   for j in range(12):b.fc([L[i][j],L[i][j+1],L[i+1][j+1],L[i+1][j]],('aqua','cream','aqua')[k])
  b.close(v0,f0,V((0,1,.6)))
  v0,f0=len(b.v),len(b.f);L=[[b.vt(p) for p in rib(a+(c_-a)*u,.965-.05*sin(pi*u))] for u in(0,1)]
  for j in range(12):b.fc([L[0][j],L[1][j],L[1][j+1],L[0][j+1]],'navy')
  b.close(v0,f0,V((0,-1,-.6)))
 for d in A_:b.tube(rib(d,1.005),.045,'chrome',6)
 for nm,c in WH.items():b.bone='w_'+nm;wheel(b,c,1 if c[0]>0 else -1,c[2]-.02)
 # booties stick out of the pram. They stay when a baby of another tower sits inside
def army():
 """One ghost baby buggy. The origin is on the ground under the pram, it drives towards -Y"""
 root=empty('GhostPram');q=lambda *p:tuple(G*a for a in p);z=3.60
 bn={'root':((0,0,0),None),'pram':(q(0,0,1.0),'root'),'hood':(q(0,.95,1.98),'pram'),'seat':(q(*SEAT),'pram'),'sheet':(q(0,-.12,3.9),'root'),'hem_F':(q(0,-1.6,3.2),'sheet'),'hem_B':(q(0,1.4,3.2),'sheet'),'hem_L':(q(1.5,0,3.2),'sheet'),'hem_R':(q(-1.5,0,3.2),'sheet'),
  'arm_L':(q(.95,-.35,3.80),'sheet'),'arm_R':(q(-.95,-.35,3.80),'sheet'),'eye_L':(q(.47,fy(.47,4.28),4.28),'sheet'),'eye_R':(q(-.47,fy(.47,4.28),4.28),'sheet'),'mouth':(q(0,fy(0,z),z),'sheet'),'paci':(q(0,fy(0,z)-.12,z),'sheet'),'tear_L':(q(.55,fy(.5,4.2)-.10,4.20),'sheet'),'tear_R':(q(-.55,fy(.5,4.2)-.10,4.20),'sheet')}
 for n,c in WH.items():bn['w_'+n]=(q(*c),'root')
 rig=armature('GhostPram_Rig',bone_table(bn),root);SG=Matrix.Scale(G,4);b=B()
 with b.on(SG):pram(b)
 b.make('Pram_Mesh',rig=rig,sharp=48);b=B()
 with b.on(SG):face(b,('eye_L','eye_R'),'mouth','paci',('tear_L','tear_R'))
 b.make('GhostFace_Mesh',rig=rig,sharp=50)
 for i in range(6):
  b=B()
  with b.on(SG):blankie(b,'bl%d'%(i+1),('sheet','hem_F','hem_B','hem_L','hem_R'))
  b.make('Blankie_%d'%(i+1),rig=rig,sharp=75)
 C=lambda n:bn[n][0]
 def pose_(t=0,bob=0,rl=0,pt=0,sh=(0,0,0),up=0,sq=1,hf=0,hb=0,hs=0,al=(0,0),eye=(1,1),mo=1,pa=(0,1),te=0,turn_=0,flat=0,all_=1,lift=0):
  D={'root':Matrix.Scale(hold(all_),4)};BO=Matrix.Translation(Z*bob)@at(C('pram'),rot('Y',rl)@rot('X',pt));D['pram']=BO;D['hood']=BO@at(C('hood'),rot('X',-6*sin(t)));D['seat']=BO@at(C('seat'),rot('Y',sh[1]*.5)@rot('X',sh[0]*.5)@scl(1/sqrt(sq),1/sqrt(sq),sq))
  SH=BO@Matrix.Translation(Z*lift)@at((0,0,G*2.6),rot('Z',sh[2])@rot('Y',sh[1])@rot('X',sh[0])@scl(1/sqrt(sq),1/sqrt(sq),sq),Z*up);D['sheet']=SH
  for n,v,o in(('hem_F',V((0,-1,0)),hf),('hem_B',V((0,1,0)),hb),('hem_L',V((1,0,0)),hs),('hem_R',V((-1,0,0)),hs)):D[n]=SH@Matrix.Translation(G*(v*o+Z*.62*abs(o)))
  for s,n in((1,'arm_L'),(-1,'arm_R')):D[n]=SH@at(C(n),rot('Y',-s*al[0])@rot('X',al[1]))
  for n in('eye_L','eye_R'):D[n]=SH@at(C(n),scl(eye[0],1,eye[1]))
  D['mouth']=SH@at(C('mouth'),scl(mo,1,mo*1.12),V((0,-.17*G*max(0,mo-1),0)));D['paci']=SH@at(C('paci'),Matrix.Scale(hold(pa[1]),4),V((0,-pa[0],.10*pa[0])))
  for n in('tear_L','tear_R'):D[n]=SH@at(C(n),Matrix.Scale(hold(te),4))
  for n in WH:D['w_'+n]=at(C('w_'+n),rot('X',turn_))
  if all_!=1:D={k:(D['root']@M if k!='root' else M) for k,M in D.items()}
  return D
 def march(f):
  a=tau*(f-1)/24;return pose_(a,.10*abs(sin(a)),3.5*sin(a),2*sin(2*a),(5*sin(2*a-.6),6*sin(a-.7),5*sin(a)),.05*sin(2*a),1+.035*sin(2*a),.10+.10*sin(2*a-1.2),.14+.12*sin(2*a-1.6),.08+.10*sin(2*a-.9),(-14+10*sin(2*a-.8),0),(1,1),1,(.03*sin(4*a),1),0,360*(f-1)/24)
 def cry(f):
  # pop goes the pacifier on frame 5, BOO on 6, a wobble, HOO from 10 to 15, and a new pacifier. Fits into 0.6 seconds and loops
  t=f-1;b_=keys(t,[(0,0),(2,-.7),(5,1),(8,.1),(18,0)]);h=keys(t,[(7,0),(10,1),(14,1),(17.5,0)]);j=sin(t*2.6)*h
  return pose_(tau*t/18,.10*h*abs(sin(t*1.7))+.22*max(0,b_),2.2*j,-5*b_,(-13*b_+9*h,3.5*j,0),.0,1+.20*b_-.10*h+.05*j,.10+.55*max(0,b_)+.12*h,.12+.32*max(0,b_)+.10*h,.08+.42*max(0,b_)+.10*h,(-14+88*max(0,b_)-10*h+14*j,-20*max(0,b_)),(1+.22*max(0,b_)+.10*h,1+.28*max(0,b_)-.62*h),1+.75*max(0,b_)+1.05*h+.16*j,(keys(t,[(3,0),(6,3.2)]) if t<9 else keys(t,[(14,.7),(17.5,0)]),keys(t,[(3.5,1),(6,.002)]) if t<9 else keys(t,[(13,.002),(16,1.12),(17.5,1)])),h*(1+.12*j),360*t/18)
 def appear(f):
  # the buggy rolls out of nowhere, then the blankie comes down from above
  t=f-1;k=keys(t,[(0,.02),(5,1.10),(8,1)]);u=smoothstep(4,14,t);l=G*3.4*(1-u)**1.6;s=keys(t,[(13,1),(15,.80),(18,1)]);return pose_(t*.5,0,0,0,(0,0,40*(1-u)),0,s,.10+.55*(1-u),.12+.55*(1-u),.08+.50*(1-u),(-14+60*(1-u),0),(1,keys(t,[(12,.05),(16,1.2),(18,1)])),1,(0,keys(t,[(13,.002),(17,1.1),(18,1)])),0,360*t/18,all_=k,lift=l)
 def vanish(f):
  # nobody home: the blankie falls flat on the pram, and the pram rolls into nothing. Hide the baby on frame 5
  t=f-1;u=smoothstep(2,11,t);k=keys(t,[(13,1),(15,1.08),(20,.01)]);D=pose_(t*.4,0,0,0,(0,0,-14*u),0,1,.10+.25*u,.12+.25*u,.08+.25*u,(-14-30*u,0),(1,1-.95*smoothstep(1,5,t)),1-.9*smoothstep(1,5,t),(0,1-.998*smoothstep(1,5,t)),0,-120*t/20)
  F=Matrix.Translation(Z*G*(2.02*u))@scl(1,1,1-.80*u)@Matrix.Translation(Z*-G*(1.0*u)*0)
  for n in('sheet','hem_F','hem_B','hem_L','hem_R','arm_L','arm_R','eye_L','eye_R','mouth','paci','tear_L','tear_R'):D[n]=Matrix.Translation(Z*G*1.45*u)@scl(1+.05*u,1+.05*u,1-.84*u)@D[n]
  K=Matrix.Scale(hold(k),4);return {n:K@M for n,M in D.items()}
 for n,l,fn in(('Ghost_March',25,march),('Ghost_BooHoo',19,cry),('Ghost_Appear',19,appear),('Ghost_Vanish',21,vanish)):clip(rig,n,l,lambda f,fn=fn:move(rig,fn(f)),1)
 rest(rig);return root
def shot():
 """The pacifier that hits somebody. 1.5 m across, flies towards -Y"""
 root=empty('Pacifier');b=B();b.bone=None;pacifier(b,V((0,0,0)),1.8);o=b.make('Pacifier_Shot',root,sharp=50)
 clip([o],'Pacifier_Fly',13,lambda f:setattr(o,'rotation_euler',(0,radians(360*(f-1)/12),0)),1);return root
def words():
 """BOO, then HOO!, and the ring of tears. The origin is on the ground under the pram, the ring is 16 m in radius, the words hang 10 m up and face -Y"""
 root=empty('BooHoo');bn={'root':((0,0,0),None),'boo':((0,0,0),'root'),'hoo':((0,0,0),'root'),'ring':((0,0,0),'root')};rig=armature('BooHoo_Rig',bone_table(bn),root);b=B()
 def burst(w,h,n,c,z,a0=1.18,a1=.90):return [(w*cos(t)*(a0 if i%2 else a1),h*sin(t)*(a0+.04 if i%2 else a1)) for i,t in((i,tau*i/n) for i in range(n))]
 b.bone='boo'
 for k,sw,y in((1.10,'navy',.14),(1,'ghost',0)):b.prism(burst(2.2*k,1.35*k,22,0,0),.22,sw,None,.03,FRONT((0,y,0)))
 b.prism([(-1.75,-.95),(1.75,-.95),(1.75,.95),(-1.75,.95)],.02,'ghost','ghost',0,FRONT((0,-.125,0)),art=('boo',-1.82,-1.02,1.82,1.02),back=False)
 b.bone='hoo'
 for k,sw,y in((1.09,'navy',.18),(1,'yellow',0)):b.prism(burst(3.3*k,1.95*k,26,0,0,1.24,.88),.28,sw,None,.04,FRONT((0,y,0)))
 b.prism([(-2.55,-1.18),(2.55,-1.18),(2.55,1.18),(-2.55,1.18)],.02,'yellow','yellow',0,FRONT((0,-.155,0)),art=('hoo',-2.55,-1.28,2.55,1.28),back=False)
 b.bone='ring';n=64;v0,f0=len(b.v),len(b.f);RW=((14.6,.04),(15.4,.55),(15.9,1.25),(16.25,.95),(16.3,.05));L=[[b.vt((r*cos(tau*i/n),r*sin(tau*i/n),z*(1+.30*sin(i*tau/n*16)))) for i in range(n)] for r,z in RW]
 for j in range(4):
  for i in range(n):b.fc([L[j][i],L[j][(i+1)%n],L[j+1][(i+1)%n],L[j+1][i]],'tears',[(.5,.10+.2*j)]*2+[(.5,.30+.2*j)]*2)
 b.close(v0,f0)
 for i in range(20):a=tau*(i+.5)/20;r=15.4+.8*(i%3);b.ball((r*cos(a),r*sin(a),1.7+.5*(i%2)),(.24,.24,.36),'tears',7,5)
 b.make('BooHoo_Mesh',rig=rig,sharp=55)
 def pop(f):
  t=f-1;w=lambda n,K,o,r:Matrix.Translation(o)@rot('Y',r)@Matrix.Scale(hold(keys(t,K)),4)
  return {'root':I4,'boo':w('boo',[(3,.002),(6,1.25),(8,.96),(10,1),(13,.002)],V((-1.6,0,9.4)),-9+3*sin(t*2)),'hoo':w('hoo',[(8,.002),(11,1.22),(13,.97),(17,1.03),(20,.002)],V((.9,-.3,10.1)),7+4*sin(t*2)),'ring':scl(*(hold(keys(t,[(8,.05),(16,1),(20,1.03)])),)*2,hold(keys(t,[(8,.4),(12,1.3),(16,.8),(20,.002)])))}
 clip(rig,'BooHoo_Pop',22,lambda f:move(rig,pop(f)),1);rest(rig);return root
# ------------------------------------------------------------------ car part: the ironing ghost has been moved to the night shift
def only(o,keep,drop=lambda c:False):
 # keeps the faces that hang on certain bones
 gn=[g.name for g in o.vertex_groups];ok=[(gn[max(v.groups,key=lambda a:a.weight).group] if len(v.groups) else '') in keep and not drop(v.co) for v in o.data.vertices];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not ok[v.index]],context='VERTS');bm.to_mesh(o.data);bm.free()
def night():
 root=empty('NightShift');GX=Matrix.Translation((-.165,.03,-.02));rb=borrow_rig('last-weapons','ghost-cars.blend','Ironing_Rig');K=('body','head','cap','brow','tail','up.R','lo.R','up.L','lo.L')
 CR=V((.215,-.02,.0));k=.118;MB=Matrix.Translation(CR+V((0,.012,-.055)))@Matrix.Scale(k,4);SC=lambda *p:tuple(MB@V(p));z=3.60
 bn={'root':((0,0,0),None),**{n:(tuple(GX@rb[n][0]),rb[n][1] if rb[n][1] in K else 'root') for n in K},'cradle':(tuple(CR),'root'),'sheet':(SC(0,-.12,3.9),'cradle'),'hem_F':(SC(0,-1.6,3.2),'sheet'),'hem_B':(SC(0,1.4,3.2),'sheet'),'hem_L':(SC(1.5,0,3.2),'sheet'),'hem_R':(SC(-1.5,0,3.2),'sheet'),'eye_L':(SC(.47,fy(.47,4.28),4.28),'sheet'),'eye_R':(SC(-.47,fy(.47,4.28),4.28),'sheet'),'mouth':(SC(0,fy(0,z),z),'sheet'),'paci':(SC(0,fy(0,z)-.12,z),'sheet'),
  'mug':((-.375,-.115,.40),'root'),'splash':((-.375,-.115,.50),'mug'),'sign':((.06,.225,.03),'root'),'lid_L':(tuple(GX@V((.060,-.02,.86))),'head'),'lid_R':(tuple(GX@V((-.060,-.02,.86))),'head')}
 rig=armature('NightShift_Rig',bone_table(bn),root);b=B();b.bone='root'
 b.box((.80,.50,.030),'navy',.012,T((0,0,.015)));[b.ball((x,y,.031),.016,'gold',6,3) for x in(-.36,.36) for y in(-.21,.21)]
 # cradle: the front half of a baby buggy on rockers
 b.bone='cradle'
 for y in(-.135,.135):b.tube([CR+V((x,y,.040+.62*x*x)) for x in(-.20,-.12,-.05,.05,.12,.20)],[(.013,.016)]*6,'coral',6,sm=2,ends=True)
 ov=lambda w,l,z_:((CR.x,CR.y,z_),X*w,Y*l);b.loft([ov(.075,.115,.058),ov(.118,.155,.095),ov(.138,.182,.170),ov(.142,.188,.215)],'yellow',20,k=.86);b.tube([(CR.x+.145*copysign(abs(cos(t))**.86,cos(t)),CR.y+.192*copysign(abs(sin(t))**.86,sin(t)),.220) for t in [tau*i/22 for i in range(22)]],.012,'ink',6,up=Z,closed=True)
 b.disc((CR.x,CR.y-.178,.145),(0,-1,-.15),.046,'five',14,bulge=.003);b.loft([((CR.x,CR.y,.212),X*.134,Y*.180),((CR.x,CR.y,.16),X*.11,Y*.15)],'maroon',18,k=.86)
 with b.on(MB):blankie(b,'bl4',('sheet','hem_F','hem_B','hem_L','hem_R'),False,30);face(b,('eye_L','eye_R'),'mouth','paci',None,12)
 # half closed lids of cloth for somebody who has not slept since Tuesday, with bags under them
 for s,n in((1,'lid_L'),(-1,'lid_R')):
  b.bone=n;c=GX@V((s*.060,-.028,.832))
  b.ball(c+V((0,.004,.012)),(.050,.018,.034),'ghost',10,6,z0=.0,z1=1);b.bone='head';b.tube([GX@V((s*.030,-.026,.752)),GX@V((s*.062,-.026,.742)),GX@V((s*.094,-.010,.752))],[(.003,.004),(.006,.008),(.003,.004)],'vio' if 'vio' in REG else 'ghostdk',5,sm=2)
 # a bucket of coffee
 b.bone='mug';c=V((-.375,-.115,.355));b.lathe([(.046,0),(.056,.008),(.062,.110),(.058,.116),(.052,.108)],['aqua','aqua','aqua','white','white'],18,T(c),cap=True);b.lathe([(.0545,.110),(.0545,.113),(0,.114)],'coffee',18,T(c));b.tube([c+V((-.056,0,.092)),c+V((-.100,0,.086)),c+V((-.100,0,.034)),c+V((-.054,0,.026))],.010,'aqua',7,sm=3);b.disc(c+V((0,-.062,.058)),(0,-1,0),.034,'five',14,bulge=.002)
 b.bone='splash';c=c+V((0,0,.112))
 for i in range(5):a=tau*i/5;d=V((cos(a),sin(a),0));b.tube([c+d*.012,c+d*.040+Z*.055,c+d*.070+Z*.050],[(.012,.010),(.011,.009),(.004,.004)],'coffee',5,sm=2,ends=True);b.ball(c+d*.080+Z*(.085+.02*(i%2)),.010,'coffee',6,4)
 # the sign
 b.bone='sign';b.tube([(.06,.225,.02),(.06,.225,.70)],.011,'chrome',8);b.prism([(-.125,-.125),(.125,-.125),(.125,.125),(-.125,.125)],.016,'shh','navy',.004,FRONT((.06,.218,.82)),art=('shh',-.127,-.127,.127,.127));b.prism([(-.137,-.137),(.137,-.137),(.137,.137),(-.137,.137)],.012,'coral',None,.004,FRONT((.06,.228,.82)))
 parts=[b.make('night',rig=rig,sharp=50)];gh=borrow('last-weapons','ghost-cars.blend',['Ironing_Mesh'],'W6')['Ironing_Mesh'];only(gh,K,lambda c:c.y<-.17 and c.z<.45);gh.data.transform(GX)
 by=borrow('last-weapons','roof-tower.blend',['Baby_Riptide'],'W6')['Baby_Riptide'];only(by,('foot.L','foot.R','hair'));by.data.transform(MB@Matrix.Translation(SEAT)@Matrix.Scale(BABY,4))
 for v in by.vertex_groups:v.name={'hair':'sheet','foot.L':'cradle','foot.R':'cradle'}.get(v.name,'x_'+v.name) if v.name!='foot.R' else 'cradle2'
 for v in list(by.vertex_groups):
  if v.name=='cradle2':
   ix=[(w.index,g.weight) for w in by.data.vertices for g in w.groups if g.group==v.index];c_=by.vertex_groups['cradle'];[c_.add([i],w,'REPLACE') for i,w in ix];by.vertex_groups.remove(v)
 for o in(gh,by):
  for v in list(o.vertex_groups):
   if v.name not in rig.data.bones:o.vertex_groups.remove(v)
  o.parent=rig;m=o.modifiers.new('Rig','ARMATURE');m.object=rig;parts.append(o)
 join(parts,'NightShift_Mesh');C=lambda n:V(bn[n][0])
 AR={'R':(GX@V((-.150,.105,.640)),GX@V((-.235,.040,.660)),GX@V((-.175,-.040,.655))),'L':(GX@V((.150,.105,.640)),GX@V((.225,.030,.600)),GX@V((.170,-.060,.540)))}
 def reach(n,BO,H,pole):
  # two bones to a point
  S,E,H0=AR[n];S1=BO@S;a,c=(E-S).length,(H0-E).length;v=H-S1;L=min(v.length,(a+c)*.995);v=v.normalized();x=(a*a-c*c+L*L)/(2*L);h=sqrt(max(0,a*a-x*x));p=V(pole);p=(p-v*p.dot(v)).normalized();E1=S1+v*x+p*h;H1=S1+v*L
  U=Matrix.Translation(S1)@(E-S).rotation_difference(E1-S1).to_matrix().to_4x4()@Matrix.Translation(-S);W=Matrix.Translation(E1)@(H0-E).rotation_difference(H1-E1).to_matrix().to_4x4()@Matrix.Translation(-E);return U,W
 def pose_(rock=0,bd=(0,0,0),bz=0,sq=1,hd=(0,0,0),cap=0,lid=1,mug=(V((0,0,0)),0),spl=0,sign=(0,0),sh=(0,0,0),ssq=1,hem=0,eye=(1,1),mo=1,pa=(0,1),tail=0,brow=0,rh=None):
  R3=lambda e:rot('Z',e[2])@rot('Y',e[1])@rot('X',e[0]);D={'root':I4};BO=at(C('body'),R3(bd)@scl(1/sqrt(sq),1/sqrt(sq),sq),Z*bz);D['body']=BO;HD=BO@at(C('head'),R3(hd));D['head']=HD;D['cap']=HD@at(C('cap'),rot('Y',cap));D['brow']=HD@Matrix.Translation(Z*brow);D['tail']=BO@at(C('tail'),rot('X',tail))
  for n in('lid_L','lid_R'):D[n]=HD@at(C(n),scl(1,1,hold(lid)))
  CR_=Matrix.Translation((CR.x+.0,0,.040))@rot('Y',rock)@Matrix.Translation((-CR.x,0,-.040))@Matrix.Translation(Z*0);D['cradle']=Matrix.Translation(X*.0025*rock)@CR_;SH=D['cradle']@at(SC(0,0,2.6),R3(sh)@scl(1/sqrt(ssq),1/sqrt(ssq),ssq));D['sheet']=SH
  for n,v in(('hem_F',V((0,-1,0))),('hem_B',V((0,1,0))),('hem_L',X),('hem_R',-X)):D[n]=SH@Matrix.Translation(k*(v*hem+Z*.6*abs(hem)))
  for n in('eye_L','eye_R'):D[n]=SH@at(C(n),scl(eye[0],1,eye[1]))
  D['mouth']=SH@at(C('mouth'),scl(mo,1,mo),V((0,-.17*k*max(0,mo-1),0)));D['paci']=SH@at(C('paci'),Matrix.Scale(hold(pa[1]),4),V((0,-pa[0],0)))
  MG=at(C('mug'),rot('X',mug[1]),mug[0]);D['mug']=MG;D['splash']=MG@at(C('splash'),scl(hold(spl),hold(spl),hold(spl)));D['sign']=at(C('sign'),rot('Y',sign[0])@rot('X',sign[1]))
  D['up.R'],D['lo.R']=reach('R',BO,MG@V((-.335,-.080,.415)),(-1,.2,-.6));D['up.L'],D['lo.L']=reach('L',BO,rh if rh is not None else D['cradle']@V((CR.x-.120,-.02,.235)),(.5,-.2,1));return D
 def rock(f):
  # rocks, nods off, his head sinks lower and lower, and he jumps awake on frame 52
  t=f-1;a=tau*t/36;nod=keys(t,[(0,.15),(20,.4),(44,1),(51,1.08),(54,-.25),(60,0),(72,.15)]);w=keys(t,[(50,0),(54,1),(66,0)])
  return pose_(9*sin(a),(2+6*nod,2*sin(a),3*sin(a)),.008*sin(a)+.03*w,1+.04*w,(30*nod-6*w,4*sin(a)+8*nod,8),6*sin(a-.6)+18*nod,keys(t,[(0,.75),(20,.95),(44,1.55),(51,1.6),(54,.25),(62,.55),(72,.75)]),(V((0,0,-.02*nod+.03*w)),10*nod),.45*w if 52<t<60 else 0,(1.5*sin(a),0),(3*sin(a),4*sin(a-.5),0),1+.03*sin(tau*t/72*2),.04,(1,.10),1,(.0,1+.05*sin(a*4)),8*sin(a),.012*w)
 def panic(f):
  # the baby is awake, and with it the whole army. Same beat as the big ones: pacifier on frame 5, HOO from 10 to 15
  t=f-1;b_=keys(t,[(0,0),(2,-.7),(5,1),(8,.1),(18,0)]);h=keys(t,[(7,0),(10,1),(14,1),(17.5,0)]);j=sin(tau*t/18*3);u=max(0,b_)
  return pose_(13*j,(-9*u,5*j,0),.030*u+.012*abs(j),1+.12*b_,(-12*u,6*j,14*h),-24*u+8*j,.22,(V((-.0,-.01,.05*u+.02*h)),-12*u+8*j),u*.9+.25*h,(8*j,-6*u),(-13*b_+9*h,4*j,0),1+.20*b_-.10*h,.10+.6*u+.15*h,(1+.25*u,1+.3*u-.6*h),1+.8*u+1.1*h,(k*(keys(t,[(3,0),(6,2.6)]) if t<9 else keys(t,[(14,.5),(17.5,0)])),keys(t,[(3.5,1),(6,.002)]) if t<9 else keys(t,[(13,.002),(16,1.1),(17.5,1)])),-20*u,.016*u)
 clip(rig,'NightShift_Rock',73,lambda f:move(rig,rock(f)),1);clip(rig,'NightShift_Panic',19,lambda f:move(rig,panic(f)),1);rest(rig);return root
KEEP=('head','cap','eye_L','eye_R','mouth','lid_L','lid_R');LODS={'Pram_Mesh':(.33,.10),'GhostFace_Mesh':(.45,.22),'NightShift_Mesh':(.33,.11),'Pacifier_Shot':(.40,.16),'BooHoo_Mesh':(.50,.22),**{'Blankie_%d'%(i+1):(.42,.14) for i in range(6)}}
def build_ghost_army(layout=True):
 for n,fn,p in(('01 Ghost baby buggy',army,(0,0,0)),('02 Pacifier',shot,(5,0,3)),('03 BOO-HOO',words,(0,22,0)),('04 Night shift',night,(-5,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
