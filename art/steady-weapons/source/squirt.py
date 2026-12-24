# Squirt gun. A goldfish shoots his own water. The longer he holds the trigger, the emptier his bowl gets.
# The stand stays on its place on the car. The gun turns on it around TOP, and the fish and his water go with it, from BOWL.
# Mini evolution, Fire Drill: a hydrant, a brass nozzle and a helmet, and a hose that gets loose and whirls around the car.
FILE='squirt-gun';TOP=V((0,0,.27));BOWL=V((0,.075,.265));RB=.185;MUZ=V((0,-.44,.165))
LOOPS=('Gun_Fire','Drill_Fire','Fish_Idle','Fish_Fire','Fish_Panic','Chief_Idle','Chief_Fire','Chief_Panic','Splash_Loop');LIMIT={'Squirt_Gun_Mesh':6000,'Drill_Gun_Mesh':6500}
LODS={'Water_Jet_Mesh':(.99,.5),'Jet_Bulge_Mesh':(.99,.5),'Jet_Splash_Mesh':(.6,.3)}
ICON=('Squirt_Stand+Squirt_Gun+Squirt_Fish+Squirt_Water','Fish_Fire',4,36,12)
INSPECT={'Squirt_Stand':(0,0,0),'Squirt_Gun':(0,0,.27),'Squirt_Fish':(0,.075,.80),'Squirt_Water':(0,.075,.535),'Drill_Stand':(1.4,0,0),'Drill_Gun':(1.4,0,.27),'Drill_Fish':(1.4,.075,.80),'Water_Jet':(-1.2,0,.4),'Jet_Splash':(-2.6,0,.6)}
def sign(b,M,w,h,art):b.on(M);b.box((2*w+.014,2*h+.014,.016),'gold',.006,None,1);b.prism([(-w,-h),(w,-h),(w,h),(-w,h)],.006,'red',None,0,T((0,0,.0105)),art=(art,-w,-h,w,h),back=False);b.M=b.stack.pop()
def stand(name,drill):
 root=empty(name);b=B()
 if drill:
  # a hydrant, a bit too small for its job
  b.lathe([(.175,0),(.180,.012),(.180,.030),(.130,.045),(.118,.060)],'red',22);b.lathe([(.118,.055),(.118,.180),(.150,.190),(.150,.215),(.120,.228),(.105,.250),(.0,.262)],['red','gold','gold','red','red','red'],22)
  for k in range(8):a=tau*k/8;b.ball((.158*cos(a),.158*sin(a),.034),(.016,.016,.012),'gold',6,3)
  for s in(-1,1):
   M=aim((s*.10,0,.125),(s,0,0));b.lathe([(.056,0),(.056,.050),(.072,.056),(.072,.082),(.052,.092),(0,.094)],['red','gold','gold','gold','gold'],14,M);b.box((.034,.034,.03),'brass',.005,M@T((0,0,.10)),1)
   b.tube([(s*.192,-.0,.06),(s*.215,.03,.02),(s*.16,.075,.012)],.010,'chrome',6,sm=2)
  sign(b,T((0,-.140,.118),(6,0,0))@FRONT(),.100,.067,'squirt');sign(b,T((0,.140,.118),(-6,0,0))@BACK(),.100,.067,'squirt')
 else:
  # a lifebuoy with a post in the middle
  n=32;b.tube([(.200*cos(tau*i/n),.200*sin(tau*i/n),.060) for i in range(n)],[(.062,.056)]*n,[('red' if (i//4)%2 else 'white') for i in range(n)],10,up=Z,closed=True)
  for k in range(4):a=tau*(k+.5)/4+tau/16;b.tube([(.200*cos(a)+.072*cos(a)*cos(t),.200*sin(a)+.072*sin(a)*cos(t),.060+.066*sin(t)) for t in(tau*i/10 for i in range(10))],[(.014,.006)]*10,'cream',5,closed=True)
  b.lathe([(.150,.004),(.150,.030),(.070,.050),(.052,.075),(.046,.200),(.085,.215),(.105,.235),(.105,.255),(0,.262)],['navy','navy','steel','chrome','steel','orange','orange','orange'],20)
  sign(b,T((0,.225,.155),(-24,0,0))@BACK(),.120,.080,'squirt')
 b.make(name+'_Mesh',root,sharp=45);return root
def bowl(b):
 # the glass, open at the top
 b.mat='glass';b.lathe([(RB*sin(t),RB-RB*cos(t)) for t in(.42+(pi-.42-.78)*i/9 for i in range(10))],'glass',20,T(BOWL),cap=False);b.mat='paint';b.ring(BOWL+V((0,0,RB+RB*cos(.78))),RB*sin(.78),.013,'aqua',22,6)
GB={'root':((0,0,0),(0,0,.1),None),'gun':((0,.05,.10),(0,-.15,.10),'root'),'pump':((0,-.20,.06),(0,-.32,.06),'gun'),'tip':((0,-.36,.165),(0,-.46,.165),'gun')}
def gun(name,drill):
 rig=armature(name,GB);b=B();b.bone='gun';b.lathe([(.075,-.012),(.082,.0),(.070,.040)],'steel',16)
 if drill:
  # brass, red and far too much pressure
  b.tube([(0,.26,.150),(0,.20,.158),(0,.02,.165),(0,-.16,.165)],[(.070,.070),(.098,.095),(.102,.100),(.080,.080)],'red',18,sm=3,ends=True)
  for y,r in((.17,.106),(.02,.110),(-.12,.094)):b.ring((0,0,0),r,.013,'gold',22,6,M=frame(X,Z,-Y,(0,y,.162)))
  F=frame(X,Z,-Y,(0,0,.165));b.lathe([(.078,.14),(.062,.20),(.052,.30),(.050,.36)],'brass',18,F,cap=False)
  # the hose: two turns around the body and off to the back
  P=[(.02,.30,.05),(.15,.24,.06),(.165,.12,.16),(.09,.07,.262),(-.10,.05,.255),(-.17,.0,.15),(-.10,-.05,.055),(.10,-.07,.055),(.165,-.10,.15),(.085,-.14,.245)];b.tube(P,.030,['cream','cream','cream','cream','cream','cream','cream','cream','cream','cream'],9,sm=3,ends=True)
  b.ball((-.115,-.02,.235),(.026,.026,.026),'red',8,5);b.ring((0,0,0),.036,.009,'red',12,5,M=T((-.115,-.02,.262)))
  b.bone='pump'
  for s in(-1,1):b.tube([(s*.05,-.21,.165),(s*.13,-.23,.180),(s*.145,-.23,.10),(s*.06,-.22,.075)],.015,'gold',7,sm=2)
  b.bone='tip';b.lathe([(.056,.345),(.072,.360),(.076,.425),(.088,.440),(.088,.462),(.062,.468),(.058,.40)],['brass','red','gold','gold','gold','ink'],18,F,cap=False);b.disc((0,-.425,.165),(0,-1,0),.060,'halo',14)
 else:
  # toy plastic in three colours, with everything a bit too round
  b.box((.165,.50,.150),'teal',.055,T((0,.005,.140)),4);b.box((.180,.20,.060),'orange',.026,T((0,.10,.205)),3);b.box((.176,.34,.030),'yellow',.012,T((0,.0,.112)),2)
  for s in(-1,1):
   b.on(frame(Y,Z,X*s,(s*.084,.02,.165)) if s>0 else frame(-Y,Z,-X,(-.084,.02,.165)));b.prism(star(.050,.5),.020,'yellow',None,.004);b.M=b.stack.pop()
   b.tube([(s*.055,.235,.165),(s*.075,.300,.150),(s*.080,.315,.075)],[.017,.021,.019],'rubber',8,sm=2,ends=True)
   # air bottles on the sides
   b.tube([(s*.118,.16,.120),(s*.118,-.10,.120)],.040,'coral',12,ends=True);b.ring((0,0,0),.042,.008,'white',14,5,M=frame(X,Z,-Y,(s*.118,.10,.120)));b.ring((0,0,0),.042,.008,'white',14,5,M=frame(X,Z,-Y,(s*.118,-.05,.120)))
  F=frame(X,Z,-Y,(0,0,.165));b.lathe([(.070,.20),(.058,.25),(.048,.36)],'orange',16,F,cap=False)
  for k in range(3):b.ring((0,0,0),.058-.004*k,.009,'yellow',16,5,M=frame(X,Z,-Y,(0,-.262-.032*k,.165)))
  b.bone='pump';b.tube([(0,-.16,.055),(0,-.33,.055)],[.036,.036],'yellow',12,ends=True)
  for k in range(5):b.ring((0,0,0),.038,.007,'orange',12,4,M=frame(X,Z,-Y,(0,-.175-.035*k,.055)))
  b.tube([(0,-.31,.055),(0,-.32,.13)],.014,'chrome',7)
  b.bone='tip';b.lathe([(.050,.345),(.068,.360),(.074,.400),(.062,.440),(.040,.446),(.036,.40)],['red','red','red','red','ink'],16,F,cap=False);b.disc((0,-.415,.165),(0,-1,0),.040,'halo',12)
 b.bone='gun';b.lathe([(.090,-.022),(.100,-.010),(.100,.030),(.086,.040)],'red' if not drill else 'gold',20,T(BOWL),cap=False);b.lathe([(.082,.018),(0,.018)],'orange',16,T(BOWL),cap=False);bowl(b)
 if not drill:
  pass
 b.make(name+'_Mesh',None,rig=rig,sharp=50);pre='Drill' if drill else 'Gun';A=V((0,.05,.05))
 def pose_(k=0,p=0,sw=(0,0,0),t=1):D={'root':I4};D['gun']=G=about(A,E3(*sw),(0,.016*k,0));D['pump']=G@Matrix.Translation(V((0,.055*p,0)));D['tip']=G@Matrix.Translation(V((0,-.36,.165)))@Matrix.Diagonal((t,2-t,t,1))@Matrix.Translation(-V((0,-.36,.165)));return D
 absclip(rig,pre+'_Fire',9,lambda f:(lambda a:pose_(.5+.5*sin(a),.5-.5*cos(a),(.9*sin(a),0,.8*sin(a+1)),1.05+.08*sin(2*a)))(tau*(f-1)/8),1)
 absclip(rig,pre+'_Idle',49,lambda f:(lambda a:pose_(0,0,(1.2*sin(a),0,0)))(tau*(f-1)/48),2);return rig
WB=7
def water():
 # water in a round bowl. Frame 1 is full, frame 25 nearly empty: the game picks the frame that fits
 BN={'root':((0,0,0),(0,0,.1),None)};BN.update({'r%d'%i:((0,0,.02+.02*i),(0,0,.05+.02*i),'root') for i in range(WB)});rig=armature('Squirt_Water',BN);b=B();b.mat='water';top=1.52*RB
 R_=lambda z:sqrt(max(1e-5,(RB*.965)**2-(z-RB)**2));Z_=[.025*RB*2+(top-.05*RB)*i/(WB-1) for i in range(WB)];b.loft([((0,0,z),X*R_(z),Y*R_(z)) for z in Z_],'RAW',18,True,ws=['r%d'%i for i in range(WB)],uv=lambda u,v:(u*2,v))
 b.uv=[[r,u or [(.5,.5)]*len(f)] for (r,u),f in zip(b.uv,b.f)];b.make('Squirt_Water_Mesh',None,rig=rig)
 def f_(f):
  h=top*(1-.80*(f-1)/24);D={'root':I4}
  for i in range(WB):z=.05*RB+(h-.05*RB)*i/(WB-1);k=R_(z)/R_(Z_[i]);D['r%d'%i]=Matrix.Translation(V((0,0,z)))@Matrix.Diagonal((k,k,1,1))@Matrix.Translation(V((0,0,-Z_[i])))
  return D
 absclip(rig,'Water_Level',25,f_,2);return rig
FB={'root':((0,0,0),(0,0,.1),None),'fish':((0,.02,.03),(0,.02,.16),'root'),'lids':((0,-.09,.10),(0,-.15,.10),'fish'),'brows':((0,-.09,.17),(0,-.15,.17),'fish'),'mouth':((0,-.13,.03),(0,-.18,.03),'fish'),'fin.L':((.11,.0,.03),(.20,.0,.02),'fish'),'fin.R':((-.11,.0,.03),(-.20,.0,.02),'fish'),'tail':((0,.12,.04),(0,.22,.10),'fish'),'lamp':((0,.03,.23),(0,.03,.29),'fish')}
def fish(name,chief):
 # his origin is the surface of the water. Head and shoulders stay above it
 rig=armature(name,FB);b=B();b.bone='fish';b.ball((0,.010,.030),(.126,.140,.128),'scales',18,11);b.ball((0,-.035,-.005),(.100,.100,.090),'orange',14,8)
 for s in(-1,1):
  c=V((s*.070,-.092,.092));b.bone='fish';b.eye(c,.062,(s*.42,-1,.18),look=(-s*.07,0),art='eyeblue',n=16,flat=.80);b.bone='lids';b.lid(c,.065,(s*.42,-1,.18),(0,0,1),'orange',.62,flat=.88)
  b.bone='brows';b.tube([(s*.022,-.142,.150),(s*.068,-.140,.176),(s*.118,-.098,.168)],[.007,.011,.005],'brown',7,sm=2,ends=True)
  b.bone='fin.'+('L' if s>0 else 'R');b.tube([(s*.105,.005,.020),(s*.165,.010,.045),(s*.225,.025,.030)],[(.022,.012),(.052,.011),(.030,.004)],'orange',9,up=(0,.3,1),sm=3,ends=True)
  b.bone='fish';b.ball((s*.098,-.092,.020),(.022,.012,.016),'coral',8,5)
 # two round lips in his own colour, wide open for the trigger moments
 b.bone='mouth';b.ring((0,0,0),(.034,.028),.015,'joey',16,7,M=T((0,-.142,.018),(8,0,0))@FRONT());b.disc((0,-.1405,.018),(0,-1,.1),.030,'mouth',12)
 b.bone='tail'
 for a,l in((38,.17),(-8,.14)):d=E3(-a,0,0)@Y;b.tube([V((0,.120,.040)),V((0,.120,.040))+d*l*.5,V((0,.120,.040))+d*l],[(.012,.026),(.012,.055),(.004,.030)],'orange',8,up=d.cross(X),sm=3,ends=True)
 b.bone='fish'
 if chief:
  # helmet with a long neck guard, a badge and a blue light
  b.on(T((0,.018,.128),(-9,0,0)));b.ball((0,0,0),(.128,.140,.110),'red',20,9,z0=.5);b.loft([((0,.012,.004),X*.128,Y*.140),((0,.022,-.004),X*.172,Y*.192),((0,.022,-.013),X*.172,Y*.192),((0,.012,-.008),X*.126,Y*.138)],'red',22,False)
  b.ring((0,.004,.012),(.130,.142),.009,'gold',22,5)
  for a in(-50,0,50):R4=T(r=(0,a,0));b.tube([R4@V((0,.140*cos(t),.112*sin(t))) for t in(pi*i/8 for i in range(9))],[(.008,.012)]*9,'gold',5,up=X)
  b.on(T((0,-.142,.055),(-14,0,0))@FRONT());b.prism([(-.040,.040),(0,.056),(.040,.040),(.034,-.018),(0,-.042),(-.034,-.018)],.014,'gold',None,.004);b.prism(star(.024,.5),.020,'red',None,.002);b.M=b.stack.pop()
  b.lathe([(.034,.104),(.036,.112),(.030,.122)],'chrome',14);b.M=b.stack.pop();b.bone='lamp';b.mat='hot';b.on(T((0,.018-.019,.128),(-9,0,0)));b.lathe([(.028,.120),(.028,.155),(.018,.170),(0,.174)],lambda i,j:'halo' if j<7 else 'white',14);b.M=b.stack.pop();b.mat='paint'
 else:b.tube([(0,-.03,.150),(0,.02,.205),(0,.09,.200),(0,.125,.115)],[(.008,.018),(.010,.040),(.009,.036),(.006,.014)],'orange',8,up=(0,0,1),sm=3,ends=True)
 b.make(name+'_Mesh',None,rig=rig,sharp=58);C=V((0,.02,.02));pre='Chief' if chief else 'Fish'
 def pose_(bob=0,tl=(0,0,0),fins=0,tail=0,lid=0,br=0,m=1,sq=1,lamp=0):
  D={'root':I4};D['fish']=H=Matrix.Translation(C+V((0,0,bob)))@E3(*tl).to_4x4()@Matrix.Diagonal((1/sq**.5,1/sq**.5,sq,1))@Matrix.Translation(-C);D['lids']=H@about((0,-.08,.092),E3(lid,0,0));D['brows']=H@Matrix.Translation(V((0,0,br)));D['mouth']=H@about((0,-.14,.018),None,(0,0,0),m)
  D['fin.L']=H@about((.105,.005,.02),E3(0,-fins,0));D['fin.R']=H@about((-.105,.005,.02),E3(0,fins,0));D['tail']=H@about((0,.12,.04),E3(0,0,tail));D['lamp']=H@about((0,-.001,.26),E3(0,0,lamp));return D
 def idle(f):a=tau*(f-1)/48;w=max(0,1-abs((f-30)/3));return pose_(.010*sin(2*a),(2*sin(a),3*sin(a),12*sin(a)),14*sin(2*a),20*sin(3*a),45*w,.004*sin(a),1+.12*sin(4*a),1,360*2*(f-1)/48)
 def fire(f):a=tau*(f-1)/12;return pose_(.008*sin(2*a),(5+2*sin(2*a),2*sin(a),0),20+16*sin(2*a),24*sin(2*a),18,-.012,.55+.08*sin(4*a),1,360*(f-1)/12)
 def panic(f):a=tau*(f-1)/12;return pose_(.022*abs(sin(a)),(-16,7*sin(a),16*sin(a)),44*sin(3*a),34*sin(3*a),-30,.022,1.30+.2*sin(2*a),1+.05*sin(2*a),360*(f-1)/12)
 absclip(rig,pre+'_Fire',13,fire,1);absclip(rig,pre+'_Panic',13,panic,1);absclip(rig,pre+'_Idle',49,idle,2);return rig
JL,WV=10.,1.25
def jet():
 # ten metres of water, 0.2 m thick, that the game stretches. Bulges run along it, one step in six frames, so it never seems to stand still
 root=empty('Water_Jet');b=B();b.mat='water';n=20;b.loft([((0,-JL*i/n,0),X*(.075+.035*i/n),Z*(.075+.035*i/n)) for i in range(n+1)],'RAW',9,True,uv=lambda u,v:(-v*4,u*1));b.uv=[[r,u or [(.5,.5)]*len(f)] for (r,u),f in zip(b.uv,b.f)];b.make('Water_Jet_Mesh',root)
 b=B();q=random.Random(2)
 for i in range(int(JL/WV)):
  y=-(i+.0)*WV-.35;k=1+.35*i/8;b.mat='water';v0=len(b.f);b.loft([((0,y+.42,0),X*.02,Z*.02),((0,y+.15,0),X*.105*k,Z*.105*k),((0,y-.08,0),X*.140*k,Z*.140*k),((0,y-.26,0),X*.09*k,Z*.09*k),((0,y-.32,0),X*.02,Z*.02)],'RAW',9,True,uv=lambda u,v:(-v*.5,u));b.uv[v0:]=[[r,u or [(.5,.5)]*len(f)] for (r,u),f in zip(b.uv[v0:],b.f[v0:])];b.mat='glow'
  for j in range(3):a=tau*(j/3+i*.37);r=.150*k;b.ball((r*cos(a),y-.30+.17*j,r*sin(a)),(.040,.075,.040),'white',6,4)
 o=b.make('Jet_Bulge_Mesh',root);clip(o,'Jet_Run',7,lambda f:setattr(o,'location',V((0,-WV*(f-1)/6,0))),1);linear('Jet_Run');return root
def splash():
 # where the water meets somebody. It faces the water, 1 m across, and never stops
 N=9;BN={'root':((0,0,0),(0,0,.1),None),'core':((0,0,0),(0,-.1,0),'root')};BN.update({'d%d'%i:((0,0,0),(0,0,.1),'root') for i in range(N)});rig=armature('Jet_Splash',BN);b=B();b.mat='glow';b.bone='core';b.ball((0,0,0),(.20,.13,.20),'white',12,7)
 for k in range(8):a=tau*k/8+.2;d=V((cos(a),.45,sin(a)));b.tube([d*.10,d*.30,d*.44],[.085,.060,.008],('aqua','white')[k%2],6,sm=2)
 for i in range(N):b.bone='d%d'%i;b.ball((0,0,0),(.055,.055,.055),('aqua','white','halo')[i%3],7,5)
 b.make('Jet_Splash_Mesh',None,rig=rig,sharp=60)
 def f_(f):
  D={'root':I4,'core':about((0,0,0),E3(0,45*(f-1)/12,0),(0,0,0),1+.12*sin(tau*(f-1)/6))}
  for i in range(N):t=((f-1)/12+i/N)%1;a=i*2.4;D['d%d'%i]=about((0,0,0),None,(cos(a)*.62*t**.7,.30*t,sin(a)*.62*t**.7-.30*t*t),max(.02,1.15*sin(pi*min(1,t*.95+.05))))
  return D
 absclip(rig,'Splash_Loop',13,f_,1);return rig
def build():
 collection('Squirt gun');return [stand('Squirt_Stand',False),gun('Squirt_Gun',False),fish('Squirt_Fish',False),water(),stand('Drill_Stand',True),gun('Drill_Gun',True),fish('Drill_Fish',True),jet(),splash()]
