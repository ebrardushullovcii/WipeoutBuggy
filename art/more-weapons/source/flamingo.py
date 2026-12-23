# Inflatable flamingo. A pool toy that cannot swim: he wears a swim ring himself, a duck one, and goggles, and floats on his wings.
# That is why he is in a bad mood. Every peck lets the air out of him, and the foot pump brings it back.
SET=5
from regions5 import R as REG
SC=(.185,.42)
def neck(b,P,r,names,head,k=1):
 # tube of inflated rolls, then the head at the end, looking along -Y. names: bones along the neck
 b.tube(P,r,'pink',12,sm=0,ws=names)
def headmesh(b,c,k=1,gog=True):
 # head around c, beak down in front
 with b.at(c,(0,0,0),k):
  b.ball((0,0,0),(.115,.135,.115),'pink',16,10);b.tube([(0,.13,.0),(0,-.0,.117),(0,-.125,.03)],(.006,.004),'pinkdk',5,sm=3)
  b.tube([(0,-.10,-.005),(0,-.175,-.010),(0,-.245,-.055)],[(.072,.062),(.062,.054),(.050,.045)],'cream',12,sm=2);b.tube([(0,-.238,-.048),(0,-.285,-.105),(0,-.285,-.185)],[(.052,.047),(.044,.040),(.010,.010)],'ink',12,sm=2,ends=True)
  for s in(-1,1):
   e=V((s*.070,-.070,.045));b.ring((0,0,0),.060,.017,'aqua',16,6,M=aim(e+V((s*.022,-.032,0)),(s*.62,-1,.08)));b.eye(e,(.056,.060),(s*.62,-1,.08),look=(-.10*s,-.12),art='eyemad',n=16,flat=.60,rim='aqua')
   b.tube([(s*.018,-.142,.098),(s*.064,-.130,.122),(s*.118,-.082,.128)],[(.008,.011),(.014,.018),(.005,.005)],'navy',7,sm=2,ends=True)
   b.tube([(s*.105,-.045,.045),(s*.121,.03,.042),(s*.09,.105,.038),(0,.140,.036)],(.013,.007),'aqua',6,up=Z,sm=2)
def flam():
 cb=empty('Flamingo');cb['socket']='flat'
 bones={'root':((0,0,.10),(0,0,.20),None),'leg':((0,.02,.04),(0,.02,.26),'root'),'body':((0,.02,.30),(0,.02,.52),'leg'),'wing.L':((.16,.03,.50),(.32,.08,.46),'body'),'wing.R':((-.16,.03,.50),(-.32,.08,.46),'body'),'duck':((0,-.24,.42),(0,-.30,.56),'body')}
 for j,x in((1,0),(2,.115),(3,-.115)):
  bones['neck%d_1'%j]=((x,-.10,.56),(x,-.17,.72),'body');bones['neck%d_2'%j]=((x,-.17,.72),(x*1.5,-.04,.86),'neck%d_1'%j);bones['head%d'%j]=((x*1.5,-.04,.86),(x*2.0,-.08,1.04),'neck%d_2'%j)
 rig=armature('Flamingo_Rig',bones,cb);b=B();b.bone='root'
 b.box((.56,.46,.030),'navy',.010,T((0,0,.015)));[b.ball((x,y,.031),.017,'gold',6,3) for x in(-.24,.24) for y in(-.19,.19)]
 # foot pump at the back right, hose to his valve, sign towards the player
 b.on(T((.17,.15,.03)));b.lathe([(.075,0),(.078,.018)],'yellow',14);[b.lathe([(.060,.018+.016*i),(.072,.026+.016*i),(.060,.034+.016*i)],'red',14,cap=False) for i in range(3)];b.lathe([(.078,.066),(.078,.082),(0,.084)],'yellow',14);b.M=b.stack.pop()
 b.tube([(.10,.17,.045),(.02,.215,.05),(-.05,.24,.16),(-.02,.235,.30),(0,.215,.40)],.013,'ink',6,sm=4)
 b.tube([(.20,-.20,.02),(.20,-.20,.25)],.010,'wood',6);b.prism([(-.115,-.058),(.115,-.058),(.115,.058),(-.115,.058)],.014,'cantswim','red',.004,FRONT((.175,-.216,.235))@T(r=(0,0,-5)),art=('cantswim',-.115,-.058,.115,.058))
 # one leg, because flamingos. A fat inflated one with rolls, toes glued to the plate
 b.bone='leg';b.lathe([(.040,.035),(.050,.07),(.036,.10),(.050,.135),(.036,.165),(.050,.20),(.036,.23),(.046,.27)],'pinkdk',12,T((0,.02,0)));[b.tube([(0,.02,.045),(.11*sin(a),.02-.11*cos(a),.040)],[.036,.024],'pinkdk',8,ends=True) for a in(0,-.75,.75)]
 b.bone='body';b.ball((0,.035,.43),(.205,.250,.170),'feather',22,13,uv=lambda u,v:(u*2%1.0 if 0<u<1 else u,v));b.tube([(0,.24,.46),(0,.33,.53),(0,.37,.60)],[(.085,.05),(.075,.035),(.03,.012)],'pinkdk',10,sm=2,ends=True)
 # valve with its plug on a strap, and a plaster on an old hole
 b.lathe([(.028,0),(.028,.02),(.018,.024),(.018,.05),(0,.052)],'white',10,aim((0,.275,.385),(0,1,-.15)));b.tube([(.02,.29,.385),(.055,.315,.36),(.07,.30,.33)],.005,'white',5);b.ball((.072,.298,.322),(.016,.016,.012),'white',7,4);b.prism([(-.055,-.024),(.055,-.024),(.055,.024),(-.055,.024)],.006,'plaster','cream',.003,aim((.115,.165,.545),(.42,.55,.72))@T(r=(0,0,35)),art=('plaster',-.055,-.024,.055,.024))
 # duck swim ring round his belly
 q=[(.245*sin(t),.03-.275*cos(t),.395) for t in(tau*i/26 for i in range(26))];b.tube(q,(.072,.068),'yellow',12,up=Z,closed=True);[b.tube([(.245*sin(t)+.075*sin(t)*cos(a),.03-.275*cos(t)-.075*cos(t)*cos(a),.395+.071*sin(a)) for a in(radians(-70+160*k/8) for k in range(9))],.007,'orange',5,ends=True) for t in(.9,2.1,4.2,5.4)]
 b.bone='duck';b.tube([(0,-.27,.42),(0,-.325,.50)],[.05,.045],'yellow',10);b.ball((0,-.335,.555),(.070,.072,.066),'yellow',12,8);b.ball((0,-.408,.545),(.036,.036,.014),'orange',8,4);[b.ball((s*.034,-.390,.580),(.012,.010,.015),'ink',6,4) for s in(-1,1)]
 # small useless wings with arm floats
 for s,n in((1,'wing.L'),(-1,'wing.R')):b.bone=n;b.tube([(s*.17,.03,.505),(s*.27,.06,.495),(s*.36,.115,.470)],[(.060,.040),(.066,.032),(.022,.012)],'pink',10,up=Z,sm=2,ends=True);b.tube([(s*.225,.045,.500),(s*.300,.080,.487)],[(.082,.066),(.080,.064)],'orange',12,up=Z,ends=True);b.ring((0,0,0),.074,.010,'yellow',12,5,M=aim((s*.262,.062,.494),(s,.42,-.12)))
 b.make('Flamingo_Mesh',None,rig=rig,sharp=60);R_=B()
 for x in(-.15,.15):R_.tube([(x,-.12,-.013),(x,.40,-.013),(x,.545,-.020)],.024,'steel',8,ends=True);R_.ring((0,0,0),.066,.020,'chrome',14,6,M=frame(Y,Z,X,(x,.60,-.020)))
 R_.make('Flamingo_HitchArms',cb)
 for j,x in((1,0),(2,.115),(3,-.115)):
  b=B();k=1.0 if j==1 else .86;n1,n2,h='neck%d_1'%j,'neck%d_2'%j,'head%d'%j;P=catmull([(x*.6,-.07,.50),(x,-.155,.62),(x*1.1,-.165,.72),(x*1.35,-.09,.80),(x*1.55,-.035,.88),(x*1.9,-.05,.98),(x*2,-.08,1.04)],2);m=len(P)-1
  r=[(.080-.020*i/m)*k*(1+.10*sin(i*2.6)) for i in range(m+1)];w=[{n1:1-smoothstep(.40,.62,i/m),n2:smoothstep(.40,.62,i/m)*(1-smoothstep(.70,.9,i/m)),h:smoothstep(.70,.9,i/m)} for i in range(m+1)];w=[{a:c for a,c in q.items() if c>0} for q in w];b.tube(P,r,'pink',12,ws=w);b.bone=h;headmesh(b,(x*2,-.09,1.075),k);b.make('Flamingo_Head_%d'%j,None,rig=rig,sharp=60)
  empty('Neck_Spot_%d'%j,cb,(x,-.12,.62),size=.1)
 LG=V((0,.02,.05));BD=V((0,.02,.28));WG={'wing.L':V((.17,.03,.505)),'wing.R':V((-.17,.03,.505))}
 def P_(air=1,lean=(0,0),bd=(0,0,0),wg=0,hd=((0,0,0),)*3,duck=0,drop=0):
  # air: 1 full, .5 rather sad
  s=air;w=1+.35*(1-s);D={'root':I4};D['leg']=Matrix.Translation(LG)@E3(lean[0],lean[1],0).to_4x4()@Matrix.Diagonal((w,w,.45+.55*s,1))@Matrix.Translation(-LG);top=D['leg']@BD
  D['body']=Matrix.Translation(top)@E3(lean[0]+bd[0],lean[1]+bd[1],bd[2]).to_4x4()@Matrix.Diagonal((1+.10*(1-s),1+.10*(1-s),.62+.38*s,1))@Matrix.Translation(-BD);D['duck']=D['body']@about((0,-.24,.42),E3(duck,0,0))
  for i,n in enumerate(WG):D[n]=D['body']@about(WG[n],E3(0,(-wg if i==0 else wg)+(18 if i==0 else -18)*(1-s)*1.6,0))
  for j,x in((1,0),(2,.115),(3,-.115)):
   a=hd[j-1];f=(1-s);D['neck%d_1'%j]=D['body']@about((x,-.10,.55),E3(a[0]*.35+(62+8*j)*f,a[1]*.4+x*160*f,a[2]*.2));D['neck%d_2'%j]=D['neck%d_1'%j]@about((x,-.165,.72),E3(a[0]*.3+50*f,a[1]*.3,a[2]*.3));D['head%d'%j]=D['neck%d_2'%j]@about((x*1.5,-.04,.87),E3(a[0]*.5-20*f,a[1]*.4,a[2]*.7))
  return D
 def idle(f):
  # glares around, and never at the water
  a=tau*(f-1)/72;return P_(1+.012*sin(4*a),(1.5*sin(2*a),2.5*sin(a)),(0,0,5*sin(a)),7*sin(4*a),((4*sin(2*a),5*sin(a),42*sin(a)),(5*sin(2*a+1),5*sin(a+2),-34*sin(a+.8)),(4*sin(2*a+2),-5*sin(a),38*sin(a+2.2))),6*sin(4*a+1))
 def peck(f):
  # goes with Neck_Peck: all his air is in the neck until frame 8. Then the pump: two strokes and he is back
  t=f-1;s=ease([(0,1),(3,.72),(6,.48),(9,.52),(11,.80),(12,.76),(14,1.03),(15,1)],t);u=1-abs(s-1);return P_(s,(-7*(1-s)*2,0),(6*(1-s),0,0),30*(1-s)*sin(t*2.2),hd=((0,0,0),)*3,duck=20*(1-s)*sin(t*1.7))
 absclip(rig,'Flamingo_Peck',16,peck);absclip(rig,'Flamingo_Idle',73,idle);return cb
def longneck():
 # the neck that does the work. 7 m along -Y from the origin, which is a Neck_Spot. The beak hits 1.1 m lower at size 1
 root=empty('PeckNeck');n=8;L=[.55+.80*i for i in range(n+1)];bones={'root':((0,0,0),(0,0,.2),None)}
 for i in range(n):bones['n%d'%(i+1)]=((0,-L[i]+.55,0),(0,-L[i+1]+.55,0),'root' if i==0 else 'n%d'%i)
 bones['head']=((0,-6.4,0),(0,-7.0,0),'n%d'%n);rig=armature('PeckNeck_Rig',bones,root);b=B();P=[];r=[];w=[];m=56
 for i in range(m+1):
  y=6.4*i/m;P.append((0,-y,0));r.append((.150-.045*i/m)*(1+.13*(1 if i%4<2 else -1)*(0<i<m)));k=y/.8;j=min(n-1,int(k));u=k-j;q={}
  for g,c in((j-1,max(0,.5-u)),(j,1-abs(u-.5)),(j+1,max(0,u-.5))):
   if c>0:nm='n%d'%(max(0,g)+1) if g<n else 'head';q[nm]=q.get(nm,0)+c
  w.append(q)
 b.tube(P,r,lambda i,j:'pinklt' if (i//2)%2 else 'pink',14,ws=w);b.bone='head';headmesh(b,(0,-6.58,.04),3.0);[b.ring((0,-y,0),.150-.045*y/6.4+.022,.030,'white',14,6,M=I4) if 0 else 0 for y in(1,)];b.make('PeckNeck_Mesh',None,rig=rig,sharp=60)
 e=empty('PeckNeck_Beak',None,size=.2);e.parent=rig;e.parent_type='BONE';e.parent_bone='head';e.matrix_world=Matrix.Translation((0,-7.42,-.52))
 def bend(sc,fold,down,side,hd,wave=0,ph=0):
  # sc: how long, fold: S shape near the body, down: total droop in degrees. The bones only move apart and turn, nothing is scaled:
  # each one turns about the middle of its own piece, and the skin between two pieces follows both
  D={'root':I4};p=V((0,0,0));A=0;last=None;h0=V((0,-.40,0))
  for i in range(n):
   A+=down/n+fold*(95 if i<2 else -70 if i<5 else 48)+wave*sin(ph-i*.8);R_=E3(A,0,side*(i+1)/n+wave*.8*cos(ph-i*.8));mid=V((0,-.40-.80*i,0));p=p+(R_@V((0,-.40*sc,0)) if last is None else (last@V((0,-.40*sc,0))+R_@V((0,-.40*sc,0))));D['n%d'%(i+1)]=Matrix.Translation(p)@R_.to_4x4()@Matrix.Translation(-mid);last=R_
  p=p+last@V((0,-.40*sc,0));D['head']=Matrix.Translation(p)@E3(hd,0,side).to_4x4()@Matrix.Translation(-V((0,-.80*n,0)));return D
 def peck(f):
  # shoots out, hits on frame 7, comes back limp
  t=f-1;sc=ease([(0,.06),(1.5,.10),(6,1.0),(7,.97),(11,.45),(14,.06)],t);fo=ease([(0,.55),(2,.6),(5,.06),(6,0),(9,.10),(14,.55)],t);dn=ease([(0,-10),(3,-26),(6,16),(8,17),(14,-6)],t);h=ease([(0,0),(3,-40),(5,-46),(6,34),(7,40),(9,-14),(14,0)],t);return bend(sc,fo,dn,0,h,6*max(0,sin(pi*(t-7)/7)),t*1.4)
 def hover(f):a=tau*(f-1)/48;return bend(.42,.32,-20,16*sin(a),8*sin(2*a)-6,3,a)
 absclip(rig,'Neck_Hover',49,hover);absclip(rig,'Neck_Peck',15,peck);return root
SPOTS={'Flamingo':[((0,.28,2.18),180,'Roof, middle'),((0,-1.02,1.045),180,'Hood, middle'),((0,1.62,1.505),180,'Rear wing, middle'),((0,2.38,.50),180,'Rear bumper')]}
INSPECT={'PeckNeck':(3,3,.4)}
FILE='inflatable-flamingo';LOOPS=('Flamingo_Idle','Neck_Hover');LIMIT={'Flamingo_Mesh':7000}
def build():
 collection('Inflatable flamingo');return [flam(),longneck()]
def icon_scene():
 # head, goggles, duck ring. One head is enough at 64 pixels
 r=bpy.data.objects['Flamingo'];play('Flamingo_Idle');bpy.context.scene.frame_set(1);P_=bpy.data.objects['Flamingo_Rig'].pose.bones;P_['head1'].scale=(1.75,)*3;r.rotation_euler.z=radians(24);show([r]);[setattr(bpy.data.objects[n],'hide_render',True) for n in('Flamingo_Head_2','Flamingo_Head_3','Flamingo_HitchArms')];return [bpy.data.objects['Flamingo_Mesh'],bpy.data.objects['Flamingo_Head_1']],0,8
