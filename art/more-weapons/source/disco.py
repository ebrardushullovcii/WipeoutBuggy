# Disco ball. An armadillo with a mirrored shell has waited his whole life for this. Afro, star shades, bell-bottoms, platform shoes.
# On the car he grooves on a light-up podium. When it is time he shoots up over the car, big, and becomes the disco ball.
SET=3
from regions3 import R as REG
CZ=1.62   # middle of the shell when he stands, for a shell of radius 1
def dillo(name,k,root,lift=0):
 bones={'root':((0,0,0),(0,0,.4),None),'body':((0,0,CZ),(0,0,CZ+.5),'root'),'shell':((0,.0,CZ),(0,.5,CZ),'body'),'head':((0,-.30,CZ+.80),(0,-.30,CZ+1.3),'body'),'afro':((0,-.12,CZ+1.34),(0,-.12,CZ+1.8),'head'),
  'arm.L':((.86,-.22,CZ+.34),(1.25,-.4,CZ+.1),'body'),'arm.R':((-.86,-.22,CZ+.34),(-1.25,-.4,CZ+.1),'body'),'leg.L':((.40,-.05,CZ-.78),(.42,-.05,.4),'body'),'leg.R':((-.40,-.05,CZ-.78),(-.42,-.05,.4),'body'),'tail':((0,.9,CZ-.35),(0,1.5,CZ-.5),'body')}
 rig=armature(name+'_Rig',bones,root);b=B();b.bone='shell'
 b.ball((0,0,CZ),1,'mirror',24,14,uv=lambda u,v:(u,v))
 sh=b.make(name+'_Shell',None,rig=rig,sharp=4);b=B();b.bone='body'
 for z,r in((.46,.90),(-.46,.90)):b.ring((0,0,CZ+z),r,.045,'gold',26,6)
 # belly, face side
 b.ball((0,-.62,CZ-.10),(.58,.44,.68),'dillo',16,9)
 b.lathe([(.085,0),(.10,.03),(.07,.06)],'dillodk',9,aim((0,-1.055,CZ-.12),-Y))
 for z in(.18,-.02,-.22):0
 b.bone='head';hz=CZ+1.06
 b.tube([(0,-.10,CZ+.70),(0,-.34,hz-.18)],[.30,.27],'dillodk',12)
 b.loft([((0,y,z),X*a,Z*h) for y,z,a,h in((.12,hz+.02,0,0),(.08,hz+.02,.24,.24),(-.10,hz+.03,.40,.38),(-.32,hz+.02,.42,.38),(-.54,hz-.04,.34,.30),(-.78,hz-.12,.22,.20),(-1.02,hz-.16,.155,.14),(-1.14,hz-.16,.10,.10),(-1.18,hz-.16,0,0))],'dillo',16)
 b.ball((0,-1.17,hz-.12),(.115,.085,.09),'nose',10,6)
 patch(b,lambda u:((u-.5)*.50,hz-.245+.05*(2*u-1)**2),lambda u:((u-.5)*.44,hz-.26-.17*(1-(2*u-1)**2)**.6),lambda x,z:-(.985-1.5*abs(x)-.45*(hz-.2-z)),'grin',10,4,depth=.022,side='dillodk')
 for s in(-1,1):
  c=V((s*.215,-.545,hz+.215));b.eye(c,(.185,.205),(s*.26,-1,.16),look=(-.10*s,.02),art='eye',n=18,flat=.6,rim='ink');b.tube([(s*.06,-.72,hz+.44),(s*.22,-.73,hz+.505),(s*.42,-.60,hz+.43)],[(.03,.04),(.045,.055),(.02,.02)],'afro',7,sm=2,ends=True)
  b.tube([(s*.34,-.12,hz+.20),(s*.58,-.10,hz+.40),(s*.70,-.10,hz+.72)],[(.10,.05),(.17,.05),(.03,.02)],'dillo',9,up=Y,sm=3,ends=True);b.tube([(s*.42,-.15,hz+.26),(s*.58,-.15,hz+.42),(s*.665,-.14,hz+.64)],[(.05,.02),(.10,.02),(.01,.01)],'pink',7,up=Y,sm=2,ends=True)
  # star shades, down on the snout
  b.prism(star(.225,.55,5),.05,'pink','pink',.014,frame(V((1,s*.20,0)).normalized(),Z,-Y,(s*.20,-.955,hz+.045))@T(r=(-20,0,0)));b.prism(star(.150,.55,5),.02,'ink','ink',.004,frame(V((1,s*.20,0)).normalized(),Z,-Y,(s*.20,-.988,hz+.040))@T(r=(-20,0,0)))
  b.tube([(s*.36,-.93,hz+.06),(s*.44,-.55,hz+.06),(s*.43,-.12,hz+.12)],[(.016,.03)]*3,'pink',6)
 b.tube([(-.06,-1.0,hz+.06),(.06,-1.0,hz+.06)],.022,'pink',6)
 b.bone='afro';b.ball((0,.02,hz+.60),(.60,.54,.48),'afro',14,9)
 q=random.Random(5)
 for i in range(34):
  z=-.35+1.32*(i+.5)/34;a=i*2.4;r=sqrt(max(0,1-z*z));d=V((r*sin(a),r*cos(a),z));p=V((0,.02,hz+.60))+V((d.x*.57,d.y*.51,d.z*.45))
  if p.y<-.42 and p.z<hz+.62:continue
  b.ball(p,q.uniform(.13,.19),'afro',8,5)
 b.box((.05,.10,.42),'eqcor',.02,T((.40,.10,hz+1.02),(0,24,0)),1);[b.box((.04,.035,.30),'eqcor',.01,T((.32+.0*j,-.02+.07*j,hz+.72),(0,24,0)),1) for j in range(4)]
 for s in(-1,1):
  n='arm.L' if s>0 else 'arm.R';b.bone=n;A=V((s*.86,-.22,CZ+.34))
  b.tube([A,A+V((s*.30,-.10,-.10)),A+V((s*.60,-.20,-.16))],[.17,.18,.26],'eqyel',10,sm=2,cap=True);b.ring((0,0,0),.255,.035,'cream',12,5,M=aim(A+V((s*.60,-.20,-.16)),(s,-.35,-.2)))
  b.tube([A+V((s*.52,-.18,-.14)),A+V((s*.80,-.27,-.20))],[.12,.11],'dillo',9);H=A+V((s*.90,-.31,-.22));b.ball(H,(.15,.13,.13),'dillo',10,6)
  D_=V((s,-.35,-.22)).normalized();b.tube([H,H+D_*.32],[.062,.05],'dillo',8,ends=True)
  for w in(-1,1):b.ball(H+V((s*.06,-.02,w*.10)),(.09,.07,.055),'dillodk',7,4)
  n='leg.L' if s>0 else 'leg.R';b.bone=n
  b.loft([((s*x,y,z),X*r,Y*r2) for z,x,y,r,r2 in((CZ-.62,.36,-.05,.26,.28),(CZ-.90,.40,-.05,.27,.28),(.62,.43,-.05,.27,.28),(.42,.45,-.06,.36,.38),(.24,.46,-.07,.47,.50))],['teal','teal','teal','teal'],14,cap=False);b.tube([(s*.46+.475*cos(tau*i/16),-.07+.505*sin(tau*i/16),.245) for i in range(16)],.035,'eqyel',5,up=Z,closed=True)
  b.lathe([(.44,.25),(0,.40)],'navy',14,T((s*.46,-.07,0),s=(1,1.06,1)),cap=False)
  b.prism([(-.50,0),(-.52,.12),(.40,.12),(.36,0)],.44,'cream','cream',.03,SIDE((s*.46,-.12,0)));b.box((.42,.30,.16),'eqcor',.05,T((s*.46,.18,.17)),1);b.ball((s*.46,-.34,.16),(.215,.32,.16),'eqcor',12,6);b.prism(star(.085,.45),.03,'eqyel','eqyel',.006,T((s*.46,-.42,.322),(-12,0,0)))
 b.bone='tail';b.tube([(0,.88,CZ-.32),(0,1.22,CZ-.52),(0,1.52,CZ-.46),(0,1.76,CZ-.22)],[.21,.15,.095,.02],'dillo',10,sm=2,ends=True);[b.ring((0,0,0),r,.028,'dillodk',12,5,M=aim((0,y,z),(0,1,s_))) for y,z,r,s_ in((1.06,CZ-.44,.185,-.5),(1.28,CZ-.525,.145,-.1),(1.48,CZ-.48,.105,.4))]
 bo=b.make(name+'_Body',None,rig=rig,sharp=60)
 return rig
ARM={s:V((s*.86,-.22,CZ+.34)) for s in(1,-1)};LEG={s:V((s*.40,-.05,CZ-.78)) for s in(1,-1)};C0=V((0,0,CZ));HD=V((0,-.20,CZ+.80))
def moves(bo,head=(0,0,0),af=(0,0,0),al=(0,0,0),ar=(0,0,0),ll=(0,0,0),lr=(0,0,0),tail=(0,0,0),shell=0,ls=(0,0),ho=0,asc=1):
 D={'body':bo,'root':I4};D['shell']=bo@about(C0,E3(0,0,shell));D['head']=bo@about(HD,E3(*head),Z*ho);D['afro']=D['head']@about((0,-.05,CZ+1.36),E3(*af),k=asc)
 D['arm.L']=bo@about(ARM[1],E3(*al));D['arm.R']=bo@about(ARM[-1],E3(*ar));D['leg.L']=bo@about(LEG[1],E3(*ll),Z*ls[0]);D['leg.R']=bo@about(LEG[-1],E3(*lr),Z*ls[1]);D['tail']=bo@about((0,.88,CZ-.32),E3(*tail));return D
def step(x):return max(-1,min(1,1.7*sin(x)))
def ball():
 root=empty('DiscoBall');rig=dillo('Disco',1,root);H=5.2
 def party(f,k=1,h=H):
  # the shell spins, he hangs in the middle of it with his head out and his shoes kicking
  a=tau*(f-1)/48;bo=Matrix.Translation(Z*(h-CZ+.12*sin(2*a)))@about(C0,E3(5*sin(2*a),6*sin(a),0),k=k);u=step(a)
  return moves(bo,(6*sin(4*a),9*sin(2*a),8*sin(a)),(7*sin(4*a-1),6*sin(2*a-1),0),(0,-52-28*u,10),(0,52-28*u,-10),(26*sin(2*a),0,8),(-26*sin(2*a),0,-8),(0,0,24*sin(4*a)),-360*(f-1)/48,(0,0),0,1+.06*sin(4*a))
 def rise(f):
  t=f-1;k=ease([(0,.18),(6,.30),(16,1.14),(20,.96),(24,1)],t);h=ease([(0,2.6),(5,2.35),(16,H+.5),(21,H-.1),(24,H)],t);D=party(1,k,h);e=1-smoothstep(12,24,t)
  M=D['body'];D2=moves(M@about(C0,E3(0,0,900*e)),(0,0,0),(-20*e,0,0),(0,-52*(1-e)+70*e,10),(0,52*(1-e)-70*e,-10),(0,0,8),(0,0,-8),(0,0,0),0,(0,0),0,1-.4*e);w=smoothstep(20,24,t)
  return D2 if w<1 else D
 def fall(f):
  t=f-1;k=ease([(0,1),(4,1.08),(18,.18),(20,.18)],t);h=ease([(0,H),(4,H+.45),(18,2.6),(20,2.6)],t);e=smoothstep(3,18,t);M=Matrix.Translation(Z*(h-CZ))@about(C0,E3(0,0,-720*e),k=k);return moves(M,(0,0,0),(18*e,0,0),(0,-52-28*0-30*e,10),(0,52+30*e,-10),(0,0,8),(0,0,-8))
 # light beams and the spots they throw, one piece that turns against the shell
 b=B();n=8
 for i in range(n):
  a=tau*i/n+.2*(i%2);r=(6.4,8.6)[i%2];c=('eqyel','pink','eqteal','eqcor')[i%4];p=V((r*sin(a),-r*cos(a),.06));w=1.25+.25*(i%2);t=Z*H+(p-Z*H).normalized()*.9
  b.mat='glass';d=(p-t);u=Z.cross(d).normalized();v=V((p.x,p.y,0)).normalized();b.loft([(t,u*.10,v*.10),(p,u*w,v*w*1.05)],c,14,cap=False);b.mat='paint';b.lathe([(w,.0),(w,.03),(0,.045)],c,20,T((p.x,p.y,0)))
 bm_=b.make('Disco_Beams',root,sharp=80)
 def beams(f,mode):
  t=f-1;k={'p':1,'r':ease([(0,.001),(14,.001),(24,1)],t),'f':ease([(0,1),(6,.001),(20,.001)],t)}[mode];bm_.scale=(max(.001,k),max(.001,k),max(.001,min(1,k*1.0)));bm_.rotation_euler=(0,0,tau*(f-1)/48/4 if mode=='p' else 0)
 absclip(rig,'Disco_Rise',25,rise);absclip(rig,'Disco_Fall',21,fall);absclip(rig,'Disco_Party',49,party)
 for nm,N,m in(('Disco_Rise',25,'r'),('Disco_Fall',21,'f'),('Disco_Party',49,'p')):clip(bm_,nm,N,lambda f:beams(f,m),1)
 linear('Disco_Party');return root
def podium():
 cb=empty('Podium');cb['socket']='flat';b=B()
 b.lathe([(.27,0),(.275,.02),(.255,.035),(.235,.045),(.235,.135),(.255,.145),(.255,.165),(.235,.172)],['navy','navy','gold','floor','gold','gold','navy'],24,uv=lambda u,v:((u*3)%1.0 if 0 else min(.99,max(.01,abs(((u*2)%2)-1))),.30+.20*v))
 b.mat='glow';b.disc((0,0,.174),Z,.232,'floor',24);b.mat='paint'
 for i in range(12):t=tau*i/12;b.ball((.262*cos(t),.262*sin(t),.155),.014,'eqyel' if i%2 else 'cream',6,4)
 b.make('Podium_Base',cb)
 b=B()
 for y in(-.13,.13):b.tube([(-.08,y,-.012),(-.33,y,-.012)],.022,'steel',8,ends=True);b.ring((0,0,0),.045,.02,'chrome',12,6,M=frame(X,Z,-Y,(-.355,y,-.012)))
 b.make('Podium_RoofArms',cb);bumper_arms(-1).make('Podium_BumperArms',cb)
 st=empty('Podium_Stage',cb);rig=dillo('Dillo',1,st)
 def groove(f):
  # one arm up, one arm down, hips the other way
  a=tau*(f-1)/48;u=step(a);h=abs(sin(2*a));bo=about((0,0,0),E3(0,7*u,12*u),(.10*u,0,-.10*(1-h)));return moves(bo,(5*sin(4*a),-8*u,-10*u),(6*sin(4*a-1),-7*sin(a-.5),0),(0,-20-46*u,8*u),(0,20-46*u,8*u),(0,-7*u,-12*u),(0,-7*u,-12*u),(0,0,26*sin(2*a)),18*sin(2*a),(.10*(1-h),.10*(1-h)),0,1+.05*sin(4*a))
 def tuck(f):
  t=f-1;k=ease([(0,1),(4,1),(9,.62),(12,.001),(14,.001)],t);z=ease([(0,0),(4,-.28),(9,2.2),(12,3.0),(14,3.0)],t);e=smoothstep(3,9,t);bo=Matrix.Translation(Z*z)@about(C0,E3(0,0,720*e),k=k)
  return moves(bo,(-10*e,0,0),(-14*e,0,0),(0,70*e-20,0),(0,20-70*e,0),(0,0,0),(0,0,0),(0,0,0),0,(ease([(0,0),(4,.28),(6,0),(14,0)],t),)*2)
 def dizzy(f):
  # back again, and the world keeps turning without him
  t=f-1;k=ease([(0,.001),(3,.7),(6,1.06),(9,1)],t);z=ease([(0,2.6),(3,1.6),(6,0),(8,-.14),(11,0),(42,0)],t);w=smoothstep(6,12,t)*(1-smoothstep(32,42,t));a=t*.55;bo=Matrix.Translation(Z*z)@about((0,0,.1),E3(9*w*cos(a),12*w*sin(a),16*w*sin(a*.5)),k=k)
  e=smoothstep(36,42,t);return moves(bo,(14*w*sin(a+1),16*w*cos(a),0),(12*w*sin(a),10*w*cos(a+1),0),(0,-20-20*w*sin(a+2),0),(0,20-20*w*sin(a+1),0),(0,-9*w*sin(a),0),(0,-9*w*sin(a),0),(0,0,20*w*sin(a)),0,(.14*(7<t<9),)*2)
 absclip(rig,'Dillo_Tuck',15,tuck);absclip(rig,'Dillo_Dizzy',43,dizzy);absclip(rig,'Dillo_Groove',49,groove)
 # car size, clips included; a clean root on the podium
 shrink(st,.205);st.location=(0,0,.176);return cb
SPOTS={'Podium':[((-.80,.13,2.0),180,'Right edge of the roof'),((0,-1.02,1.045),180,'Hood, middle'),((0,-2.08,.60),180,'Front bumper')]}
INSPECT={'Podium':(12,0,0)}
FILE='disco-ball';LOOPS=('Disco_Party','Dillo_Groove');LIMIT={'Disco_Body':9500,'Dillo_Body':9500}
def build():
 MAT['glass'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.085
 collection('Disco ball');return [ball(),podium()]
def icon_scene():
 # head and shell only, pointing up
 play('Disco_Party');bpy.context.scene.frame_set(8);[o.__setattr__('hide_render',True) for o in bpy.data.objects if 'Beams' in o.name];r=bpy.data.objects['DiscoBall'];show([r]);P_=bpy.data.objects['Disco_Rig'].pose.bones;P_['head'].scale=(1.6,)*3;P_['leg.L'].scale=P_['leg.R'].scale=(.01,)*3;P_['arm.L'].scale=P_['arm.R'].scale=(1.25,)*3;P_['tail'].scale=(.01,)*3;bpy.data.objects['Disco_Beams'].hide_render=True;return [bpy.data.objects['Disco_Shell'],bpy.data.objects['Disco_Body']],16,4
