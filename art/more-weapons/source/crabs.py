# Crab crew. Pinchy is a racing driver, and a racing driver has a pit crew. They live in the toolbox, wear the team cap,
# and their right claw is an adjustable spanner. Any ankle is a wheel nut to them. The king is the crew chief, with a nut for a crown.
SET=4
from regions4 import R as REG
def crab(name,root,king=False):
 # a quarter of Pinchy: flat, orange, short eyes. 0.62 m across the claws, feet on the ground, faces -Y, runs sideways
 bones={'root':((0,0,0),(0,0,.1),None),'body':((0,0,.15),(0,0,.27),'root'),'eye.L':((.055,-.07,.24),(.065,-.08,.33),'body'),'eye.R':((-.055,-.07,.24),(-.065,-.08,.33),'body'),'cap':((0,0,.26),(0,0,.34),'body'),'claw.L':((.17,-.07,.17),(.26,-.17,.20),'body'),'claw.R':((-.17,-.07,.17),(-.26,-.17,.20),'body'),'jaw.L':((.275,-.17,.20),(.275,-.29,.22),'claw.L'),'jaw.R':((-.275,-.17,.20),(-.275,-.29,.22),'claw.R'),'legs.A':((0,0,.13),(0,.05,.13),'body'),'legs.B':((0,0,.13),(.05,0,.13),'body')}
 if king:bones['cape']=((0,.10,.24),(0,.24,.12),'body')
 rig=armature(name+'_Rig',bones,root);b=B();b.bone='body'
 b.ball((0,0,.185),(.200,.145,.100),'shell',20,10,k=.86,uv=lambda u,v:(u,v));b.tube([(-.185,-.045,.165),(-.10,-.128,.150),(0,-.148,.147),(.10,-.128,.150),(.185,-.045,.165)],(.020,.013),'teal',7,up=Z,sm=3,ends=True) if 0 else 0
 for s in(-1,1):[b.lathe([(.020,0),(0,.038)],'crabdk',6,aim((s*(.180-.022*i),-.02+.045*i,.215-.004*i),(s,.25*i,.55))) for i in range(3)]
 patch(b,lambda u:((u-.5)*.17,.178+.016*(2*u-1)**2),lambda u:((u-.5)*.155,.172-.052*(1-(2*u-1)**2)**.6),lambda x,z:-(.150*sqrt(max(.05,1-(x/.215)**2-((z-.185)/.13)**2))+.004),'grin',10,4,depth=.0075,side='crabdk')
 # overalls: a teal bib strap and the 05 on the back
 b.ring((0,0,0),(.196,.143),.017,'teal',26,6,M=T((0,0,.150)));b.disc((0,.128,.212),(0,1,.55),.050,'five',14,bulge=.006)
 for s in(-1,1):
  n='eye.L' if s>0 else 'eye.R';b.bone=n;b.tube([(s*.052,-.065,.225),(s*.060,-.082,.290)],[.024,.020],'crab',8);c=V((s*.066,-.092,.335));b.ball(c+V((0,.010,0)),(.052,.045,.054),'crabdk',11,7);b.eye(c,(.050,.056),(s*.16,-1,.06),look=(-.08*s,.0),art='eyemad',n=14,flat=.75,rim='crabdk');b.tube([(s*.018,-.142,.375),(s*.062,-.150,.398),(s*.112,-.120,.402)],[(.007,.009),(.011,.014),(.004,.004)],'navy',6,sm=2,ends=True)
 if not king:
  b.bone='cap';b.on(T((0,.035,.285),(-10,0,0),1.14));b.ball((0,0,0),(.108,.108,.100),'cap',16,7,z0=.5,uv=lambda u,v:(u,v));b.prism([(-.090,.0),(.090,.0),(.082,.075),(.045,.110),(-.045,.110),(-.082,.075)],.013,'teal','teal',.004,T((0,.085,.008),(-6,0,0)));b.ball((0,0,.100),.016,'red',7,4);b.M=b.stack.pop()
 else:
  # crown: a gold wheel nut set with spark plugs
  b.bone='cap';b.on(T((0,.040,.305),(-6,0,0),1.12));b.ball((0,0,-.02),(.10,.09,.05),'red',12,5);hx=[(.118*cos(tau*i/6),.118*sin(tau*i/6)) for i in range(6)];v0=len(b.v)
  b.lathe([(.082,.0),(.120,.0),(.124,.012),(.124,.062),(.118,.074),(.084,.074),(.078,.062),(.078,.012)],'gold',6,cap=False);b.lathe([(.080,.030),(.0,.034)],'red',12,cap=False)
  for i in range(6):
   a=tau*(i+.0)/6;M=T((.100*sin(a),-.100*cos(a),.070));b.lathe([(.015,0),(.015,.018),(.011,.022),(.011,.052),(.006,.056),(.006,.070),(0,.072)],['steel','steel','white','white','chrome','chrome'],8,M)
  b.M=b.stack.pop();b.bone='cape'
  v0,f0=len(b.v),len(b.f);G=[[b.vt((( i/6-.5)*(.24+.16*j/5),.105+.035*j+.012*sin(i*2.1)*(j>0),.262-.043*j)) for i in range(7)] for j in range(6)]
  for j in range(5):
   for i in range(6):b.fc([G[j][i],G[j+1][i],G[j+1][i+1],G[j][i+1]],'flag',[(i/6,1-j/5),(i/6,1-(j+1)/5),((i+1)/6,1-(j+1)/5),((i+1)/6,1-j/5)])
  b.close(v0,f0,Y);v0,f0=len(b.v),len(b.f);G=[[b.vt((( i/6-.5)*(.24+.16*j/5),.099+.035*j+.012*sin(i*2.1)*(j>0),.257-.043*j)) for i in range(7)] for j in range(6)]
  for j in range(5):
   for i in range(6):b.fc([G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]],'red')
  b.close(v0,f0,-Y);b.tube([(-.12,.100,.262),(0,.112,.268),(.12,.100,.262)],.014,'gold',6,sm=2,ends=True)
 # left claw: his own. Right claw: the spanner
 b.bone='claw.L';b.tube([(.165,-.055,.175),(.225,-.075,.165),(.262,-.130,.190)],[.028,.026,.034],'crab',8,sm=2,ends=True);b.ring((0,0,0),.036,.010,'teal',10,5,M=aim((.250,-.112,.182),(.5,-.8,.3)));b.ball((.275,-.190,.205),(.062,.070,.050),'crab',12,8);b.tube([(.300,-.215,.205),(.330,-.285,.208),(.300,-.345,.212)],[(.036,.032),(.030,.026),(.006,.006)],'crab',8,sm=2,ends=True)
 b.bone='jaw.L';b.tube([(.250,-.225,.207),(.232,-.285,.210),(.262,-.340,.212)],[(.028,.026),(.024,.022),(.005,.005)],'crabdk',8,sm=2,ends=True)
 b.bone='claw.R';b.tube([(-.165,-.055,.175),(-.225,-.075,.165),(-.262,-.130,.190)],[.028,.026,.030],'crab',8,sm=2,ends=True);b.ring((0,0,0),.036,.010,'teal',10,5,M=aim((-.250,-.112,.182),(-.5,-.8,.3)))
 sp=T((-.275,-.150,.200),(0,0,0));b.box((.044,.13,.028),'chrome',.009,sp@T((0,-.030,0)),1);b.prism([(-.052,-.085),(.050,-.085),(.056,-.150),(.030,-.150),(-.022,-.150),(-.040,-.158),(-.044,-.230),(-.078,-.215),(-.080,-.120)],.036,'chrome','steel',.006,sp);b.lathe([(.017,-.022),(.017,.022)],'brass',9,aim(sp@V((.020,-.105,0)),X))
 b.bone='jaw.R';b.prism([(.002,-.146),(.052,-.146),(.066,-.205),(.040,-.232),(.018,-.222),(.012,-.170)],.034,'chrome','steel',.006,sp)
 # six legs in two sets of three, checked socks like his boss
 for i,(s,y) in enumerate(((1,-.045),(1,.025),(1,.090),(-1,-.045),(-1,.025),(-1,.090))):
  b.bone='legs.A' if i in(0,2,4) else 'legs.B';w=1-.10*abs(y-.025)/.07;P=[(s*.155,y*.9,.150),(s*.235*w,y*1.35,.195),(s*.290*w,y*1.75,.085),(s*.305*w,y*1.95,.0)];b.tube(P,[.026,.024,.019,.006],['crab','crab','teal','crabdk','navy','navy'] if 0 else 'crab',7,sm=2);b.ring((0,0,0),.0235,.007,'teal',9,4,M=aim(V(P[1]).lerp(V(P[2]),.78),V(P[2])-V(P[1])));b.tube([V(P[2]).lerp(V(P[3]),.45),P[3]],[.0165,.007],'navy',7,ends=True)
 b.make(name+'_Mesh',None,rig=rig,sharp=60);return rig
def cp(M=I4,eye=(0,0),blink=1,cap=0,cl=(0,0,0),cr=(0,0,0),jl=0,jr=0,A=(0,0),Bb=(0,0),cape=0):
 D={'root':I4,'body':M}
 for s,n in((1,'eye.L'),(-1,'eye.R')):D[n]=M@about((s*.055,-.07,.24),E3(eye[0],eye[1]+s*0,0))
 D['cap']=M@about((0,.03,.262),E3(cap,0,0),Z*max(0,cap)*.0006);D['claw.L']=M@about((.17,-.06,.17),E3(*cl));D['claw.R']=M@about((-.17,-.06,.17),E3(*cr));D['jaw.L']=D['claw.L']@about((.262,-.215,.205),E3(0,0,-jl));D['jaw.R']=D['claw.R']@Matrix.Translation(X*jr*.034)
 D['legs.A']=about((0,0,.13),E3(0,A[0],0),Z*A[1]);D['legs.B']=about((0,0,.13),E3(0,Bb[0],0),Z*Bb[1]);D['cape']=M@about((0,.10,.26),E3(cape,0,0));return D
def moves(rig,pre,boss=False):
 has=lambda D:{k:v for k,v in D.items() if k in rig.data.bones}
 def run(f):
  # flat out, sideways, towards +X. Eyes forward, tools up
  a=tau*(f-1)/8;s_=sin(a);h=abs(s_);return has(cp(about((0,0,.12),E3(0,6+3*s_,7*sin(a)),Z*(.016+.022*h)),(0,16+6*sin(2*a)),1,8*h,(-34+8*s_,0,16),(-34-8*s_,0,-16),16+12*s_,.5+.5*s_,(15*s_,.030*max(0,cos(a))),(-15*s_,.030*max(0,-cos(a))),-28+12*sin(a+1)))
 def hold(f):
  # got it. Tightens, a quarter turn at a time
  a=tau*(f-1)/12;q=sin(a);return has(cp(about((0,-.10,.18),E3(-9+4*sin(2*a),0,15*q),Z*(.055+.012*sin(2*a))),(6*q,-10*q),1,5*abs(q),(8,0,-22),(8,0,22),-12,0,(16*sin(2*a),.015),(-16*sin(2*a),.015),-10+10*sin(2*a)))
 def pinch(f):
  # last steps, jaws open, and snap on frame 7
  t=f-1;j=ease([(0,16),(4,34),(6,-12),(12,-12)],t);k=ease([(0,.5),(4,1.2),(6,0),(12,0)],t);u=smoothstep(6,12,t);M=about((0,-.10*u,.12+.06*u),E3(ease([(0,0),(4,-16),(6,10),(9,-5),(12,-9)],t),6*(1-smoothstep(0,4,t)),0),V((0,ease([(0,0),(4,.06),(6,-.07),(12,0)],t),.016+ease([(0,0),(4,.09),(6,.05),(12,.039)],t))));return has(cp(M,(0,16*(1-smoothstep(0,4,t))),1,ease([(0,0),(5,16),(9,0),(12,0)],t),(ease([(0,-34),(4,-30),(6,10),(12,8)],t),0,ease([(0,16),(4,26),(6,-24),(12,-22)],t)),(ease([(0,-34),(4,-30),(6,10),(12,8)],t),0,ease([(0,-16),(4,-26),(6,24),(12,22)],t)),j,k,(0,.015*u),(0,.015*u),ease([(0,-20),(6,24),(12,-10)],t)))
 def cheer(f):
  # job done, tools in the air
  a=tau*(f-1)/24;h=abs(sin(2*a));return has(cp(about((0,0,.10),E3(-6,7*sin(2*a),0),Z*.07*h),(-6,8*sin(2*a)),1,14*h,(-62+10*sin(4*a),0,18),(-62-10*sin(4*a),0,-18),14+14*sin(8*a),.5+.5*sin(8*a),(8*sin(2*a),.05*h),(-8*sin(2*a),.05*h),16*h))
 absclip(rig,pre+'_Pinch',13,pinch);absclip(rig,pre+'_Hold',13,hold);absclip(rig,pre+'_Cheer',25,cheer);absclip(rig,pre+'_Run',9,run)
def crew():
 root=empty('Crab');rig=crab('Crab',root);moves(rig,'Crab');return root
def king():
 root=empty('CrabKing');rig=crab('King',root,True);moves(rig,'King',True);shrink(root,1.9);return root
def toolbox():
 cb=empty('Toolbox');cb['socket']='flat';b=B();b.box((.60,.40,.030),'navy',.010,T((0,0,.015)));[b.ball((x,y,.031),.017,'gold',6,3) for x in(-.26,.26) for y in(-.16,.16)]
 # chest, drawers come out towards +Y
 for s in(-1,1):b.box((.022,.32,.40),'red',.006,T((s*.249,0,.250)),1);b.tube([(s*.262,-.07,.36),(s*.300,-.055,.36),(s*.300,.055,.36),(s*.262,.07,.36)],.012,'chrome',6,sm=2);b.disc((s*.2615,0,.215),(s,0,0),.075,'five',16);b.lathe([(.080,-.004),(.080,.0005)],'navy',16,aim((s*.2605,0,.215),(s,0,0)))
 b.box((.50,.020,.40),'red',.006,T((0,-.152,.250)),1);b.box((.50,.32,.022),'navy',.006,T((0,0,.052)),1)
 for z in(.180,.310):b.box((.48,.30,.010),'steel',.003,T((0,0,z)),1)
 # open top tray with tools standing in it
 b.box((.52,.34,.026),'red',.010,T((0,0,.458)),1);b.box((.46,.28,.010),'ink',.002,T((0,0,.474)),1)
 for s in(-1,1):b.box((.022,.32,.075),'red',.006,T((s*.249,0,.505)),1);b.box((.50,.022,.075),'red',.006,T((0,s*.155,.505)),1)
 b.make('Toolbox_Chest',cb);hitch_arms().make('Toolbox_HitchArms',cb);bumper_arms(-1).make('Toolbox_BumperArms',cb)
 b=B()
 with b.at((-.15,-.05,.50),(8,-14,0)):b.box((.030,.012,.20),'chrome',.004,T((0,0,.06)),1);b.lathe([(.020,-.008),(.044,-.008),(.044,.008),(.020,.008)],'chrome',6,aim((0,0,.185),Y),cap=False)
 with b.at((-.05,-.08,.50),(6,6,0)):b.tube([(0,0,-.02),(0,0,.12)],.009,'chrome',6);b.lathe([(.020,.12),(.027,.14),(.024,.21),(.014,.225)],'yellow',9)
 with b.at((.16,-.05,.50),(4,18,20)):b.box((.020,.020,.20),'wood',.005,T((0,0,.05)),1);b.box((.10,.040,.045),'steel',.010,T((0,0,.165)),1)
 # checked flag for the good days
 b.tube([(.215,.10,.48),(.225,.10,.86)],.008,'wood',6);v0,f0=len(b.v),len(b.f)
 for y0 in(.096,.104):
  G=[[b.vt((.223-.20*i/6,y0+.018*sin(i*1.4),.845-.13*j/3+.012*sin(i*.9))) for i in range(7)] for j in range(4)]
  for j in range(3):
   for i in range(6):q=[G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]];w=[(i/6,1-j/3*.66),((i+1)/6,1-j/3*.66),((i+1)/6,1-(j+1)/3*.66),(i/6,1-(j+1)/3*.66)];b.fc(q if y0>.1 else q[::-1],'flag',w if y0>.1 else w[::-1])
 b.make('Toolbox_Tools',cb)
 dr=[]
 def heads(b,xs):
  # what you see of the crew: eyes, caps and claws over the edge
  for k,(x,y,s) in enumerate(xs):
   with b.at((x,y,.035),(0,0,180+(-14,10,4)[k%3]),s):
    b.ball((0,0,.03),(.090,.070,.050),'shell',14,7,uv=lambda u,v:(u,v))
    for e in(-1,1):b.tube([(e*.030,-.035,.055),(e*.034,-.045,.095)],[.013,.011],'crab',6);c=V((e*.037,-.050,.118));b.ball(c+V((0,.006,0)),(.030,.026,.031),'crabdk',9,6);b.eye(c,(.029,.032),(e*.16,-1,.05),look=(-.06*e,-.05),art='eyemad',n=12,flat=.75,rim='crabdk')
    b.on(T((0,.026,.070),(-16,0,0)));b.ball((0,0,0),(.056,.056,.046),'cap',12,5,z0=.5,uv=lambda u,v:(u,v));b.prism([(-.046,.0),(.046,.0),(.030,.055),(-.030,.055)],.008,'teal','teal',.002,T((0,.044,.004)));b.M=b.stack.pop()
    for e in(-1,1):b.ball((e*.088,-.065,.040),(.026,.030,.022),'crab' if e>0 else 'chrome',8,5)
 for i,(z,h,xs) in enumerate(((.118,.112,((-.13,.02,1.0),(.03,.05,.92),(.15,.0,1.0))),(.245,.112,((-.09,.02,1.05),(.11,.03,.95))),(.378,.118,()))):
  b=B();b.box((.468,.020,h),'coral',.007,T((0,.160,h/2-.056)),1);b.tube([(-.11,.172,.010),(-.10,.198,.010),(.10,.198,.010),(.11,.172,.010)],.010,'chrome',6,sm=2) if i<2 else 0
  if i==2:b.prism([(-.222,-.050),(.222,-.050),(.222,.050),(-.222,.050)],.010,'tool','gold',.003,BACK((0,.173,.002)),art=('tool',-.222,-.111,.222,.111))
  b.box((.455,.29,.010),'steel',.003,T((0,.010,-.050)),1)
  for s in(-1,1):b.box((.010,.29,h*.7),'steel',.003,T((s*.224,.010,-.014)),1)
  b.on(Matrix.Translation((0,.0,-.045)));heads(b,xs);b.M=b.stack.pop();o=b.make('Toolbox_Drawer_%d'%(i+1),cb);o.location=(0,0,z);dr.append((o,z))
 parts=[o for o,_ in dr]
 for o in parts:o.rotation_mode='XYZ'
 def idle(f):
  # a drawer opens a bit, looks, closes again
  a=tau*(f-1)/96;pk=[max(0,sin(2*a))**2,max(0,sin(2*a+pi))**2*(1),0]
  for i,(o,z) in enumerate(dr):q=pk[i]*(.10 if i<2 else 0);o.location=(0,q,z+.0);o.rotation_euler=(0,0,radians(1.2*sin(8*a)*pk[i]))
 def out(f):
  # drawers fly open one after the other from the bottom. The crew jumps on frames 4 and 7
  t=f-1
  for i,(o,z) in enumerate(dr):
   s=3*i;q=ease([(0,0),(s+1,0),(s+4,.225),(s+6,.195),(18,.20),(24+0*i,.0),(29,0)],t) if i<2 else ease([(0,0),(29,0)],t);o.location=(0,q,z+.004*sin(t*3.1)*(q>.05));o.rotation_euler=(0,0,radians(2.5*sin(t*2.2)*(q>.05)*max(0,1-t/20)))
 clip(parts,'Toolbox_Out',30,out,1);clip(parts,'Toolbox_Peek',97,idle,2);return cb
SPOTS={'Toolbox':[((0,2.40,.50),0,'Rear bumper'),((.33,-.02,.96),-90,'Passenger seat'),((0,-2.30,.60),180,'Front bumper')]}
INSPECT={'CrabKing':(1.6,0,0),'Toolbox':(3.4,0,0)}
FILE='crab-crew';LOOPS=('Crab_Run','Crab_Hold','Crab_Cheer','King_Run','King_Hold','King_Cheer','Toolbox_Peek');LIMIT={'King_Mesh':5500}
def build():
 collection('Crab crew');return [crew(),king(),toolbox()]
def icon_scene():
 # one mechanic, cap on, spanner first
 r=bpy.data.objects['Crab'];play('Crab_Cheer');bpy.context.scene.frame_set(4);P_=bpy.data.objects['Crab_Rig'].pose.bones;P_['claw.R'].scale=(1.45,)*3;P_['claw.L'].scale=(1.2,)*3;P_['eye.L'].scale=P_['eye.R'].scale=(1.15,)*3;P_['cap'].scale=(1.25,)*3;P_['cap'].location=P_['cap'].bone.matrix_local.to_3x3().transposed()@V((0,-.01,.035));r.rotation_euler.z=radians(-10);show([r]);return [bpy.data.objects['Crab_Mesh']],0,14
