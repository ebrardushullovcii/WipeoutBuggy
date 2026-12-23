# Tornado drift. Drifting in circles sets off the spin cycle of a washing machine on the roof. Somebody left a red sock in the white wash,
# so the tornado is pink. It wears heart boxers, but a tornado has one leg, so the other trouser leg flaps empty.
H=6.8;RT=[(0,.62),(.12,.74),(.25,.86),(.40,1.08),(.55,1.36),(.70,1.72),(.84,2.12),(.94,2.42),(1,2.52)]
Z0=1.35
def radius(z):return interp(RT,(z-Z0)/(H-Z0))
SAW=[(0,-.10),(.18,-.075),(.42,-.01),(.64,.055),(.80,.10),(.90,.105),(.97,.02),(1,-.10)]
def helix(b,z0,z1,R,turns,starts,n,cx=0,wt=None,ph=(0,.18,.42,.64,.80,.90,.97),cu=1):
 # stacked lips that climb like soft ice cream. Turning it makes them rise
 v0,f0=len(b.v),len(b.f);b.mat='water';G=[];rows=[k+p for k in range(turns+starts) for p in ph]+[turns+starts]
 for q in rows:
  g=[]
  for j in range(n+1):
   t=j/n;s=max(0,min(1,(q-starts*t)/turns));z=z0+(z1-z0)*s;e=s*turns+starts*t;r=R(z)*(1+interp(SAW,e%1 if 0<s<1 else e%1)*(.55+.45*min(1,s*4)));a=tau*t;g.append((b.vt((cx+r*sin(a),-r*cos(a),z),wt(z) if wt else None),s,e,t))
  G.append(g)
 for A,C in zip(G,G[1:]):
  for j in range(n):
   q=[A[j],A[j+1],C[j+1],C[j]]
   if max(x[1] for x in q)-min(x[1] for x in q)<1e-6:continue
   b.fc([x[0] for x in q],'WATER',[(cu*(x[3]*starts*1.0+x[2]*.13),x[2]-floor(min(y[2] for y in q)+1e-4)) for x in q])
 b.close(v0,f0);b.mat='paint'
def lerpw(z,L):
 # blend between the bones stacked along the funnel
 for (a,za),(c,zc) in zip(L,L[1:]):
  if z<=zc:t=smoothstep(za,zc,z);return {a:1-t,c:t} if 0<t<1 else {a:1} if t<=0 else {c:1}
 return {L[-1][0]:1}
SPIN=[('wind_1',1.6),('wind_2',3.1),('wind_3',4.7),('wind_4',6.4)]
def tornado():
 root=empty('Tornado')
 bones={'root':((0,0,0),(0,0,.5),None),'foot':((.44,0,.05),(.44,0,.6),'root'),'hips':((0,0,1.9),(0,0,2.3),'root'),'leg':((-.40,0,1.35),(-.8,0,.7),'hips')}
 for k,z in SPIN:bones[k]=((0,0,z),(0,0,z+.5),'root')
 bones.update({'face':((0,0,4.6),(0,-.6,4.6),'root'),'eye.L':((.52,-1.5,5.0),(.52,-1.9,5.0),'face'),'eye.R':((-.52,-1.5,5.0),(-.52,-1.9,5.0),'face'),'brow.L':((.55,-1.9,5.55),(.9,-1.9,5.55),'face'),'brow.R':((-.55,-1.9,5.55),(-.9,-1.9,5.55),'face'),
  'tongue':((.30,-1.35,3.75),(.8,-1.6,3.5),'face'),'tongue_tip':((.8,-1.62,3.5),(1.3,-1.6,3.55),'tongue'),'sock':((-1.55,-1.18,6.35),(-1.55,-1.18,7.2),'root'),'sock_tip':((-1.75,-1.18,7.6),(-2.6,-1.18,7.45),'sock'),
  'laundry_1':((0,0,5.4),(0,0,5.9),'root'),'laundry_2':((0,0,3.2),(0,0,3.7),'root'),'suds':((0,0,.1),(0,0,.5),'root')})
 for i,(a,r,z) in enumerate(((40,2.35,3.0),(160,2.75,4.4),(280,3.0,5.9))):bones['catch_%d'%(i+1)]=((r*sin(radians(a)),-r*cos(radians(a)),z),(r*sin(radians(a)),-r*cos(radians(a)),z+.5),'root')
 rig=armature('Tornado_Rig',bones,root);b=B()
 helix(b,Z0,H,radius,5,2,34,wt=lambda z:lerpw(z,SPIN))
 # inside of the funnel, seen from the build camera
 v0,f0=len(b.v),len(b.f);b.mat='water';G=[];n=30
 for i in range(7):
  s=i/6;z=H-.02-1.9*s**1.2;r=2.42*(1-s)**.8+.02;G.append([b.vt((r*sin(tau*j/n),-r*cos(tau*j/n),z),lerpw(z,SPIN)) for j in range(n)])
 for i in range(6):
  for j in range(n):k=(j+1)%n;b.fc([G[i][j],G[i][k],G[i+1][k],G[i+1][j]],'WATER',[(2*(j/n+i*.09),.80-.13*i),(2*((j+1)/n+i*.09),.80-.13*i),(2*((j+1)/n+(i+1)*.09),.80-.13*(i+1)),(2*(j/n+(i+1)*.09),.80-.13*(i+1))])
 b.close(v0,f0,Z);b.mat='paint'
 # torn wisps that leave the rim and the shoulders
 for i,(a0,z,r,l,w,k) in enumerate(((10,6.62,2.45,95,.30,1.32),(125,6.45,2.42,85,.26,1.25),(235,6.66,2.45,105,.30,1.34),(320,5.1,1.75,70,.20,1.30),(150,4.3,1.42,75,.18,1.34),(60,3.2,1.1,70,.15,1.36))):
  P=[];q=[]
  for j in range(9):t=j/8;a=radians(a0+l*t);rr=r*(1+(k-1)*t**1.3);P.append((rr*sin(a),-rr*cos(a),z+.45*t*w/.3));q.append((w*.42*sin(pi*(.12+.88*t))**.7+.002,w*sin(pi*(.12+.88*t))**.7+.004))
  q[-1]=(0,0);wt=lerpw(z,SPIN);b.tube(P,q,'pinklt' if i%2 else 'foam',8,up=Z,ws=[wt]*9)
 # one leg, in one trouser leg
 b.bone='foot';helix(b,.04,1.75,lambda z:.12+.36*min(1,z/1.3)**.8,3,2,20,cx=.44,cu=1)
 b.bone='suds'
 for i in range(15):
  a=tau*i/15;r=.70+.24*sin(i*2.7);q=.15+.09*abs(sin(i*1.9));b.ball((.44+r*sin(a),-r*cos(a),q*.62),(q*1.15,q*1.15,q),'foam',8,5)
 for i in range(4):
  a0=90*i+20;P=[];q=[]
  for j in range(7):t=j/6;a=radians(a0+80*t);rr=.62+.75*t;P.append((.44+rr*sin(a),-rr*cos(a),.12+.30*t*t));q.append((.05+.05*sin(pi*t),.02+.13*sin(pi*min(1,.15+t))))
  q[-1]=(0,0);b.tube(P,q,'pinklt',6,up=Z)
 # boxers
 b.bone='hips';uvh=lambda u,v:(min(1,max(0,u)),.30+.66*v)
 b.loft([((0,0,z),X*r,Y*r*.94) for z,r in((2.42,1.02),(2.30,1.10),(2.0,1.20),(1.66,1.24),(1.36,1.16),(1.14,.96),(1.02,.62),(.98,.02))][::-1],'hearts',28,cap=False,uv=uvh,phase=14,ring=lambda i,a,d:(a,d))
 b.lathe([(1.0,2.30),(1.075,2.34),(1.10,2.44),(1.09,2.60),(1.04,2.66),(.98,2.60)],['coral','cream','coral','coral','coral'],28,cap=False)
 for s in(1,-1):
  # full leg on the wind's side, limp one on the other
  W='hips' if s>0 else None;L=[(1.62,.50,.58),(1.36,.52,.62),(1.12,.50,.62),(.92,.48,.64),(.80,.47,.66)] if s>0 else [(1.62,-.50,.56),(1.36,-.58,.55),(1.08,-.68,.48),(.80,-.80,.50),(.58,-.90,.62)]
  ws=['hips']*5 if s>0 else ['hips',{'hips':.6,'leg':.4},'leg','leg','leg']
  b.loft([((x,0,z),X*r,Y*r*(1 if s>0 else .74)) for z,x,r in L],'hearts',20,cap=False,uv=lambda u,v:(.04+.46*u+(.48 if s>0 else 0),.62-.42*v),ws=ws,phase=10)
  z,x,r=L[-1];b.bone='hips' if s>0 else 'leg'
  with b.at((x,0,z-.01)):b.tube([V((r*1.02*cos(tau*i/20),r*(1 if s>0 else .74)*1.02*sin(tau*i/20),0)) for i in range(20)],.045,'coral',6,up=Z,closed=True)
  if s<0:b.bone='leg';b.lathe([(r*.98,z+.02),(.0,z+.30)],'maroon',16,T((x,0,0),s=(1,.74,1)),cap=False)
  b.bone='hips'
 b.prism([(-.09,-.34),(.09,-.34),(.09,.34),(-.09,.34)],.05,'cream','coral',.015,FRONT((0,-1.15,1.75))@T(r=(-4,0,0)))
 for z in(1.60,1.88):b.lathe([(.055,0),(.05,.03),(0,.035)],'coral',10,aim((0,-1.18,z),-Y))
 # face, floating in front of the turning wind
 fy=lambda x,z:-(sqrt(max(.05,(radius(z)*1.13)**2-x*x))+.10)
 for s in(-1,1):
  b.bone='eye.L' if s>0 else 'eye.R';c=V((s*.50,fy(s*.50,5.0)+.02,5.02));d=(s*.30,-1,-.12);rr=(.50,.56) if s<0 else (.43,.48)
  b.eye(c,rr,d,look=(.15,.0),art='eyemad',n=18,flat=.55)
  b.bone='brow.L' if s>0 else 'brow.R';z=5.62 if s<0 else 5.52
  P=[(s*x,fy(s*x,z)-.22,z+h) for x,h in((.12,-.20),(.38,.02),(.70,.12),(1.0,.0))];b.tube(P,[(.08,.10),(.11,.15),(.10,.13),(.03,.03)],'maroon',8,up=Z,sm=2,ends=True)
 b.bone='face'
 patch(b,lambda u:((u-.5)*2.0,4.32+.30*(2*u-1)**2),lambda u:((u-.5)*1.86,4.24-.86*(1-(2*u-1)**2)**.62),fy,'grin',16,6,depth=.055,side='maroon')
 for s in(-1,1):b.ball((s*1.06,fy(s*1.06,4.72)+.02,4.70),(.15,.10,.17),'pinkdk',8,5)
 y=lambda x,z:fy(x,z)-.08
 P=[(.34,y(.34,3.86)+.12,3.86),(.55,y(.55,3.60)-.04,3.62),(.86,-1.28,3.42),(1.22,-1.02,3.46),(1.52,-.74,3.62)]
 b.tube(P,[(.16,.05),(.24,.07),(.27,.07),(.25,.065),(.14,.05)],'tongue',10,up=V((.4,-.2,1)),sm=2,ends=True,ws=['tongue',{'tongue':.8,'tongue_tip':.2},{'tongue':.35,'tongue_tip':.65},'tongue_tip','tongue_tip'])
 # the guilty red sock, stuck on the rim
 v0=len(b.v);O=[(-.27,0),(.27,0),(.28,.55),(.30,.95),(.42,1.22),(.36,1.52),(.06,1.70),(-.45,1.66),(-1.0,1.48),(-1.40,1.16),(-1.42,.86),(-1.18,.72),(-.84,.86),(-.50,.90),(-.31,.74),(-.27,.40)]
 O=[(p.x,p.y) for p in catmull([(x,z,0) for x,z in O[2:]],2)];O=[(-.27,0),(.27,0)]+O;SK=FRONT((-1.55,-1.18,6.35))@T(r=(0,0,-6))
 b.bone='sock';b.prism(O,.34,'red','red',.07,SK)
 b.prism([(p.x,p.y) for p in catmull([(.16,1.02,0),(.34,1.02,0),(.475,1.22,0),(.40,1.58,0),(.16,1.71,0),(.02,1.50,0)],2,True)],.37,'cream','cream',.08,SK)
 b.prism([(p.x,p.y) for p in catmull([(-.96,1.50,0),(-1.22,1.38,0),(-1.46,1.16,0),(-1.48,.84,0),(-1.20,.68,0),(-1.04,.76,0),(-1.08,1.10,0)],2,True)],.37,'cream','cream',.08,SK)
 for z in(.10,.26,.42):b.box((.62,.40,.10),'cream' if z!=.26 else 'coral',.045,SK@T((.005,z,0),(90,0,0)))
 S_=SK.inverted()
 for i in range(v0,len(b.v)):
  q=S_@b.v[i];t=smoothstep(.2,-.75,q.x);b.w[i]={'sock':1-t,'sock_tip':t} if q.y>.6 else {'sock':1}
 # laundry on its way round
 def shirt():
  v0=len(b.v);P=[(-.42,.62),(-.62,.60),(-1.18,.20),(-.94,-.12),(-.60,.12),(-.62,-.78),(.62,-.78),(.60,.12),(.94,-.12),(1.18,.20),(.62,.60),(.42,.62),(.16,.46),(-.16,.46)]
  b.prism(P,.13,'shirt','teal',.04,FRONT(),art=('shirt',-1.2,-.8,1.2,.64));b.box((.05,.03,1.1),'cream',.01,T((0,-.08,-.16)));[b.ball((0,-.10,z),.035,'yellow',6,3) for z in(.2,-.1,-.4)]
  for s in(-1,1):b.prism([(s*.02,.44),(s*.42,.62),(s*.34,.30)],.06,'yellow','yellow',.015,FRONT((0,-.09,0)))
  return v0
 def sockk(s=1):
  v0=len(b.v);b.tube([(0,0,.55),(0,0,.15),(.04,0,-.18),(.26,0,-.36),(.56,0,-.38)],[(.17,.12),(.17,.12),(.19,.13),(.17,.12),(.13,.10)],'sock',10,sm=2,ends=True,uv=lambda u,v:(u,v));b.ring((0,0,.55),(.17,.125),.04,'coral',12,5);return v0
 def flop():
  v0=len(b.v);o=[(.17*sin(t)*(1.12 if cos(t)>0 else .92),.42*cos(t)) for t in(tau*i/16 for i in range(16))];b.prism(o,.09,'yellow','coral',.02,FRONT())
  for s in(-1,1):b.tube([(0,-.06,.22),(s*.10,-.13,.10),(s*.16,-.05,-.04)],.03,'teal',6,sm=2)
  return v0
 def peg():
  v0=len(b.v)
  for s in(-1,1):b.box((.07,.10,.62),'bamboo',.02,T((s*.055,0,0),(0,s*4,0)))
  b.ring((0,0,.06),.10,.02,'chrome',10,4,M=T((0,0,.06),(90,0,0)));return v0
 def place(f,a,r,z,rot,k=1):
  with b.at((0,0,0),rot,k):v0=f()
  wrap(b,v0,r,z,a)
 b.bone='laundry_1';place(shirt,215,2.95,5.55,(0,-14,0),.98);place(peg,330,2.85,5.0,(0,40,0),1);place(sockk,95,2.7,4.7,(0,60,0),1.1)
 b.bone='laundry_2';place(sockk,250,2.0,3.35,(0,-35,0),1.0);place(flop,70,1.95,3.0,(0,30,0),1.1);place(peg,150,2.1,3.8,(0,-30,0),.9)
 for i in range(9):
  a=i*2.4;z=2.9+.33*i;r=radius(z)*1.34;q=.07+.05*((i*5)%3);b.bone='laundry_1' if z>4.2 else 'laundry_2';b.ball((r*sin(a),-r*cos(a),z),q,'foam',7,4)
 m=b.make('Tornado_Mesh',None,rig=rig,sharp=60)
 def sway(f,N=48,amt=1):
  # shared motion: bend, lean, turn. One sway per loop, two turns of the wind
  a=tau*(f-1)/N;D={};off=lambda z:V((.13*(z/H)**1.2*z*.35*sin(a-z*.42),.10*(z/H)**1.2*z*.30*cos(a-z*.42),0))*amt
  til=lambda z:E3(degrees(-(off(z+.2)-off(z-.2)).y/.4),degrees((off(z+.2)-off(z-.2)).x/.4),0)
  spin=720*(f-1)/N;hop=.10*abs(sin(a*2))*amt
  for k,z in SPIN:D[k]=about((0,0,z),til(z)@E3(0,0,spin),off(z)+Z*hop)
  D['foot']=about((.44,0,0),E3(0,0,spin*2),(0,0,0));D['suds']=about((.44,0,0),E3(0,0,spin/2),(0,0,0))
  D['hips']=about((0,0,1.9),til(1.9)@E3(0,0,7*sin(a*2)),off(1.9)+Z*hop);D['leg']=D['hips']@about((-.40,0,1.35),E3(18*sin(a*4),24+16*sin(a*2),0))
  F=about((0,0,4.6),til(4.6)@E3(4*sin(a+1),5*sin(a),9*sin(a+.6)),off(4.6)+Z*hop);D['face']=F
  for s,k in((1,'eye.L'),(-1,'eye.R')):
   c=V((s*.50,fy(s*.5,5.0),5.02));ax=V((s*.30,-1,-.12)).normalized();D[k]=F@about(c,Matrix.Rotation(s*2*a,3,ax),k=1+.05*sin(4*a+s))
  D['brow.L']=F@about((.5,-1.8,5.5),E3(0,-5*sin(2*a),0),Z*.07*sin(2*a+.5));D['brow.R']=F@about((-.5,-1.8,5.6),E3(0,-6*sin(2*a+1),0),Z*.09*sin(2*a+2))
  D['tongue']=F@about((.34,-1.5,3.86),E3(6*sin(4*a),10*sin(4*a),6*sin(4*a+1)));D['tongue_tip']=D['tongue']@about((.86,-1.28,3.42),E3(0,20*sin(4*a-1),12*sin(4*a)))
  D['sock']=about((-1.45,-1.15,6.5),til(6.4)@E3(8*sin(3*a),9*sin(2*a),0),off(6.6)+Z*hop);D['sock_tip']=D['sock']@about((-1.75,-1.18,7.6),E3(0,-12+20*sin(4*a-.8),12*sin(4*a)))
  D['laundry_1']=about((0,0,5.4),til(5.4)@E3(5*sin(a),0,spin/2),off(5.4)+Z*(.18*sin(a)+hop));D['laundry_2']=about((0,0,3.3),til(3.3)@E3(0,6*sin(a),spin),off(3.3)+Z*(.15*sin(a+2)))
  for i,(ca,r,z) in enumerate(((40,2.35,3.0),(160,2.75,4.4),(280,3.0,5.9))):
   g=D['laundry_2' if i==0 else 'laundry_1'];D['catch_%d'%(i+1)]=g@Matrix.Translation(Z*.25*sin(2*a+i*2))
  return D
 absclip(rig,'Tornado_Loop',49,sway)
 def grow(f,out=False):
  # in: pours up from the ground, overshoots, then yanks its shorts up. out: winds down and drops them
  t=f-1;D=sway(1+t,48,.6);q={}
  if not out:
   S=[(0,.05,.05),(8,.55,.5),(14,1.12,1.0),(19,.95,1.0),(24,1,1)];k,w=ease([(a,b_,c) for a,b_,c in S],t);shorts=ease([(0,.05),(9,.3),(13,.62),(17,1.12),(21,.97),(24,1)],t);drop=ease([(0,-.0),(10,-.15),(14,-.95),(18,.12),(24,0)],t)
  else:
   k,w=ease([(0,1,1),(4,1.08,1),(18,.03,.03),(30,.03,.03)],t);shorts=ease([(0,1),(6,1.05),(30,1)],t);drop=ease([(0,0),(7,.45),(12,.35),(17,-.50),(19,-.42),(21,-.52),(30,-.52)],t)
  base=about((.0,0,0),k=max(.03,k))
  for n in D:D[n]=base@D[n]
  D['hips']=about((0,0,0),k=max(.03,shorts))@about((0,0,1.9),E3(0,0,0 if not out else 8*sin(t*.7)*max(0,1-t/20)),Z*drop);D['leg']=D['hips']@about((-.40,0,1.35),E3(10*sin(t),24 if not out else ease([(0,24),(8,60),(17,10),(30,14)],t),0))
  if out:
   fall=ease([(0,0),(10,.6),(20,-6.45),(30,-6.45)],t);D['sock']=about((-1.45,-1.15,6.5),E3(0,ease([(0,0),(10,40),(20,118),(30,118)],t),0),(ease([(0,0),(20,.9),(30,.9)],t),0,fall));D['sock_tip']=D['sock']
  D['root']=I4;return D
 absclip(rig,'Tornado_Appear',25,grow);absclip(rig,'Tornado_Vanish',31,lambda f:grow(f,True))
 return root
# ------------------------------------------------------------------ the washing machine
def washer():
 cb=empty('Washer');cb['socket']='roof, middle';b=B()
 b.box((.60,.60,.05),'navy',.02,T((0,0,.025)))
 for s in(-1,1):b.box((.05,.62,.035),'steel',.01,T((s*.24,0,.055)));[b.ball((s*.265,y,.055),.022,'gold',6,3) for y in(-.25,.25)]
 b.make('Washer_Base',cb)
 body=empty('Washer_Body',cb,(0,0,.06));b=B()
 # door side is +Y, towards the player's camera
 b.box((.54,.50,.60),'cream',.055,T((0,0,.34)),3);b.box((.55,.51,.05),'coral',.02,T((0,0,.115)));b.box((.56,.52,.15),'teal',.045,T((0,0,.625)),3)
 for x in(-.2,.2):
  for y in(-.18,.18):b.lathe([(.045,0),(.05,.02),(.035,.06)],'rubber',10,T((x,y,-.005)))
 b.disc((.145,.2625,.625),Y,.092,'knob',22,bulge=.004);b.ring((0,0,0),.095,.012,'chrome',20,5,M=BACK((.145,.262,.625)))
 b.box((.24,.03,.10),'cream',.015,T((-.12,.262,.625),(8,0,0)));b.box((.14,.02,.025),'navy',.006,T((-.12,.280,.635)))
 for i,z in enumerate((0,1,2,3)):b.ball((-.21+.055*i,.285+.01*(i%2),.675+.012*(i%2)),.036+.01*(i%2),'foam',10,6)
 b.ring((0,0,0),.195,.034,'chrome',26,8,M=BACK((0,.255,.335)));b.ring((0,0,0),.165,.022,'navy',24,6,M=BACK((0,.262,.335)))
 b.disc((-.281,-.02,.36),-X,.15,'five',20);b.disc((.281,-.02,.36),X,.15,'five',20);b.lathe([(.158,0),(.158,.012)],'navy',20,aim((-.262,-.02,.36),-X));b.lathe([(.158,0),(.158,.012)],'navy',20,aim((.262,-.02,.36),X))
 # drain hose
 b.tube([(.16,-.24,.55),(.20,-.31,.50),(.10,-.33,.30),(-.12,-.33,.26),(-.20,-.30,.12),(-.24,-.24,.04)],.032,'grey',8,sm=3)
 b.make('Washer_Case',body)
 b=B();b.disc((0,0,0),Y,.158,'drum',26,bulge=.045);d=b.make('Washer_Drum',body);d.location=(0,.250,.335)
 b=B();b.lathe([(.045,0),(.05,.012),(.046,.034),(.02,.04)],'red',14,T((0,0,0),(-90,0,0)));b.box((.016,.012,.07),'cream',.004,T((0,.038,.018)));k=b.make('Washer_Knob',body);k.location=(.145,.266,.625)
 # a sock that nearly got away
 b=B();b.tube([(0,0,0),(.0,.07,-.02),(.01,.11,-.11),(.02,.10,-.22),(.07,.10,-.29),(.15,.10,-.30)],[(.05,.03),(.05,.035),(.052,.036),(.055,.04),(.05,.036),(.038,.03)],['red','red','red','cream','cream'],10,sm=2,ends=True);s_=b.make('Washer_Sock',body);s_.location=(-.115,.255,.25)
 parts=[body,d,k,s_]
 for o in parts:o.rotation_mode='XYZ'
 def reset():
  body.location=(0,0,.06);body.rotation_euler=(0,0,0);body.scale=(1,1,1);d.rotation_euler=(0,0,0);k.rotation_euler=(0,0,0);s_.rotation_euler=(0,0,0)
 def idle(f):
  a=tau*(f-1)/48;reset();d.rotation_euler.y=radians(24)*sin(a);k.rotation_euler.y=radians(46);s_.rotation_euler=(radians(5*sin(a)),radians(6*sin(a)),0);body.location.z=.06+.004*sin(2*a)
 def spin(f):
  # the unbalanced load: it walks, hops and bangs against its base
  a=tau*(f-1)/24;reset();body.location=(.028*sin(4*a),.02*cos(6*a),.06+.075*abs(sin(3*a))+.012*sin(8*a));body.rotation_euler=(radians(5*sin(5*a)),radians(7*sin(3*a)),radians(5*sin(4*a)));q=.05*cos(6*a);body.scale=(1+q,1+q,1-q)
  d.rotation_euler.y=-2*a;k.rotation_euler.y=radians(-74+9*sin(8*a));s_.rotation_euler=(radians(30+16*sin(5*a)),radians(34*sin(4*a)),0)
 clip(parts,'Washer_Spin',25,spin,1);clip(parts,'Washer_Idle',49,idle,2);linear('Washer_Spin');reset();shrink(cb,.88);return cb
SPOTS={'Washer':[((0,.28,2.18),0,'Roof, middle'),((.33,.04,.96),180,'Passenger seat')]}
def build():
 collection('Tornado drift');a=tornado();c=washer();return [a,c]
INSPECT={'Washer':(4.6,0,0)}
FILE='tornado-drift';ICON=('Tornado','Tornado_Loop',5,14,8);LOOPS=('Tornado_Loop','Washer_Idle','Washer_Spin');LIMIT={'Tornado_Mesh':13000}
def icon_scene():
 # a stockier cut-out of the same model, without loose laundry over its eyes, so the face still reads at 64 pixels
 r=bpy.data.objects['Tornado'];play('Tornado_Loop');bpy.context.scene.frame_set(4);o=bpy.data.objects['Tornado_Mesh'];names={g.index for g in o.vertex_groups if g.name.startswith('laundry')};drop={v.index for v in o.data.vertices if any(g.group in names and g.weight>.5 for g in v.groups)}
 me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in drop],context='VERTS')
 Zs=[(0,0),(2.5,1.75),(3.2,2.0),(5.9,4.7),(8.4,6.5)]
 for v in bm.verts:v.co.z=interp(Zs,v.co.z);v.co.x*=1.1
 bm.to_mesh(me);n=bpy.data.objects.new('icon',me);COL.objects.link(n);show([n]);return [n],10,8
