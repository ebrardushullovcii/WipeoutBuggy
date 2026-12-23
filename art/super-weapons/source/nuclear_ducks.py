# Nuclear ducks: bath bombs. A giant duck in a shower cap floats in inside a soap bubble with its own bath plug in its beak.
# It pulls the plug, swells up, and becomes an even bigger duck made of foam.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))
def ev(k):return Matrix.Scale(max(.002,k),4)
# ------------------------------------------------------------------ the duck, 3 m tall, sitting on its origin
def duck():
 root=empty('BathDuck');BL=2.45
 bn={'root':((0,0,0),None),'body':((0,0,.55),'root'),'head':((0,-.55,1.55),'body'),'cap':((0,-.50,2.35),'head'),'eye_L':((.37,-1.32,2.02),'head'),'eye_R':((-.37,-1.32,2.02),'head'),'wing_L':((1.02,-.30,1.05),'body'),'wing_R':((-1.02,-.30,1.05),'body'),'plug':((0,-1.98,1.55),'head'),'bubble':((0,0,1.55),'root')}
 rig=armature('BathDuck_Rig',bone_table(bn),root);b=B()
 b.bone='body';SEC=[(-1.45,0,0,0,1.02),(-1.38,.48,.36,.42,.98),(-1.08,.92,.60,.70,.90),(-.48,1.20,.70,.82,.86),(.20,1.26,.68,.84,.86),(.80,1.05,.62,.70,.88),(1.24,.66,.47,.42,1.02),(1.60,.30,.32,.22,1.32),(1.82,0,0,0,1.62)]
 b.loft([((0,y,z),X*a,Z) for y,a,t,d,z in SEC],'duck',18,ring=lambda i,a,d:(a,d*(SEC[i][2] if d>0 else SEC[i][3])))
 # moulded seam and an air valve, it is a pool toy after all
 b.tube([(1.27*sin(t)*(1 if cos(t)>0 else .98),-1.42*cos(t) if cos(t)>0 else -1.28*cos(t),.90+.12*max(0,-cos(t))) for t in [tau*i/26 for i in range(26)]],.035,'yellow',5,closed=True)
 b.lathe([(.16,-.03),(.16,.05),(.09,.07),(.08,.17),(.11,.19),(.0,.21)],['cream','cream','coral','coral','coral'],12,aim((.62,.98,1.16),(.5,.7,.6)))
 for s in(-1,1):b.disc((s*1.22,.42,.98),(s,.22,.22),.30,'five',16)
 b.bone='head';b.ball((0,-.62,1.98),(.90,.88,.84),'duck',18,11)
 for s in(-1,1):
  b.ball((s*.66,-1.10,1.70),(.30,.26,.25),'pink',10,7)
  b.bone='eye_L' if s>0 else 'eye_R';c=V((s*.37,-1.32,2.06));d=(s*.26,-1,.10);b.eye(c,(.30,.35),d,look=(-.11*s,-.02),art='eye',n=18,flat=.6);b.bone='head'
  b.tube([(s*.16,-1.53,2.44),(s*.40,-1.52,2.55),(s*.66,-1.34,2.46)],[(.03,.05),(.05,.07),(.02,.03)],'brown',6,sm=2,ends=True)
 b.tube([(0,-1.34,1.70),(0,-1.62,1.70),(0,-1.92,1.63),(0,-2.02,1.60)],[(.40,.14),(.50,.13),(.38,.09),(.10,.03)],'beak',12,up=Z,sm=2);b.tube([(0,-1.34,1.52),(0,-1.60,1.49),(0,-1.80,1.48)],[(.32,.10),(.34,.09),(.08,.03)],'orange',10,up=Z)
 # shower cap: elastic, polka dots, a puffy crown
 b.bone='cap'
 with b.on(T((0,-.52,2.32),(-15,0,0))):
  b.ball((0,0,.04),(.96,.95,.70),'dotmint',22,9,z0=.5,uv=lambda u,v:((u*2)%1.0 if (u*2)%1.0 or u==0 else 1,v));b.tube([((.93+.05*(i%2))*cos(tau*i/30),(.92+.05*(i%2))*sin(tau*i/30),.02+.03*(i%2)) for i in range(30)],.085,'cream',6,closed=True);b.tube([(-.30,-.92,.12),(-.12,-1.0,.17),(0,-.99,.13),(.12,-1.0,.17),(.30,-.92,.12)],[(.05,.10),(.07,.15),(.05,.05),(.07,.15),(.05,.10)],'coral',7,ends=True)
 for s in(-1,1):
  b.bone='wing_L' if s>0 else 'wing_R';b.tube([(s*1.04,-.62,1.02),(s*1.32,.05,1.12),(s*1.28,.66,1.20),(s*1.14,1.08,1.48)],[(.18,.28),(.24,.44),(.18,.32),0],'yellow',8,sm=2)
 # the plug hangs from its beak on a chain, like the pin of something worse
 b.bone='plug'
 for i in range(5):b.ring((0,0,0),(.075,.10),.022,'chrome',8,4,M=T((0,-1.99,1.50-.155*i),(90,0,90*(i%2))))
 b.lathe([(.0,-.30),(.19,-.30),(.23,-.14),(.27,-.12),(.27,-.03),(.10,.0),(.07,.05),(0,.06)],['rubber','rubber','coral','coral','rubber','chrome','chrome'],16,T((0,-1.99,.76)))
 b.make('BathDuck_Mesh',rig=rig,sharp=55)
 # the bubble that carries it. A mesh of its own, because it is see-through
 b=B();b.bone='bubble';b.mat='glass';C_=V((0,-.15,1.55));b.ball(C_,BL,'film',26,15,uv=lambda u,v:(u,v));b.mat='paint'
 def stroke(q,w,sw):
  p=catmull([P(*x) for x in q],4);n=len(p);k=len(b.v)
  for i,u in enumerate(p):e=(p[min(i+1,n-1)]-p[max(i-1,0)]).normalized();t=i/(n-1);ww=w*1.45*sin(pi*min(1,max(0,.06+.9*t)))**.6;sd=e.cross(u);b.vt(C_+(u*1.004+sd*ww/BL)*BL);b.vt(C_+(u*1.004-sd*ww/BL)*BL)
  f0=len(b.f)
  for i in range(n-1):b.fc([k+2*i,k+2*i+1,k+2*i+3,k+2*i+2],sw)
  b.close(k,f0,P(*q[len(q)//2]))
 for q,w,sw in(([(-68,18),(-58,42),(-34,60),(0,68)],.11,'white'),([(-74,-4),(-73,4)],.09,'white'),([(62,-38),(44,-52),(16,-60)],.07,'white'),([(150,20),(176,40),(210,52)],.10,'white'),([(75,20),(64,44),(36,62)],.045,'pink'),([(82,12),(73,38),(46,59)],.035,'yellow'),([(-80,-22),(-62,-44),(-30,-60)],.05,'aqua'),([(120,-25),(150,-48),(190,-56)],.05,'aqua')):stroke(q,w,sw)
 b.make('BathDuck_Bubble',rig=rig,sharp=180)
 def base(f,N=48,amt=1):
  a=tau*(f-1)/N;D={'root':I4};bd=at((0,0,1.4),rot('X',7*sin(a)*amt)@rot('Y',9*sin(a+1.2)*amt)@rot('Z',8*sin(a)*amt),Z*.10*sin(2*a)*amt);D['body']=bd;hd=bd@at((0,-.55,1.55),rot('Z',16*sin(a+.4)*amt)@rot('Y',6*sin(2*a)*amt));D['head']=hd;D['cap']=hd@at((0,-.50,2.35),rot('X',3*sin(2*a+1)*amt));D['plug']=hd@at((0,-1.98,1.55),rot('Y',18*sin(2*a-.8)*amt)@rot('X',10*sin(a)*amt))
  for s_,k in((1,'L'),(-1,'R')):D['wing_'+k]=bd@at((s_*1.02,-.30,1.05),rot('Y',-s_*(14+12*sin(3*a)*amt)));D['eye_'+k]=hd
  return D
 def floaty(f):a=tau*(f-1)/48;D=base(f);D['bubble']=at((0,0,1.55),rot('Z',14*sin(a))@rot('Y',6*sin(a)),Z*.06*sin(2*a));return D
 clip(rig,'Duck_Float',49,lambda f:move(rig,floaty(f)),1)
 def fuse(f):
  # drops, lands on its bottom, spits the plug out, swells, crosses its eyes, holds it, holds it ... gone at frame 40
  t=f-1;D=base(1,48,1);sq=keys(t,[(0,1),(5,1.10),(7,.62),(11,1.12),(15,.96),(18,1)]);w=1/sqrt(sq);gr=keys(t,[(16,1),(21,1.28),(24,1.20),(29,1.72),(32,1.62),(38,2.25),(39,2.35)]);gone=.002 if t>=40 else 1
  jit=(.0 if t<26 else .05*(t-26)/13)*sin(t*5.1);drop=keys(t,[(0,.95),(5,0)]);z0=drop if t<5 else 0
  Bd=Matrix.Translation((jit,0,z0))@Matrix.Scale(gr*gone,4)@scl(w,w,sq);puff=Matrix.Translation((jit,0,z0+(1.55*(gr-1)*.95+1.4*(sq-1))*gone if gone==1 else 0))
  D['body']=Bd;tuck=keys(t,[(15,0),(18,-12),(22,6),(39,-4)])
  hc=(Bd@V((0,-.55,1.55)));D['head']=Matrix.Translation(hc)@rot('X',tuck)@Matrix.Scale((1+.42*(gr-1))*gone,4)@Matrix.Translation((0,.55,-1.55))
  D['cap']=D['head']@at((0,-.50,2.35),rot('X',0),Z*keys(t,[(28,0),(32,.12),(38,.30)]))
  # the plug: one shake, and out it goes
  k=max(0,min(1,(t-17)/14));D['plug']=D['head']@at((0,-1.98,1.55),rot('Y',30*sin(t*1.5)) if t<17 else rot('X',-520*k),(1.2*k,-3.2*k,3.2*k-6.0*k*k)) if gone==1 else D['head']
  ey=keys(t,[(18,1),(24,1.18),(31,1.42),(39,1.75)]);cr=keys(t,[(20,0),(30,.10),(38,.17)])
  for s_,n in((1,'L'),(-1,'R')):c0=V((s_*.37,-1.32,2.02));D['eye_'+n]=D['head']@at(c0,Matrix.Scale(ey,4)@rot('Z',-s_*0),(-s_*cr*.4,-.05*(ey-1),0));D['wing_'+n]=Bd@at((s_*1.02,-.30,1.05),rot('Y',-s_*keys(t,[(0,40),(5,-10),(11,20),(17,8),(30,46+10*sin(t*2.6)),(39,66+14*sin(t*2.9))])))
  b_=keys(t,[(0,1),(2,1.14)]);D['bubble']=at((0,0,1.55),ev(b_ if t<3 else .002));return D
 clip(rig,'Duck_Fuse',42,lambda f:move(rig,fuse(f)),1);rest(rig);return root
# ------------------------------------------------------------------ the blast: a duck of foam, ring 7.5 m
def foam_duck():
 root=empty('FoamDuck');bn={'root':((0,0,0),None),'duck':((0,0,.1),'root'),'head':((0,-1.4,4.2),'duck'),'face':((0,-2.9,5.4),'head'),'suds':((0,0,2.5),'root')}
 for i in range(6):a=tau*i/6;bn['ring_%d'%(i+1)]=((0,0,.05),'root')
 rig=armature('FoamDuck_Rig',bone_table(bn),root);r_=random.Random(5);b=B()
 def lump(c,r,n,k,col=('foam','suds','foam','soap'),sq=1):
  # one big soft ball with smaller ones stuck to it
  b.ball(c,(r,r,r*sq),'foam',12,7)
  for i in range(n):
   z=1-2*(i+.5)/n;a=i*2.4;d=V((sqrt(1-z*z)*sin(a),sqrt(1-z*z)*cos(a),z*sq))
   if c[2]+d.z*r<.25:continue
   q=r*k*r_.uniform(.75,1.3);b.ball(V(c)+d*r*.90,q,col[i%4],7,5)
 b.bone='duck';lump((0,.45,1.75),2.45,22,.26,sq=.70);lump((0,2.55,2.6),.95,6,.34);b.tube([(0,2.6,2.7),(0,3.5,3.4),(0,3.9,4.5)],[.95,.62,0],'foam',8,sm=2)
 for s in(-1,1):lump((s*2.15,.35,2.0),.85,7,.36,sq=.8)
 b.bone='head';lump((0,-1.25,5.05),1.85,16,.20);b.tube([(0,-1.2,6.75),(.1,-1.0,7.5),(.40,-.7,8.1)],[.50,.34,0],'soap',8,sm=2)
 b.bone='face';b.tube([(0,-2.7,4.72),(0,-3.6,4.74),(0,-4.4,4.56),(0,-4.7,4.46)],[(1.05,.36),(1.32,.33),(.95,.23),(.25,.07)],'beak',12,up=Z,sm=2)
 for s in(-1,1):
  c=V((s*.78,-2.72,5.72));b.eye(c,(.62,.70),(s*.26,-1,.12),look=(-.10*s,.0),art='eye',n=16,flat=.6)
 # six arcs of foam that race outwards and leave the middle free
 for i in range(6):
  b.bone='ring_%d'%(i+1);m=7
  for j in range(m):
   a=tau*(i+(j+.5)/m)/6;rr=7.05+.25*sin(j*2.3+i);q=.55+.22*sin(j*1.9+i*2);b.ball((rr*sin(a),-rr*cos(a),q*.55),(q*1.1,q*1.1,q),'foam' if (i+j)%3 else 'suds',7,5)
  b.tube([(6.9*sin(tau*(i+t/8)/6),-6.9*cos(tau*(i+t/8)/6),.18) for t in range(9)],[.02]+[.42]*7+[.02],'soap',6)
 b.bone='suds'
 for i in range(26):
  z=r_.uniform(-.2,1);a=i*2.4;d=V((sqrt(max(0,1-z*z))*sin(a),-sqrt(max(0,1-z*z))*cos(a),z));q=r_.uniform(.10,.34);b.ball(V((0,0,2.5))+d*r_.uniform(3.4,5.6),q,('foam','aqua','suds','soap')[i%4],7,5)
 b.make('FoamDuck_Mesh',rig=rig,sharp=60)
 def boom(f):
  # frame 1 is the bang. Full duck by frame 8, a proud look round, then it goes flat like every foam bath
  t=f-1;D={'root':I4};z=keys(t,[(0,.10),(4,1.22),(8,.93),(12,1.03),(16,1),(26,1.0),(34,.36),(41,.004)]);w=keys(t,[(0,.25),(4,1.0),(8,1.06),(12,.99),(26,1),(34,1.30),(41,.004)])
  if t>=41:z=w=.002
  w*=1.28;z*=1.28;M=scl(w,w,z);D['duck']=M;hc=M@V((0,-1.4,4.2));turn_=keys(t,[(10,0),(15,24),(20,-22),(25,0)]);h=keys(t,[(0,.2),(5,1.18),(9,.95),(13,1),(28,1),(36,.55),(41,.004)])*1.28;nod=keys(t,[(26,0),(34,34)])
  D['head']=Matrix.Translation(hc)@rot('Z',turn_)@rot('X',nod)@Matrix.Scale(max(.002,h if t<41 else .002),4)@Matrix.Translation((0,1.4,-4.2));D['face']=D['head']@at((0,-2.9,5.4),ev(keys(t,[(0,.01),(5,.05),(8,1.25),(11,1),(33,1),(39,.01)])))
  for i in range(6):r=keys(t,[(0,.12),(7,.90),(13,1.0),(24,1.03),(38,1.05)])*(1+.02*sin(i*2));q=keys(t,[(0,.4),(6,1.5),(14,1),(24,.8),(38,.004)]);D['ring_%d'%(i+1)]=rot('Z',3*sin(i))@scl(r,r,max(.002,q*r if t<40 else .002))
  s_=keys(t,[(0,.15),(9,1.12),(26,1.5),(34,.004)]);D['suds']=at((0,0,2.5),rot('Z',1.6*t)@ev(s_),Z*keys(t,[(0,0),(10,1.6),(34,-1.6)]));return D
 clip(rig,'FoamDuck_Boom',43,lambda f:move(rig,boom(f)),1);rest(rig);return root
# ------------------------------------------------------------------ car part: a bathtub with the pufferfish in it
def tub():
 root=empty('BathTub');h={'root':((0,0,0),None),'tub':((0,0,.10),'root'),'puffer':((0,-.02,.42),'tub'),'cheeks':((0,-.20,.52),'puffer'),'pipe':((0,-.26,.52),'puffer'),'duck':((0,.02,.86),'puffer'),'soap':((0,-.52,.80),'pipe')};rig=armature('BathTub_Rig',bone_table(h),root);b=B();b.bone='root'
 b.lathe([(.27,0),(.28,.03),(.22,.05)],'navy',18)
 for x in(-1,1):
  for y in(-1,1):b.tube([(x*.15,y*.20,.16),(x*.20,y*.25,.09),(x*.20,y*.26,.035)],[.035,.03,.045],'gold',7,sm=2,ends=True)
 b.bone='tub';b.loft([((0,0,z),X*x,Y*y) for z,x,y in((.10,.05,.10),(.105,.15,.21),(.18,.21,.28),(.36,.245,.325),(.42,.255,.335))],['cream','cream','coral','cream'],20,cap=False,k=.88)
 b.tube([(.262*copysign(abs(sin(t))**.88,sin(t)),-.342*copysign(abs(cos(t))**.88,cos(t)),.425) for t in [tau*i/22 for i in range(22)]],.030,'gold',6,closed=True);b.loft([((0,0,z),X*x,Y*y) for z,x,y in((.38,.24,.32),(.39,0,0))],'soap',18)
 b.prism([(-.17,-.045),(.17,-.045),(.17,.045),(-.17,.045)],.016,'teal','gold',.004,FRONT((0,-.340,.27)),art=('clean',-.17,-.045,.17,.045))
 r_=random.Random(2)
 for i in range(15):a=tau*i/15;q=r_.uniform(.045,.085);b.ball((.19*sin(a),-.27*cos(a),.42+.015*(i%2)),q,('foam','suds','soap')[i%3],7,4)
 # the lungs of the beach
 b.bone='puffer';b.ball((0,-.02,.56),(.185,.20,.175),lambda i,j:'pufferlt' if i<3 else 'puffer',16,9)
 for i in range(22):
  z=-.1+1.0*i/21;a=i*2.4;d=V((sqrt(max(0,1-z*z))*sin(a),-sqrt(max(0,1-z*z))*cos(a),z))
  if d.y<-.55 and abs(d.x)<.6:continue
  b.lathe([(.020,-.01),(0,.055)],'pufferlt',5,aim(V((0,-.02,.56))+V((d.x*.185,d.y*.20,d.z*.175)),d))
 for s in(-1,1):b.eye((s*.095,-.165,.655),(.068,.075),(s*.45,-1,.25),look=(-.06*s,.03),art='eye',n=14,flat=.6);b.prism([(0,-.05),(.11,-.09),(.13,0),(.11,.09),(0,.05)],.022,'orange','coral',.005,T((s*.175,.0,.53),(0,0,0 if s>0 else 180))@rot('X',70))
 b.prism([(-.05,-.05),(.05,-.05),(.09,-.15),(0,-.12),(-.09,-.15)],.02,'orange','coral',.005,T((0,.19,.56),(90,0,0))@rot('X',-90)) 
 b.bone='cheeks'
 for s in(-1,1):b.ball((s*.10,-.175,.53),(.075,.065,.065),'puffer',9,6)
 b.ring((0,0,0),.035,.016,'coral',10,5,M=FRONT((0,-.222,.525)))
 # blows ducks through a giant wand, dripping with soap
 b.bone='pipe';b.tube([(0,-.225,.525),(0,-.33,.515),(0,-.45,.55),(0,-.52,.64)],[.022,.024,.028,.034],'teal',8,sm=3);b.ring((0,0,0),.165,.026,'coral',20,6,M=aim((0,-.52,.80),(0,-1,.25)))
 for i in range(10):t=tau*i/10;b.box((.03,.05,.03),'coral',.008,aim((0,-.52,.80),(0,-1,.25))@T((.188*cos(t),.188*sin(t),0)),1)
 b.bone='soap';b.mat='glass';b.disc((0,-.52,.80),(0,-1,.25),.158,'film',16,bulge=.03);b.mat='paint'
 # and a small duck on his head, for morale
 b.bone='duck'
 with b.on(T((0,-.02,.735))@Matrix.Scale(.42,4)):
  b.ball((0,.02,.14),(.20,.27,.15),'duck',12,7);b.ball((0,-.10,.36),.145,'duck',12,8);b.tube([(0,-.22,.345),(0,-.30,.34),(0,-.35,.335)],[(.065,.025),(.07,.022),(.02,.01)],'beak',7,up=Z,sm=1);b.tube([(0,.24,.17),(0,.33,.26)],[.07,0],'duck',6)
  for s in(-1,1):b.ball((s*.06,-.225,.40),.026,'ink',6,4)
 b.make('BathTub_Mesh',rig=rig,sharp=55)
 def idle(f,N=48):a=tau*(f-1)/N;P0=at((0,-.02,.42),rot('Y',5*sin(a))@rot('Z',8*sin(a+1)),Z*.012*sin(2*a));return {'root':I4,'tub':I4,'puffer':P0,'cheeks':P0,'pipe':P0,'soap':P0@at((0,-.52,.80),Matrix.Scale(1+.05*sin(4*a),4)),'duck':P0@at((0,.02,.86),rot('Y',10*sin(2*a)))}
 def blow(f):
  # breath in, five puffs, one duck each
  t=f-1;D=idle(1);S0=(8,12,16,20,24);pf=keys(t,[(0,0),(6,1.2)]+[k for q in S0 for k in((q,-.35),(q+2,.75 if q<24 else 0))]+[(30,0)]);k=1+.16*pf;P0=at((0,-.02,.42),rot('X',keys(t,[(0,0),(6,9)]+[x for q in S0 for x in((q,-10),(q+2,4))]+[(30,0)]))@Matrix.Scale(k,4),Z*.02*pf);sq=1+.05*sin(t*1.7)*(1 if 5<t<28 else 0)
  D.update({'tub':at((0,0,.10),rot('Y',2.5*sin(t*1.6))) if 5<t<28 else I4});D['puffer']=D['tub']@P0;D['cheeks']=D['puffer']@at((0,-.20,.52),Matrix.Scale(1+.35*max(0,pf),4));D['pipe']=D['puffer'];near=min(abs(t-q) for q in S0);D['soap']=D['pipe']@at((0,-.52,.80),Matrix.Scale(1.25 if near==0 else .5 if near==1 and t>7 else 1,4));D['duck']=D['puffer']@at((0,.02,.86),rot('Y',14*sin(t*1.6)),Z*max(0,.07*abs(sin(t*.8))*(5<t<28)));return D
 clip(rig,'BathTub_Idle',49,lambda f:move(rig,idle(f)),2);clip(rig,'BathTub_Fire',31,lambda f:move(rig,blow(f)),1);rest(rig);empty('Duck_Spawn',root,(0,-.60,.80),(0,0,0),.12,'SPHERE');return root
LODS={'BathDuck_Mesh':(.32,.10),'BathDuck_Bubble':(.45,.18),'FoamDuck_Mesh':(.28,.13),'BathTub_Mesh':(.33,.11)}
def build_nuclear_ducks(layout=True):
 for n,fn,p in(('01 Duck with a plug',duck,(0,0,0)),('02 The foam duck',foam_duck,(12,0,0)),('03 Pufferfish in the tub',tub,(-4,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
