# Popcorn cannon. A corn cob sits in a popcorn cart and shoots off its own kernels, which pop on whoever they hit.
# The cart stands still on its place on the car. The cob turns on it, around the middle of the rim, see RIM.
# Mini evolution, Movie Night: 3D glasses, film reels for wheels, and a tub of popcorn that nobody can walk past.
FILE='popcorn-cannon';RIM=V((0,0,.36));AX=.175
LOOPS=('Cob_Idle','Cob_Fire','MovieCob_Idle','MovieCob_Fire','Tub_Wait');LIMIT={'Popcorn_Cart_Mesh':8000,'Movie_Cart_Mesh':8000,'Popcorn_Cob_Mesh':9600,'Movie_Cob_Mesh':9900,'Movie_Tub_Mesh':10500}
LODS={'Kernel_Mesh':(.99,.4),'Pop_Burst_Mesh':(.40,.14),'Movie_Tub_Mesh':(.40,.12)}
ICON=('Popcorn_Cart+Popcorn_Cob','Cob_Fire',3,32,14)
INSPECT={'Popcorn_Cart':(0,0,0),'Popcorn_Cob':(0,0,.36),'Movie_Cart':(1.4,0,0),'Movie_Cob':(1.4,0,.36),'Kernel':(-1.0,0,.3),'Pop_Burst':(-1.8,0,.4),'Movie_Tub':(3.6,0,0)}
def flake(b,c,r,seed=0,n=8,l=5,husk=True):
 # one popped piece: a few fat lobes around a buttery middle
 q=random.Random(seed);c=V(c);R3=E3(q.uniform(0,360),q.uniform(0,360),q.uniform(0,360));b.ball(c,r*.55,'ball2',n,l)
 for i,d in enumerate(((1,.1,.25),(-.2,.95,.15),(-.95,-.2,.2),(.3,-.95,.1),(.05,.15,1),(.45,.55,-.7),(-.5,-.4,-.8))):d=R3@V(d).normalized();k=r*q.uniform(.36,.52);b.ball(c+d*r*.58,(k,k*q.uniform(.8,1),k*q.uniform(.85,1.05)),('cream','white','cream','yellow','cream','cream','white')[i],n,l)
 if husk:b.ball(c+R3@V((.45,.5,.55)).normalized()*r*.62,(r*.20,r*.16,r*.12),'joey',6,3)
def tub(b,r0,r1,h,n=32,stripe=2,rim=.016,sw=('red','cream')):
 b.lathe([(r0,0),(r0*1.02,h*.03),((r0+r1)/2,h*.5),(r1,h*.97),(r1*.96,h*.97),(r1*.93,h*.80),(0,h*.78)],lambda i,j:sw[(j//stripe)%2] if i<3 else 'brown',n);b.ring((0,0,h*.97),r1*.985,rim,'gold',n,6);b.ring((0,0,h*.02),r0*1.01,rim*.9,'gold',n,6)
def cart(name,movie):
 root=empty(name);b=B();b.box((.42,.40,.045),'navy',.016,T((0,0,.024)),2)
 with b.at((0,0,.045)):tub(b,.175,.245,.315)
 for k in range(15):a=tau*k/15;flake(b,(.215*cos(a),.215*sin(a),.365+.014*(k%3)),.054,k,6,4,k%3==0)
 for s in(-1,1):
  F=frame(Y,Z,X*s,(s*.262,0,.145)) if s>0 else frame(-Y,Z,X*s,(s*.262,0,.145));b.tube([(s*.17,0,.145),(s*.30,0,.145)],.020,'chrome',8)
  if movie:
   b.lathe([(.185,-.022),(.190,-.018),(.190,-.010),(.185,-.006)],'chrome',26,F);b.lathe([(.165,-.004),(.165,.016)],'xblack',26,F);b.lathe([(.185,.018),(.190,.022),(.190,.030),(.185,.034)],'chrome',26,F);b.disc((0,0,0),(0,0,1),.05,'gold',12,bulge=0) if 0 else None
   for k in range(5):a=tau*k/5;b.on(F);b.disc((.105*cos(a),.105*sin(a),.0355),(0,0,1),.047,'ink',12,up=Y);b.M=b.stack.pop()
   b.on(F);b.ball((0,0,.036),(.030,.030,.018),'red',10,5);b.M=b.stack.pop()
  else:
   b.on(F);b.ring((0,0,0),.128,.020,'rubber',26,7);b.ring((0,0,0),.108,.010,'gold',26,5)
   for k in range(8):a=tau*k/8;b.tube([(.02*cos(a),.02*sin(a),0),(.108*cos(a),.108*sin(a),0)],.0085,'yellow',5,cap=False)
   b.ball((0,0,.008),(.032,.032,.024),'red',10,6);b.M=b.stack.pop()
 # a sign on each side, so it reads from behind as well
 for s,F in((-1,FRONT),(1,BACK)):
  w,h=(.178,.089);b.on(T((0,s*.232,.185),(-s*8*-1,0,0))@F());b.box((2*w+.016,2*h+.016,.018),'gold',.007,None,1);b.prism([(-w,-h),(w,-h),(w,h),(-w,h)],.006,'red',None,0,T((0,0,.0115)),art=('showing' if movie else 'popcorn',-w,-h,w,h),back=False);b.M=b.stack.pop()
 b.make(name+'_Mesh',root,sharp=58);return root
CB={'root':((0,0,0),(0,0,.1),None),'body':((0,.05,.08),(0,.05,.24),'root'),'barrel':((0,.02,AX),(0,-.20,AX),'body'),'lids':((0,-.02,.36),(0,-.10,.36),'body'),'brow.L':((.075,-.05,.44),(.075,-.12,.44),'body'),'brow.R':((-.075,-.05,.44),(-.075,-.12,.44),'body'),'silk':((0,.08,.33),(0,.16,.42),'body'),'leaf.L':((.14,.02,.17),(.26,-.08,.20),'body'),'leaf.R':((-.14,.02,.17),(-.26,-.08,.20),'body'),'tail':((0,.24,.16),(0,.36,.14),'body')}
CR=[(-.10,.150),(.04,.152),(.18,.146),(.28,.128),(.36,.100),(.415,.070)]   # how far ahead, radius
def leaf(b,ang,L,w,flare,bone,y0=.255,sw='lime'):
 # one leaf of the husk: along the cob from behind, then it curls away
 d=V((sin(ang),0,cos(ang)));C=V((0,0,AX));p=[C+V((0,y0,0))+d*.045,C+V((0,y0-.05,0))+d*.115,C+V((0,.10,0))+d*.168,C+V((0,.10-L*.45,0))+d*.176,C+V((0,.10-L*.80,0))+d*(.182+flare*.35),C+V((0,.10-L,0))+d*(.190+flare)];b.bone=bone;b.tube(p,[(.030,.014),(w*.85,.016),(w,.014),(w*.92,.012),(w*.60,.010),(.004,.004)],sw,8,up=d,sm=3)
def cob(name,movie):
 rig=armature(name,CB);b=B();b.bone='body'
 # the turntable, and two brass arms that hold the cob
 b.lathe([(.120,-.045),(.130,-.030),(.130,.0),(.090,.022),(.0,.026)],'brass',20)
 for s in(-1,1):b.tube([(s*.085,.03,.0),(s*.150,.04,.06),(s*.182,.03,AX)],[.024,.020,.022],'brass',8,sm=2,ends=True);b.ball((s*.188,.03,AX),(.022,.034,.034),'gold',10,6)
 # the cob: rows of kernels, turning
 b.bone='barrel';b.lathe([(.120,-.12),(.128,.10),(.108,.28),(.078,.38),(.052,.41)],'gold',14,frame(X,Z,-Y,(0,0,AX)));N=13
 for i in range(9):
  u=.005+.047*i;r=interp(CR,u);n=N if i<7 else 10 if i<8 else 8
  for k in range(n):
   a=tau*(k+.5*(i%2))/n;d=V((sin(a),0,cos(a)));w=tau*r/n*.56;v0=len(b.v);b.ball((0,0,0),(w,.028,.024),('yellow','ball2','gold','yellow')[(k*5+i*3)%4],6,4)
   M=Matrix.Translation(V((0,-u,AX))+d*r)@frame(d.cross(Y),Y,d)
   for q in range(v0,len(b.v)):b.v[q]=M@b.v[q]
 F=frame(X,Z,-Y,(0,0,AX));b.lathe([(.046,.395),(.062,.402),(.066,.425),(.058,.442),(.044,.438),(.040,.40)],'brass',16,F,cap=False);b.disc((0,-.428,AX),(0,-1,0),.047,'xblack',14)
 # husk
 for k,(a,L,w,fl,bn) in enumerate(((0,.13,.070,.030,'body'),(pi,.30,.082,.050,'body'),(.95,.24,.078,.040,'body'),(-.95,.24,.078,.040,'body'),(1.75,.36,.084,.120,'leaf.L'),(-1.75,.36,.084,.120,'leaf.R'),(2.5,.28,.080,.035,'body'),(-2.5,.28,.080,.035,'body'),(.45,.02,.060,.030,'body'),(-.45,.02,.060,.030,'body'))):leaf(b,a,L,w,fl,bn,sw=('lime','lime','lime','lime','lime','lime','teal','teal','teal','teal')[k])
 b.bone='tail';b.tube([(0,.235,AX),(0,.295,AX-.005),(0,.345,AX-.035)],[.044,.032,.026],'lime',9,sm=2,ends=True)
 # silk: a quiff that shows from behind
 b.bone='silk'
 for k in range(9):x=(k-4)/4;z=.02*(1-x*x);b.tube([(x*.035,.105,.330),(x*.062,.120,.395+z),(x*.098,.165,.425+z*1.5),(x*.115,.215,.405+z)],[.016,.014,.010,.002],('orange','ball2','yellow')[k%3],6,sm=2)
 # eyes on top, like a crab. They look along the barrel
 for s,q,lb in((1,.070,'brow.L'),(-1,.060,'brow.R')):
  c=V((s*.074,-.030,.372));b.bone='body';b.tube([(s*.060,.020,.300),(s*.070,.0,.345)],[.050,.052],'lime',10,ends=True);b.ball(c+V((0,.018,0)),(q*1.12,q*.95,q*1.12),'lime',14,8)
  if not movie or 1:b.eye(c+V((0,-.012,0)),q,(s*.22,-1,.10),look=(-s*.05,0),art='eye',n=16,flat=.72)
  b.bone='lids';b.lid(c+V((0,-.010,0)),q*1.05,(s*.20,-1,.10),(0,0,1),'lime',.50,roll=s*-10,flat=.80)
  b.bone=lb;b.tube([(s*.020,-.082,.430),(s*.068,-.092,.462),(s*.125,-.064,.452)],[.011,.015,.006],'brown',7,sm=2,ends=True)
 if movie:
  # cardboard glasses, one red and one blue. The film trails behind like a scarf
  b.bone='body'
  for s,sw in((-1,'red'),(1,'halo')):
   F=T((s*.078,-.108,.378),(4,0,s*-9))@FRONT();w,h=.080,.062;b.prism([(-w,-h*.7),(-w*.8,-h),(w*.8,-h),(w,-h*.7),(w,h*.8),(w*.85,h),(-w*.85,h),(-w,h*.8)],.014,'white',None,.003,F);b.mat='glow';b.prism([(-w*.76,-h*.70),(w*.76,-h*.70),(w*.76,h*.72),(-w*.76,h*.72)],.020,sw,None,.003,F);b.mat='paint';b.prism([(-w*.60,h*.05),(-w*.22,h*.60),(-w*.02,h*.60),(-w*.46,-h*.10)],.0225,'white',None,0,F);b.tube([(s*.150,-.092,.395),(s*.168,.0,.392),(s*.150,.085,.372)],[(.012,.004)]*3,'white',6,sm=2)
  b.bone='tail';v0,f0=len(b.v),len(b.f);P=[V((.0,.18,.352)),V((.01,.25,.350)),V((-.02,.33,.330)),V((.03,.41,.345)),V((.0,.49,.310))];P=catmull(P,4);g=[(b.vt(p+V((-.055,0,.004))),b.vt(p+V((.055,0,-.004)))) for p in P];m=len(P)-1
  for i in range(m):b.fc((g[i][0],g[i][1],g[i+1][1],g[i+1][0]),'film',[(i/m,0),(i/m,1),((i+1)/m,1),((i+1)/m,0)]);b.fc((g[i+1][0],g[i+1][1],g[i][1],g[i][0]),'film',[((i+1)/m,0),((i+1)/m,1),(i/m,1),(i/m,0)])
 b.make(name+'_Mesh',None,rig=rig,sharp=55);A=V((0,.02,AX));BC=V((0,.05,.0));pre='MovieCob' if movie else 'Cob'
 def pose_(spin,back=0,bob=0,sq=1,tilt=(0,0,0),lid=0,br=0,silk=0,lf=0,tail=0):
  D={'root':I4};D['body']=H=Matrix.Translation(BC+V((0,back,bob)))@E3(*tilt).to_4x4()@Matrix.Diagonal((1/sq**.5,sq,1/sq**.5,1))@Matrix.Translation(-BC);D['barrel']=H@about(A,E3(0,spin,0));D['lids']=H@about((0,-.03,.372),E3(lid,0,0));D['brow.L']=H@Matrix.Translation(V((0,0,br)));D['brow.R']=H@Matrix.Translation(V((0,0,br*.6)));D['silk']=H@about((0,.10,.33),E3(silk,silk*.4,0));D['leaf.L']=H@about((.14,.10,AX),E3(0,0,-lf));D['leaf.R']=H@about((-.14,.10,AX),E3(0,0,lf));D['tail']=H@about((0,.24,AX),E3(tail,0,tail*.8));return D
 def idle(f):
  a=tau*(f-1)/48;w=max(0,1-abs((f-34)/3));return pose_(360/N*3*(f-1)/48,0,.006*sin(2*a),1+.012*sin(2*a),(1.5*sin(a),0,5*sin(a)),52*w,.008*sin(a),5*sin(2*a+1),7*sin(2*a),6*sin(2*a+.6))
 def fire(f):
  # three kernels each turn of the clip. It shivers more than it kicks, so it can go on for minutes
  a=tau*(f-1)/12;k=.5+.5*cos(3*a);return pose_(-360*(f-1)/12,.022*k,.004*sin(3*a),1-.05*k,(-1.6*k,1.6*sin(a),0),-20,.014+.006*k,-16+9*sin(3*a),14+9*sin(3*a+1),-8*k)
 absclip(rig,pre+'_Fire',13,fire,1);absclip(rig,pre+'_Idle',49,idle,1);return rig
def kernel():
 rig=armature('Kernel',{'root':((0,0,0),(0,0,.1),None),'k':((0,0,0),(0,-.1,0),'root')});b=B();b.bone='k';b.mat='glow';b.lathe([(0,-.155),(.060,-.125),(.098,-.060),(.104,.0),(.082,.075),(.036,.135),(0,.150)],['orange','yellow','yellow','yellow','cream','cream'],10,frame(X,Z,-Y)@T(s=(1,.72,1)));b.make('Kernel_Mesh',None,rig=rig);A=V((0,0,0))
 absclip(rig,'Kernel_Fly',9,lambda f:{'root':I4,'k':about(A,E3(-360*(f-1)/8,0,0)@E3(0,30*sin(tau*(f-1)/8),0))},1);return rig
def pop():
 # a kernel swells up and jumps open, and small ones fly off. One metre across at its widest, on frame 5
 q=random.Random(11);D_=[V((cos(tau*i/7+.3),sin(tau*i/7+.3),q.uniform(.25,1.0))) for i in range(7)];BN={'root':((0,0,0),(0,0,.1),None),'big':((0,0,0),(0,0,.2),'root')};BN.update({'s%d'%i:((0,0,0),(0,0,.1),'root') for i in range(7)});rig=armature('Pop_Burst',BN);b=B();b.mat='glow';b.bone='big';flake(b,(0,0,0),.36,3,11,7)
 for i in range(7):b.bone='s%d'%i;flake(b,(0,0,0),.125,20+i,7,4,False)
 b.make('Pop_Burst_Mesh',None,rig=rig,sharp=60)
 def f_(f):
  t=(f-1)/24;k=ease([(1,.16),(2,.30),(4,1.18),(6,.96),(9,1.0),(13,.45),(15,.02)],f);D={'root':I4,'big':about((0,0,0),E3(40*t*6,70*t*6,30),(0,0,.9*t-2.6*t*t),k)}
  for i,d in enumerate(D_):s=ease([(1,.02),(3,.02),(4,1.1),(11,1),(15,.02)],f);u=max(0,t-.10);D['s%d'%i]=about((0,0,0),E3(900*u*(1 if i%2 else -1),700*u,0),(d.x*2.0*u**.75,d.y*2.0*u**.75,d.z*2.4*u-5.2*u*u),s)
  return D
 absclip(rig,'Pop_Burst',15,f_,1);return rig
def movie_tub():
 # stands in the crowd, 2 m high. Everybody around it sits down to eat until it pops
 H_=1.45;BN={'root':((0,0,0),(0,0,.3),None),'tub':((0,0,0),(0,0,.8),'root'),'heap':((0,0,1.3),(0,0,1.8),'tub'),'lids':((0,-.55,1.0),(0,-.8,1.0),'tub')};q=random.Random(5);PC=[]
 for i in range(14):a=tau*i/14*2.0+.2;r=(.62,.34)[i%2];PC.append(V((r*cos(a),r*sin(a),1.52+(.0,.24)[i%2]+q.uniform(-.04,.05))))
 PC.append(V((0,0,1.98)));BN.update({'p%d'%i:(p,p+V((0,0,.2)),'heap') for i,p in enumerate(PC)});rig=armature('Movie_Tub',BN);b=B();b.bone='tub';tub(b,.52,.76,H_,36,2,.045)
 b.ball((0,0,1.36),(.70,.70,.30),'yellow',18,6,z0=.5)
 for i,p in enumerate(PC):b.bone='p%d'%i;flake(b,p,.265,40+i,7,5)
 # face: big round eyes and an open, happy mouth right on the stripes
 fr=lambda z:-(.52+.24*z/H_)
 b.bone='tub'
 for s in(-1,1):c=V((s*.235,fr(1.02)*.955,1.02));b.eye(c,(.165,.185),(s*.28,-1,-.06),look=(-s*.04,.03),art='eyeblue',n=18,flat=.45);b.bone='lids';b.lid(c,(.172,.19),(s*.28,-1,-.06),(0,0,1),'red',.62,flat=.52);b.bone='tub'
 pts=[(-.21,.10),(.21,.10),(.17,-.03),(.09,-.105),(0,-.125),(-.09,-.105),(-.17,-.03)];M_=T((0,fr(.62)-.006,.62),(-9.5,0,0))@FRONT();b.prism(pts,.05,'mouth','ink',.012,M_);b.prism([(-.115,-.045),(.0,-.015),(.115,-.045),(.06,-.095),(0,-.108),(-.06,-.095)],.058,'tongue',None,.008,M_)
 for s in(-1,1):b.ball((s*.36,fr(.76)*.915,.76),(.075,.03,.055),'coral',10,5)
 b.make('Movie_Tub_Mesh',None,rig=rig,sharp=55);O=V((0,0,0))
 def pose_(sq=1,bob=0,lean=(0,0,0),lid=0,heap=0,hop=None,out=None,k=1):
  D={'root':I4,'tub':(M:=Matrix.Translation(V((0,0,bob)))@E3(*lean).to_4x4()@Matrix.Diagonal((k/sq**.5,k/sq**.5,k*sq,1)))};D['heap']=M@Matrix.Translation(V((0,0,heap)));D['lids']=M@about((0,fr(1.02)*.95,1.02),E3(lid,0,0))
  for i,p in enumerate(PC):
   D['p%d'%i]=D['heap']@Matrix.Translation(V((0,0,hop(i) if hop else 0)))
   if out is not None:d=V((p.x,p.y,.55+.25*(i%3))).normalized();s=max(.02,1-smoothstep(.45,1,out));u=out*1.0;D['p%d'%i]=Matrix.Translation(p+V((d.x*3.1*u,d.y*3.1*u,d.z*3.4*u-3.8*u*u)))@E3(500*u*(1 if i%2 else -1),360*u,0).to_4x4()@Matrix.Scale(s*(1+.35*sin(pi*min(1,u*3))),4)@Matrix.Translation(-p)
  return D
 def land(f):sq=ease([(1,1.25),(3,.62),(6,1.16),(9,.94),(12,1)],f);return pose_(sq,0,(0,0,0),-20 if f<8 else 0,ease([(1,0),(3,-.10),(6,.42),(10,.0),(13,0)],f))
 def wait(f):a=tau*(f-1)/24;return pose_(1+.035*sin(2*a),0,(0,4*sin(a),0),0,0,lambda i:.13*max(0,sin(2*a+i*2.1)))
 def burst(f):
  t=(f-1)/24;return pose_(ease([(1,1),(4,.70),(6,1.35),(8,1.1),(16,1)],f),0,(0,0,0),-30,0,None,max(0,(f-5)/13) if f>5 else None,ease([(1,1),(5,1.10),(9,.5),(11,.02),(18,.02)],f))
 absclip(rig,'Tub_Land',13,land,1);absclip(rig,'Tub_Burst',18,burst,1);absclip(rig,'Tub_Wait',25,wait,1);return rig
def build():
 collection('Popcorn cannon');return [cart('Popcorn_Cart',False),cob('Popcorn_Cob',False),cart('Movie_Cart',True),cob('Movie_Cob',True),kernel(),pop(),movie_tub()]
