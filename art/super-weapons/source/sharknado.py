# Sharknado: the tornado is a fairground swing ride and the sharks are having the best day of their lives. Surfers end up in the empty seats.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
H=10.6;Z0=2.2;SEATS=8;ROPE=3.55
RT=[(0,.95),(.12,1.10),(.28,1.36),(.45,1.75),(.62,2.25),(.80,2.85),(.93,3.25),(1,3.35)]
def radius(z):return interp(RT,(z-Z0)/(H-Z0))
SAW=[(0,-.10),(.18,-.075),(.42,-.01),(.64,.055),(.80,.10),(.90,.105),(.97,.02),(1,-.10)]
def helix(b,z0,z1,R,turns,starts,n,cx=0,wt=None,ph=(0,.20,.45,.66,.82,.90,.97),cu=1,amp=1):
 # stacked lips that climb like soft ice cream, as on the tornado drift. Turning it makes them rise
 v0,f0=len(b.v),len(b.f);b.mat='water';G=[];rows=[k+p for k in range(turns+starts) for p in ph]+[turns+starts]
 for q in rows:
  g=[]
  for j in range(n+1):
   t=j/n;s=max(0,min(1,(q-starts*t)/turns));z=z0+(z1-z0)*s;e=s*turns+starts*t;r=R(z)*(1+amp*interp(SAW,e%1)*(.55+.45*min(1,s*4)));a=tau*t;g.append((b.vt((cx+r*sin(a),-r*cos(a),z),wt(z) if wt else None),s,e,t))
  G.append(g)
 for A,C in zip(G,G[1:]):
  for j in range(n):
   q=[A[j],A[j+1],C[j+1],C[j]]
   if max(x[1] for x in q)-min(x[1] for x in q)<1e-6:continue
   b.fc([x[0] for x in q],'WATER',[(cu*(x[3]*starts+x[2]*.13),max(.02,min(.985,x[2]-floor(min(y[2] for y in q)+1e-4)))) for x in q])
 b.close(v0,f0);b.mat='paint'
def lerpw(z,L):
 for (a,za),(c,zc) in zip(L,L[1:]):
  if z<=zc:t=smoothstep(za,zc,z);return {a:1-t,c:t} if 0<t<1 else {a:1} if t<=0 else {c:1}
 return {L[-1][0]:1}
SPIN=[('wind_1',2.6),('wind_2',5.6),('wind_3',9.2)]
# ------------------------------------------------------------------ one shark, nose along -Y, about 2.7 m, built around its own middle
def shark(b,kind,bone,tail,jaw,skin='shark',dk='sharkdk',bl='belly'):
 b.bone=bone;open_={'scream':34,'chomp':16,'sick':0,'cool':8,'kid':22}[kind]
 rows=[(-1.36,0,0,0,.07),(-1.32,.14,.10,.05,.07),(-1.16,.31,.22,.09,.05),(-.90,.44,.35,.10,.02),(-.55,.49,.455,.12 if kind!='sick' else .40,0),(-.22,.48,.465,.38,0),(.20,.42,.42,.36,0),(.62,.26,.29,.23,.01),(1.0,.12,.155,.13,.03),(1.22,.075,.12,.09,.04)]
 puff=1.22 if kind=='sick' else 1;wt=[bone]*7+[{bone:.6,tail:.4},tail,tail]
 def sk(i,j):
  if j in(5,6,7):return dk
  if j in(0,1,11):return 'mouth' if i<4 and open_ else bl
  if j in(2,10):return bl
  return skin
 b.loft([((0,y,z),X*a*(puff if -1<y<-.4 else 1),Z*(1 if a else 0)) for y,a,t,d,z in rows],sk,12,ws=wt if tail!=bone else [bone]*10,ring=lambda i,a,d:(a,d*(rows[i][2] if d>0 else rows[i][3])))
 # jaw: an open scoop with a tongue
 b.bone=jaw or bone;J=[(-.36,.45,.36),(-.66,.44,.31),(-.95,.36,.21),(-1.14,.18,.10),(-1.19,0,0)];M=T((0,-.36,-.06))@rot('X',open_)@T((0,.36,.06))
 with b.on(M):
  b.loft([((0,y,-.095),X*a*(puff if y<-.4 else 1),Z*(1 if a else 0)) for y,a,d in J],lambda i,j:bl if j in(0,1,2,8,9) else 'gum' if j in(3,7) else 'mouth',10,ring=lambda i,a,d:(a,d*(.015 if d>0 else J[i][2])))
  if open_:b.ball((0,-.72,-.06),(.22,.34,.06),'tongue',8,4)
  if open_>12:
   for s in(-1,1):
    for y,x in((-.72,.40),(-.90,.35),(-1.07,.23)):b.lathe([(.06,0),(0,.17)],'tooth',4,aim((s*x,y,-.10),(s*.1,-.1,1)))
 b.bone=bone
 if open_:
  for s in(-1,1):
   for y,x in((-.66,.45),(-.84,.42),(-1.02,.36),(-1.18,.26)):b.lathe([(.07,0),(0,.21)],'tooth',4,aim((s*x,y,-.0),(s*.12,-.12,-1)))
 if kind=='sick':   # cheeks full, lips pressed together
  b.tube([(.40,-.86,-.02),(.24,-1.10,-.07),(0,-1.18,-.02),(-.24,-1.10,-.07),(-.40,-.86,-.02)],.045,'sickdk',6,sm=2,ends=True)
  for s in(-1,1):b.ball((s*.44,-.80,.0),(.22,.24,.22),skin,8,6)
 # eyes
 for s in(-1,1):
  c=V((s*.33,-.82,.30));d=V((s*.60,-.70,.52));art={'sick':'dizzy','chomp':'eyemad'}.get(kind,'eye');r=.21 if kind in('scream','kid') else .18
  if kind=='cool':continue
  b.eye(c,r,d,look=(-.08*s,0),art=art,n=12,z=1 if kind!='sick' else 1.0)
  if kind=='chomp':b.lid(c,r,d,Z,dk,.30,roll=26*s,n=10)
  if kind=='sick':b.lid(c,r,d,Z,dk,.42,roll=-14*s,n=10)
 if kind=='cool':
  for s in(-1,1):b.ball((s*.23,-.98,.30),(.21,.07,.15),'ink',12,6,rot=(-28,0,s*-16));b.tube([(s*.42,-.94,.32),(s*.52,-.55,.30)],.03,'coral',5)
  b.tube([(-.08,-1.05,.33),(.08,-1.05,.33)],.035,'coral',6)
  for i,(x,c) in enumerate(((.62,'pink'),)):b.lathe([(.0,-.30),(.13,.04)],'wood',8,T((x,-.55,.30)));b.ball((x,-.55,.46),.17,c,10,7);b.ball((x,-.55,.66),.12,'cream',8,6);b.ball((x,-.55,.79),.045,'red',6,4)
 # fins: thrown up when screaming, holding on or hanging otherwise
 up={'scream':62,'kid':58,'cool':12,'chomp':-12,'sick':-46}[kind]
 for s in(-1,1):
  P=[(.30,-.26),(.60,-.20),(.92,-.02),(1.10,.22),(1.05,.32),(.78,.24),(.50,.20),(.30,.16)]
  b.prism([(x*s,y) for x,y in P],.09,skin,dk,.028,T((0,-.05,-.05))@T((s*.30,0,0))@rot('Y',-s*up)@T((-s*.30,0,0)))
 b.prism([(-.30,.36),(-.12,.70),(.10,1.0),(.32,1.14),(.36,1.02),(.30,.76),(.36,.54),(.46,.34)],.13,skin,dk,.04,SIDE())
 if kind=='chomp':[b.disc((s*.07,.12,.72),(s,0,0),.17,'five',12) for s in(-1,1)]
 if kind=='kid':   # propeller cap
  b.ball((0,-.50,.44),(.30,.32,.22),lambda i,j:('red','yellow','teal','cream')[j%4],12,5,z0=.5);b.tube([(0,-.50,.62),(0,-.50,.78)],.025,'gold',5);b.prism([(-.34,-.05),(0,-.02),(.34,-.05),(.34,.05),(0,.02),(-.34,.05)],.03,'coral','coral',0,T((0,-.50,.78),(0,0,30)))
 b.bone=tail;b.prism([(1.10,.12),(1.30,.36),(1.56,.70),(1.68,.72),(1.62,.50),(1.50,.10),(1.58,-.24),(1.54,-.36),(1.26,-.14),(1.10,-.05)],.10,skin,dk,.032,SIDE());b.bone=None
KIND={0:('scream','shark','sharkdk','belly',1.0),1:('sick','sick','sickdk','sickbelly',.98),3:('chomp','sharkdk','navy','belly',1.12),4:('cool','shark','sharkdk','belly',.96),6:('kid','aqua','blue','belly',.74)}
SURF=(2,5,7);LEN=[4.7,3.0,3.8,5.9,3.4,4.3,2.6,5.0]
def seat(i):
 # hinge on the canopy rim and the seat it carries, both at rest
 a=radians(360*i/SEATS+20);h=V((ROPE*sin(a),-ROPE*cos(a),H+.30));o=V((sin(a),-cos(a),0));L=LEN[i];return a,h,o,h+o*L*sin(radians(30))-Z*L*cos(radians(30))
def nado():
 root=empty('Sharknado');bn={'root':((0,0,0),None),'foot':((.70,0,.05),'root'),'hips':((0,0,3.0),'root'),'leg':((-.65,0,2.2),'hips'),'face':((0,0,7.3),'root'),'eyes':((0,-2.2,7.8),'face'),'brows':((0,-2.6,8.7),'face'),'canopy':((0,0,H),'root')}
 for k,z in SPIN:bn[k]=((0,0,z),'root')
 for i in range(SEATS):
  a,h,o,p=seat(i);bn['seat_%d'%(i+1)]=(h,'canopy')
  if i in KIND:bn['tail_%d'%(i+1)]=(p+V((cos(a),sin(a),0))*.78,'seat_%d'%(i+1))
  else:bn['catch_%d'%(SURF.index(i)+1)]=(p,'seat_%d'%(i+1))
 bn['jaw']=(seat(3)[3]-V((cos(seat(3)[0]),sin(seat(3)[0]),0))*.5,'seat_4')
 rig=armature('Sharknado_Rig',bone_table(bn),root);b=B()
 helix(b,Z0,H,radius,4,2,28,wt=lambda z:lerpw(z,SPIN))
 for i,(a0,z,r,l,w,k) in enumerate(((40,8.8,3.1,95,.36,1.22),(200,7.4,2.4,85,.32,1.25),(310,5.2,1.7,75,.26,1.34))):
  P_,q=[],[]
  for j in range(8):t=j/7;a=radians(a0+l*t);rr=r*(1+(k-1)*t**1.3);P_.append((rr*sin(a),-rr*cos(a),z+.5*t));e=sin(pi*(.12+.88*t))**.7;q.append((w*.42*e+.002,w*e+.004))
  q[-1]=(0,0);b.tube(P_,q,'foam' if i%2 else 'soap',7,up=Z,ws=[lerpw(z,SPIN)]*8)
 b.bone='foot';helix(b,.04,2.9,lambda z:.20+.58*min(1,z/2.1)**.8,3,2,16,cx=.70)
 for i in range(11):a=tau*i/11;r=1.10+.36*sin(i*2.7);q=.26+.14*abs(sin(i*1.9));b.ball((.70+r*sin(a),-r*cos(a),q*.62),(q*1.15,q*1.15,q),'foam',7,5)
 # shark print boxers, cut like the ones on the tornado drift. One trouser leg stays empty
 k=1.62;b.bone='hips';uvh=lambda u,v:(min(1,max(0,u)),.30+.66*v)
 with b.on(Matrix.Scale(k,4)):
  b.loft([((0,0,z),X*r,Y*r*.94) for z,r in((2.42,1.02),(2.26,1.12),(1.9,1.22),(1.55,1.22),(1.2,1.02),(1.02,.62),(.98,.02))][::-1],'sharkprint',24,cap=False,uv=uvh,phase=12)
  b.lathe([(1.0,2.30),(1.075,2.34),(1.10,2.44),(1.09,2.60),(1.04,2.66),(.98,2.60)],['coral','cream','coral','coral','coral'],24,cap=False)
  for s in(1,-1):
   L=[(1.62,.50,.58),(1.36,.52,.62),(1.0,.49,.63),(.80,.47,.66)] if s>0 else [(1.62,-.50,.56),(1.36,-.58,.55),(1.0,-.70,.48),(.58,-.90,.62)];ws=['hips']*4 if s>0 else ['hips',{'hips':.6,'leg':.4},'leg','leg']
   b.loft([((x,0,z),X*r,Y*r*(1 if s>0 else .74)) for z,x,r in L],'sharkprint',16,cap=False,uv=lambda u,v:(.04+.46*u+(.48 if s>0 else 0),.62-.42*v),ws=ws,phase=8);z,x,r=L[-1];b.bone='hips' if s>0 else 'leg'
   with b.at((x,0,z-.01)):b.tube([V((r*1.02*cos(tau*i/16),r*(1 if s>0 else .74)*1.02*sin(tau*i/16),0)) for i in range(16)],.05,'coral',5,up=Z,closed=True)
   if s<0:b.lathe([(r*.98,z+.02),(.0,z+.30)],'navy',12,T((x,0,0),s=(1,.74,1)),cap=False)
   b.bone='hips'
 # face: the ride's owner, very proud
 fy=lambda x,z:-(sqrt(max(.05,(radius(z)*1.13)**2-x*x))+.12)
 for s in(-1,1):
  b.bone='eyes';c=V((s*.80,fy(s*.80,7.75)+.05,7.78));rr=(.80,.88) if s<0 else (.70,.77);b.eye(c,rr,(s*.30,-1,-.16),look=(.13,.02),art='eyemad',n=18,flat=.55)
  b.bone='brows';z=8.78 if s<0 else 8.62;b.tube([(s*x,fy(s*x,z)-.34,z+h) for x,h in((.18,-.30),(.60,.04),(1.1,.18),(1.55,.0))],[(.12,.15),(.17,.23),(.15,.20),(.04,.04)],'navy',7,up=Z,sm=2,ends=True)
 b.bone='face';patch(b,lambda u:((u-.5)*3.3,6.72+.46*(2*u-1)**2),lambda u:((u-.5)*3.1,6.62-1.35*(1-(2*u-1)**2)**.62),fy,'chomp',16,6,depth=.08,side='navy')
 # the striped canopy with its lights, and a fin on top where a flag should be
 b.bone='canopy';n=16
 b.lathe([(4.35,H+.18),(3.2,H+.95),(1.6,H+1.75),(.42,H+2.35),(0,H+2.40)],lambda i,j:('coral','cream')[(j//2)%2],n*2);b.lathe([(4.28,H+.20),(3.1,H+.55),(0,H+.9)],'navy',n*2,cap=False)
 for i in range(n):
  t=tau*(i+.5)/n;o=V((sin(t),-cos(t),0));u=V((cos(t),sin(t),0));p=o*4.33+Z*(H+.20);b.prism([(-.84,.10),(.84,.10),(.84,-.12),(.50,-.44),(0,-.58),(-.50,-.44),(-.84,-.12)],.10,('cream','coral')[i%2],'gold',.02,frame(u,Z,u.cross(Z),p))
  bulb(b,p+o*.10+Z*.12,.12,'glowgold' if i%2 else 'glowwhite')
 b.prism([(-.75,0),(-.42,.66),(.10,1.32),(.62,1.62),(.70,1.45),(.56,1.0),(.62,.52),(.85,0)],.24,'shark','sharkdk',.07,SIDE((0,0,H+2.25)));[b.disc((s*.125,.18,H+2.80),(s,0,0),.30,'five',14) for s in(-1,1)]
 # eight swings: life rings on two ropes
 for i in range(SEATS):
  a,h,o,p=seat(i);u=V((cos(a),sin(a),0));nm='seat_%d'%(i+1);b.bone=nm;up_=(h-p).normalized();F=Matrix.Translation(p)@Matrix((u.cross(up_),u,up_)).transposed().to_4x4()   # nose the way the ride turns, back towards the rope
  if i in KIND:
   kd,sk_,dk,bl,q=KIND[i]
   with b.on(F@Matrix.Scale(1.36*q,4)):
    shark(b,kd,nm,'tail_%d'%(i+1),'jaw' if kd=='chomp' else None,sk_,dk,bl);b.bone=nm;b.ring((0,0,0),(.56,.55),.13,lambda i,j:'orange' if (i//3)%2 else 'cream',18,6,M=frame(X,Z,-Y,(0,.02,.05)))
    ends=[b.M@V((s*.60,.02,.10)) for s in(-1,1)]
  else:
   with b.on(F):b.ring((0,0,0),(.62,.62),.16,lambda i,j:'orange' if (i//3)%2 else 'cream',18,6,M=T((0,0,-.45)));ends=[b.M@V((s*.62,0,-.40)) for s in(-1,1)]
  M_=b.M;b.M=I4
  for e in ends:b.tube([h+(e-p)*.25,e],.045,'rope',5)
  b.ball(h,.14,'gold',7,5);b.M=M_
 b.make('Sharknado_Mesh',rig=rig,sharp=55)
 def ride(f,N=48,amt=1,swing=30):
  # the wind turns twice, the ride once. Riders swing out, bob one after another and wag their tails
  a=tau*(f-1)/N;D={};off=lambda z:V((.24*(z/H)**1.3*sin(a-z*.26),.18*(z/H)**1.3*cos(a-z*.26),0))*amt
  til=lambda z:rot('Y',degrees((off(z+.3)-off(z-.3)).x/.6))@rot('X',-degrees((off(z+.3)-off(z-.3)).y/.6));hop=.16*abs(sin(2*a))*amt
  at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+o)@M@Matrix.Translation(-V(c))
  D['root']=I4
  for k_,z in SPIN:D[k_]=at((0,0,z),til(z)@rot('Z',-720*(f-1)/N),off(z)+Z*hop)
  D['foot']=at((.70,0,0),rot('Z',-1440*(f-1)/N));D['hips']=at((0,0,3.0),til(3)@rot('Z',7*sin(2*a)),off(3)+Z*hop);D['leg']=D['hips']@at((-.65,0,2.2),rot('X',18*sin(4*a))@rot('Y',24+16*sin(2*a)))
  Fc=at((0,0,7.3),til(7.3)@rot('X',4*sin(a+1))@rot('Y',5*sin(a))@rot('Z',9*sin(a+.6)),off(7.3)+Z*hop);D['face']=Fc;D['eyes']=Fc@Matrix.Translation((.05*sin(2*a),0,.05*sin(4*a)));D['brows']=Fc@Matrix.Translation(Z*.16*sin(2*a+.5))
  C=at((0,0,H),til(H)@rot('X',3*sin(a))@rot('Z',-360*(f-1)/N),off(H)+Z*(hop+.10*sin(2*a)));D['canopy']=C
  for i in range(SEATS):
   w,h,o,p=seat(i);u=V((cos(w),sin(w),0));ph=2*a+i*1.7;nm='seat_%d'%(i+1);D[nm]=C@at(h,Matrix.Rotation(radians(-(swing-30)-9*sin(ph)),4,u)@Matrix.Rotation(radians(6*sin(ph+1)),4,o))
   if i in KIND:
    ax=(p-h).normalized();D['tail_%d'%(i+1)]=D[nm]@at(p+u*.78,Matrix.Rotation(radians((20 if i!=1 else 7)*sin(4*a+i)),4,ax))
  # one of them would like a surfer to go with the ride
  w=seat(3)[0];u=V((cos(w),sin(w),0));side=u.cross((seat(3)[1]-seat(3)[3]).normalized());c=seat(3)[3]-u*.5;D['jaw']=D['seat_4']@at(c,Matrix.Rotation(radians(20*max(0,sin(4*a))),4,side))
  return D
 clip(rig,'Sharknado_Loop',49,lambda f:move(rig,ride(f)),1)
 def change(f,out):
  t=f-1;D=ride(1+t,48,.7,keys(t,[(0,4),(14,10),(24,44),(30,30)]) if not out else keys(t,[(0,30),(10,58),(30,6)]));S0=lambda c,k,o=V((0,0,0)):Matrix.Translation(V(c)+o)@Matrix.Scale(max(.004,k),4)@Matrix.Translation(-V(c))
  if not out:
   # wind pours up from the ground, then the canopy pops open like an umbrella and the seats fly out
   w=keys(t,[(0,.03),(12,1.10),(18,.96),(24,1),(30,1)]);h=keys(t,[(0,.03),(14,1.16),(19,.95),(24,1),(30,1)]);c=keys(t,[(0,.02),(9,.05),(18,1.22),(23,.94),(28,1),(30,1)])
   B0=S0((0,0,0),w);R={n:B0@m for n,m in D.items()};lift=Z*(H*(w-1))
   R['canopy']=Matrix.Translation(lift)@S0((0,0,H),c)@D['canopy']
   for n in D:
    if n[:4] in('seat','tail') or n=='jaw' or n.startswith('catch'):R[n]=Matrix.Translation(lift)@S0((0,0,H),c)@D[n]
   for n in('hips','leg'):R[n]=S0((0,0,0),keys(t,[(0,.03),(10,.05),(20,1.12),(25,.97),(30,1)]))@D[n]
  else:
   # the wind runs out, the canopy sails down like an umbrella and everybody is let off with a hop
   w=keys(t,[(0,1),(5,1.05),(22,.02),(30,.02)]);B0=S0((0,0,0),w);R={n:B0@m for n,m in D.items()};z=keys(t,[(0,0),(6,.5),(26,-H+.1),(30,-H+.1)]);c=keys(t,[(0,1),(24,.92),(30,.01)])
   C=Matrix.Translation(Z*z)@S0((0,0,H),c);R['canopy']=C@D['canopy']
   for i in range(SEATS):
    n='seat_%d'%(i+1);wv,h,o,p=seat(i);u=max(0,min(1,(t-7)/19));A=D[n]
    m=Matrix.Translation(A.to_3x3()@o*0+(rot('Z',-360*t/48)@o).to_3d()*(5.5*u)+Z*(9.0*u-(10.5+p.z)*u*u))@A if u else C@A;c2=(m@p);k_=keys(t,[(0,1),(20,1),(28,.004)]);m=Matrix.Translation(c2)@Matrix.Scale(k_,4)@Matrix.Translation(-c2)@m
    rel=A.inverted();R[n]=m
    if i in KIND:R['tail_%d'%(i+1)]=m@rel@D['tail_%d'%(i+1)]
    if i==3:R['jaw']=m@rel@D['jaw']
   fall=keys(t,[(0,0),(8,.5),(18,-1.5),(30,-1.5)]);R['hips']=Matrix.Translation(Z*fall)@S0((0,0,3),keys(t,[(0,1),(13,1.02),(19,.004)]))@D['hips'];R['leg']=R['hips']@D['hips'].inverted()@D['leg']
  R['root']=I4;return R
 clip(rig,'Sharknado_Appear',31,lambda f:move(rig,change(f,False)),1);clip(rig,'Sharknado_Vanish',31,lambda f:move(rig,change(f,True)),1);rest(rig);return root
# ------------------------------------------------------------------ car part: the shark got into the washing machine
def shark_washer():
 root=empty('SharkWasher');h={'root':((0,0,0),None),'body':((0,0,.06),'root'),'shark':((0,-.04,.80),'body'),'jaw':((0,.10,.85),'shark'),'tail':((.27,-.02,.44),'body')};rig=armature('SharkWasher_Rig',bone_table(h),root);b=B();b.bone='root'
 b.box((.60,.60,.05),'navy',.02,T((0,0,.025)))
 for s in(-1,1):b.box((.05,.62,.035),'steel',.01,T((s*.24,0,.055)));[b.ball((s*.265,y,.055),.022,'gold',6,3) for y in(-.25,.25)]
 b.bone='body';b.box((.56,.48,.62),'cream',.055,T((0,0,.39)),2);b.box((.59,.51,.05),'coral',.02,T((0,0,.14)));b.box((.60,.52,.13),'teal',.045,T((0,0,.69)),2)
 b.disc((.19,.2625,.69),Y,.055,'knob',14,bulge=.004);[b.disc((s*.296,-.04,.42),(s,0,0),.15,'five',16) for s in(-1,1)]
 for i in range(5):bulb(b,(-.22+.075*i,.268,.70),.02,'glowgold' if i%2 else 'glowwhite')
 # soap in the porthole, shark out of the lid: head towards the player, tail out of the side
 b.ring((0,0,0),.185,.034,'chrome',22,7,M=BACK((0,.242,.40)));b.disc((0,.246,.40),Y,.165,'drum',22,bulge=.03)
 r_=random.Random(4);NK=V((0,-.04,.80));DR=V((0,cos(radians(28)),sin(radians(28))))
 for i in range(12):a=tau*i/12;b.ball((.19*cos(a),-.03+.16*sin(a),.765),r_.uniform(.045,.075),'foam',6,4)
 with b.on(Matrix.Translation(NK)@rot('X',28)@rot('Z',180)@Matrix.Scale(.37,4)@T((0,.16,0))):
  v0,f0=len(b.v),len(b.f);shark(b,'scream','shark','shark','jaw')
 ks={i for i in range(v0,len(b.v)) if (b.v[i]-NK).dot(DR)>-.10};idx=[k for k in range(len(b.f)) if k<f0 or all(i in ks for i in b.f[k])];b.f=[b.f[k] for k in idx];b.uv=[b.uv[k] for k in idx];b.mi=[b.mi[k] for k in idx]
 b.bone='tail'
 with b.on(T((.27,-.02,.44))@rot('Y',72)):
  b.lathe([(.125,-.05),(.10,.06),(.06,.17),(.048,.22)],'shark',10);b.prism([(-.08,.19),(-.24,.31),(-.29,.43),(-.21,.42),(0,.28),(.21,.42),(.29,.43),(.24,.31),(.08,.19)],.05,'shark','sharkdk',.015,BACK())
 b.bone='body'
 for i in range(8):a=tau*i/8;b.ball((.305,-.02+.135*cos(a),.44+.135*sin(a)),.04+.014*(i%3),'foam',6,4)
 b.make('SharkWasher_Mesh',rig=rig,sharp=50);b=B()     # only shown at the back of the car, where nothing holds it up. The washer stands 20 cm to the right of the middle there, the feet stay in the middle
 for s in(-1,1):b.tube([(s*.21,.16,.0),(s*.21,-.22,-.005),(.10+s*.20,-.41,.01),(.20+s*.19,-.59,.03)],.034,'gold',8,sm=2,ends=True);b.box((.10,.05,.12),'navy',.012,T((.20+s*.19,-.58,.03)));b.ball((s*.21,-.10,-.035),.022,'chrome',6,4)
 b.tube([(-.21,-.20,-.005),(.21,-.20,-.005)],.026,'navy',7);b.make('SharkWasher_HitchArms',root,sharp=50)
 at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+o)@M@Matrix.Translation(-V(c))
 def spin(f,N,go):
  a=tau*(f-1)/N;D={'root':I4}
  bd=at((0,0,.06),rot('X',4*sin(5*a)*go)@rot('Y',6*sin(3*a)*go),V((.022*sin(4*a),0,.055*abs(sin(3*a))))*go+Z*.004*sin(2*a));D['body']=bd
  ax=V((0,cos(radians(28)),sin(radians(28))));D['shark']=bd@at((0,-.04,.80),Matrix.Rotation(-tau*(f-1)/N if go else .16*sin(a),4,ax),ax*(.02+.02*sin(2*a)));D['jaw']=D['shark']@at((0,.10,.85),rot('X',(-14*sin(6*a) if go else -6-6*sin(a))))
  D['tail']=bd@at((.27,-.02,.44),rot('Y',(20 if go else 8)*sin((4 if go else 1)*a))@rot('Z',(16 if go else 6)*sin((6 if go else 2)*a+1)));return D
 clip(rig,'SharkWasher_Idle',49,lambda f:move(rig,spin(f,48,0)),2);clip(rig,'SharkWasher_Spin',25,lambda f:move(rig,spin(f,24,1)),1);rest(rig);return root
LODS={'Sharknado_Mesh':(.32,.09),'SharkWasher_Mesh':(.35,.12)}
def build_sharknado(layout=True):
 for n,fn,p in(('01 Sharknado',nado,(0,0,0)),('02 Shark in the washing machine',shark_washer,(9,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
