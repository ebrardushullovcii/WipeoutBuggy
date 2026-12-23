# UFO. The alien on holiday has found the best claw machine in the galaxy. That is why the surfers are always dropped: the claw never holds.
# On the car stands the machine he started on, and his little parking space on top.
SET=4
from regions4 import R as REG
def saucer(b,k=1,lamps=12):
 b.lathe([(.0,-.30),(.34,-.30),(.44,-.24),(1.02,-.15),(1.36,-.03),(1.42,.03),(1.36,.09),(1.06,.19),(.72,.27),(.66,.31),(.60,.31)],['navy','navy','grey','grey','coral','coral','coral','cream','cream','gold'],36)
 b.ring((0,0,.31),.64,.05,'gold',30,7);b.ring((0,0,-.27),.40,.05,'yellow',22,6)
 b.mat='glow'
 for i in range(lamps):a=tau*(i+.5)/lamps;b.ball((1.15*sin(a),-1.15*cos(a),.185),(.095,.095,.06),('eqa','x')[0] and ('yellow','mint','pink')[i%3],9,5)
 b.mat='paint'
 for i in range(4):a=tau*(i+.5)/4;p=V((.90*sin(a),-.90*cos(a),.245));b.disc(p+V((sin(a)*.0,0,.008)),(.32*sin(a),-.32*cos(a),1),.125,'five',16) if i==0 else 0
def alien(b,z=.30,body='alien',head='head',al='arm.L',ar='arm.R'):
 # round head, tongue out in concentration, bucket hat because the sun here is brutal
 b.bone=body;b.ball((0,.06,z+.10),(.17,.14,.20),'alien',12,7);b.prism([(-.15,.0),(.15,.0),(.11,.16),(-.11,.16)],.03,'coral','coral',.01,FRONT((0,-.085,z+.06))@T(r=(-10,0,0)))
 b.bone=head;c=V((0,.03,z+.44));b.ball(c,(.255,.225,.215),'alien',18,11);b.ball(c+V((0,-.02,-.115)),(.17,.17,.11),'alien',12,7)
 for s in(-1,1):
  e=c+V((s*.108,-.165,.025));dd=(s*.36,-1,.02);b.eye(e,(.092,.108),dd,look=(-.08*s,-.30),art='eyemad',n=16,flat=.62,rim='aliendk');b.tube([(s*.03,-.232,z+.575),(s*.11,-.236,z+.600),(s*.20,-.18,z+.565)],[(.012,.016),(.018,.024),(.007,.007)],'aliendk',7,sm=2,ends=True)
  b.tube([(s*.235,.03,z+.46),(s*.32,.03,z+.50)],[.045,.03],'alien',7,ends=True)
 b.tube([(-.075,-.200,z+.325),(-.02,-.222,z+.310),(.05,-.212,z+.322)],.011,'aliendk',6,sm=2,ends=True);b.tube([(.035,-.212,z+.318),(.055,-.255,z+.295),(.058,-.262,z+.255)],[(.028,.010),(.030,.012),(.018,.008)],'tongue',7,up=Z,sm=2,ends=True)
 H=T((0,.05,z+.575),(9,0,0));b.on(H);b.lathe([(.235,0),(.225,.02),(.195,.13),(.15,.165),(0,.17)],'yellow',20,cap=False);b.lathe([(.225,.012),(.335,-.045),(.345,-.032),(.230,.036)],'yellow',22,cap=False);b.lathe([(.233,.025),(.225,.066)],'coral',20,cap=False);b.M=b.stack.pop()
 for s,n in((1,al),(-1,ar)):b.bone=n;b.tube([(s*.14,.02,z+.17),(s*.235,-.10,z+.12),(s*(.13 if s>0 else .20),-.225,z+.145)],[.040,.034,.030],'alien',8,sm=2,ends=True);b.ball((s*(.13 if s>0 else .20),-.235,z+.15),(.045,.042,.040),'alien',8,5)
def ufo():
 root=empty('UFO');S0=[.0,.78,1.56,2.34];bones={'root':((0,0,0),(0,0,.3),None),'hull':((0,0,0),(.3,0,0),'root'),'alien':((0,.05,.30),(0,.05,.55),'hull'),'head':((0,.04,.56),(0,.04,.90),'alien'),'arm.L':((.14,.02,.47),(.13,-.22,.45),'alien'),'arm.R':((-.14,.02,.47),(-.20,-.22,.45),'alien'),'stick':((.13,-.27,.30),(.13,-.27,.45),'hull')}
 for i in range(1,6):bones['tube_%d'%i]=((0,0,-.28),(0,0,-.05),'hull' if i==1 else 'tube_%d'%(i-1))
 bones['claw']=((0,0,-.36),(0,0,-.10),'tube_5')
 for i in range(3):a=tau*i/3;bones['prong_%d'%(i+1)]=((.16*sin(a),-.16*cos(a),-.46),(.40*sin(a),-.40*cos(a),-.70),'claw')
 rig=armature('UFO_Rig',bones,root);b=B();b.bone='hull';saucer(b)
 # console with the joystick and the one button that matters
 b.box((.46,.17,.10),'teal',.03,T((0,-.33,.36),(18,0,0)));b.ball((-.14,-.36,.415),(.045,.045,.035),'red',9,5);b.bone='stick';b.tube([(.13,-.30,.38),(.13,-.27,.45)],.014,'chrome',6);b.ball((.13,-.265,.465),.036,'red',9,6)
 alien(b);b.bone='hull'
 for s in(-1,1):b.tube([(s*.66,.18,.29),(s*.80,.26,.62),(s*.92,.30,.86)],[.022,.016,.012],'chrome',6,sm=2);b.ball((s*.93,.305,.89),.055,'pink' if s>0 else 'mint',9,6)
 for i in range(1,6):b.bone='tube_%d'%i;r=.135-.017*i;b.lathe([(r,-1.10+.0),(r+.016,-1.09),(r+.016,-1.03),(r,-1.02),(r,-.24)],['steel','yellow','yellow','chrome'],12,cap=True) if 0 else b.lathe([(r+.016,-.36),(r+.016,-.28),(r,-.27),(r,.26)],['yellow','yellow','chrome'],12)
 b.bone='claw';b.ball((0,0,-.47),(.20,.20,.16),'yellow',16,9);b.lathe([(.185,-.50),(.205,-.49),(.205,-.45),(.185,-.44)],'navy',18,cap=False);b.lathe([(.07,-.36),(.07,-.28)],'steel',10);b.ball((0,0,-.62),(.055,.055,.045),'red',9,5)
 for i in range(3):
  a=360*i/3;b.bone='prong_%d'%(i+1)
  with b.at((0,0,0),(0,0,a)):b.ball((0,-.17,-.47),.060,'navy',9,6);b.tube([(0,-.17,-.47),(0,-.44,-.56),(0,-.52,-.80),(0,-.38,-1.04),(0,-.17,-1.14)],[(.058,.05),(.062,.05),(.058,.046),(.05,.04),(.030,.028)],'chrome',8,sm=3,ends=True);b.tube([(0,-.36,-1.055),(0,-.17,-1.14)],[(.060,.052),(.036,.034)],'coral',8,ends=True)
 b.make('UFO_Mesh',None,rig=rig,sharp=50)
 b=B();b.bone='hull';b.mat='glass';b.lathe([(.62,.30),(.625,.50),(.57,.76),(.43,.99),(.22,1.12),(0,1.155)],'glass',26,cap=False);b.make('UFO_Dome',None,rig=rig,sharp=180)
 g_=empty('UFO_Grip',None,(0,0,0),size=.3);g_.parent=rig;g_.parent_type='BONE';g_.parent_bone='claw';g_.matrix_world=Matrix.Translation((0,0,-.66))
 HC=V((0,.04,.56));AL={1:V((.14,.02,.47)),-1:V((-.14,.02,.47))}
 def P(hull,down=0,op=0,sw=(0,0),al=(0,0,0),head=(0,0,0),arl=(0,0,0),arr=(0,0,0),st=(0,0)):
  # down: metres the claw is lowered. op: 0 closed, 1 wide open
  D={'root':I4,'hull':hull};D['alien']=hull@about((0,.05,.30),E3(*al));D['head']=D['alien']@about(HC,E3(*head));D['arm.L']=D['alien']@about(AL[1],E3(*arl));D['arm.R']=D['alien']@about(AL[-1],E3(*arr));D['stick']=hull@about((.13,-.30,.37),E3(st[0],st[1],0))
  W_=hull@about((0,0,-.28),E3(sw[0],sw[1],0))
  for i in range(1,6):D['tube_%d'%i]=W_@Matrix.Translation((0,0,-down*i/5))
  D['claw']=W_@Matrix.Translation((0,0,-down))
  for i in range(3):a=tau*i/3;ax=V((cos(a),sin(a),0));D['prong_%d'%(i+1)]=D['claw']@about((.17*sin(a),-.17*cos(a),-.47),Matrix.Rotation(radians(-34*op),3,ax))
  return D
 def hul(a,k=1):return about((0,0,0),E3(3*k*sin(a),4*k*sin(a+1.3),0),Z*.09*k*sin(2*a))
 def hover(f):
  # looking for a good one
  a=tau*(f-1)/48;return P(hul(a),0,.55+.1*sin(2*a),(3*sin(a),4*sin(a+1)),(0,0,0),(10+3*sin(2*a),6*sin(a),22*sin(a)),(0,0,0),(0,0,0),(10*sin(2*a),14*sin(a)))
 LOW=3.0
 def grab(f):
  t=f-1;dn=ease([(0,0),(9,LOW+.12),(11,LOW),(14,LOW),(24,.05),(26,0),(29,0)],t);op=ease([(0,.6),(3,1.05),(10,1.05),(13,-.05),(29,0)],t);j=smoothstep(14,20,t)
  return P(about((0,0,0),E3(2*sin(t*.5),2*cos(t*.5),0),Z*(-.10*smoothstep(12,15,t)*(1-smoothstep(16,24,t)))),dn,op,(2*sin(t*.7)*(1-j),0),(0,0,0),(18-26*j+5*sin(t*1.4)*j,0,4*sin(t*1.5)*j),(-38*j*abs(sin(t*.8)),0,0),(-70*j,0,0),(16*(t<12),0))
 def carry(f):
  a=tau*(f-1)/24;return P(about((0,0,0),E3(-7,3*sin(a),0),Z*.05*sin(2*a)),.05,0,(9*sin(a),7*sin(a+.8)),(0,0,0),(-6+4*sin(2*a),0,9*sin(a)),(0,0,0),(-62+14*sin(4*a),0,0),(-10,5*sin(a)))
 def drop(f):
  # the claw opens on frame 6. Of course it does. He freezes, then he lets the machine know
  t=f-1;op=ease([(0,0),(4,0),(6,1.0),(9,.7),(24,.55)],t);fr=smoothstep(4,7,t)*(1-smoothstep(10,12,t));an=smoothstep(11,13,t)*(1-smoothstep(21,24,t));sh=sin(t*2.6)*an
  return P(about((0,0,0),E3(5*sh,7*cos(t*2.6)*an,0),Z*(.12*smoothstep(5,8,t)*(1-smoothstep(12,18,t)))),0,op,(8*sin(t*.8)*(1-smoothstep(6,20,t)),0),(0,0,0),(-14*fr+22*an+8*sh,0,14*sh),(-58*an*abs(sin(t*1.3)),0,0),(-62*(1-smoothstep(4,7,t))-58*an*abs(cos(t*1.3)),0,0),(14*sh,14*sh))
 absclip(rig,'UFO_Grab',30,grab);absclip(rig,'UFO_Carry',25,carry);absclip(rig,'UFO_Drop',25,drop);absclip(rig,'UFO_Hover',49,hover);return root
def arcade():
 cb=empty('Arcade');cb['socket']='flat';b=B();fr=lambda p=(0,0,0):BACK(p)
 b.box((.48,.44,.035),'navy',.012,T((0,0,.0175)));[b.ball((x,y,.036),.017,'gold',6,3) for x in(-.2,.2) for y in(-.18,.18)]
 # customers stand on the +Y side
 b.box((.42,.36,.26),'teal',.03,T((0,-.01,.165)),2);b.prism([(-.17,-.085),(.17,-.085),(.17,.085),(-.17,.085)],.014,'coin','cream',.004,BACK((0,.175,.145)),art=('coin',-.17,-.085,.17,.085))
 b.box((.40,.13,.045),'navy',.015,T((0,.215,.300),(-14,0,0)));b.ball((.10,.225,.328),(.028,.028,.02),'red',8,5);b.ball((.155,.225,.328),(.022,.022,.016),'yellow',8,5)
 for x in(-.19,.19):
  for y in(-.17,.15):b.box((.028,.028,.36),'coral',.007,T((x,y,.475)),1)
 b.box((.42,.36,.03),'coral',.010,T((0,-.01,.308)),1);b.box((.42,.36,.03),'coral',.010,T((0,-.01,.660)),1)
 # sign on both long sides, lamps round the top
 b.box((.44,.12,.13),'navy',.02,T((0,.10,.735)));b.prism([(-.205,-.058),(.205,-.058),(.205,.058),(-.205,.058)],.012,'arcade','gold',.003,BACK((0,.166,.735)),art=('arcade',-.205,-.058,.205,.058));b.mat='glow'
 for i in range(6):b.ball((-.19+.076*i,.150,.808),.018,'yellow' if i%2 else 'pink',7,4)
 b.mat='paint'
 # prizes: little plush surfers' heads, a duck, a ball, a star
 q=random.Random(3);c=['yellow','pink','aqua','lime','orange','coral','mint','yellow','red','aqua','pink','lime']
 for i in range(12):
  x,y=-.135+.09*(i%4)+q.uniform(-.01,.01),-.11+.10*(i//4);z=.375+q.uniform(0,.05)+(.03 if i%3==0 else 0);r=q.uniform(.052,.066);b.ball((x,y,z),(r,r,r*.94),c[i],10,7)
  for s in(-1,1):b.ball((x+s*.021,y+r*.86,z+.014),(.014,.008,.018),'ink',6,4)
  if i%2:[b.ball((x+s*r*.72,y,z+r*.75),r*.36,c[i],6,4) for s in(-1,1)]
 b.tube([(-.16,-.01,.632),(.16,-.01,.632)],.010,'chrome',6);b.lathe([(.10,0),(.125,.0),(.125,.022),(.08,.035)],['navy','gold','navy'],16,T((0,-.06,.678)));b.make('Arcade_Box',cb);hitch_arms().make('Arcade_HitchArms',cb)
 b=B();b.mat='glass'
 for y,w,M in((.158,.36,BACK),(-.178,.36,FRONT)):b.prism([(-w/2,-.165),(w/2,-.165),(w/2,.165),(-w/2,.165)],.004,'glass',M=M((0,y,.485)))
 for x in(-.198,.198):b.prism([(-.15,-.165),(.15,-.165),(.15,.165),(-.15,.165)],.004,'glass',M=SIDE((x,-.01,.485)))
 b.make('Arcade_Glass',cb)
 b=B();b.box((.05,.05,.025),'navy',.006,None,1);b.tube([(0,0,0),(0,0,-.075)],.008,'chrome',6);b.ball((0,0,-.085),(.026,.026,.02),'yellow',9,5)
 for i in range(3):a=tau*i/3;b.tube([(.016*sin(a),-.016*cos(a),-.09),(.050*sin(a),-.050*cos(a),-.108),(.045*sin(a),-.045*cos(a),-.140),(.018*sin(a),-.018*cos(a),-.156)],.007,'chrome',5,sm=2)
 cl=b.make('Arcade_Claw',cb);cl.location=(0,-.01,.625)
 b=B();b.tube([(0,0,0),(0,0,.055)],.008,'chrome',6);b.ball((0,0,.068),.022,'red',9,6);jo=b.make('Arcade_Stick',cb);jo.location=(-.09,.222,.318)
 b=B();K=.20
 with b.on(Matrix.Scale(K,4)):saucer(b,lamps=9);alien(b)
 b.bone=None;m=b.make('Arcade_UFO',cb,sharp=50);b=B();b.mat='glass'
 with b.on(Matrix.Scale(K,4)):b.lathe([(.62,.30),(.625,.50),(.57,.76),(.43,.99),(.22,1.12),(0,1.155)],'glass',18,cap=False)
 dm=b.make('Arcade_UFO_Dome',m,sharp=180);H0=.795;m.location=(0,-.06,H0);m.rotation_euler=(0,0,pi);parts=[m,cl,jo]
 for o in parts:o.rotation_mode='XYZ'
 def idle(f):
  a=tau*(f-1)/72;m.location=(0,-.06,H0+.025+.018*sin(3*a));m.rotation_euler=(radians(4*sin(2*a)),radians(5*sin(a)),pi+radians(16*sin(a)));x=.11*sin(a);dn=max(0,sin(2*a-1.2))**4;cl.location=(x,-.01+.03*sin(2*a),.625-.045*dn);cl.rotation_euler=(0,radians(7*cos(a)),0);jo.rotation_euler=(radians(12*sin(2*a)),radians(-20*cos(a)),0)
 def fire(f):
  # off he goes, and the small one takes over the parking space again
  t=f-1;idle(1);k=ease([(0,1),(3,1.12),(10,.55),(12,.001),(20,.001),(21,.5),(26,1.10),(29,1)],t);z=ease([(0,0),(3,-.015),(12,1.6),(20,1.6),(21,.7),(26,-.012),(29,0)],t);m.scale=(k,)*3;m.location.z=H0+.025+z;m.rotation_euler=(0,0,pi+radians(ease([(0,0),(12,540),(21,540),(29,720)],t)));jo.rotation_euler=(radians(24*sin(t*1.9)*(t<14)),radians(24*cos(t*1.6)*(t<14)-20*(1-smoothstep(0,2,t))*0),0);e=1-smoothstep(24,29,t);jo.rotation_euler.y=radians(24*cos(t*1.6)*(2<t<14)-20*(1-e))
 clip(parts,'Arcade_Fire',30,fire,1);clip(parts,'Arcade_Idle',73,idle,2);m.scale=(1,1,1);shrink(cb,.92);return cb   # so it fits under the roof on the passenger seat
SPOTS={'Arcade':[((0,2.37,.50),0,'Rear bumper'),((.33,.04,.93),0,'Passenger seat'),((-1.45,-.02,.42),90,'Right running board')]}
INSPECT={'Arcade':(3.2,0,0)}
FILE='ufo';LOOPS=('UFO_Hover','UFO_Carry','Arcade_Idle');LIMIT={'UFO_Mesh':9000,'Arcade_Box':5500}
def build():
 collection('UFO');MAT['glass'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.07;return [ufo(),arcade()]
def icon_scene():
 # the alien up close, tongue out. Head and claw bigger than life, so they survive 64 pixels
 r=bpy.data.objects['UFO'];play('UFO_Hover');bpy.context.scene.frame_set(10);P_=bpy.data.objects['UFO_Rig'].pose.bones;P_['alien'].scale=(2.25,)*3;P_['claw'].scale=(.85,)*3;show([r]);bpy.data.objects['UFO_Dome'].hide_render=True;m=bpy.data.objects['UFO_Mesh'];me=bpy.data.meshes.new_from_object(m.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.transform(T(s=(.80,.80,1.0)));q=bpy.data.objects.new('icon ufo',me);COL.objects.link(q);show([q]);return [q],14,6
