# Frost exhaust. A snowman has caught a cold. He sits on the warm exhaust, looks back, and sneezes at everybody who drives up too close.
SET=5
from regions5 import R as REG
def snowman():
 # origin: middle of the pipe's mouth, like the hot sauce. Faces +Y, straight at the player
 root=empty('Snowman');bones={'root':((0,-.10,.10),(0,-.10,.18),None),'body':((0,-.10,.14),(0,-.10,.40),'root'),'head':((0,-.09,.46),(0,-.09,.72),'body'),'bag':((0,-.10,.76),(0,-.10,.90),'head'),'nose':((0,.07,.60),(0,.24,.60),'head'),'arm.L':((-.17,-.06,.38),(-.30,.05,.42),'body'),'arm.R':((.17,-.06,.38),(.30,.05,.42),'body'),'scarf':((.10,.05,.45),(.14,.09,.24),'body')}
 rig=armature('Snowman_Rig',bones,root);b=B();b.bone='root'
 # saddle on the pipe, with icicles because of his cold bottom
 b.loft([((0,y,0),X*.158,Z*.158) for y in(-.22,-.02)],'icedk',18,cap=False);b.ring((0,-.02,0),.158,.018,'ice',18,6,M=T(r=(90,0,0)));b.ring((0,-.22,0),.158,.018,'ice',18,6,M=T(r=(90,0,0))) if 0 else 0
 for x,l in((-.12,.10),(-.05,.16),(.03,.12),(.10,.18),(.145,.09)):b.tube([(x,-.03,-sqrt(max(0,.158**2-x*x))-.004),(x,-.03,-.13-l)],[.019,.001],'ice',6)
 b.bone='body';b.ball((0,-.10,.29),(.205,.195,.185),'snow',18,11);b.ball((0,-.10,.165),(.18,.17,.055),'snowdk',16,6)
 for z,y in((.36,.083),(.28,.096),(.20,.080)):b.ball((0,y,z),(.024,.014,.024),'coal',8,5)
 for s,n in((-1,'arm.L'),(1,'arm.R')):
  b.bone=n;b.tube([(s*.165,-.06,.375),(s*.245,.0,.345),(s*.265,.085,.43)],[.016,.013,.010],'brown',6,sm=2,ends=True)
  for dx,dz in((-.05,.04),(.0,.06),(.045,.035)):b.tube([(s*.262,.080,.42),(s*(.265+dx),.105,.43+dz)],[.009,.005],'brown',5,ends=True)
 # tissue in one hand
 b.bone='arm.L';b.prism([(-.020,.050),(.030,.050),(.075,-.030),(.088,-.125),(.050,-.112),(.018,-.140),(-.022,-.110),(-.060,-.135),(-.088,-.105),(-.066,-.020)],.016,'white','snowdk',.005,BACK((-.268,.118,.452))@T(r=(0,0,6)),dome=.012)
 # scarf round the neck, one end hanging in front
 b.bone='body';P=[(.150*sin(t),-.095-.145*cos(t),.468+.010*sin(3*t)) for t in(tau*i/22 for i in range(22))];b.tube(P,(.050,.040),'red',8,up=Z,closed=True)
 b.bone='scarf';b.prism([(-.055,0),(.055,0),(.062,-.25),(-.050,-.25)],.030,'knit','red',.008,BACK((.10,.075,.475))@T(r=(-6,0,-8)),art=('knit',-.06,-.26,.07,.01));[b.tube([(.10+.030*i-.005,.098,.225),(.10+.032*i,.105,.185)],.007,'cream',5,ends=True) for i in(-1,0,1)]
 # head: feverish cheeks, red-tipped carrot, bloodshot eyes, wobbly mouth with a thermometer
 b.bone='head';c=V((0,-.09,.605));b.ball(c,(.180,.172,.165),'snow',18,11)
 for s in(-1,1):
  b.eye(c+V((s*.072,.128,.045)),(.053,.058),(s*.28,1,.06),look=(0,-.10),art='sick',n=16,flat=.62,rim='snowdk');b.ball(c+V((s*.118,.118,-.032)),(.036,.020,.024),'fever',9,5)
  b.tube([(s*.022,.080,.748),(s*.076,.068,.732),(s*.132,.030,.690)],[(.006,.009),(.011,.015),(.004,.004)],'coal',7,sm=2,ends=True)
 b.tube([(-.062,.074,.522),(-.030,.082,.534),(.0,.084,.522),(.030,.082,.533),(.062,.074,.520)],.009,'coal',6,sm=2,ends=True)
 b.tube([(.040,.078,.526),(.095,.165,.548)],.0095,'glass',7,ends=True);b.ball((.098,.170,.549),(.018,.018,.018),'red',8,5);b.tube([(.045,.092,.531),(.082,.150,.546)],.0052,'red',5,ends=True)
 b.bone='nose';b.tube([(0,.060,.598),(0,.130,.600),(0,.235,.590)],[.034,.026,.012],['carrot','carrot','red'],10,sm=2,ends=True);b.ball((0,.232,.590),(.026,.024,.024),'red',9,6);b.ball((.004,.246,.562),(.011,.010,.017),'ice',7,5)
 # ice bag on his head, tied at the top
 b.bone='bag';b.ball((0,-.10,.785),(.150,.142,.078),'aqua',16,8);b.lathe([(.062,.050),(.066,.060),(.066,.092),(.058,.100),(0,.100)],['steel','chrome','steel','chrome'],16,T((0,-.10,.79)));[b.ball((.07*cos(t),-.10+.07*sin(t),.825),(.026,.026,.016),'ice',7,4) for t in()]
 b.make('Snowman_Mesh',None,rig=rig,sharp=60)
 # his box of tissues on the pipe behind him
 b=B();b.box((.20,.11,.10),'aqua',.012,T((0,-.36,.20)));b.prism([(-.095,-.045),(.095,-.045),(.095,.045),(-.095,.045)],.008,'achoo','cream',.002,BACK((0,-.305,.20)),art=('achoo',-.095,-.045,.095,.045));b.prism([(-.04,0),(.05,0),(.035,.06),(.0,.045),(-.03,.075)],.010,'white','white',.003,FRONT((0,-.36,.245)));b.box((.10,.10,.05),'steel',.008,T((0,-.36,.135)),1);b.make('Snowman_Tissues',root)
 HD=V((0,-.09,.47));AR={'arm.L':V((-.16,-.06,.375)),'arm.R':V((.16,-.06,.375))}
 def P_(bd=(0,0,0),sq=1,hd=(0,0,0),off=(0,0,0),bag=(0,0,0),ns=0,al=(0,0,0),ar=(0,0,0),sc=0):
  D={'root':I4};D['body']=Matrix.Translation((0,0,.13))@(E3(*bd).to_4x4()@Matrix.Diagonal((1/sq**.5,1/sq**.5,sq,1)))@Matrix.Translation((0,0,-.13));up=D['body']@HD;H=Matrix.Translation(up-HD+V(off));D['head']=H@about(HD,E3(*[a+q for a,q in zip(hd,bd)]));D['bag']=D['head']@about((0,-.10,.75),E3(*bag));D['nose']=D['head']@about((0,.07,.60),E3(ns,0,0))
  for n in AR:D[n]=D['body']@about(AR[n],E3(*(al if n=='arm.L' else ar)))
  D['scarf']=D['body']@about((.10,.06,.47),E3(sc,0,0));return D
 def sniff(f):
  a=tau*(f-1)/72;s_=max(0,sin(6*a))**3*(sin(a)>0);return P_((2*sin(2*a),2*sin(a),0),1+.012*sin(2*a),(3*sin(2*a)-5*s_,5*sin(a),12*sin(a+.6)),(0,0,.010*s_),(4*sin(2*a),4*sin(a),0),10*s_,(6*sin(2*a),0,0),(6*sin(2*a+1),0,0),5*sin(2*a+.6))
 def sneeze(f):
  # aah... aaaah... frame 11: CHOO. The head goes along for a moment and comes back on frame 20
  t=f-1;ln=ease([(0,0),(3,8),(5,6),(9,26),(10,-34),(13,-26),(20,4),(28,0)],t);q=ease([(0,1),(4,1.04),(9,1.13),(10,.80),(14,1.06),(19,.98),(28,1)],t);o=ease([(0,0),(9.4,0),(12,1),(15,.8),(19,-.05),(22,0),(28,0)],t);w=sin(t*2.6)*max(0,1-abs(t-14)/6);a0=smoothstep(0,9,t)*(1-smoothstep(10,17,t))
  return P_((ln*.45,2*w,0),q,(ln*.75,10*w,14*w),(0,.24*o,.05*o),(-ln*.35+10*w,12*w,0),16*w,(46*a0,0,30*a0),(46*a0,0,-30*a0),-ln*.9)
 absclip(rig,'Snowman_Sneeze',29,sneeze);absclip(rig,'Snowman_Sniffle',73,sniff);return root
def face(b,s,n=18):
 # the germ's face follows the ball: rings from the middle outwards, a hair above the skin
 v0,f0=len(b.v),len(b.f);R_=[0,.24,.44,.60,.72];P=[[b.vt((s*r*cos(tau*i/n),s*(.9*sqrt(1-r*r)+(.035 if r<.7 else -.02)),s*r*sin(tau*i/n))) for i in range(n if r else 1)] for r in R_];U=lambda r,i:(.5-.48*r/.72*cos(tau*i/n),.5+.48*r/.72*sin(tau*i/n))
 for i in range(n):b.fc([P[0][0],P[1][i],P[1][(i+1)%n]],'germ',[(.5,.5),U(R_[1],i),U(R_[1],i+1)])
 for k in range(1,4):
  for i in range(n):j=(i+1)%n;b.fc([P[k][i],P[k+1][i],P[k+1][j],P[k][j]],'germ',[U(R_[k],i),U(R_[k+1],i),U(R_[k+1],i+1),U(R_[k],i+1)])
 b.close(v0,f0,Y)
def cloud():
 # one slice of the sneeze: 28 degrees wide, 10 m long, from the exhaust towards +Y
 root=empty('FrostCloud');q=random.Random(9);parts=[];tn=tan(radians(14))
 for k,(r0,r1,n,s0) in enumerate(((.8,3.4,9,.30),(3.4,6.6,11,.44),(6.6,9.6,12,.55))):
  b=B()
  for i in range(n):y=r0+(r1-r0)*((i+.5)/n);x=(2*((i*.618)%1)-1)*max(.05,y*tn-s0*.55);s=s0*q.uniform(.72,1.15);b.ball((x,y,s*.30+q.uniform(0,.12)*(k+1)),(s,s,s*.62),('snow','snow','ice','foam')[i%4] if i%4<3 else 'snowdk',9,6)
  parts.append(b.make('FrostCloud_%d'%(k+1),root,sharp=180))
 b=B()
 # germs, and they are up to something
 for x,y,z,s in((-.25,2.3,1.15,.26),(.55,4.9,1.55,.34),(-.95,6.6,1.35,.36),(.9,8.6,1.75,.40)):
  M=T((x,y,z),(0,14*sin(y),0));b.on(M);b.ball((0,0,0),(s,s*.9,s),'mint',12,8);face(b,s)
  for i in range(8):a=tau*i/8;b.tube([(s*.9*cos(a),0,s*.9*sin(a)),(s*1.28*cos(a),0,s*1.28*sin(a))],[s*.08,s*.05],'teal',5);b.ball((s*1.32*cos(a),0,s*1.32*sin(a)),s*.11,'teal',6,4)
  b.M=b.stack.pop()
 g=b.make('FrostCloud_Germs',root);b=B()
 for i in range(9):
  y=1.6+.92*i;x=(2*((i*.618+.3)%1)-1)*y*tn*.85;r=.15+.012*i;b.on(T((x,y,.9+.9*((i*.37)%1)),(20*sin(i),30*cos(i),0)))
  for k in range(3):b.box((r*2.1,.035,.045),'ice',.006,T(r=(0,60*k,0)),1)
  b.M=b.stack.pop()
 fl=b.make('FrostCloud_Flakes',root);al=parts+[g,fl]
 for o in al:o.rotation_mode='XYZ'
 def blast(f):
  # leaves the snowman's mouth on frame 11 of the sneeze: start it there. Full reach on frame 9, gone on frame 21
  t=f-1
  for k,o in enumerate(parts):u=smoothstep(k*2,k*2+4,t);e=1-smoothstep(12+k,19+k*.5,t);o.scale=(max(.001,(.25+.75*u)*e*(u>0)),max(.001,(.15+.85*u)*(.4+.6*e)*(u>0)),max(.001,u*e*1.08));o.location=(0,.5*(1-e),.35*(1-e))
  u=smoothstep(1,8,t);e=1-smoothstep(14,20,t);g.scale=(max(.001,u*e),max(.001,u*(.5+.5*e)),max(.001,u*e));g.location=(0,0,.5*smoothstep(8,20,t));fl.scale=(max(.001,u*e),max(.001,u),max(.001,u*e));fl.location=(0,.6*smoothstep(8,20,t),.4*sin(pi*u))
 clip(al,'Frost_Blast',21,blast,1);return root
def ice():
 # what is left of a surfer who drives up too close from level 3 on. Goes round Surfer_Frozen. 1.55 times for the tower breaker
 root=empty('IceBlock');b=B();b.mat='glass';b.box((1.30,.98,1.92),'ice',.14,T((0,0,.97)),2);bl=b.make('IceBlock_Ice',root,sharp=60);b=B()
 for x,y,s in((-.62,-.40,.20),(.58,-.42,.24),(.62,.38,.18),(-.58,.42,.22),(0,-.50,.17)):b.ball((x,y,.07),(s,s,s*.5),'snow',9,5)
 for x,y in((-.52,-.36),(.50,-.38),(.12,-.44),(-.18,.40)):b.tube([(x,y,1.86),(x,y*1.04,1.60)],[.045,.002],'ice',6)
 b.ball((.10,.0,1.95),(.50,.36,.10),'snow',14,6);b.ball((-.40,-.1,1.93),(.24,.24,.08),'snow',10,5);sn=b.make('IceBlock_Snow',root);b=B();q=random.Random(5);sh=[]
 for i in range(8):b=B();s=q.uniform(.24,.40);b.ball((0,0,0),(s,s*.7,s*.9),'ice' if i%3 else 'snow',5,3);o=b.make('IceBlock_Bit_%d'%(i+1),root,sharp=10);sh.append(o)
 al=[bl,sn]+sh
 for o in al:o.rotation_mode='XYZ'
 def bits(u):
  for i,o in enumerate(sh):a=tau*i/8+.3;o.scale=(max(.001,(1-u)*(u>0)),)*3;o.location=(cos(a)*(.4+1.7*u),sin(a)*(.35+1.7*u),.35+.22*(i%4)+4.6*u*(1-u));o.rotation_euler=(5*u+i,4*u,i)
 def grow(f):t=f-1;s=ease([(0,.02),(4,1.12),(7,.96),(9,1)],t);bits(0);bl.scale=(s,s,ease([(0,.02),(5,1.10),(8,.98),(9,1)],t));sn.scale=(s,)*3;[setattr(o,'location',(0,0,0)) or setattr(o,'rotation_euler',(0,0,0)) for o in(bl,sn)]
 def shake(f):a=tau*(f-1)/24;bits(0);w=max(0,sin(a))*sin(8*a);[setattr(o,'location',(.018*w,0,0)) or setattr(o,'rotation_euler',(0,radians(1.4*w),0)) or setattr(o,'scale',(1,1,1)) for o in(bl,sn)]
 def burst(f):t=f-1;u=max(0,(t-3)/14);bits(min(1,u));s=max(.001,1.06 if t<=3 else 0);[setattr(o,'scale',(s,)*3) or setattr(o,'location',(.03*sin(t*3)*(t<4),0,0)) or setattr(o,'rotation_euler',(0,0,0)) for o in(bl,sn)]
 clip(al,'Ice_Grow',10,grow,1);clip(al,'Ice_Burst',18,burst,1);clip(al,'Ice_Shake',25,shake,1);return root
SPOTS={'Snowman':[((.56,1.835,.78),0,'Left exhaust'),((-.56,1.835,.78),0,'Right exhaust')]}
INSPECT={'FrostCloud':(3.4,0,0),'IceBlock':(-2.2,0,0)}
FILE='frost-exhaust';LOOPS=('Snowman_Sniffle','Ice_Shake');LIMIT={'Snowman_Mesh':6500,'FrostCloud_Germs':6000}
def build():
 collection('Frost exhaust');MAT['glass'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.27;return [snowman(),cloud(),ice()]
def icon_scene():
 # just before the sneeze
 r=bpy.data.objects['Snowman'];play('Snowman_Sniffle');bpy.context.scene.frame_set(10);P_=bpy.data.objects['Snowman_Rig'].pose.bones;P_['head'].scale=(1.45,)*3;P_['nose'].scale=(1.15,)*3;r.rotation_euler.z=pi+radians(16);show([r]);return [bpy.data.objects['Snowman_Mesh']],0,8
