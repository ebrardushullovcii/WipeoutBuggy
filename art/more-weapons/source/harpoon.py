# Harpoon chain. Long, thin and pointed at the front: nature already made a harpoon, and it is called a dachshund.
# He lives in a kennel that is really a launcher, flies out on an anchor chain, bites a surfer by the shorts and gets reeled in.
SET=3
from regions3 import R as REG
def dog(name,root):
 # nose towards -Y, the ring for the chain at the origin, on his harness above the tail
 bones={'root':((0,0,0),(0,0,.25),None),'rear':((0,-.25,-.10),(0,-.70,-.10),'root'),'front':((0,-.72,-.10),(0,-1.15,-.08),'rear'),'head':((0,-1.20,.02),(0,-1.55,.10),'front'),'jaw':((0,-1.44,.06),(0,-1.75,.02),'head'),
  'ear.L':((.15,-1.34,.26),(.36,-1.2,.05),'head'),'ear.R':((-.15,-1.34,.26),(-.36,-1.2,.05),'head'),'leg.F':((0,-1.08,-.18),(0,-1.08,-.40),'front'),'leg.B':((0,-.14,-.18),(0,-.14,-.40),'rear'),'tail':((0,.06,-.02),(0,.42,.10),'rear')}
 rig=armature(name+'_Rig',bones,root);b=B();w=lambda y:{'rear':smoothstep(-.95,-.50,y),'front':1-smoothstep(-.95,-.50,y)};uv=lambda u,v:(u,v)
 R_=[(.10,-.10,0,0),(.07,-.10,.12,.12),(-.06,-.10,.195,.20),(-.30,-.11,.19,.195),(-.60,-.12,.175,.18),(-.90,-.11,.185,.195),(-1.10,-.08,.215,.23),(-1.25,-.01,.18,.19),(-1.36,.05,.10,.10)]
 b.loft([((0,y,z),X*r,Z*q) for y,z,r,q in R_],'coat',16,ws=[w(r[0]) for r in R_],uv=uv)
 # harness with a big ring, and his number
 for y in(-.02,-1.02):b.bone=w(y);r=.212 if y>-.5 else .238;b.ring((0,0,0),(r,r*1.03),.030,'coral',20,6,M=FRONT((0,y,-.10 if y>-.5 else -.085)))
 b.bone=w(-.5);b.box((.075,1.02,.035),'coral',.012,T((0,-.52,.085)),1);b.bone='rear';b.ring((0,0,0),.075,.024,'chrome',14,6,M=SIDE((0,.0,.165)))
 for s in(-1,1):b.bone=w(-.62);b.lathe([(.125,-.02),(.125,.014)],'coral',16,aim((s*.178,-.62,-.09),(s,0,.1)));b.disc((s*.194,-.62,-.088),(s,0,.1),.108,'five',16)
 # head
 b.bone='head';b.tube([(0,-1.18,-.02),(0,-1.34,.12)],[.17,.17],'dog',12)
 b.loft([((0,y,z),X*a,Z*h) for y,z,a,h in((-1.16,.17,0,0),(-1.19,.17,.14,.13),(-1.30,.18,.225,.205),(-1.44,.165,.215,.185),(-1.56,.125,.15,.125),(-1.70,.10,.115,.085),(-1.82,.095,.095,.070),(-1.88,.095,.055,.045),(-1.895,.095,0,0))],lambda i,j:'dogtan' if j in(0,1,14,15) or i>4 else 'dog',16)
 b.ball((0,-1.885,.125),(.072,.055,.058),'nose',10,6)
 for s in(-1,1):
  b.bone='head';c=V((s*.118,-1.475,.265));d=V((s*.34,-1,.20)).normalized();b.eye(c,(.098,.112),d,look=(-.12*s,-.02),art='eyemad',n=16,flat=.62,rim='nose');b.tube([(s*.030,-1.575,.352),(s*.11,-1.585,.395),(s*.215,-1.50,.425)],[(.016,.022),(.026,.034),(.010,.010)],'dogdk',7,sm=2,ends=True)
  for y,x in((-1.62,.112),(-1.72,.095),(-1.81,.078)):b.lathe([(.018,0),(0,.055)],'tooth',5,aim((s*x,y,.045),(0,0,-1)))
  n='ear.L' if s>0 else 'ear.R';b.bone=n;b.tube([(s*.17,-1.32,.27),(s*.27,-1.27,.20),(s*.35,-1.19,.06),(s*.36,-1.14,-.08)],[(.045,.05),(.055,.10),(.05,.135),(.02,.04)],'dogdk',9,up=Y,sm=2,ends=True)
 b.bone='jaw';b.loft([((0,y,z),X*a,Z*h) for y,z,a,h in((-1.40,.045,0,0),(-1.43,.040,.11,.045),(-1.58,.030,.105,.040),(-1.72,.028,.088,.034),(-1.82,.030,.062,.026),(-1.845,.030,0,0))],lambda i,j:'mouth' if j in(5,6,7,8) else 'dogtan',14);b.ball((.01,-1.70,.060),(.055,.14,.018),'tongue',9,5)
 for s in(-1,1):
  for y,x in((-1.66,.080),(-1.77,.060)):b.lathe([(.016,0),(0,.045)],'tooth',5,aim((s*x,y,.050),(0,0,1)))
 # harpoon helmet: steel cap, long point, two barbs
 b.bone='head';ax=V((0,-1,.10)).normalized();b.ball((0,-1.315,.235),(.232,.225,.20),'steel',16,7,z0=.50);b.lathe([(.225,.0),(.248,.004),(.248,.030),(.225,.034)],'gold',18,T((0,-1.315,.222),s=(1,.97,1)),cap=False)
 P=V((0,-1.36,.425));b.lathe([(.085,-.08),(.092,.0),(.070,.04),(.060,.30),(.105,.31),(0,.66)],['steel','gold','steel','chrome','chrome'],12,aim(P,ax))
 for s in(-1,1):b.tube([P+ax*.40+X*s*.055,P+ax*.27+X*s*.14,P+ax*.15+X*s*.175],[.034,.030,0],'chrome',6,sm=2)
 b.tube([(s_*.225,-1.33,z) for s_,z in((-1,.23),)]+[(-.20,-1.35,.03),(0,-1.36,-.08),(.20,-1.35,.03),(.225,-1.33,.23)],(.012,.026),'brown',6,sm=2,up=Y)
 # short legs, big paws
 for n,y in(('leg.F',-1.08),('leg.B',-.14)):
  b.bone=n
  for s in(-1,1):b.tube([(s*.135,y,-.17),(s*.155,y-.01,-.29),(s*.155,y-.03,-.38)],[.085,.066,.058],'dog',8,sm=2);b.ball((s*.155,y-.055,-.405),(.078,.105,.050),'dogtan',9,5);[b.ball((s*.155+x,y-.145,-.408),(.024,.03,.024),'dogtan',6,3) for x in(-.045,0,.045)]
 b.bone='tail';b.tube([(0,.04,-.05),(0,.20,.0),(0,.34,.09),(0,.45,.21)],[.055,.042,.030,.012],'dogdk',8,sm=2,ends=True)
 b.make(name+'_Mesh',None,rig=rig,sharp=60);return rig
def dogpose(M=I4,rear=(0,0,0),front=(0,0,0),head=(0,0,0),jaw=0,ear=(0,0),lf=0,lb=0,tail=(0,0,0),k=1):
 D={'root':M};D['rear']=M@about((0,-.72,-.10),E3(*rear));D['front']=M@about((0,-.72,-.10),E3(*front));D['head']=D['front']@about((0,-1.22,.02),E3(*head));D['jaw']=D['head']@about((0,-1.44,.06),E3(jaw,0,0))
 for s,n in((1,'ear.L'),(-1,'ear.R')):D[n]=D['head']@about((s*.17,-1.32,.27),E3(ear[1],s*ear[0],0))
 D['leg.F']=D['front']@about((0,-1.08,-.16),E3(lf,0,0));D['leg.B']=D['rear']@about((0,-.14,-.16),E3(lb,0,0));D['tail']=D['rear']@about((0,.05,-.05),E3(*tail));return D
def hound():
 root=empty('HarpoonDog');rig=dog('Dog',root)
 def fly(f):
  # paws first, ears flapping, tail as a propeller
  a=tau*(f-1)/12;return dogpose(about((0,-.7,-.1),E3(0,14*sin(a),0),Z*.03*sin(2*a)),(2*sin(2*a),0,3*sin(a)),(-2*sin(2*a),0,-3*sin(a)),(6+2*sin(2*a),0,0),9+7*sin(2*a),(-52+22*sin(2*a),30),-78+6*sin(2*a),72-6*sin(2*a),(20*cos(a),0,34*sin(a)))
 def bite(f):
  t=f-1;j=ease([(0,12),(4,52),(6,0),(7,3),(9,0)],t);return dogpose(I4,(0,0,0),(0,0,0),(ease([(0,6),(4,-26),(6,16),(9,4)],t),0,0),j,(-52+40*smoothstep(4,8,t),30*(1-smoothstep(4,8,t))),-78,72,(20,0,0))
 def hold(f):
  # never lets go: shakes it, growls, brakes with all fours
  a=tau*(f-1)/24;return dogpose(Matrix.Translation(Z*.05*abs(sin(2*a))),(4*sin(2*a),0,5*sin(2*a)),(-4*sin(2*a+.6),0,-6*sin(2*a+.6)),(4+4*sin(4*a),12*sin(4*a),10*sin(4*a+.5)),0,(-12+16*sin(4*a),8*sin(4*a)),-58+6*sin(4*a),-48+6*sin(4*a+1),(0,0,38*sin(6*a)))
 absclip(rig,'Dog_Bite',10,bite);absclip(rig,'Dog_Hold',25,hold);absclip(rig,'Dog_Fly',13,fly);return root
def link(b,p,flat):
 with b.on(T(p,(0,0,0) if flat else (0,90,0))):b.tube([(.062*cos(t)*(1),.040*copysign(1,sin(t))*(abs(sin(t))>.01)+.085*sin(t),0) for t in(tau*i/12 for i in range(12))],.024,'steel',6,up=Z,closed=True)
def chain():
 # one metre along Y, starting at the origin. Six links, so the next metre carries on in the same rhythm
 root=empty('Chain');b=B()
 for i in range(6):link(b,(0,(i+.5)/6,0),i%2==0)
 b.make('Chain_Meter',root);return root
def kennel():
 cb=empty('Kennel');cb['socket']='flat';b=B()
 b.box((.46,.52,.035),'navy',.012,T((0,0,.0175)));[b.ball((x,y,.036),.018,'gold',6,3) for x in(-.19,.19) for y in(-.22,.22)];b.lathe([(.17,.03),(.18,.05),(.15,.075)],'steel',20);b.make('Kennel_Base',cb);bumper_arms(1).make('Kennel_BumperArms',cb)
 tn=empty('Kennel_Turn',cb,(0,0,.075));b=B()
 # plank kennel, open in front (-Y), a hole at the back for the tail
 W_,L_,H0=.21,.24,.30
 for s in(-1,1):
  for i in range(4):b.box((.030,L_*2,.070),'wood',.010,T((s*W_,0,.045+.075*i)),1)
 b.box((W_*2,L_*2,.03),'wood',.010,T((0,0,.015)),1)
 ga=[(-.225,0),(.225,0),(.225,.32),(0,.52),(-.225,.32)]
 hol=lambda r,cz:[(r*cos(t),cz+r*sin(t)) for t in(tau*i/20 for i in range(20))]
 # gables with a round opening: a ring of quads between outline and hole
 for y,r,cz,sd in((-L_-.005,.158,.222,-1),(L_+.005,.062,.195,1)):
  o=[];h=hol(r,cz)
  for x,z in h:
   d=V((x,z-cz)).normalized();best=9
   for (x0,z0),(x1,z1) in zip(ga,ga[1:]+ga[:1]):
    ex,ez=x1-x0,z1-z0;den=d.x*ez-d.y*ex
    if abs(den)>1e-9:
     t=((x0)*ez-(z0-cz)*ex)/den;u=((x0)*d.y-(z0-cz)*d.x)/den
     if t>0 and -.001<=u<=1.001:best=min(best,t)
   o.append((d.x*best,cz+d.y*best))
  v0,f0=len(b.v),len(b.f);G=[[b.vt((x,y+dy,z)) for x,z in q] for q,dy in((o,-.014),(h,-.014),(h,.014),(o,.014))];n=20
  for k in range(4):
   for i in range(n):j=(i+1)%n;b.fc([G[k][i],G[k][j],G[(k+1)%4][j],G[(k+1)%4][i]],'cream')
  b.close(v0,f0);b.ring((0,0,0),r+.004,.020 if r>.1 else .012,'navy' if r>.1 else 'coral',22,6,M=FRONT((0,y,cz)))
 0
 for s in(-1,1):
  M=T((s*.128,0,.435),(0,s*41.5,0))
  for i in range(4):b.box((.100,L_*2+.09,.030),'coral' if i%2 else 'red',.010,M@T((s*(-.135+.090*i),0,.004*(3-i)),(0,s*-4,0)),1)
 b.box((.05,L_*2+.11,.045),'navy',.015,T((0,0,.548)),1)
 b.prism([(-.135,-.084),(.135,-.084),(.135,.084),(-.135,.084)],.016,'sign','cream',.004,BACK((0,.262,.372))@T((0,.0,0)),art=('sign',-.135,-.084,.135,.084))
 for s in(-1,1):b.disc((s*.2295,.02,.17),(s,0,0),.085,'five',16);b.lathe([(.09,-.01),(.09,.003)],'navy',16,aim((s*.2235,.02,.17),(s,0,0)))
 b.make('Kennel_House',tn)
 # winch on the side
 b=B();b.box((.02,.16,.16),'navy',.006,T((-.245,-.10,.10)),1);b.make('Kennel_WinchPlate',tn)
 b=B();b.lathe([(.075,-.055),(.075,-.045),(.045,-.043),(.045,.043),(.075,.045),(.075,.055)],['chrome','chrome','navy','chrome','chrome'],18,aim((0,0,0),X))
 for k in range(3):b.ring((0,0,0),.054,.013,'steel',14,5,M=aim((-.028+.028*k,0,0),X))
 b.tube([(-.055,0,0),(-.085,0,0),(-.085,0,.075),(-.13,0,.075)],.012,'coral',6);b.ball((-.14,0,.075),.022,'yellow',8,5);wd=b.make('Kennel_Winch',tn);wd.location=(-.31,-.10,.10)
 st=empty('Kennel_DogSpot',tn);rig=dog('Hound',st);parts=[tn,wd]
 for o in parts:o.rotation_mode='XYZ'
 K_=.36;home=(0,.20,.165)
 def base():tn.location=(0,0,.075);tn.rotation_euler=(0,0,0);tn.scale=(1,1,1);wd.rotation_euler=(0,0,0)
 off=lambda y,z=0:Matrix.Translation((0,y,z))
 def wait_d(f):
  # too long for his house on both ends
  a=tau*(f-1)/48;l=22*max(-1,min(1,1.8*sin(a)));return dogpose(off(-.02*sin(8*a)*.5),(0,0,0),(0,0,0),(-4+3*sin(8*a),0,l),16+9*sin(8*a),(6+5*sin(8*a),0),-55,0,(10,0,40*sin(8*a)))
 def wait_t(f):base();a=tau*(f-1)/48;tn.scale=(1,1,1+.010*sin(8*a))
 def fire_d(f):
  t=f-1;y=ease([(0,.0),(3,.35),(5,-1.2),(7,-5.0),(14,-5.0)],t);k=1 if t<6.5 else .001;return {n:about((0,y-.7,0),k=k)@M for n,M in dogpose(off(y),(0,0,0),(0,0,0),(6,0,0),10,(-50,30),-78,72,(20,0,0)).items()}
 def fire_t(f):base();t=f-1;q=ease([(0,0),(3,-.14),(5,.22),(8,-.07),(11,.02),(14,0)],t);tn.scale=(1-q*.5,1+q,1-q*.5);tn.location.y=ease([(0,0),(3,-.015),(5,.05),(9,-.008),(14,0)],t);wd.rotation_euler.x=radians(-ease([(0,0),(4,0),(14,1080)],t))
 def reel_d(f):return {n:about((0,-.7,0),k=.001)@M for n,M in dogpose().items()}
 def reel_t(f):base();a=tau*(f-1)/24;wd.rotation_euler.x=2*a;tn.rotation_euler=(radians(-3+2*sin(4*a)),radians(2*sin(2*a)),0);tn.scale=(1,1+.02*sin(4*a),1)
 def home_d(f):
  t=f-1;y=ease([(0,-3.4),(6,.28),(9,-.08),(12,0)],t);return {n:about((0,y-.7,0),k=.001 if t<1 else 1)@M for n,M in dogpose(off(y),(0,0,0),(0,0,0),(-4,0,0),16*smoothstep(7,12,t),(6-50*(1-smoothstep(5,9,t)),0),-55,0,(10,0,30*sin(t*1.6)*(t<12))).items()}
 def home_t(f):base();t=f-1;q=ease([(0,0),(5,0),(7,-.16),(9,.06),(12,0)],t);tn.scale=(1-q*.5,1+q,1-q*.5)
 for nm,N,fd,ft in(('Kennel_Fire',15,fire_d,fire_t),('Kennel_Reel',25,reel_d,reel_t),('Kennel_Home',13,home_d,home_t),('Kennel_Wait',49,wait_d,wait_t)):absclip(rig,nm,N,fd);clip(parts,nm,N,ft,1)
 linear('Kennel_Reel');base();shrink(st,K_);st.location=home;return cb
SPOTS={'Kennel':[((0,1.60,1.505),180,'Rear wing, middle'),((.33,.04,.96),180,'Passenger seat'),((0,-2.30,.60),0,'Front bumper')]}
INSPECT={'Chain':(1.2,0,0),'Kennel':(3,0,0)}
FILE='harpoon-chain';LOOPS=('Dog_Fly','Dog_Hold','Kennel_Wait','Kennel_Reel');LIMIT={}
def build():
 collection('Harpoon chain');return [hound(),chain(),kennel()]
def icon_scene():
 # head and front half flying at you, three links of chain behind
 r=bpy.data.objects['HarpoonDog'];play('Dog_Fly');bpy.context.scene.frame_set(4);P_=bpy.data.objects['Dog_Rig'].pose.bones;P_['head'].scale=(1.45,)*3;w=empty('turn');r.parent=w;w.rotation_euler=(radians(-17),radians(-8),radians(-34));b=B()
 for i in range(4):link(b,(0,.09+.17*i,.17),i%2==1)
 c=b.make('icon chain',r);show([w]);return [o for o in w.children_recursive if o.type=='MESH'],0,5
