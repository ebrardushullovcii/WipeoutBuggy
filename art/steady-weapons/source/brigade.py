# Fire Brigade: squirt gun and fire trail in one. The goldfish has made a career. His new colleague is a small flame, and nobody has noticed that he starts the fires.
# The engine stays on its place on the car. The gun turns on it around TOP, and fish, water and flame go with it, from BOWL and SEAT.
# Round effect, "Bucket chain": buckets with a face fly to the tank and fill it up again.
FILE='fire-brigade';SET='Merge';TOP=V((0,0,.30));BOWL=V((.172,.09,.215));SEAT=V((-.172,.09,.205));NOZ=.095;KB=.82   # the bowl is this much smaller than on the squirt gun
exec(open(SRC+'/parts.py').read())
LOOPS=('Brigade_Fire','Spark_Idle','Spark_Fire','Bucket_Fly');LIMIT={'Brigade_Engine_Mesh':6500,'Brigade_Gun_Mesh':6500,'Brigade_Flame_Mesh':4500,'Brigade_Bucket_Mesh':3200,'Steam_Burst_Mesh':3000}
LODS={'Fire_Jet_Mesh':(.99,.5),'Fire_Bulge_Mesh':(.99,.5),'Steam_Burst_Mesh':(.6,.3),'Brigade_Bucket_Mesh':(.6,.3)}
ICON=('Brigade_Engine+Brigade_Gun+Brigade_Flame+Drill_Fish+Squirt_Water','Spark_Fire',4,30,14)
INSPECT={'Brigade_Engine':(0,0,0),'Brigade_Gun':(0,0,.30),'Brigade_Flame':(-.172,.09,.505),'Fire_Jet':(-1.2,0,.4),'Steam_Burst':(-3,0,.6),'Brigade_Bucket':(1.2,0,.1)}
def engine():
 # a fire engine for very small fires
 root=empty('Brigade_Engine');b=B();b.box((.40,.46,.13),'red',.045,T((0,.0,.125)),3);b.box((.415,.47,.028),'white',.010,T((0,0,.112)),2);b.box((.36,.17,.13),'red',.045,T((0,-.135,.205)),3)
 b.box((.30,.02,.075),'navy',.012,T((0,-.222,.212),(6,0,0)),2);b.box((.34,.03,.035),'chrome',.010,T((0,-.236,.075)),2)
 for s in(-1,1):
  b.mat='glow';b.ball((s*.140,-.232,.128),(.030,.016,.030),'halo',10,6);b.mat='paint';b.ring((s*.140,-.230,.128),.031,.007,'chrome',12,5,M=T((s*.140,-.232,.128))@FRONT()) if 0 else b.on(T((s*.140,-.234,.128))@FRONT());b.ring((0,0,0),.031,.007,'chrome',12,5);b.M=b.stack.pop()
  for y in(-.135,.145):F=frame(Y,Z,X*s,(s*.192,y,.075)) if s>0 else frame(-Y,Z,X*s,(s*.192,y,.075));b.lathe([(.075,-.03),(.078,.0),(.075,.028),(.050,.030)],'rubber',18,F);b.lathe([(.050,.022),(.044,.034),(0,.038)],'gold',14,F)
  # a ladder on each side, about as long as a ruler
  for z in(.165,.215):b.tube([(s*.214,-.02,z),(s*.214,.225,z)],.007,'chrome',5)
  for k in range(6):b.tube([(s*.214,.0+.041*k,.165),(s*.214,.0+.041*k,.215)],.005,'chrome',4,cap=False)
 # what the gun turns on, and the bell
 b.lathe([(.135,.185),(.140,.200),(.105,.225),(.092,.262),(.112,.275),(.112,.290),(0,.296)],['gold','red','red','gold','gold','gold'],22);b.tube([(.13,-.17,.26),(.13,-.17,.31),(.13,-.215,.315)],.007,'chrome',6,sm=2);b.lathe([(.040,-.052),(.030,-.026),(.022,-.004),(0,.0)],'gold',14,T((.13,-.215,.310)))
 for M in(T((0,.246,.150),(-4,0,0))@BACK(),):b.on(M);b.box((.264,.212,.016),'gold',.006,None,1);b.prism([(-.125,-.10),(.125,-.10),(.125,.10),(-.125,.10)],.006,'white',None,0,T((0,0,.0105)),art=('brigade',-.125,-.10,.125,.10),back=False);b.M=b.stack.pop()
 b.make('Brigade_Engine_Mesh',root,sharp=45);return root
GB={'root':((0,0,0),(0,0,.1),None),'gun':((0,.05,.10),(0,-.15,.10),'root'),'tip.L':((NOZ,-.30,.15),(NOZ,-.42,.15),'gun'),'tip.R':((-NOZ,-.30,.15),(-NOZ,-.42,.15),'gun')}
def gun():
 rig=armature('Brigade_Gun',GB);b=B();b.bone='gun';b.lathe([(.080,-.010),(.088,.005),(.070,.05)],'gold',16);b.box((.30,.20,.09),'red',.035,T((0,.02,.095)),3);b.box((.31,.05,.10),'gold',.014,T((0,-.03,.095)),2)
 for s,n in((1,'L'),(-1,'R')):
  # two barrels, blue for water and red for the other thing
  b.bone='gun';c='blue' if s>0 else 'red';b.tube([(s*.085,.10,.13),(s*NOZ,.0,.15),(s*NOZ,-.16,.15)],[(.05,.05),(.064,.064),(.056,.056)],c,16,sm=3,ends=True);F=frame(X,Z,-Y,(s*NOZ,0,.15))
  for y in(-.02,-.11):b.ring((0,0,0),.068,.010,'gold',18,5,M=frame(X,Z,-Y,(s*NOZ,y,.15)))
  b.lathe([(.055,.14),(.040,.20),(.034,.31)],'brass',16,F,cap=False)
  b.bone='tip.'+n;b.lathe([(.040,.30),(.054,.312),(.057,.37),(.066,.382),(.066,.400),(.047,.405),(.043,.35)],['brass',c,'gold','gold','gold','ink'],16,F,cap=False);b.disc((s*NOZ,-.372,.15),(0,-1,0),.045,'halo' if s>0 else 'yellow',12)
  # the seats: a bowl of water on one side, a brazier on the other
  b.bone='gun';S=BOWL if s>0 else SEAT;b.tube([(s*.06,.04,.10),(s*.12,.09,.13),(S.x,S.y,S.z-.01)],[.035,.040,.05],'gold',10,sm=3)
 b.lathe([(.080,-.022),(.090,-.010),(.090,.030),(.076,.040)],'gold',18,T(BOWL),cap=False);K=KB
 b.mat='glass';RB=.185*K;b.lathe([(RB*sin(t),RB-RB*cos(t)) for t in(.42+(pi-.42-.78)*i/9 for i in range(10))],'glass',18,T(BOWL),cap=False);b.mat='paint';b.ring(BOWL+V((0,0,RB+RB*cos(.78))),RB*sin(.78),.011,'aqua',20,6)
 # the brazier is a paint bucket with holes, that glows inside
 b.lathe([(.075,0),(.085,.01),(.118,.16),(.126,.165),(.126,.180),(.110,.178),(.095,.10),(0,.10)],['ink','steel','gold','gold','gold','ink','ink'],18,T(SEAT));b.mat='hot';b.lathe([(.100,.13),(0,.15)],'orange',14,T(SEAT));b.mat='glow'
 for k in range(7):a=tau*k/7+.3;b.ball(SEAT+V((.099*cos(a),.099*sin(a),.075)),(.016,.016,.024),'yellow',7,5)
 b.mat='paint'
 # hoses to both barrels
 for s,c in((1,'cream'),(-1,'cream')):b.tube([(s*.18,.17,.20),(s*.11,.23,.10),(s*.05,.17,.055),(s*.085,.10,.13)],.022,c,8,sm=3,ends=True)
 b.make('Brigade_Gun_Mesh',None,rig=rig,sharp=50);A=V((0,.05,.05))
 def pose_(k=0,sw=(0,0,0),t=0):
  D={'root':I4};D['gun']=G=about(A,E3(*sw),(0,.012*k,0))
  for s,n,p in((1,'L',0),(-1,'R',1)):u=1+.09*sin(t+p*pi)*(k>0);c=V((s*NOZ,-.30,.15));D['tip.'+n]=G@Matrix.Translation(c)@Matrix.Diagonal((u,2-u,u,1))@Matrix.Translation(-c)
  return D
 absclip(rig,'Brigade_Fire',9,lambda f:(lambda a:pose_(1+.4*sin(2*a),(.8*sin(a),0,.9*sin(a)),2*a))(tau*(f-1)/8),1);absclip(rig,'Brigade_Idle',49,lambda f:(lambda a:pose_(0,(1.2*sin(a),0,0)))(tau*(f-1)/48),2);return rig
SB={'root':((0,0,0),(0,0,.1),None),'fire':((0,0,.0),(0,0,.16),'root'),'mid':((0,0,.10),(0,0,.2),'fire'),'top':((0,0,.20),(0,0,.32),'mid'),'lids':((0,-.08,.13),(0,-.14,.13),'mid'),'brows':((0,-.09,.18),(0,-.15,.18),'mid'),'hat':((0,0,.20),(0,0,.30),'mid'),'arm.L':((.09,0,.07),(.17,-.02,.10),'fire'),'arm.R':((-.09,0,.07),(-.17,-.02,.10),'fire')}
def flame():
 # he stands in the brazier, his origin is the coals. The helmet is two sizes too big and his tip burns through it
 rig=armature('Brigade_Flame',SB);b=B();b.mat='glow'
 z_=[(0,.085,'red'),(.03,.115,'orange'),(.08,.128,'orange'),(.14,.115,'yellow'),(.19,.090,'yellow')]
 b.loft([((0,0,z),X*r,Y*r*.94) for z,r,_ in z_],lambda i,j:z_[i][2],18,True,ws=['fire','fire','mid','mid','mid'])
 for k in range(5):
  a=tau*k/5+.3;b.bone='fire';d=V((cos(a),sin(a),0));b.tube([d*.085+Z*.01,d*.135+Z*.07,d*.120+Z*.135],[(.045,.03),(.035,.022),(.004,.004)],('red','orange')[k%2],7,sm=3) if d.y>-.6 else None
 b.bone='top'
 for (x,y),h,r,l,c in(((0,.01),.145,.046,.02,'orange'),((.036,.02),.095,.034,.045,'red'),((-.036,.015),.085,.034,-.040,'yellow'),((.004,.045),.110,.034,.0,'red')):b.tube([(x,y,.255),(x-l*.3,y,.255+h*.35),(x+l*.5,y+.01,.255+h*.7),(x+l*.2,y+.02,.255+h)],[r,r*.95,r*.45,.001],c,8,sm=3)
 b.bone='mid'
 b.mat='paint'
 for s in(-1,1):
  c=V((s*.052,-.092,.140));b.bone='mid';b.eye(c,.047,(s*.35,-1,.1),look=(-s*.06,0),art='eye',n=14,flat=.80);b.bone='lids';b.lid(c,.050,(s*.35,-1,.1),(0,0,1),'orange',.55,flat=.88);b.bone='brows';b.tube([(s*.014,-.142,.172),(s*.050,-.138,.200),(s*.090,-.110,.206)],[.006,.010,.004],'brown',7,sm=2,ends=True)
  # a match in one hand, a thumb up with the other
  b.bone='arm.'+('L' if s>0 else 'R');b.mat='glow';b.tube([(s*.10,-.01,.065),(s*.155,-.04,.060),(s*.185,-.065,.105)],[.020,.017,.020],'orange',8,sm=3,ends=True);b.ball((s*.187,-.068,.115),(.028,.026,.028),'orange',9,6)
  if s>0:b.tube([(s*.187,-.080,.125),(s*.187,-.080,.165)],[.011,.010],'yellow',6,ends=True)
  b.mat='paint'
  if s<0:b.box((.014,.014,.17),'wood',.003,T((s*.190,-.085,.170),(18,0,0)),1);b.ball((s*.190,-.112,.255),(.018,.018,.024),'red',8,5);b.mat='hot';b.tube([(s*.190,-.112,.265),(s*.190,-.112,.295),(s*.190,-.108,.33)],[.020,.018,.002],'yellow',7,sm=2);b.mat='paint'
 b.bone='mid';b.smile=None;b.tube([(x,-.130+.35*x*x*8,.077+3.2*x*x*3) for x in(-.045,-.022,0,.022,.045)],.0075,'ink',6,sm=2,ends=True)
 b.bone='hat';helmet(b,(0,.012,.205),.92,(-6,0,5));b.make('Brigade_Flame_Mesh',None,rig=rig,sharp=58)
 def pose_(sq=1,lean=(0,0,0),top=(0,0,0),hat=0,hr=0,lid=0,br=0,al=0,ar=0,tk=1):
  D={'root':I4};D['fire']=F=E3(*[x*.4 for x in lean]).to_4x4()@Matrix.Diagonal((1/sq**.5,1/sq**.5,sq,1));D['mid']=M=F@about((0,0,.10),E3(*[x*.6 for x in lean]));D['top']=M@about((0,0,.24),E3(*top),(0,0,hat),tk);D['lids']=M@about((0,-.08,.14),E3(lid,0,0));D['brows']=M@Matrix.Translation(V((0,0,br)));D['hat']=M@about((0,.01,.20),E3(0,hr,0),(0,0,hat))
  D['arm.L']=F@about((.09,0,.065),E3(al,0,0));D['arm.R']=F@about((-.09,0,.065),E3(ar,0,0));return D
 def idle(f):a=tau*(f-1)/48;w=max(0,1-abs((f-20)/3));return pose_(1+.035*sin(4*a),(2*sin(2*a),4*sin(a),8*sin(a)),(6*sin(3*a),10*sin(4*a),0),.004+.004*sin(4*a),3*sin(a),48*w,.004*sin(a),8*sin(2*a),12*sin(a),1+.10*sin(6*a))
 def fire(f):a=tau*(f-1)/12;return pose_(1.06+.08*sin(2*a),(7+3*sin(2*a),5*sin(a),0),(-14+6*sin(2*a),14*sin(3*a),0),.014+.016*sin(2*a),5*sin(a),14,-.010,-26+22*sin(2*a),-30+26*sin(2*a+2),1.35+.15*sin(4*a))
 absclip(rig,'Spark_Fire',13,fire,1);absclip(rig,'Spark_Idle',49,idle,2);return rig
JL,WV=10.,1.25
def jet():
 # the fire next to the water. Same length and same steps as Water_Jet, so the game stretches both alike
 root=empty('Fire_Jet');b=B();b.mat='fire';n=20;b.loft([((0,-JL*i/n,0),X*(.060+.055*i/n),Z*(.060+.055*i/n)) for i in range(n+1)],'RAW',9,True,uv=lambda u,v:(-v*4,u*1));b.uv=[[r,u or [(.5,.5)]*len(f)] for (r,u),f in zip(b.uv,b.f)];b.make('Fire_Jet_Mesh',root)
 b=B();q=random.Random(4)
 for i in range(int(JL/WV)):
  y=-i*WV-.35;k=1+.6*i/8;v0=len(b.f);b.mat='fire'
  for j in range(3):a=tau*(j/3+i*.29);d=V((cos(a),0,sin(a)));o=V((0,y-.30*j,0));b.loft([(o+d*.05*k+Y*.18,d*.02,Y.cross(d)*.02),(o+d*.09*k,d*.075*k,Y.cross(d)*.075*k),(o+d*.15*k-Y*.18,d*.055*k,Y.cross(d)*.055*k),(o+d*.23*k-Y*.40,d*.006,Y.cross(d)*.006)],'RAW',7,True,uv=lambda u,v:(-v*.7,u))
  b.uv[v0:]=[[r,u or [(.5,.5)]*len(f)] for (r,u),f in zip(b.uv[v0:],b.f[v0:])]
 o=b.make('Fire_Bulge_Mesh',root);clip(o,'Fire_Run',7,lambda f:setattr(o,'location',V((0,-WV*(f-1)/6,0))),1);linear('Fire_Run');return root
def steam():
 # where fire and water meet. 1 m across at frame 1 of its growth, gone at frame 16
 N=11;BN={'root':((0,0,0),(0,0,.1),None)};BN.update({'c%d'%i:((0,0,0),(0,0,.1),'root') for i in range(N)});rig=armature('Steam_Burst',BN);b=B();b.mat='glow'
 for i in range(N):
  b.bone='c%d'%i;q=random.Random(i);b.ball((0,0,0),(.20,.20,.17),('white','cream','halo')[i%3],9,6)
  for k in range(2):b.ball((q.uniform(-.14,.14),q.uniform(-.14,.14),q.uniform(-.02,.12)),.12,'white',8,5)
 b.make('Steam_Burst_Mesh',None,rig=rig,sharp=60)
 def f_(f):
  t=(f-1)/15;D={'root':I4}
  for i in range(N):a=i*2.4;r=.42*sqrt((i+.5)/N)*(1-(1-t)**3);k=max(.02,ease([(0,.25),(.22,1.25),(.5,1.0),(1,.02)],t)*(1-.02*i));D['c%d'%i]=about((0,0,0),E3(0,0,40*t*(1 if i%2 else -1)),(cos(a)*r,sin(a)*r,.10+(.55+.05*(i%4))*t),k)
  return D
 absclip(rig,'Steam_Puff',16,f_,1);return rig
def bucket():
 # flies to the tank on its own, and enjoys it. 0.5 m tall, looks along -Y
 BN={'root':((0,0,0),(0,0,.1),None),'body':((0,0,.02),(0,0,.2),'root'),'handle':((0,0,.36),(0,0,.5),'body'),'wing.L':((.19,0,.28),(.34,0,.32),'body'),'wing.R':((-.19,0,.28),(-.34,0,.32),'body'),'water':((0,0,.33),(0,0,.4),'body')};rig=armature('Brigade_Bucket',BN);b=B();b.bone='body';b.lathe([(.135,0),(.145,.012),(.200,.345),(.212,.350),(.212,.372),(.186,.370),(.180,.31)],['gold','red','gold','gold','gold','ink'],20)
 b.ring((0,0,.045),.153,.008,'gold',20,5);b.bone='water';b.mat='water';b.lathe([(.183,.32),(.170,.350),(.10,.372),(0,.380)],'RAW',16);b.uv=[[r,u if r!='RAW' else [(.1*i,.13*i) for i in range(len(f))]] for (r,u),f in zip(b.uv,b.f)];b.mat='paint'
 for x,y,z,r in((.10,.08,.43,.030),(-.12,.02,.45,.022),(.02,-.10,.44,.026)):b.mat='glow';b.ball((x,y,z),(r,r,r*1.3),'aqua',7,5);b.mat='paint'
 b.bone='body'
 for s in(-1,1):b.eye(V((s*.072,-.165,.225)),.062,(s*.25,-1,.05),look=(-s*.05,0),art='eyeblue',n=14,flat=.7);b.tube([(s*.03,-.225,.300),(s*.075,-.225,.318),(s*.12,-.195,.305)],[.007,.011,.005],'brown',6,sm=2,ends=True);b.bone='wing.'+('L' if s>0 else 'R');b.tube([(s*.185,.02,.27),(s*.27,.04,.33),(s*.37,.06,.33)],[(.05,.012),(.085,.012),(.03,.005)],'cream',8,up=(0,1,.3),sm=3,ends=True);b.bone='body'
 b.on(T((0,-.158,.112),(12,0,0))@FRONT());b.prism([(-.055,.022),(.055,.022),(.034,-.022),(0,-.036),(-.034,-.022)],.012,'mouth',None,.004);b.M=b.stack.pop()
 b.bone='handle';b.tube([(.205*cos(t),0,.35+.20*sin(t)) for t in(pi*i/10 for i in range(11))],.011,'chrome',6);b.make('Brigade_Bucket_Mesh',None,rig=rig,sharp=50)
 def f_(f):
  a=tau*(f-1)/12;D={'root':I4};D['body']=H=about((0,0,.18),E3(-10+4*sin(a),6*sin(a),0),(0,0,.03*sin(2*a)));D['handle']=H@about((0,0,.36),E3(16*sin(a),0,0));D['water']=H@about((0,0,.33),E3(5*sin(a),6*sin(a+1),0),(0,0,.01*sin(2*a)))
  for s,n in((1,'L'),(-1,'R')):D['wing.'+n]=H@about((s*.185,.02,.27),E3(0,-s*(42*sin(2*a)+6),0))
  return D
 absclip(rig,'Bucket_Fly',13,f_,1);return rig
def build():
 collection('Fire Brigade');A=[engine(),gun(),flame(),jet(),steam(),bucket()]
 if not globals().get('BORROW'):return A
 # the fish and his water come from squirt-gun.blend. Pictures borrow them
 ns=dict(globals());exec(open(SRC+'/squirt.py').read(),ns);O=[ns['fish']('Drill_Fish',True),ns['water']()];INSPECT.update({'Drill_Fish':BOWL+V((0,0,.30+.27*KB)),'Squirt_Water':BOWL+V((0,0,.30))})
 for o in O:o.scale=(KB,)*3
 return A+O
