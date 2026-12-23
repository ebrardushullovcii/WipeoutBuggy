# The builder's moves, 30 fps, on the crowd's 21 bones. The helpers come from ../../new-enemies/source/moves.py, which is only read.
exec(compile(open(THEIRS+'/moves.py',encoding='utf8').read(),'their moves','exec'))
from mathutils import Quaternion
def setup_moves():
 # a light body without a board, to find the ground
 global FEET
 # the neck has to leave the chest, see builder.py. In Blender a connected bone can't. Its rest pose stays as it is
 v=bpy.context.view_layer;v.objects.active=ARM;ARM.hide_viewport=False;ARM.hide_set(False);bpy.ops.object.mode_set(mode='EDIT')
 for e in ARM.data.edit_bones:e.use_connect=e.use_connect and e.name not in('neck','head')
 bpy.ops.object.mode_set(mode='OBJECT')
 src=bpy.data.objects['surfer-kip_LOD3'];FEET=src.copy();FEET.data=src.data.copy();bpy.context.scene.collection.objects.link(FEET);bm=bmesh.new();bm.from_mesh(FEET.data);dl=bm.verts.layers.deform.active;gb=FEET.vertex_groups['board'].index;bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[dl].get(gb,0)>.5],context='VERTS');bm.to_mesh(FEET.data);bm.free();FEET.hide_viewport=False;FEET.hide_set(False);FEET.hide_render=True
def tool(P,d,face=(0,-1,0)):
 # where the spade is when his left hand would hold it at P, with the blade towards d and its front towards face
 y=V(d).normalized();z=V(face);z=(z-y*z.dot(y)).normalized();return frame(y.cross(z),y,z,P)
def spade_at(arm,F):set_world(arm,{'board':F@tool(GRIP,LEAN).inverted()@arm.pose.bones['board'].bone.matrix_local})
def way(t,*K):
 # smooth between places of the spade: (time, P, d, face)
 K=[(k[0],tuple(k[1]),tuple(V(k[2]).normalized()),tuple(V(k[3]).normalized())) for k in K]
 if t<=K[0][0]:q=K[0][1:]
 elif t>=K[-1][0]:q=K[-1][1:]
 else:
  a,b=next((a,b) for a,b in zip(K,K[1:]) if t<=b[0]);u=smoothstep(a[0],b[0],t);q=[V(x).lerp(V(y),u) for x,y in zip(a[1:],b[1:])]
 return tool(*q)
def both(arm,F,r=-.62,l=0,pr=(-.9,.6,-.3),pl=(.9,.2,-.5)):
 # both hands on the shaft
 spade_at(arm,F);grab(arm,'L',F@V((0,l,0)),pl);grab(arm,'R',F@V((0,r,0)),pr)
HEAD_C=V((0,-.09,1.30))
def hat(arm,v=(0,0,0),r=(0,0,0),k=1):
 # moves the bucket against the head, in head space, and can make the head inside it smaller (k), or it wouldn't fit. Always call it last.
 # bucket = 9/10 head + 1/10 neck, so neck = 10 x bucket - 9 x head. For a turn by w that gives a turn by p and a size s
 upd();h=arm.pose.bones['head'];H=h.matrix@h.bone.matrix_local.inverted();ax,w=Euler([radians(a) for a in r]).to_quaternion().to_axis_angle();p=atan2(10*sin(w),10*cos(w)-9*k);s=hypot(10*sin(w),10*cos(w)-9*k)
 K=Matrix.Translation(HEAD_C)@Matrix.Scale(k,4)@Matrix.Translation(-HEAD_C);S=Matrix.Translation((HAT_C+V(v))*10-(K@HAT_C)*9)@Matrix.Rotation(p,4,ax)@Matrix.Scale(s,4)@Matrix.Translation(-HAT_C)
 set_world(arm,{'neck':H@S@arm.pose.bones['neck'].bone.matrix_local,'head':H@K@h.bone.matrix_local})
def boing(t,t0,h,n=9):return h*sin(pi*(t-t0)/n) if t0<t<t0+n else .28*h*sin(pi*(t-t0-n)/(n*.55)) if t0+n<=t<t0+n*1.55 else 0
REST=dict(body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(-3,0,0),head=(0,0,0),ua=((-.42,-.02,-.90),(.42,-.02,-.90)),fa=((-.10,-.62,-.74),(.10,-.62,-.74)),th=((-.20,-.06,-.97),(.20,-.06,-.97)),ca=((-.05,.08,-.99),(.05,.08,-.99)),foot=((0,0,-16),(0,0,16)))
HOLD_S=-.50                                   # he carries it low on the shaft, so that the blade stands high above the crowd
CARRY=V((.02,.42,.86)).normalized()           # over the shoulder
def carry(arm,P,d=CARRY,face=(-.12,-1,.3)):F=tool(V(P)-V(d).normalized()*HOLD_S,d,face);spade_at(arm,F);grab(arm,'L',P,(.8,.7,-.3))
def b_run(arm,f):
 # a man with an appointment: straight back, long steps, chin up, spade over the shoulder
 a=tau*(f-1)/18;q=sin(a);l,r=max(0,q),max(0,-q);k=abs(cos(a))
 pose(arm,(4,2.5*q,7*q),(0,0,0),(-3,0,-5*q),(-6,0,-9*q),(-4+3*k,-2*q,9*q),ua=((-.34,-.62*q-.05,-.78),(.4,0,-.9)),fa=((-.12,-.72-.30*q,-.10+.30*q),(.1,-.7,-.5)),
  th=((-.12,-.98*r-.02+.42*l,-.90+.62*r),(.12,-.98*l-.02+.42*r,-.90+.62*l)),ca=((-.03,.30*r+.72*l,-.92),(.03,.30*l+.72*r,-.92)),foot=((38*l-12*r,0,-5),(38*r-12*l,0,5)));ground(arm,.06*k)
 carry(arm,(.315,-.30,.86+.05*k),V((.02+.03*q,.42,.86)));hat(arm,(0,0,.030*max(0,sin(2*a+.9))),(1.2*sin(2*a),0,1.4*q))
def b_hit(side):
 def fn(arm,f):
  t=f-1;b_run(arm,(f-1+(0 if side=='A' else 9))%18+1);u=ease([(0,0),(2,1),(5,.35),(9,0)],t);s=1 if side=='A' else -1
  for n,(x,y,z) in dict(chest=(-15,0,13*s),head=(-15,9*s,-10*s)).items():
   p=arm.pose.bones[n];m=p.bone.matrix_local.to_3x3();p.rotation_quaternion=p.rotation_quaternion@(m.transposed()@E3(x*u,y*u,z*u)@m).to_quaternion()
  upd();h=arm.pose.bones['hand.L'];carry(arm,V((.315,-.30,.90))+V((.05*s,.09,.06))*u,V((.02+.16*s*u,.42+.10*u,.86)));hat(arm,(0,0,.17*sin(pi*min(1,t/8))),(-3*u,3*s*u,0))
 return fn
def b_dig(arm,f):
 # three quick loads, thrown forward onto the pile, and then he pats it flat, twice. Loads leave the blade on 11, 25 and 39, pats land on 49 and 57
 t=f-1
 UP=((-.13,-.52,1.00),(.22,-.80,.62),(0,.35,1));DN=((-.12,-.56,.76),(.26,-.90,-.37),(0,-.30,1));IN=((-.13,-.70,.70),(.24,-.90,-.40),(0,-.42,1));LV=((-.13,-.60,.80),(.22,-.95,-.10),(0,.1,1))
 HI=((-.12,-.50,1.10),(.24,-.76,.55),(0,.6,.9));PT=((-.12,-.56,.92),(.22,-.96,-.17),(0,.1,1));K=[]
 for i in range(3):o=14*i;K+=[(o,*DN),(o+4,*IN),(o+7,*LV),(o+11,*UP)]
 K+=[(43,*HI),(48,*PT),(52,*HI),(56,*PT),(60,*DN)];F=way(t,*K)
 if t<42:u=t%14;lean=ease([(0,20),(4,30),(7,22),(11,-4),(14,20)],u);yaw_=ease([(0,-10),(4,-14),(8,0),(11,16),(14,-10)],u);dip=ease([(0,.05),(4,.13),(11,0),(14,.05)],u)
 else:lean=ease([(42,14),(44,-6),(48,20),(52,-4),(56,20),(60,20)],t);yaw_=ease([(42,4),(48,-2),(60,-10)],t);dip=ease([(42,.04),(44,0),(48,.10),(52,0),(56,.10),(60,.05)],t)
 k=dip*5;pose(arm,(lean*.55,0,yaw_*.5),(0,-.02,0),(lean*.2,0,yaw_*.2),(lean*.35,0,yaw_*.5),(-lean*.55-2,0,-yaw_*.7),th=((-.26,.12-.30*k,-.95),(.22,-.50-.35*k,-.86)),ca=((-.08,.22+.55*k,-.95),(.06,.12+.55*k,-.97)),foot=((10,0,-22),(0,0,10)));ground(arm)
 both(arm,F);j=max(boing(t%14,10,.10,4) if t<42 else 0,boing(t,48,.07,4),boing(t,56,.07,4));hat(arm,(0,0,j),(0,0,2*sin(t*.9)))
PLANT=((.66,-.06,1.67),(.03,.02,-1),(0,-1,0))      # the spade stands in the sand beside him, upside down
def flag_up(t):return ease([(38,0),(44,1),(48,.55),(52,1.12),(56,1)],t)      # how straight the little flag stands. The hotel's clip Hotel_Flag has the same
def b_proud(arm,f):
 # sticks the spade in the sand (frame 9), hands on his hips, admires it. Then he straightens the little flag (frames 38 to 58) and nods. That's how it's done
 t=f-1;F=way(t,(0,(.33,-.30,.95),(.02,.42,.86),(-.1,-1,.3)),(4,(.60,-.30,2.05),(.10,-.05,-1),(0,-1,0)),(8,*PLANT),(80,*PLANT))
 A=dict(REST,body=(4,0,0));H=dict(REST,body=(-7,0,0),spine=(-4,0,0),chest=(-12,0,0),head=(-9,0,0),th=((-.27,-.02,-.96),(.27,-.02,-.96)),foot=((0,0,-24),(0,0,24)));N=dict(H,head=(16,0,0),chest=(-6,0,0));G=dict(H,body=(3,0,8),chest=(2,0,14),head=(-12,10,14))
 D_=dict(REST,body=(14,0,-8),chest=(10,0,-8),head=(6,0,-10))
 q=keyed(t,(0,A),(4,dict(A,body=(-4,0,0))),(8,D_),(16,H),(24,dict(H,head=(-9,9,-16))),(31,dict(H,head=(-9,-6,12))),(38,G),(56,G),(62,H),(66,N),(70,H),(74,N),(80,H));pose(arm,**q);ground(arm,.03*max(0,sin(pi*(t-8)/7)) if 8<t<15 else 0)
 h=smoothstep(10,17,t);W_=arm.pose.bones['pelvis'].matrix@arm.data.bones['pelvis'].matrix_local.inverted();hip=lambda s:W_@V((s*.205,-.085,.86))
 spade_at(arm,F)
 if h<1:gl=F@V((0,HOLD_S+(.60-HOLD_S)*smoothstep(0,4,t),0));L0=gl;grab(arm,'L',L0.lerp(hip(1),h),(1,.35,-.2))
 else:grab(arm,'L',hip(1),(1,.35,-.2))
 fl=smoothstep(33,40,t)*(1-smoothstep(56,62,t));FL=V((-.56+.24*flag_up(t),-.50,1.50))
 swing=V((-.38,-.30,.85)).lerp(hip(-1),h);grab(arm,'R',swing.lerp(FL,fl),(-1,.35,-.2));hat(arm,(0,0,boing(t,8,.07,6)),(0,0,0))
def b_cry(arm,f):
 # sees his life's work fly apart. The bucket jumps, the spade falls, he falls on his knees (frame 40). To let him go on crying, repeat frames 61 to 91
 t=f-1;w=sin(t*2.4)*smoothstep(14,18,t)*(1-smoothstep(30,36,t));sob=sin(tau*t/10)*smoothstep(48,56,t)
 S0=dict(REST);J=dict(REST,body=(-12,0,0),chest=(-10,0,0),head=(-10,0,0),th=((-.36,-.12,-.92),(.36,-.12,-.92)),foot=((0,0,-20),(0,0,20)));C_=dict(J,body=(-5,0,0),chest=(-4,0,0),head=(-4,0,0),th=((-.22,-.24,-.94),(.22,-.24,-.94)),ca=((-.02,.36,-.93),(.02,.36,-.93)))
 K_=dict(C_,body=(2,0,0),chest=(4,0,0),head=(8,0,0),th=((-.26,-.20,-.94),(.26,-.20,-.94)),ca=((-.06,.97,-.10),(.06,.97,-.10)),foot=((74,0,-6),(74,0,6)));E_=dict(K_,body=(12,0,0),spine=(8,0,0),chest=(18,0,0),head=(26,0,0),th=((-.24,.10,-.96),(.24,.10,-.96)))
 q=keyed(t,(0,S0),(5,J),(14,C_),(30,C_),(39,K_),(50,E_),(90,E_));b_=q['chest'];h_=q['head'];pose(arm,**dict(q,chest=(b_[0]+4*sob,b_[1],b_[2]+2*w),head=(h_[0]+5*sob,h_[1]+3*w,h_[2]+5*w)));ground(arm,.13*sin(pi*min(1,t/7)) if t<7 else .07*max(0,sin(pi*(t-39)/6)) if 39<t<45 else 0)
 F=way(t,(0,(.33,-.30,1.29),(.02,.42,.86),(-.1,-1,.3)),(5,(.50,-.30,1.50),(.18,.30,.93),(-.1,-1,.3)),(12,(.95,-.24,.85),(.80,.12,.55),(-.3,-1,.3)),(17,(1.30,-.20,.10),(1,.08,.02),(0,-.1,1)),(20,(1.32,-.20,.20),(1,.08,.05),(0,-.1,1)),(23,(1.32,-.20,.06),(1,.08,.0),(0,-.1,1)));spade_at(arm,F)
 u=smoothstep(3,13,t);H_=arm.pose.bones['head'].matrix@arm.data.bones['head'].matrix_local.inverted();dn=smoothstep(42,52,t)
 for sd,s in(('R',-1),('L',1)):
  ch=H_@V((s*.255,-.300,1.335)).lerp(V((s*.120,-.455,1.50)),dn);h0=V((s*.36,-.30,.86)).lerp(V((s*.60,-.30,1.45)),smoothstep(0,5,t));grab(arm,sd,h0.lerp(ch,u),(s*1,-.1,-.7))
 hat(arm,(0,0,boing(t,1,.30,13)+boing(t,39,.12,8)-.05*smoothstep(48,56,t)+.018*sob),(0,0,2*w))
def b_attack(arm,f):
 # the biggest fly swatter on the beach. Lands flat on frame 19, 2.4 m in front of him
 t=f-1;C0=tuple(V((.315,-.30,.88))-CARRY*HOLD_S);sh=sin(t*2.6)*smoothstep(18,19,t)*(1-smoothstep(19,28,t))
 BK=((.06,-.26,1.74),(.02,.62,.78),(0,-.8,.6));UP=((.02,-.40,1.78),(0,.18,1),(0,-1,.2));HT=((-.05,-.62,.72),(.27,-.90,-.335),(0,-.335,.94))
 F=way(t,(0,C0,CARRY,(-.12,-1,.3)),(9,*BK),(13,*BK),(15,*UP),(18,*HT),(27,*HT),(40,C0,CARRY,(-.12,-1,.3)));F=F@T(r=(0,0,2.2*sh))
 A=dict(REST,body=(2,0,0));B_=dict(REST,body=(-12,0,0),spine=(-6,0,0),chest=(-12,0,0),head=(-2,0,0),th=((-.22,-.40,-.88),(.24,.08,-.96)),ca=((-.05,.25,-.96),(.06,.25,-.96)));H=dict(REST,body=(24,0,0),at=(0,-.10,0),spine=(8,0,0),chest=(16,0,0),head=(-30,0,0),th=((-.22,-.72,-.66),(.26,.34,-.90)),ca=((-.04,.24,-.97),(.06,.52,-.85)),foot=((0,0,-8),(28,0,14)))
 q=keyed(t,(0,A),(9,B_),(13,B_),(18,H),(27,H),(40,A));pose(arm,**q);ground(arm,.10*max(0,sin(pi*(t-12)/6)) if 12<t<18 else 0);g=smoothstep(2,8,t)*(1-smoothstep(30,37,t));spade_at(arm,F)
 grab(arm,'L',F@V((0,HOLD_S*(1-smoothstep(3,9,t)*(1-smoothstep(30,39,t))),0)),(.9,.2,-.4));free=V((-.40,-.24,.84));grab(arm,'R',free.lerp(F@V((0,-.55,0)),g),(-.9,.3,-.4));hat(arm,(0,0,boing(t,18,.20,9)),(3*sh,0,0))
BONK=27
def b_down(arm,f):
 # beaten: he loses the spade, it comes back down (frame 28), and his own bucket slips over his face. He looks for the way out with both hands, turns once, and sits down on nothing (frame 62)
 t=f-1;k=smoothstep(BONK-1,BONK+2,t);bl=smoothstep(31,36,t)*(1-smoothstep(52,57,t));w=sin((t-31)*tau/11)*bl
 S0=dict(REST,ua=((-.6,-.2,-.5),(.6,-.2,-.5)));O=dict(REST,body=(-16,0,0),at=(0,.10,0),chest=(-12,0,0),head=(8,0,0),ua=((-.90,-.25,.20),(.90,-.25,.20)),fa=((-.72,-.30,.62),(.72,-.30,.62)),th=((-.30,-.40,-.86),(.30,-.05,-.95)),ca=((-.06,.10,-.99),(.06,.20,-.97)))
 L=dict(REST,at=(0,.10,0),body=(-6,0,0),chest=(-8,0,0),head=(-34,0,0),ua=((-.80,-.30,-.40),(.80,-.30,-.40)),fa=((-.60,-.60,.40),(.60,-.60,.40)),th=((-.24,-.10,-.96),(.24,-.10,-.96)));Q=dict(REST,at=(0,.10,0),body=(8,0,0),chest=(8,0,0),head=(12,0,0),ua=((-.80,.10,-.55),(.80,.10,-.55)),fa=((-.80,-.30,-.40),(.80,-.30,-.40)),th=((-.42,-.62,-.66),(.42,-.62,-.66)),ca=((.06,.74,-.66),(-.06,.74,-.66)))
 G=dict(REST,at=(0,.10,0),body=(4,0,0),chest=(4,0,0),head=(0,0,0),ua=((-.34,-.92,.10),(.34,-.92,.10)),fa=((-.10,-.98,.12),(.10,-.98,.12)),th=((-.22,-.10,-.96),(.22,-.10,-.96)))
 FA=dict(REST,at=(0,.45,0),body=(-46,0,0),chest=(6,0,0),head=(16,0,0),ua=((-.80,-.40,.40),(.80,-.40,.40)),fa=((-.60,-.60,.50),(.60,-.60,.50)),th=((-.24,-.86,-.10),(.24,-.86,-.10)),ca=((-.10,-.60,-.70),(.10,-.60,-.70)));E_=dict(FA,at=(0,.80,0),body=(-84,0,0),chest=(0,0,0),head=(10,0,0),ua=((-.94,-.05,-.12),(.94,-.05,-.12)),fa=((-.90,-.20,.20),(.90,-.20,.20)),th=((-.36,-.10,-.93),(.36,-.10,-.93)),ca=((-.10,.08,-.99),(.10,.08,-.99)),foot=((-20,0,-26),(-20,0,26)))
 q=keyed(t,(0,S0),(4,O),(12,L),(BONK-1,L),(BONK+2,Q),(33,G),(53,G),(58,FA),(63,E_),(80,E_));b_=q['body'];turn_=360*smoothstep(33,54,t);y=turn_ if t<54.5 else 0
 th,ca=q['th'],q['ca']
 if bl>0:up=(max(0,w),max(0,-w));th=tuple((a,c-.62*u*bl,z+.12*u) for (a,c,z),u in zip(th,up));ca=tuple((a,c+.55*u*bl,z) for (a,c,z),u in zip(ca,up))
 legs=sin((t-61)*.9)*smoothstep(61,64,t)*(1-smoothstep(68,78,t))
 pose(arm,**dict(q,body=(b_[0],b_[1]+7*w,y),th=tuple((a,c-.30*max(0,s*legs),z) for (a,c,z),s in zip(th,(1,-1))),ca=ca,head=(q['head'][0],q['head'][1],q['head'][2]+22*w)));ground(arm,.10*sin(pi*min(1,t/5)) if t<5 else .10*max(0,sin(pi*(t-54)/7)) if 54<t<61 else .05*max(0,sin(pi*(t-62)/5)) if 62<t<67 else 0)
 # the spade: up, once around, flat on the bucket, and off to the side
 top=arm.pose.bones['head'].matrix@arm.data.bones['head'].matrix_local.inverted()@V((0,-.05,2.24))
 if t<=BONK:
  u=t/BONK;a=radians(-25+450*u);d=V((.10,sin(a)*-1,cos(a)));mid=V((.33,-.30,1.6)).lerp(V((.0,.12,2.24)),smoothstep(0,.6,u));mid.z+=2.6*4*u*(1-u)*.5;F=tool(mid-d*1.2*smoothstep(0,.4,u)-V((0,0,.31))*(1-u),d,(1,0,0));f1=smoothstep(.72,1,u)
  if f1>0:e=tool(V((0,1.32,2.31)),(0,-1,.03),(0,.03,1));p0,q0,_=F.decompose();p1,q1,_=e.decompose();F=Matrix.Translation(p0.lerp(p1,f1))@q0.slerp(q1,f1).to_matrix().to_4x4()
 else:
  F=way(t,(BONK,(0,1.32,2.31),(0,-1,.03),(0,.03,1)),(BONK+5,(.50,1.15,2.55),(.25,-.95,.25),(.3,0,1)),(BONK+13,(1.25,.95,.45),(.55,-.80,-.10),(.3,.1,1)),(BONK+15,(1.30,.92,.07),(.58,-.81,0),(0,0,1)),(BONK+18,(1.32,.90,.16),(.59,-.81,.03),(0,0,1)),(BONK+21,(1.32,.90,.06),(.59,-.81,0),(0,0,1)))
 spade_at(arm,F);j=.05*max(0,sin(pi*(t-62)/6)) if 62<t<68 else 0;hat(arm,(0,0,boing(t,1,.12,8)-.365*k+.03*sin((t-BONK)*1.6)*k*(1-smoothstep(BONK+2,BONK+12,t))+j),(3*k,0,0),1-.28*k)
BUILD={'Build_Run':(19,b_run),'Build_Hit_A':(10,b_hit('A')),'Build_Hit_B':(10,b_hit('B')),'Build_Dig':(61,b_dig),'Build_Proud':(81,b_proud),'Build_Cry':(91,b_cry),'Build_Attack':(41,b_attack),'Build_Down':(81,b_down)}
LOOPED=('Build_Run','Build_Dig')
