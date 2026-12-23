# Pickups for defence maps, and the race item box with its four one-use items.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/weapons.py').read())
# ------------------------------------------------------------------ XP
def puffstar(b,r,th,n=4,q=.60,cols=('violet','magenta','lilac'),M=None):
 # soft five point star: rim, shoulder, crown on both faces
 o=[]
 P=star(r,q)
 for i in range(10):
  a,c,d=V((*P[i-1],0)),V((*P[i],0)),V((*P[(i+1)%10],0))
  if i%2==0:o+=[c.lerp(a,.26),c.lerp((a+d)/2,.10),c.lerp(d,.26)]
  else:o+=[c]
 with b.on(M or I4):
  v0,f0=len(b.v),len(b.f);m=len(o);rim=[b.vt(p) for p in o]
  for s in(-1,1):
   A=[b.vt(p*.80+Z*s*th*.62) for p in o];C=b.vt((0,0,s*th));D=[b.vt(p*.40+Z*s*th*.96) for p in o[::4]]
   D2=[b.vt(p*.36+Z*s*th*.96) for p in o[3::4]];ring=[x for t in zip(D,D2) for x in t];k=len(ring)
   for i in range(m):
    f=[rim[i],rim[(i+1)%m],A[(i+1)%m],A[i]];b.fc(f if s>0 else f[::-1],cols[0])
   for i in range(k):
    lo=[A[(4*(i//2)+j)%m] for j in((0,1,2,3) if i%2==0 else (3,4))];f=lo+[ring[(i+1)%k],ring[i]];b.fc(f if s>0 else f[::-1],cols[1])
    f=[ring[i],ring[(i+1)%k],C];b.fc(f if s>0 else f[::-1],cols[2])
  b.close(v0,f0)
def xp():
 root=empty('XP');out=[]
 b=B();b.mat='glow';puffstar(b,.27,.115,M=FRONT());o=b.make('XP_Small',root,sharp=50)
 def spin(ob,z,h,n):
  def g(f):t=(f-1)/n;ob.rotation_euler=(0,0,tau*t);ob.location.z=z+h*sin(tau*t)
  return g
 clip(o,'XP_Spin',37,spin(o,.42,.05,36),3)
 big=empty('XP_Large',root);b=B();b.mat='glow';puffstar(b,.50,.21,M=FRONT());b.make('XP_Large_Star',big,sharp=50)
 b=B();b.mat='glow'
 b.ring((0,0,0),.70,.038,'glowgold',28,6)
 for i in range(3):t=tau*i/3;puffstar(b,.155,.07,cols=('glowgold','glowgold','lilac'),M=T((.70*cos(t),.70*sin(t),0))@FRONT()@T(r=(0,90-degrees(t),0)))
 r=b.make('XP_Large_Orbit',big,sharp=50);r.rotation_euler=(radians(20),radians(14),0)
 def g(f):
  t=(f-1)/48;bpy.data.objects['XP_Large_Star'].rotation_euler=(0,0,tau*t);bpy.data.objects['XP_Large_Star'].location.z=.85+.06*sin(tau*t)
  q=Euler((radians(20),radians(14),0)).to_matrix()@Euler((0,0,-tau*t*2)).to_matrix();r.rotation_mode='XYZ';r.rotation_euler=q.to_euler('XYZ',r.rotation_euler);r.location.z=.85+.06*sin(tau*t)
 clip([bpy.data.objects['XP_Large_Star'],r],'XP_Large_Spin',49,g,2)
 return root
# ------------------------------------------------------------------ loot box
def loot():
 root=empty('LootBox');H_=(0,.46,.72)
 bones={'root':((0,0,0),(0,0,.3),None),'body':((0,0,.05),(0,0,.5),'root'),'lid':(H_,(0,-.45,.72),'body'),'shades':((0,-.62,1.08),(0,-.85,1.08),'lid'),'eye.L':((.29,-.36,1.10),(.29,-.6,1.10),'lid'),'eye.R':((-.29,-.36,1.10),(-.29,-.6,1.10),'lid'),
  'tongue1':((0,-.12,.70),(0,-.50,.74),'body'),'tongue2':((0,-.50,.74),(0,-.80,.44),'tongue1'),'tongue3':((0,-.80,.44),(0,-1.18,.08),'tongue2'),
  'prize1':((-1.05,-.15,2.05),(-1.05,-.15,2.35),'root'),'prize2':((0,-.25,2.45),(0,-.25,2.75),'root'),'prize3':((1.05,-.15,2.05),(1.05,-.15,2.35),'root')}
 rig=armature('LootBox_Rig',bones,root);b=B();b.bone='body'
 # tub: puffy, wider at the brim
 R_=[(.03,.62,.40),(.08,.70,.46),(.36,.75,.50),(.60,.80,.54),(.645,.82,.555),(.70,.83,.56),(.73,.80,.535)]
 b.loft([((0,0,z),X*w,Y*d) for z,w,d in R_],['navy','gold','gold','navy','navy','navy'],24,k=.30)
 b.mat='glow';b.loft([((0,0,z),X*w,Y*d) for z,w,d in((.722,.76,.50),(.755,.62,.38),(.77,.3,.18))],'glowgold',20,k=.45)
 cr=random.Random(6)
 for i in range(20):
  x,y=cr.uniform(-.60,.60),cr.uniform(-.34,.30);n_=V((cr.uniform(-.6,.6),cr.uniform(-.9,.2),1));b.lathe([(.105,-.018),(.105,.018)],'glowgold',9,aim((x,y,.785+.05*(1-abs(x)/.6)+.02*(i%3)),n_));b.lathe([(.066,.018),(.05,.03)],'orange',7,aim((x,y,.785+.05*(1-abs(x)/.6)+.02*(i%3)),n_))
 b.mat='paint';b.box((1.50,.05,.36),'mouth',.015,T((0,.475,.85)))
 for sx in(-1,1):b.box((.05,.62,.20),'mouth',.015,T((sx*.735,.17,.78)))
 for x in(-.46,.46):
  b.loft([((x,0,z),X*.085,Y*d) for z,d in((.05,.47),(.09,.495),(.36,.535),(.60,.572))],'navy',12,k=.3)
  for z in(.19,.36,.53):b.ball((x,-.52-.05*(z-.1),z),.035,'chrome',8,5)
 for x in(-1,1):
  for y in(-1,1):b.ball((x*.60,y*.36,.07),(.13,.12,.10),'navy',10,6)
  b.ring((0,0,0),(.11,.13),.032,'chrome',14,6,M=SIDE((x*.835,0,.42)));b.box((.07,.12,.07),'navy',.02,T((x*.79,0,.52)))
 b.disc((0,-.548,.34),(0,-1,.06),.185,'question',22);b.ring((0,0,0),.19,.026,'chrome',22,6,M=FRONT((0,-.54,.34)))
 def tooth(x,y,z,s,d,w=.075):b.loft([((x,y,z),X*w,Y*.035),((x,y,z+d*s*.65),X*w*.92,Y*.034),((x,y,z+d*s),X*w*.55,Y*.02)],'tooth',8,k=.5)
 for i in range(7):x=-.54+.18*i;tooth(x,-.515+.05*abs(x)**3,.715,.105,1)
 # lid: half barrel
 b.bone='lid'
 def lid_ring(i,a,d):return (a,max(d,-.0)) if d>0 else (a,-.03)
 xs=[(-.86,.90),(-.84,.97),(-.80,1.0),(-.56,1.02),(-.54,1.07),(-.38,1.07),(-.36,1.02),(.36,1.02),(.38,1.07),(.54,1.07),(.56,1.02),(.80,1.0),(.84,.97),(.86,.90)]
 b.loft([((x,-.02,.86),Y*.55*s,Z*.42*s) for x,s in xs],lambda i,j:'mouth' if j in(0,1,2,17,18,19) and 2<=i<=10 else 'navy' if i in(0,1,3,4,5,7,8,9,11,12) else 'gold',20,ring=lid_ring,k=.86)
 b.box((1.72,.07,.10),'navy',.03,T((0,-.555,.87)));b.box((1.66,.03,.045),'chrome',.012,T((0,-.592,.87)))
 for i in range(8):x=-.63+.18*i;tooth(x,-.515,.85,.12,-1,.08)
 for x in(-.46,.46):
  for a in(35,75,115):b.ball((x,-.02-.60*cos(radians(a)),.86+.455*sin(radians(a))),.034,'chrome',8,5)
 # frog eyes, brows
 for s,n in((1,'L'),(-1,'R')):
  c=V((s*.29,-.36,1.10));b.bone='lid';b.ball(c,(.262,.20,.262),'gold',14,8)
  b.bone='eye.'+n;b.ball(c+V((0,-.05,0)),(.235,.215,.235),'white',16,10);b.eye(c+V((0,-.185,0)),.182,(0,-1,.05),flat=.50,look=(-.07*s,0),rim=None)
  b.bone='lid';b.tube([c+V((s*-.20,-.24,.21)),c+V((0,-.24,.285)),c+V((s*.23,-.20,.27))],[(.03,.05),(.035,.062),(.012,.02)],'navy',8,up=-Y,sm=3)
 # tongue / red carpet
 tg=[(0,.02,.70),(0,-.30,.755),(0,-.50,.765),(0,-.66,.70),(0,-.80,.50),(0,-.90,.26),(0,-1.02,.09),(0,-1.20,.045),(0,-1.42,.04)]
 tw=['body','tongue1','tongue1',{'tongue1':.5,'tongue2':.5},'tongue2',{'tongue2':.5,'tongue3':.5},'tongue3','tongue3','tongue3']
 b.tube(tg,[(.24,.03),(.26,.035),(.26,.035),(.27,.035),(.28,.035),(.29,.035),(.30,.035),(.29,.03),(.16,.02)],'tongue',10,up=Z,sm=2,ws=tw)
 b.make('LootBox_Mesh',None,rig=rig)
 # shades, own mesh so the game can throw them
 b=B();b.bone='shades'
 for s in(-1,1):
  b.prism([(s*x+s*.31,z+1.09) for x,z in((-.26,.15),(-.20,.20),(.22,.21),(.29,.15),(.26,-.08),(.15,-.20),(-.06,-.21),(-.21,-.10))],.07,'ink','navy',.02,FRONT((0,-.71,0)))
  b.prism([(s*x+s*.31,z+1.09) for x,z in((-.21,.12),(-.17,.155),(.19,.165),(.24,.12),(.215,-.07),(.125,-.16),(-.05,-.165),(-.17,-.08))],.02,'lens','ink',.004,FRONT((0,-.75,0)),art=('lens',-.60,.90,.60,1.27))
  b.tube([(s*.60,-.69,1.20),(s*.64,-.45,1.20),(s*.62,-.15,1.16)],[.03,.028,.02],'ink',6)
 b.box((.14,.06,.07),'ink',.02,T((0,-.71,1.20)));b.make('LootBox_Shades',None,rig=rig)
 # three prize bubbles, one per choice
 b=B()
 for i,(x,y,z) in enumerate(((-1.05,-.15,2.05),(0,-.25,2.45),(1.05,-.15,2.05))):
  b.bone='prize%d'%(i+1);b.mat='glass';b.ball((x,y,z),.46,'glass',18,11);b.mat='glow';b.ring((0,0,0),.47,.026,'glowgold',28,6,M=FRONT((x,y,z)));b.mat='paint'
  b.tube([(x-.27,y-.32,z+.20),(x-.19,y-.32,z+.30),(x-.06,y-.32,z+.36)],[.02,.035,.012],'white',6,sm=2)
 b.make('LootBox_Bubbles',None,rig=rig)
 for i in range(3):
  e=empty('Prize_Spot_%d'%(i+1),None,size=.3);e.parent=rig;e.parent_type='BONE';e.parent_bone='prize%d'%(i+1);e.location=(0,-.3,0)
 P=rig.pose.bones
 def base(lid=9,prize=0,tongue=0,eyes=0):
  rest(rig);turn(rig,'lid',-lid,0,0)
  for e in('eye.L','eye.R'):turn(rig,e,lid*.93,0,0);P[e].scale=(1+.22*eyes,)*3
  for k,(n,dx) in enumerate((('prize1',1.05),('prize2',0),('prize3',-1.05))):
   u=prize if not hasattr(prize,'__len__') else prize[k];P[n].scale=(max(.001,u),)*3;shift(rig,n,(dx*(1-u),.1*(1-u),(-1.35 if k!=1 else -1.7)*(1-u)))
  t=tongue;P['tongue1'].scale=(.35+.65*t,max(.02,t),.6+.4*t)
  if t<.05:P['tongue1'].scale=(.001,.001,.001)
  turn(rig,'tongue2',70*(1-t),0,0);turn(rig,'tongue3',95*(1-t),0,0)
 def squash(k):P['root'].scale=(1-k*.5,1+k,1-k*.5)
 def idle(f):
  a=tau*(f-1)/48;base(5+2*sin(a)+(14 if 33<=f<=35 else 6 if f in(32,36) else 0));squash(.035*sin(a*2));turn(rig,'root',0,2.2*sin(a),0);shift(rig,'root',(0,0,.0))
  shift(rig,'shades',(0,0,.012*sin(a*2)));turn(rig,'shades',0,2*sin(a+1),0)
 clip(rig,'Loot_Idle',49,idle,2)
 def key(f,K):
  for (a,x),(c,y) in zip(K,K[1:]):
   if a<=f<=c:return x+(y-x)*smoothstep(a,c,f)
  return K[-1][1] if f>K[-1][0] else K[0][1]
 def opened(f):
  sh=min(1,(f-1)/18) if f<22 else 0
  lid=key(f,[(1,9),(18,5),(23,0),(27,112),(31,88),(35,100),(40,95)])+sh*6*abs(sin(f*1.5))
  base(lid,[key(f,[(26+i*3,0),(36+i*3,1.14),(41+i*3,1)]) for i in range(3)],key(f,[(27,0),(37,1.08),(42,1)]),key(f,[(25,0),(29,1.4),(38,1)]))
  squash(key(f,[(1,0),(17,0),(22,-.24),(27,.30),(32,-.12),(37,.05),(42,0)]));turn(rig,'root',0,sh*7*sin(f*2.4),sh*4*sin(f*1.7));shift(rig,'root',(0,0,key(f,[(22,0),(27,.42),(32,0)])))
  u=max(0,(f-24)/12)
  if u>0:shift(rig,'shades',(0,-.35*u*0+.0,0));P['shades'].location=P['shades'].location+P['shades'].bone.matrix_local.to_3x3().transposed()@V((.35*u,-1.6*u,.25*u));turn(rig,'shades',-lid*0-330*u,120*u,40*u);P['shades'].scale=(max(.001,1-max(0,u-1.0)*2.2),)*3
 clip(rig,'Loot_Open',61,opened,1)
 def hold(f):
  a=tau*(f-1)/36;base(95+2*sin(a),[1+.03*sin(a+i*2.1) for i in range(3)],1,1);P['shades'].scale=(.001,)*3
  for i,n in enumerate(('prize1','prize2','prize3')):shift(rig,n,(0,0,.07*sin(a+i*2.1)))
  turn(rig,'tongue3',4*sin(a),0,0);squash(.02*sin(a))
 clip(rig,'Loot_Open_Hold',37,hold,2);base();return root
# ------------------------------------------------------------------ race item box
def item_box():
 root=empty('ItemBox');h=.56;hub=empty('ItemBox_Spin',root,(0,0,.95));b=B()
 def edge(p,q,c1,c2):
  p,q=V(p),V(q);d=(q-p)
  for i in range(5):b.tube([p+d*(.06+.176*i),p+d*(.06+.176*(i+1))],.085,c1 if i%2==0 else c2,8,cap=False)
 for s in(-1,1):
  for t in(-1,1):
   edge((-h,s*h,t*h),(h,s*h,t*h),'yellow','cream');edge((s*h,-h,t*h),(s*h,h,t*h),'yellow','cream');edge((s*h,t*h,-h),(s*h,t*h,h),'yellow','cream')
   for u in(-1,1):b.ball((s*h,t*h,u*h),.135,'coral',10,6)
 b.make('ItemBox_Frame',hub);b=B();b.mat='glass'
 for ax in range(3):
  for s in(-1,1):
   U,W,N=[(X,Y,Z),(Y,Z,X),(Z,X,Y)][ax];v0,f0=len(b.v),len(b.f);q=[b.vt(N*s*(h+.0)+U*a*(h-.05)+W*c*(h-.05)) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))];m=b.vt(N*s*(h+.09))
   for i in range(4):b.fc([q[i],q[(i+1)%4],m],'aqua')
   b.close(v0,f0,N*s)
 b.make('ItemBox_Panels',hub,sharp=80);b=B()
 pt=[(-.20,0,.16),(-.17,0,.30),(0,0,.385),(.18,0,.30),(.20,0,.14),(.06,0,.0),(0,0,-.13)]
 for r,d,c in((.125,.075,'navy'),(.088,.125,'glowgold')):
  b.mat='glow' if c=='glowgold' else 'paint';b.tube(pt,[(r,d)]*7,c,8,up=Y,sm=3);b.ball((0,0,-.33),(r*1.12,d*1.08,r*1.12),c,10,7)
 q=b.make('ItemBox_Question',root,(0,0,0));q.location=(0,0,.95)
 def spin(f):t=(f-1)/60;hub.rotation_euler=(radians(14*sin(tau*t)),radians(10*cos(tau*t)),tau*t);hub.location.z=.95+.07*sin(tau*2*t);q.location.z=.95+.07*sin(tau*2*t);k=1+.06*sin(tau*3*t);q.scale=(k,k,k)
 clip([hub,q],'ItemBox_Float',61,spin,2)
 b=B();b.ball((0,0,0),.135,'coral',12,7)
 for a in(X,Y,Z):
  b.tube([-a*.08,-a*.24],.085,'cream',9);b.tube([-a*.24,-a*.42],.085,'yellow',9);b.lathe([(.085,0),(.03,.05)],'ink',9,aim(-a*.42,a))
 b.make('ItemBox_Corner',root);return root
# ------------------------------------------------------------------ one-use race items
def water_balloon():
 root=empty('WaterBalloon');b=B();pr=[(0,-.40),(.12,-.385),(.23,-.34),(.325,-.25),(.385,-.12),(.40,.0),(.375,.12),(.31,.23),(.22,.32),(.13,.385),(.07,.43),(.045,.46)]
 b.lathe([(p.x,p.y) for p in catmull([V((*p,0)) for p in pr],2)],'balloon',28,uv=lambda u,v:(u,v),phase=14);b.ring((0,0,.465),.05,.028,'blue',12,6);b.lathe([(.035,.46),(.06,.50),(.115,.545),(.10,.555),(.04,.52)],'blue',12)
 b.tube([(-.24,-.16,.20),(-.17,-.17,.275),(-.09,-.16,.335)],[.012,.032,.010],'white',7,sm=2);b.ball((-.285,-.17,.12),.024,'white',7,5)
 o=b.make('WaterBalloon_Mesh',root,sharp=80)
 def wob(f):a=tau*(f-1)/16;k=.07*sin(a);o.scale=(1+k,1-.6*k,1-k);o.rotation_euler=(radians(6*sin(a+1)),radians(5*cos(a)),0)
 clip(o,'Balloon_Wobble',17,wob,1)
 b=B();b.prism([(0,-.16),(.12,-.07),(.09,.03),(.17,.10),(.04,.12),(0,.24),(-.06,.10),(-.17,.08),(-.08,-.02),(-.13,-.10)],.02,'aqua','blue',.005);b.make('WaterBalloon_Scrap',root);return root
def banana():
 root=empty('BananaBoard');b=B();z=lambda y:.27+.16*(abs(y)/.8)**2.4+(.06 if y>0 else 0)*(abs(y)/.8)**3
 R_=[(-.34,.225,.085),(-.10,.26,.10),(.15,.265,.105),(.40,.235,.10),(.62,.17,.085),(.80,.085,.06),(.88,.05,.05),(.99,.05,.05),(1.0,0,0)]
 b.loft([((0,y,z(y)),X*w,Z*t) for y,w,t in R_],['banana','banana','banana','banana','banana','brown','brown','brown'],14,k=.85)
 F=[(-.30,.175,.09),(-.50,.165,.095),(-.70,.135,.085),(-.84,.08,.06),(-.90,0,0)]
 b.loft([((0,y,z(y)+.005),X*w,Z*t) for y,w,t in F],['peel','peel','peel','brown'],12)
 for s in(-1,1):b.tube([(s*.17,-.24,z(-.3)),(s*.30,-.44,.40),(s*.50,-.58,.43),(s*.66,-.62,.33),(s*.76,-.60,.20)],[(.13,.03),(.15,.028),(.13,.025),(.09,.02),0],lambda i,j:'peel' if 3<=j<=6 else 'banana',10,up=Z,sm=2)
 b.tube([(0,-.28,z(-.3)-.06),(0,-.50,.22),(0,-.74,.20),(0,-.92,.10)],[(.12,.025),(.13,.022),(.09,.02),0],'banana',8,up=Z,sm=2)
 b.ball((0,.14,.362),(.165,.27,.028),'navy',16,6);b.disc((0,.14,.393),(0,-.03,1),.115,'five',18,up=Y)
 for s in(-1,1):
  c=V((s*.082,-.60,.44));b.eye(c,(.085,.10),(s*.15,-.75,.65),look=(-.1*s,-.05),flat=.6);b.lid(c,(.085,.10),(s*.15,-.75,.65),Z,'yellow',.22,roll=8*s)
 b.tube([(-.07,-.80,.415),(0,-.835,.385),(.075,-.795,.43)],[.012,.02,.010],'mouth',6,sm=2)
 b.make('BananaBoard_Deck',root)
 for nm,y in(('Front',-.36),('Rear',.46)):
  b=B();b.tube([(-.23,0,0),(.23,0,0)],.026,'chrome',8);b.box((.11,.13,.13),'steel',.03,T((0,0,.08)))
  for s in(-1,1):b.lathe([(.04,-.062),(.085,-.062),(.11,-.04),(.11,.04),(.085,.062),(.05,.062),(.04,.045),(0,.045)],['cream','coral','coral','coral','coral','cream','cream'],14,aim((s*.26,0,0),(s,0,0)))
  w=b.make('BananaBoard_Wheels_'+nm,root);w.location=(0,y,.11)
 return root
def mini_wave():
 root=empty('MiniWave');b=B();path=lambda s:V((-1.0+2.0*s,.10+.30*(2*s-1)**2,0));H=lambda s:.42+.78*sin(pi*s)**.8;C=lambda s:1.0
 sec,frm=wave(b,path,H,C,lambda s:.80,18,6,uscale=.25,endcap=2,rm=.95)
 for s in(-1,1):
  c=V((s*.27,.02,1.20));b.ball(c,(.215,.19,.215),'white',14,9);b.eye(c+V((0,-.115,.01)),.17,(0,-1,.12),flat=.5,look=(-.08*s,.0),rim=None)
  b.tube([c+V((-s*.19,-.10,.265)),c+V((s*.02,-.11,.315)),c+V((s*.24,-.06,.24))],[(.042,.035),(.055,.042),(.02,.02)],'foam',7,up=-Y,sm=2)
 M=FRONT((0,-.355,.42))@T(r=(-14,0,0));sm=[(.40*cos(t),.09-.0*cos(t)+(-.27*sin(t))) for t in [pi*i/12 for i in range(13)]]
 b.prism([(x,y+.05*(x/.4)**2) for x,y in sm],.05,'mouth','ink',.012,M);b.prism([(x*.86,y*.40+.045+.05*(x/.4)**2) for x,y in sm],.03,'tooth','tooth',.006,M@T((0,0,.022)));b.ball((0,-.375,.245),(.14,.035,.055),'tongue',10,5)
 rr=random.Random(4)
 for i in range(12):b.ball((rr.uniform(-1,1),rr.uniform(-.9,-.2),rr.uniform(.05,1.2)),rr.uniform(.025,.065),'foam',6,4)
 o=b.make('MiniWave_Mesh',root,sharp=75)
 def roll(f):a=tau*(f-1)/20;k=.055*sin(2*a);o.scale=(1-k,1+k*.5,1+k);o.rotation_euler=(radians(-5+5*sin(2*a+.8)),radians(4*sin(a)),0)
 clip(o,'MiniWave_Bounce',21,roll,1);return root
def seagull():
 root=empty('SeagullThief')
 bones={'root':((0,0,0),(0,0,.25),None),'body':((0,.15,0),(0,-.25,.04),'root'),'head':((0,-.34,.12),(0,-.70,.22),'body'),'jaw':((0,-.62,.14),(0,-.90,.10),'head'),'tail':((0,.42,.03),(0,.80,.06),'body')}
 for s,n in((1,'L'),(-1,'R')):bones.update({'wing1.'+n:((s*.18,-.08,.10),(s*.60,-.10,.14),'body'),'wing2.'+n:((s*.60,-.10,.14),(s*1.02,-.02,.13),'wing1.'+n),'wing3.'+n:((s*1.02,-.02,.13),(s*1.45,.16,.10),'wing2.'+n),'leg.'+n:((s*.10,.10,-.20),(s*.11,.08,-.46),'body')})
 bones['swag']=((0,.05,-.48),(0,.05,-.85),'body');rig=armature('Seagull',bones,root);b=B()
 rows=[(-.44,.10,.10,.115),(-.36,.18,.175,.075),(-.26,.235,.22,.04),(-.15,.265,.245,.015),(-.04,.275,.255,0),(.07,.265,.245,0),(.18,.24,.22,.005),(.29,.20,.18,.015),(.40,.145,.13,.03),(.50,.09,.07,.045),(.55,0,0,.05)]
 b.loft([((0,y,z),X*w,Z*h) for y,w,h,z in rows],['white','navy','cream','navy','cream','navy','cream','navy','white','white'],16,ws=['head']+['body']*8+['tail']*2)
 b.bone='head';b.ball((0,-.54,.25),(.225,.235,.225),'white',16,10)
 b.loft([((0,-.545,z),X*.232*k,Y*.242*k) for z,k in((.215,1.0),(.225,1.035),(.335,.965),(.345,.91))],'ink',18,cap=False)
 for s in(-1,1):
  b.tube([(s*.02,-.31,.27),(s*.07,-.18,.29),(s*.13,-.06,.22)],[(.02,.02),(.055,.015),(.03,.01)],'ink',6,up=Z,sm=2)
  c=V((s*.102,-.725,.285));b.eye(c,(.088,.082),(s*.36,-1,.10),look=(-.12*s,0),art='eyemad',rim=None);b.lid(c,(.088,.082),(s*.36,-1,.10),Z,'ink',.28,roll=20*s)
 b.tube([(0,-.72,.205),(0,-.85,.205),(0,-.97,.185),(0,-1.05,.12),(0,-1.055,.06)],[(.095,.05),(.075,.05),(.055,.045),(.035,.035),0],['yellow','yellow','beak','beak'],10,up=Z,sm=2)
 b.bone='jaw';b.tube([(0,-.69,.145),(0,-.84,.135),(0,-.96,.12)],[(.08,.022),(.06,.022),(.02,.012)],'yellow',8,up=Z,sm=2);b.ball((0,-.80,.158),(.045,.09,.012),'tongue',8,4)
 b.bone='head';b.ball((0,-.60,.47),(.07,.09,.05),'white',8,5)
 for i in(-1,0,1):b.tube([(i*.02,-.55,.455),(i*.05,-.50,.54),(i*.10,-.43,.58)],[.035,.028,0],'white',6)
 b.bone='tail'
 for i in(-1.5,-.5,.5,1.5):b.tube([(i*.045,.44,.05),(i*.085,.62,.06),(i*.12,.78,.055),(i*.125,.83,.05)],[(.05,.02),(.062,.016),(.05,.012),0],['white','white','navy'],7,up=Z)
 for s,n in((1,'L'),(-1,'R')):
  w1,w2,w3='wing1.'+n,'wing2.'+n,'wing3.'+n
  b.tube([(s*x,y,z) for x,y,z in((.14,-.02,.10),(.32,-.05,.125),(.60,-.06,.14),(.84,-.02,.135),(1.06,.04,.12),(1.24,.11,.11))],[(.21,.055),(.22,.055),(.205,.045),(.185,.036),(.15,.028),(.09,.018)],['grey','grey','grey','slate','navy'],12,up=Z,sm=2,ws=['body',{w1:.8,'body':.2},{w1:.5,w2:.5},w2,{w2:.4,w3:.6},w3])
  for i,(x,y,x2,y2,c) in enumerate(((.36,.06,.38,.31,'grey'),(.54,.06,.58,.34,'grey'),(.72,.06,.79,.38,'grey'),(.90,.08,1.02,.40,'slate'),(1.04,.08,1.24,.40,'navy'),(1.14,.06,1.45,.34,'navy'),(1.18,.02,1.58,.22,'ink'))):
   b.bone=[w1,{w1:.62,w2:.38},{w1:.2,w2:.8},w2][i] if i<4 else w3;p,q=V((s*x,y-.05,.115)),V((s*x2,y2,.085));b.tube([p,p.lerp(q,.55),q.lerp(p,.12),q],[(.07,.014),(.075,.014),(.045,.010),0],c,6,up=Z)
  b.bone='leg.'+n;b.tube([(s*.10,.10,-.16),(s*.11,.09,-.32),(s*.10,.06,-.44)],[.035,.026,.026],'beak',7)
  for k in(-1,0,1):b.tube([(s*.10,.06,-.44),(s*.10+k*.06,-.04,-.47),(s*.10+k*.075,-.10,-.52)],[.026,.024,0],'beak',6)
  b.tube([(s*.10,.06,-.44),(s*.10,.14,-.48)],[.024,0],'beak',6)
 b.make('Seagull_Mesh',None,rig=rig)
 b=B();b.bone='swag';b.lathe([(0,-.42),(.13,-.41),(.22,-.34),(.26,-.23),(.25,-.12),(.18,-.02),(.085,.055),(.075,.085),(.13,.14),(.155,.17),(.08,.15),(0,.10)],'rope',14,T((0,.03,-.55)))
 b.ring((0,.03,-.48),.082,.026,'coral',12,6);b.disc((0,-.225,-.77),(0,-1,.12),.135,'question',18,bulge=.02);b.disc((0,.288,-.77),(0,1,.12),.135,'question',18,bulge=.02);b.make('Seagull_Swag',None,rig=rig)
 def fly(f):
  a=tau*(f-1)/20;rest(rig);u=sin(a)
  shift(rig,'root',(0,0,-.07*u));turn(rig,'body',-3+3*cos(a),0,0);turn(rig,'head',2*cos(a),3*sin(a),0)
  for s,n in((1,'L'),(-1,'R')):turn(rig,'wing1.'+n,0,-s*(8+34*u),0);turn(rig,'wing2.'+n,0,-s*(24*sin(a-.8)-8),0);turn(rig,'wing3.'+n,0,-s*(26*sin(a-1.5)),s*5);turn(rig,'leg.'+n,-14,0,0)
  turn(rig,'swag',7*sin(a-1),6*sin(a-.5),0);turn(rig,'tail',7*sin(a-1),0,0)
 clip(rig,'Gull_Fly',21,fly,1)
 def grab(f):
  t=(f-1)/23;k=sin(pi*t);fly(1+(f*2)%20);shift(rig,'root',(0,0,-.55*k));turn(rig,'body',26*cos(pi*t),0,0);turn(rig,'jaw',30*k,0,0);turn(rig,'head',-22*k,0,0)
  for s,n in((1,'L'),(-1,'R')):turn(rig,'wing1.'+n,0,-s*(20+34*k),0);turn(rig,'leg.'+n,55*k-10,0,0)
 clip(rig,'Gull_Grab',24,grab,1);rest(rig);return root
ITEMS={'07 XP drops':(xp,(0,0,0)),'08 Loot box':(loot,(4,0,0)),'09 Race item box':(item_box,(7.4,0,0)),'10 Water balloon':(water_balloon,(9.6,0,.42)),'11 Banana board':(banana,(11.4,0,0)),'12 Mini wave':(mini_wave,(13.8,0,0)),'13 Seagull thief':(seagull,(16.8,0,1.2))}
ISPREAD={'XP_Large':(1.4,0,0),'ItemBox_Corner':(.3,-1.6,.42),'WaterBalloon_Scrap':(0,-1.2,-.4)}
def build_items(layout=True):
 out={}
 for n,(fn,p) in ITEMS.items():
  collection(n);r=fn();out[n]=r
  if layout:
   r.location=p
   for o in COL.objects:
    if o.name in ISPREAD:o.location=V(ISPREAD[o.name])
 return out
