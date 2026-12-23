# Flip-flop launcher. A centipede with far too many flip-flops, still in the shoe box, slaps the closest surfer.
# The box stays on its place on the car. The centipede turns in it, around the middle of the box floor.
# Mini evolution, Sole Mates: heart glasses, and a giant left and right one that find each other over a group of surfers.
FILE='flip-flop-launcher'
LOOPS=('Pede_Idle','MatesPede_Idle');LIMIT={'Centipede_Mesh':10000,'Mates_Centipede_Mesh':10300}
LODS={'FlipFlop_%d_Mesh'%i:(.99,.45) for i in(1,2,3,4)};LODS.update({'Slap_Star_Mesh':(.6,.3),'Sole_Mates_Mesh':(.40,.12)})
ICON=('Shoe_Box+Centipede','Pede_Throw',3,28,14);KEEP=('lids.L','lids.R')
INSPECT={'Shoe_Box':(0,0,0),'Centipede':(0,0,0),'Mates_Box':(1.4,0,0),'Mates_Centipede':(1.4,0,0),'FlipFlop_1':(-1,0,.3),'FlipFlop_2':(-1.6,0,.3),'FlipFlop_3':(-2.2,0,.3),'FlipFlop_4':(-2.8,0,.3),'Slap_Star':(-4.2,0,.6),'Sole_Mates':(6,0,0)}
RIMS=('red','teal','pink','yellow');STRAPS=('yellow','orange','aqua','violet')
SOLE=[(-.02,-.50),(.10,-.485),(.165,-.40),(.165,-.27),(.135,-.10),(.140,.06),(.185,.22),(.200,.34),(.165,.44),(.08,.50),(-.03,.495),(-.13,.43),(-.185,.31),(-.180,.16),(-.145,.0),(-.140,-.16),(-.165,-.30),(-.150,-.42),(-.095,-.485)]
def flop(b,k,M,L=1,th=.085,fine=1,side=1,mat=None):
 # one flip-flop, L long. Sole flat in XY, toes to +Y, straps on +Z. k picks the colours, side -1 is the left one
 P=[(side*x*L,y*L) for x,y in SOLE];h=th*L
 if fine>1:P=[(p.x,p.y) for p in catmull([V((*p,0)) for p in P],fine,True)]
 if fine<1:P=P[::2]
 b.prism(P,h*.55,'white',RIMS[k],0,M@T((0,0,-h*.26)),back=True);b.prism(P,h*.5,'cream',RIMS[k],h*.16,M@T((0,0,h*.22)),art=('sole%d'%(k+1),-.21*L,-.51*L,.21*L,.51*L),back=False)
 t=(-side*.045*L,.285*L,h*.4);n=5 if fine<1 else 7;q=4 if fine<1 else 6
 for s in(-1,1):
  e=(s*.150*L,-.04*L,h*.35);p=[V(t),V((t[0]+s*.030*L,.235*L,.105*L)),V((s*.115*L,.09*L,.125*L)),V(e)];b.on(M);b.tube(p,[(.020*L,.014*L),(.036*L,.014*L),(.040*L,.014*L),(.026*L,.014*L)],STRAPS[k],n,up=Z,sm=q//2);b.M=b.stack.pop()
 b.on(M);b.ball((t[0]+0,.262*L,.100*L),(.030*L,.030*L,.024*L),STRAPS[k],8,5);b.M=b.stack.pop()
def heart(r):return [(r*.062*16*sin(t)**3,r*.062*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))) for t in(tau*i/20 for i in range(20))]
def box(name,mates):
 root=empty(name);b=B();w,d,h=.33,.25,.215;sw='pink' if mates else 'orange';e='red' if mates else 'teal'
 b.box((2*w+.02,2*d+.02,.03),'navy',.012,T((0,0,.016)),1)
 for s in(-1,1):b.box((2*w,.026,h),sw,.008,T((0,s*d,.03+h/2)),1);b.box((.026,2*d,h),sw,.008,T((s*w,0,.03+h/2)),1)
 b.tube([(-w,-d,.03+h),(w,-d,.03+h),(w,d,.03+h),(-w,d,.03+h)],.017,e,6,closed=True);b.box((2*w-.03,2*d-.03,.02),'cream',.004,T((0,0,.15)),1)
 # tissue paper that stands up out of the box
 q=random.Random(4)
 for i in range(14):
  a=tau*i/14;x,y=(w-.05)*max(-1,min(1,1.35*cos(a))),(d-.05)*max(-1,min(1,1.35*sin(a)));k=q.uniform(.8,1.25);b.tube([(x*.8,y*.8,.15),(x*.97,y*.97,.24),(x*1.08,y*1.10,.24+.065*k)],[(.075,.012),(.070,.010),(.012,.004)],('white','cream')[i%2],6,up=(cos(a),sin(a),.2),sm=2)
 for s,F in((-1,FRONT),(1,BACK)):
  b.on(T((0,s*(d+.016),.138))@F());b.prism([(-.19,-.085),(.19,-.085),(.19,.085),(-.19,.085)],.012,'gold',None,.003,art=('shoebox',-.19,-.085,.19,.085),back=False);b.M=b.stack.pop()
 # spare pairs on the ends, where the rubber band holds them
 for s in(-1,1):
  M=frame(Y,Z,X*s,(s*(w+.045),0,.150)) if s>0 else frame(-Y,Z,-X,(s*(w+.045),0,.150))
  if mates:b.prism(heart(.105),.040,'red',None,.010,M);b.prism(heart(.070),.050,'pink',None,.008,M)
  else:
   for j in(-1,1):flop(b,1 if s>0 else 2,M@T((j*.062,0,0),(0,0,-j*9)),.235,.10,.5,j)
 b.make(name+'_Mesh',root,sharp=45);return root
SEG=[((0,.055,.215),.128),((0,.100,.325),.122),((0,.095,.430),.116),((0,.045,.525),.112)];HEAD=V((0,-.035,.655))
PB={'root':((0,0,0),(0,0,.1),None),'s0':((0,.02,.15),(0,.09,.27),'root'),'s1':((0,.09,.27),(0,.10,.38),'s0'),'s2':((0,.10,.38),(0,.07,.48),'s1'),'s3':((0,.07,.48),(0,.0,.57),'s2'),'head':((0,.0,.57),(0,-.06,.74),'s3'),'lids':((0,-.12,.70),(0,-.18,.70),'head'),'brows':((0,-.12,.78),(0,-.18,.78),'head'),'feel':((0,-.02,.78),(0,.0,.86),'head')}
LEG={}
for i in range(3):
 for s in(-1,1):
  c,r=SEG[i];c=V(c);h=c+V((s*r*.80,-.045,-.02));f=c+V((s*(r+.095),-.115+.02*i,-.005+.012*i));n='l%d%s'%(i,'L' if s>0 else 'R');LEG[n]=(h,f,s,i);PB[n]=(h,f,'s%d'%i)
ARM={}
for s in(-1,1):n='arm.'+('L' if s>0 else 'R');h=V((s*.090,.030,.535));f=V((s*.265,-.020,.660));ARM[n]=(h,f,s);PB[n]=(h,f,'s3');PB['shoe.'+n[-1]]=(f,f+V((0,-.08,0)),n)
def pede(name,mates):
 rig=armature(name,PB);b=B();body='violet' if mates else 'lime';belly='pink' if mates else 'yellow'
 for i,(c,r) in enumerate(SEG):
  b.bone='s%d'%i;c=V(c);b.ball(c,(r*1.06,r,r*.74),body,18,10);b.ball(c+V((0,-r*.30,-.004)),(r*.80,r*.80,r*.62),belly,16,9);b.ring((0,0,0),r*.90,.010,'gold' if i%2 else 'teal',18,5,M=T(c+V((0,0,r*.60)),((-6,2,12,26)[i],0,0)))
  if i:b.ball(c+V((0,r*.96,0)),(.030,.026,.030),'gold',8,5)
 for n,(h,f,s,i) in LEG.items():
  b.bone=n;b.tube([h,h.lerp(f,.5)+V((0,0,.022)),f],[.026,.021,.022],body,7,sm=2,ends=True);b.ball(f,(.030,.036,.024),body,8,5);flop(b,(i*2+(s>0))%4,Matrix.Translation(f+V((s*.004,-.020,-.026)))@E3(-12,s*-12,180-s*-18).to_4x4(),.175,.12,.5,s)
 for n,(h,f,s) in ARM.items():
  b.bone=n;b.tube([h,h.lerp(f,.45)+V((s*.018,0,-.022)),f],[.034,.028,.030],body,9,sm=3,ends=True);b.ball(f,(.040,.040,.036),body,10,6);b.bone='shoe.'+n[-1];flop(b,0 if s>0 else 2,Matrix.Translation(f+V((s*.018,.0,.030)))@E3(0,s*62,180+s*8).to_4x4(),.255,.11,1,s)
 # head: a big round face on the end
 b.bone='head';b.ball(HEAD,(.150,.138,.128),body,20,12)
 for s in(-1,1):
  c=HEAD+V((s*.066,-.098,.052));b.bone='head';b.eye(c,(.064,.072),(s*.30,-1,.12),look=(-s*.06,0),art='eyevio' if not mates else 'eye',n=18,flat=.74);b.bone='lids';b.lid(c,(.067,.075),(s*.30,-1,.12),(0,0,1),body,.55,flat=.82)
  b.bone='brows';b.tube([(HEAD.x+s*.022,-.170,.785),(s*.070,-.160,.806),(s*.120,-.115,.796)],[.007,.012,.005],'brown',7,sm=2,ends=True);b.bone='head';b.ball(HEAD+V((s*.112,-.092,-.028)),(.024,.018,.018),'coral',8,5)
  b.bone='feel';b.tube([(s*.045,-.030,.770),(s*.075,-.020,.815),(s*.115,-.045,.835)],[.010,.008,.007],body,6,sm=2,ends=True);b.ball((s*.120,-.050,.836),(.020,.020,.020),'gold' if not mates else 'red',8,5)
 b.bone='head';b.on(T(HEAD+V((0,-.131,-.046)),(18,0,0))@FRONT());b.prism([(-.050,.016),(.050,.016),(.034,-.018),(0,-.030),(-.034,-.018)],.018,'mouth',None,.004);b.prism([(-.026,-.010),(0,-.004),(.026,-.010),(0,-.026)],.024,'tongue',None,.002);b.M=b.stack.pop()
 if mates:
  for s in(-1,1):
   F=T(HEAD+V((s*.074,-.172,.056)),(4,0,s*13))@FRONT();b.prism(heart(.092),.016,'red',None,.004,F);b.mat='glow';b.prism(heart(.066),.024,'pink',None,.003,F);b.mat='paint';b.prism([(-.034,.010),(-.018,.034),(-.006,.034),(-.026,.004)],.0265,'white',None,0,F);b.tube([(s*.150,-.170,.715),(s*.162,-.09,.712),(s*.150,-.005,.700)],[.007]*3,'red',6,sm=2)
  b.tube([(-.018,-.196,.715),(.018,-.196,.715)],.007,'red',6)
 else:
  # a sweatband for a professional thrower
  b.ring((0,0,0),(.128,.118),.017,'red',22,7,M=T(HEAD+V((0,.012,.080)),(-10,0,0)));b.ring((0,0,0),(.132,.122),.006,'white',22,5,M=T(HEAD+V((0,.012,.080)),(-10,0,0)))
 b.make(name+'_Mesh',None,rig=rig,sharp=55);pre='MatesPede' if mates else 'Pede';O=V((0,.02,.15))
 def pose_(bend=(0,0,0),head=(0,0,0),arm=0,shoe=1,legs=lambda i,s:0,lid=0,br=0,feel=0,sq=1):
  D={'root':I4};M=I4
  for i in range(4):h=V(PB['s%d'%i][0]);M=M@about(h,E3(*[x/4 for x in bend]))@(Matrix.Translation(h)@Matrix.Diagonal((1/sq**.125,1/sq**.125,sq**.25,1))@Matrix.Translation(-h));D['s%d'%i]=M
  D['head']=H=M@about((0,.0,.57),E3(*head));D['lids']=H@about(HEAD+V((0,-.09,.052)),E3(lid,0,0));D['brows']=H@Matrix.Translation(V((0,0,br)));D['feel']=H@about((0,-.03,.77),E3(feel,0,0))
  for n,(h,f,s,i) in LEG.items():D[n]=D['s%d'%i]@about(h,E3(legs(i,s),0,0))
  for n,(h,f,s) in ARM.items():D[n]=A=M@about(h,E3(arm if not isinstance(arm,tuple) else arm[s>0],0,0));D['shoe.'+n[-1]]=A@about(f,None,(0,0,0),max(.02,shoe if not isinstance(shoe,tuple) else shoe[s>0]))
  return D
 def idle(f):a=tau*(f-1)/48;w=max(0,1-abs((f-22)/3));return pose_((3*sin(2*a),9*sin(a),0),(3*sin(2*a+1),-6*sin(a),6*sin(a)),(8*sin(2*a),-8*sin(2*a)),1,lambda i,s:16*sin(2*a+i*1.2+(s>0)*pi),50*w,.006*sin(a),8*sin(2*a),1+.02*sin(2*a))
 def throw(f):
  # winds up, whips forward on frame 5, and puts on the next pair
  k=ease([(1,0),(3,-62),(5,78),(7,60),(13,0)],f);bd=ease([(1,0),(3,-22),(5,30),(8,10),(13,0)],f);return pose_((bd,0,0),(-bd*.55,0,0),k,1 if f<5 else ease([(5,.02),(9,.02),(12,1.15),(13,1)],f),lambda i,s:bd*.8*(1 if (i+(s>0))%2 else -1),-18 if f<9 else 0,ease([(1,0),(3,.014),(5,-.012),(13,0)],f),-bd,ease([(1,1),(3,.88),(5,1.12),(8,.98),(13,1)],f))
 absclip(rig,pre+'_Throw',13,throw,1);absclip(rig,pre+'_Idle',49,idle,2);return rig
def shot(k):
 # 0.6 m long, its origin in the middle. The game spins it
 n='FlipFlop_%d'%(k+1);root=empty(n);b=B();flop(b,k,I4,.60,.12,1);b.make(n+'_Mesh',root,sharp=45);return root
def slap():
 # the slap itself: a comic star that jumps open and is gone, 1.2 m across on frame 4
 N=10;rig=armature('Slap_Star',{'root':((0,0,0),(0,0,.1),None),'star':((0,0,0),(0,0,.2),'root'),'in':((0,0,0),(0,0,.1),'root'),'bits':((0,0,0),(0,.1,0),'root')});b=B();b.mat='glow'
 dirs=[]
 for i in range(12):z=1-2*(i+.5)/12;a=i*2.399963;s=sqrt(1-z*z);dirs.append(V((s*cos(a),s*sin(a),z)))
 b.bone='star';b.ball((0,0,0),.24,'orange',12,8)
 for i,d in enumerate(dirs):b.tube([d*.12,d*(.60 if i%2 else .46)],[.150,.006],('orange','red')[i%2],5,cap=False)
 b.bone='in';b.ball((0,0,0),.29,'yellow',12,8)
 for i,d in enumerate(dirs):d=V((d.y,d.z,d.x));b.tube([d*.18,d*(.47 if i%2 else .39)],[.120,.006],('yellow','white')[i%2],5,cap=False)
 b.make('Slap_Star_Mesh',None,rig=rig,sharp=25)
 def f_(f):k=ease([(1,.25),(3,1.15),(5,1.0),(8,.75),(11,.02)],f);j=ease([(1,.4),(3,1.0),(5,1.08),(8,.6),(11,.02)],f);return {'root':I4,'star':about((0,0,0),E3(0,0,6*f),(0,0,0),k),'in':about((0,0,0),E3(0,0,-8*f),(0,0,0),j),'bits':I4}
 absclip(rig,'Slap_Hit',11,f_,1);return rig
def mates():
 # a giant left and right one. They stand 1.9 m apart with their soles to each other, clap on frame 14, and leave hearts behind
 L=2.7;HX=1.25;BN={'root':((0,0,0),(0,0,.3),None)}
 for s,n in((1,'L'),(-1,'R')):BN['flop.'+n]=((s*HX,0,.1),(s*HX,0,1.5),'root');BN['lids.'+n]=((s*HX,-.4,2.3),(s*HX,-.7,2.3),'flop.'+n)
 HS=[V((.55*cos(a),.40*sin(a),1.2+.35*(i%3))) for i,a in enumerate(tau*i/7 for i in range(7))];BN.update({'h%d'%i:(p,p+V((0,0,.2)),'root') for i,p in enumerate(HS)});rig=armature('Sole_Mates',BN);b=B()
 for s,n,k in((1,'L',2),(-1,'R',0)):
  b.bone='flop.'+n;b.on(frame(Y*-s*1,Z,X*s,(s*HX,0,L/2+.08)));flop(b,k,I4,L,.13,2,1);b.M=b.stack.pop()
  # the face is on the edge of the sole, near the toes, so both look the same way
  for j in(-1,1):
   c=V((s*(HX+.21+j*.155),-.50,2.02));b.bone='flop.'+n;b.ball(c+V((0,.09,0)),(.176,.17,.176),RIMS[k],14,8);b.eye(c,.150,(j*.18,-1,.05),look=(-s*.10,0),art='eyeblue' if s>0 else 'eye',n=18,flat=.72);b.bone='lids.'+n;b.lid(c,.157,(j*.18,-1,.05),(0,0,1),RIMS[k],.60,flat=.80)
  b.bone='flop.'+n;b.on(T((s*(HX+.03),-.40,1.66),(2,0,0))@FRONT());b.prism([(-.14,.06),(.14,.06),(.10,-.05),(0,-.10),(-.10,-.05)],.09,'mouth',None,.01);b.prism([(-.07,-.03),(0,-.005),(.07,-.03),(0,-.085)],.105,'tongue',None,.006);b.M=b.stack.pop()
 b.mat='glow'
 for i,p in enumerate(HS):b.bone='h%d'%i;b.prism(heart(.20),.10,('red','pink')[i%2],None,.03,T(p,(0,0,i*40))@FRONT())
 b.make('Sole_Mates_Mesh',None,rig=rig,sharp=40)
 def f_(f):
  g=ease([(1,.02),(5,1.12),(7,1),(26,1),(30,.02)],f);gap=ease([(1,.0),(7,.0),(10,.42),(14,-1.05),(16,-.96),(18,-1.05),(24,-1.02),(30,-.9)],f);up=ease([(1,.9),(6,.25),(10,.45),(14,.0),(20,0),(30,.5)],f);sq=ease([(1,1),(13,1.05),(14,.86),(17,1.08),(20,1)],f);D={'root':I4}
  for s,n in((1,'L'),(-1,'R')):
   t=ease([(1,0),(9,20),(12,12),(14,0),(30,0)],f);M=Matrix.Translation(V((s*(HX+gap),0,up)))@E3(0,s*t,0).to_4x4()@Matrix.Diagonal((g,g,g*sq,1))@Matrix.Translation(V((-s*HX,0,0)));D['flop.'+n]=M;D['lids.'+n]=M@about((s*HX,-.45,2.02),E3(-20 if f<13 else 48*smoothstep(14,17,f),0,0))
  for i,p in enumerate(HS):u=max(0,(f-14)/24);k=ease([(1,.02),(14,.02),(17,1.2),(24,1),(30,.02)],f);D['h%d'%i]=about(p,E3(0,20*sin(5*u+i),200*u),(p.x*2.6*u,p.y*3.0*u,2.4*u),k)
  return D
 absclip(rig,'Mates_Clap',30,f_,1);return rig
def build():
 collection('Flip-flop launcher');return [box('Shoe_Box',False),pede('Centipede',False),box('Mates_Box',True),pede('Mates_Centipede',True)]+[shot(k) for k in range(4)]+[slap(),mates()]
