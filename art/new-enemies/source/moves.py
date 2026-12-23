# Moves for the new enemies, 30 fps, on the crowd's 21 bones. Pose helpers from more-weapons/source/surfers.py. Right side first, limb directions in the surfer's own space.
from mathutils import Quaternion
I3=Matrix.Identity(3)
def upd():bpy.context.view_layer.update()
def world_turn(arm,tag,R3):
 p=arm.pose.bones[tag];m=p.bone.matrix_local.to_3x3();q=p.parent;rp=q.matrix.to_3x3().normalized()@q.bone.matrix_local.to_3x3().transposed() if q else I3;p.rotation_quaternion=(m.transposed()@rp.transposed()@R3@m).to_quaternion();upd()
def bone_to(arm,tag,d,R0=I3):b=arm.pose.bones[tag].bone;world_turn(arm,tag,(R0@(b.tail_local-b.head_local)).rotation_difference(R0@V(d)).to_matrix()@R0)
def pose(arm,body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=None,fa=None,th=None,ca=None,foot=((0,0,0),(0,0,0)),hand=None):
 for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=I4.copy()
 R0=E3(*body);p=arm.pose.bones['pelvis'];p.location=p.bone.matrix_local.to_3x3().transposed()@V(at);world_turn(arm,'pelvis',R0);world_turn(arm,'spine',R0@E3(*spine));world_turn(arm,'chest',R0@E3(*chest));world_turn(arm,'head',R0@E3(*chest)@E3(*head))
 for k,sd in enumerate('RL'):
  for t,b in((ua,'upperarm.'),(fa,'forearm.'),(th,'thigh.'),(ca,'calf.')):
   if t:bone_to(arm,b+sd,t[k],R0)
  if hand:world_turn(arm,'hand.'+sd,R0@E3(*hand[k]))
  world_turn(arm,'foot.'+sd,R0@E3(*foot[k]))
def keyed(t,*K):
 # smooth between poses. K: (time, dict of pose arguments). Nested tuples are blended number by number
 def mix_(a,b,u):return tuple(mix_(x,y,u) for x,y in zip(a,b)) if isinstance(a,(tuple,list)) else a+(b-a)*u
 if t<=K[0][0]:return K[0][1]
 for (a,p),(b,q) in zip(K,K[1:]):
  if t<=b:u=smoothstep(a,b,t);return {k:mix_(p[k],q[k],u) for k in p}
 return K[-1][1]
FEET=None
def lowest(arm):
 # lowest point of the feet, hands and seat: measured on the light body, that is close enough
 import numpy as np
 global FEET
 o=FEET;upd();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a);z=float(a[2::3].min());e.to_mesh_clear();return z
def ground(arm,h=0):p=arm.pose.bones['pelvis'];p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,0,h-lowest(arm)));upd()
def set_world(arm,new):
 # put bones where these matrices say. Bones left out keep their place in the world
 upd();W={p.name:p.matrix.copy() for p in arm.pose.bones};W.update(new);todo=[p for p in arm.pose.bones if not p.parent]
 while todo:
  p=todo.pop(0);todo+=list(p.children);r=p.bone.matrix_local;l=p.parent.bone.matrix_local.inverted()@r if p.parent else r;m=l.inverted()@((W[p.parent.name].inverted()@W[p.name]) if p.parent else W[p.name]);a,b,c=m.decompose();p.location=a;p.rotation_quaternion=b;p.scale=c
 upd()
CEN={'pelvis':V((0,-.015,.62)),'spine':V((0,-.015,.925)),'chest':V((0,-.045,1.105))}
def puff_(arm,S):
 # blow rings up or let them shrink, each around its own middle. S: bone -> (scale, shift). Nothing else moves
 upd();N={}
 for n,(k,o) in S.items():p=arm.pose.bones[n];c=p.matrix@p.bone.matrix_local.inverted()@CEN[n];N[n]=Matrix.Translation(c+V(o))@Matrix.Scale(k,4)@Matrix.Translation(-c)@p.matrix
 set_world(arm,N)
def grab(arm,sd,target,pole=(0,.35,-1)):
 # hand to a point: elbow in between, middle of the fist on the target
 upd();S=arm.pose.bones['upperarm.'+sd].head.copy();u=arm.data.bones['upperarm.'+sd];f=arm.data.bones['forearm.'+sd];a=u.length;b=f.length+.075;T_=V(target);d=T_-S;L=min(d.length,(a+b)*.998);w=d.normalized();x=(a*a-b*b+L*L)/(2*L);h=sqrt(max(0,a*a-x*x));q=V(pole);q=(q-w*q.dot(w)).normalized();E=S+w*x+q*h
 bone_to(arm,'upperarm.'+sd,E-S);bone_to(arm,'forearm.'+sd,S+w*L-E);p=arm.pose.bones['hand.'+sd];fr=arm.pose.bones['forearm.'+sd];R_=fr.matrix.to_3x3()@fr.bone.matrix_local.to_3x3().transposed();hd=p.bone;bone_to(arm,'hand.'+sd,w*L+S-E,I3);return (S+w*L-T_).length
BC=V((.634,-.271,1.074))
def board_back(arm,y=.35,z=1.14):
 # the board rides on the back, upright, like a fence post
 upd();c=arm.pose.bones['chest'];D_=c.matrix@c.bone.matrix_local.inverted();b=arm.pose.bones['board'];set_world(arm,{'board':D_@Matrix.Translation((0,y,z))@E3(-7,0,0).to_4x4()@Matrix.Rotation(-.178,4,'Y')@Matrix.Translation(-BC)@b.bone.matrix_local})
def held(arm,d=(0,0,0),r=(0,0,0)):
 # what he holds instead of the board follows the left hand
 upd();h=arm.pose.bones['hand.L'];g=V((.415,-.300,1.0));p=h.matrix@h.bone.matrix_local.inverted()@g;b=arm.pose.bones['board'];set_world(arm,{'board':Matrix.Translation(p+V(d))@E3(*r).to_4x4()@Matrix.Translation(-g)@b.bone.matrix_local})
BASE={}
def base(arm,clip_,f):
 # a frame of one of the crowd's own clips as a starting point
 if clip_ not in BASE:
  a=bpy.data.actions[clip_];k=arm.animation_data;u,o=k.use_nla,k.action;k.use_nla=False;k.action=a;k.action_slot=a.slots[0];M=[]
  for q in range(1,int(a.frame_range[1])+1):bpy.context.scene.frame_set(q);upd();M.append({p.name:p.matrix_basis.copy() for p in arm.pose.bones})
  k.action=o;k.use_nla=u;BASE[clip_]=M
 for p in arm.pose.bones:p.matrix_basis=BASE[clip_][(f-1)%len(BASE[clip_])][p.name].copy()
 upd()
# ================================================================ surfer chain
HOLD,TIGHT,HZ=.80,.62,1.03       # half the distance between neighbours' hands, wide and tight, and how high they are
def grips(f):a=tau*(f-1)/48;return .035*sin(a),HZ+.030*abs(sin(2*a))
def link(arm,f,h=HOLD):
 dx,z=grips(f);return max(grab(arm,'R',(-h+dx,0,z)),grab(arm,'L',(h+dx,0,z)))
def sway(arm,f,h=HOLD):
 a=tau*(f-1)/48;q=sin(a);l,r=max(0,q),max(0,-q)
 pose(arm,(2,5*q,0),(.075*q,0,0),(2,-3*q,0),(4,-4*q,0),(-4,-9*q,5*sin(2*a)),th=((-.24-.05*q,-.10-.30*l,-.96),(.24-.05*q,-.10-.30*r,-.96)),ca=((-.10,.14+.30*l,-.98),(.10,.14+.30*r,-.98)),foot=((14*l,0,-14),(14*r,0,14)));ground(arm);link(arm,f,h);board_back(arm)
def kick(arm,f,h=HOLD):
 # can-can: hop, knee, hop, kick, and the other leg
 t=(f-1)%48;s=0 if t<24 else 1;u=(t%24);kn=ease([(0,0),(5,1),(10,.15),(16,1.75),(22,.1),(24,0)],u);hop=.075*abs(sin(tau*u/24))
 up=max(0,min(1,kn));ki=max(0,kn-1);T1=(0,-.98*up,-.95+1.10*up+.25*ki);C1=(0,.18+.10*up*(1-ki)-1.15*ki,-.98+1.02*ki);sg=(-1,1)
 th=[(-.13,-.10,-.98),(.13,-.10,-.98)];ca=[(-.04,.16,-.98),(.04,.16,-.98)];ft=[(0,0,-10),(0,0,10)];th[s]=(sg[s]*.14,T1[1],T1[2]);ca[s]=(sg[s]*.05,C1[1],C1[2]);ft[s]=(-55*ki+35*up*(1-ki),0,sg[s]*8)
 pose(arm,(-7*ki-2,4*(1-2*s)*up,0),(0,.04*ki,0),(-3*ki,0,0),(2,0,0),(-6,8*(1-2*s)*up,6*sin(tau*u/24)),th=th,ca=ca,foot=ft);ground(arm,hop);link(arm,f,h);board_back(arm)
def weak(arm,f,h=HOLD):
 # he should have gone before they left. Knees together, hops on the spot, looks for a bush. Drive through here
 a=tau*(f-1)/48;j=sin(8*a);l,r=max(0,j),max(0,-j)
 pose(arm,(15,4*j,0),(0,.03,0),(6,0,0),(6,0,0),(-14+5*sin(2*a),4*j,40*sin(a)),th=((.16,-.50-.22*l,-.84),(-.16,-.50-.22*r,-.84)),ca=((-.24,.52+.20*l,-.80),(.24,.52+.20*r,-.80)),foot=((22*l,0,22),(22*r,0,-22)));ground(arm,.035*abs(j));link(arm,f,h);board_back(arm)
def run_in(arm,f):
 # running with both arms out, hands open for the neighbours
 base(arm,'Run',(f-1)%18+1);a=tau*(f-1)/18
 grab(arm,'R',(-HOLD-.02,-.12+.05*sin(2*a),1.10+.05*cos(2*a)));grab(arm,'L',(HOLD+.02,-.12+.05*sin(2*a+1),1.10+.05*cos(2*a+1)));board_back(arm)
def linking(arm,f):
 # last step, stop, and SNAP on frame 8. Ends on the first frame of the holding loops
 t=f-1;u=smoothstep(0,7,t);k=ease([(0,0),(7,1),(10,-.5),(14,.15),(18,0)],t);q=1-smoothstep(0,8,t)
 pose(arm,(8*k+2,0,0),(0,.10*k,0),(2+4*k,0,0),(4+4*k,0,0),(-4-8*k,0,0),th=((-.24,-.10-.55*q,-.96),(.24,-.10+.35*q,-.96)),ca=((-.10,.14+.2*q,-.98),(.10,.14+.5*q,-.98)),foot=((0,0,-14),(25*q,0,14)));ground(arm)
 for sd,s in(('R',-1),('L',1)):grab(arm,sd,V((s*HOLD,-.12,1.12)).lerp(V((s*HOLD,0,HZ)),u)+V((0,0,.05*k)))
 board_back(arm)
def closing(arm,f):
 # everybody takes four small steps to the middle while the arms bend. h(f) is in the README, the game moves the ring with it
 t=f-1;h=hold_at(f);q=sin(tau*t/12);l,r=max(0,q),max(0,-q);m=sin(pi*t/48)
 pose(arm,(2+7*m,5*q*m,0),(0,0,0),(2+3*m,0,0),(4+3*m,0,0),(-4-6*m,0,4*q*m),th=((-.24+.06*m,-.10-.42*l*m,-.96),(.24-.06*m,-.10-.42*r*m,-.96)),ca=((-.10,.14+.34*l*m,-.98),(.10,.14+.34*r*m,-.98)),foot=((16*l*m,0,-14),(16*r*m,0,14)));ground(arm);link(arm,f,h);board_back(arm)
def hold_at(f):return HOLD+(TIGHT-HOLD)*smoothstep(0,48,f-1)
def look_up(arm,f):
 # the car flies over them. Heads follow it from the front, over the top, to the back. Nobody lets go
 t=f-1;u=ease([(0,0),(12,.35),(30,1),(44,1),(56,0)],t);w=smoothstep(4,12,t)*(1-smoothstep(46,56,t));j=.4*sin(t*1.3)*w
 pose(arm,(2-13*u,0,0),(0,-.05*u,0),(2-9*u,0,0),(4-12*u,0,0),(-4-44*u,3*j,7*j),th=((-.24,-.10-.06*w,-.96),(.24,-.10-.06*w,-.96)),ca=((-.10,.14+.10*w,-.98),(.10,.14+.10*w,-.98)),foot=((0,0,-14),(0,0,14)));ground(arm);link(arm,1);board_back(arm)
def torn(side):
 # the car went through beside him: the hand on that side is ripped along, he spins like a top, and then looks for the hand he was holding
 s=-1 if side=='R' else 1
 def fn(arm,f):
  t=f-1;sp=ease([(0,0),(3,.05),(20,1),(24,1)],t);yaw_=s*720*sp;fl=max(0,sin(pi*min(1,t/22)));dz=smoothstep(22,28,t);w=sin((t-22)*.42)*dz*(1-smoothstep(48,56,t));e=smoothstep(50,58,t)
  A=dict(body=(4,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=((-.95,-.05,.18),(.95,-.05,.18)),fa=((-.98,-.10,.10),(.98,-.10,.10)),th=((-.05,-.10,-.99),(.10,-.60,-.78)),ca=((-.02,.06,-1),(.02,.85,-.50)),foot=((0,0,0),(20,0,0)))
  Q=dict(body=(6,7*w,0),at=(.05*w,0,0),spine=(4,0,0),chest=(8,-5*w,0),head=(12,10*w,16*s),ua=((-.45,-.35,-.80),(.45,-.35,-.80)),fa=((-.10,-.88,.28),(.10,-.88,.28)),th=((-.26,-.16,-.95),(.26,-.16,-.95)),ca=((-.08,.24,-.96),(.08,.24,-.96)),foot=((0,0,-16),(0,0,16)))
  k=keyed(t,(0,A),(20,A),(30,Q),(60,Q));b=k['body'];R_=E3(0,0,yaw_);pose(arm,**dict(k,body=(b[0]*(t>21),b[1],yaw_ if t<=24 else 0)));ground(arm,.10*fl)
  if t<3:grab(arm,'R' if s<0 else 'L',(s*(HOLD+.10*t),-.10*t,HZ))
  board_back(arm)
 return fn
CHAIN={'Chain_Run':(19,run_in),'Chain_Link':(19,linking),'Chain_Sway':(49,sway),'Chain_Kick':(49,kick),'Chain_Weak':(49,weak),'Chain_Close':(49,closing),'Chain_Sway_Tight':(49,lambda a,f:sway(a,f,TIGHT)),'Chain_Weak_Tight':(49,lambda a,f:weak(a,f,TIGHT)),'Chain_LookUp':(57,look_up),'Chain_Torn_R':(61,torn('R')),'Chain_Torn_L':(61,torn('L'))}
# ================================================================ rubber surfer
def jig(a,k,ph=0):return (1+k*sin(a+ph),(0,0,.55*k*sin(a+ph+.6)))
def r_run(arm,f):
 # the crowd's own run, and every ring arrives a little later than the one below
 base(arm,'Run',(f-1)%18+1);a=2*tau*(f-1)/18;puff_(arm,{'pelvis':jig(a,.045),'spine':jig(a,.055,-.9),'chest':jig(a,.060,-1.8)})
def r_boing(side):
 # a small hit while he runs: boing. The legs keep running, so it takes as long as the crowd's Hit
 def fn(arm,f):
  t=f-1;base(arm,'Run',(f-1+(0 if side=='A' else 9))%18+1);d=ease([(0,0),(2,1),(4,-.75),(6,.45),(8,-.2),(9,0)],t);s=1 if side=='A' else -1
  puff_(arm,{'pelvis':(1-.14*d,(.05*d*s,.07*d,0)),'spine':(1+.18*ease([(0,0),(1,0),(3,1),(5,-.8),(7,.4),(9,0)],t),(-.05*d*s,-.04*d,.03*d)),'chest':(1-.13*d,(.05*d*s,.05*d,.05*d))})
 return fn
STAND=dict(body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=((-.80,-.10,-.35),(.62,-.35,-.62)),fa=((-.62,-.50,.35),(.25,-.95,-.05)),th=((-.24,-.10,-.96),(.24,-.10,-.96)),ca=((-.06,.12,-.99),(.06,.12,-.99)),foot=((0,0,-14),(0,0,14)))
def r_wobble(arm,f):
 # a strong hit he survives: the plug pops on frame 4, air shoots out, he is suddenly quite thin, and plugs himself again
 t=f-1;k=ease([(0,1),(3,1.16),(8,.72),(26,.62),(34,.62),(44,1.10),(50,.97),(54,1)],t);h=smoothstep(3,6,t)*(1-smoothstep(28,34,t));j=sin(t*2.7)*h
 pose(arm,**dict(STAND,body=(-10*h+3*j,6*j,16*h*sin(t*.5)),at=(.03*j,.05*h,0),head=(10*h,8*j,-10*h),ua=((-.90,-.10,.10+.5*h+.2*j),(.90,-.10,.10+.4*h-.2*j)),fa=((-.75,-.25,.50),(.75,-.25,.50))));ground(arm);puff_(arm,{'pelvis':(k,(0,0,0)),'spine':(k*(1+.05*j),(0,0,0)),'chest':(k,(0,0,0))});held(arm,(0,0,0),(8*j,10*j,0))
def r_pump(arm,f):
 # stands still and pumps himself up again. Three strokes a loop
 t=f-1;a=tau*t/16;u=.5+.5*cos(a);k=1+.05*sin(a-.8);D_=dict(body=(16-10*u,0,-8),at=(0,0,0),spine=(4,0,0),chest=(8-4*u,0,0),head=(-6+6*u,0,8),ua=((-.40,-.62,-.55),(.40,-.62,-.55)),fa=((.4,-.8,0),(-.4,-.8,0)),th=((-.24,-.30+.15*u,-.94),(.24,-.30+.15*u,-.94)),ca=((-.06,.38-.2*u,-.94),(.06,.38-.2*u,-.94)),foot=((0,0,-14),(0,0,14)))
 pose(arm,**D_);ground(arm);z=.93+.16*u
 for sd,s in(('R',-1),('L',1)):grab(arm,sd,(.02+s*.12,-.60,z),(s*.8,.2,-.4))
 puff_(arm,{'pelvis':(k,(0,0,0)),'spine':(1+.06*sin(a-1.5),(0,0,0)),'chest':(1+.06*sin(a-2.2),(0,0,0))});b=arm.pose.bones['board'];g=V((.415,-.300,1.0));top=staff(-.80)+LEAN*1.37;lean=LEAN.rotation_difference(Z).to_matrix().to_4x4();set_world(arm,{'board':Matrix.Translation(V((.02,-.60,z)))@lean@Matrix.Translation(-top)@b.bone.matrix_local})
def r_deflate(arm,f):
 # beaten: swells up, the plug flies on frame 9, and off he goes like a balloon that somebody let go. Ends flat on his belly, all air gone
 t=f-1;k=ease([(0,1),(5,1.22),(7,1.30),(9,1.20),(20,.92),(44,.45),(52,.26),(70,.24)],t);u=smoothstep(8,50,t);a=ease([(0,0),(8,0),(50,1),(70,1)],t);x=1.15*sin(a*tau*1.75)*(1-a*.55);y=.95*sin(a*tau*1.25+.4)*(1-a*.6)-.37*(1-a);z=ease([(0,0),(8,.0),(18,1.7),(26,1.1),(35,2.0),(45,.9),(52,.0),(70,0)],t);fl=smoothstep(8,12,t)*(1-smoothstep(47,52,t));w=sin(t*2.1)*fl
 S0=dict(STAND,ua=((-.95,-.05,.10),(.95,-.05,.10)),fa=((-.90,-.15,.30),(.90,-.15,.30)),th=((-.45,-.05,-.88),(.45,-.05,-.88)));F_=dict(body=(70,0,0),at=(0,0,0),spine=(-6,0,0),chest=(-10,0,0),head=(-40,0,0),ua=((-.55,-.30,.70),(.55,-.30,.70)),fa=((-.50,-.10,.80),(.50,-.10,.80)),th=((-.35,.10,-.88),(.35,.10,-.88)),ca=((-.25,.30,-.88),(.25,.30,-.88)),foot=((40,0,0),(40,0,0)));L_=dict(body=(86,0,0),at=(0,0,0),spine=(0,0,0),chest=(-2,0,0),head=(-24,0,14),ua=((-.90,.05,.10),(.90,.05,.10)),fa=((-.80,-.10,.45),(.80,-.10,.45)),th=((-.35,.02,-.93),(.35,.02,-.93)),ca=((-.20,.05,-.97),(.20,.05,-.97)),foot=((70,0,-20),(70,0,20)))
 q=keyed(t,(0,STAND),(6,S0),(9,S0),(14,F_),(46,F_),(53,L_),(70,L_));b_=q['body'];yaw_=a*360*2.75;pose(arm,**dict(q,body=(b_[0]+14*w,16*w,yaw_)));ground(arm,0);p=arm.pose.bones['pelvis'];p.location+=p.bone.matrix_local.to_3x3().transposed()@V((x,y,z));puff_(arm,{'pelvis':(k,(0,0,0)),'spine':(k*(1+.07*w),(0,0,0)),'chest':(k,(0,0,0))})
 b=arm.pose.bones['board'];v=smoothstep(7,16,t);d_=smoothstep(7,30,t);set_world(arm,{'board':Matrix.Translation(V((.9*d_,-.7*d_,.55*sin(pi*min(1,d_*1.15))-.18*d_)))@Matrix.Translation(GRIP)@E3(-88*d_,50*d_,30*d_).to_4x4()@Matrix.Translation(-GRIP)@b.bone.matrix_local})
RUBBER={'Rubber_Run':(19,r_run),'Rubber_Boing_A':(10,r_boing('A')),'Rubber_Boing_B':(10,r_boing('B')),'Rubber_Pop':(55,r_wobble),'Rubber_Pump':(49,r_pump),'Rubber_Deflate':(71,r_deflate)}
# ================================================================ the leader
def l_march(arm,f):
 # knees up, chest out, flag in one hand, number one in the other. As fast as the crowd runs
 a=tau*(f-1)/18;q=sin(a);l,r=max(0,q),max(0,-q);b_=abs(cos(a))
 pose(arm,(-6,3*q,5*q),(0,0,0),(-5,0,-3*q),(-9,0,-6*q),(-6,-3*q,8*q),ua=((-.72,-.10,.62+.14*q),(.62,-.42,-.55)),fa=((-.18,-.25,.95),(.15,-.95,.10)),hand=((8*q,-10+14*q,0),(0,0,0)),
  th=((-.12,-.98*r-.02+.30*l,-.90+.80*r),(.12,-.98*l-.02+.30*r,-.90+.80*l)),ca=((-.03,.18*r+.52*l,-.96),(.03,.18*l+.52*r,-.96)),foot=((30*l-8*r,0,-6),(30*r-8*l,0,6)));ground(arm,.05*b_);held(arm,(0,0,.03*q),(-4+3*q,-3*q,0))
def l_command(arm,f):
 # stops, turns to his people and shows them where to go. With the foam finger. Twice
 t=f-1;u=smoothstep(0,8,t)*(1-smoothstep(52,60,t));p_=ease([(0,0),(8,.1),(13,1),(18,.75),(23,1),(28,.75),(33,1),(44,1),(52,0),(60,0)],t);y=ease([(0,0),(10,28),(36,28),(44,-30),(52,-10),(60,0)],t)
 pose(arm,(-3*u-4,0,.5*y*u),(0,0,0),(-4,0,0),(-8,0,.4*y),(-8,0,.8*y),ua=((-.60+.20*p_,-.20-.68*p_,.60-.50*p_),(.62,-.30,-.62)),fa=((-.15,-.25-.72*p_,.95-.80*p_),(.20,-.95,.05)),hand=((78*p_,0,0),(0,0,0)),th=((-.30,-.05,-.95),(.30,-.05,-.95)),ca=((-.05,.08,-.99),(.05,.08,-.99)),foot=((0,0,-20),(0,0,20)));ground(arm);held(arm,(0,0,.10*abs(sin(t*.39))*u),(-3,0,0))
def l_beaten(arm,f):
 # the end of a career: the chest pushes itself off his back on frame 6, and that knocks him flat on his face. The finger still says number one
 t=f-1;w=sin(t*1.4)*smoothstep(18,22,t)*(1-smoothstep(26,40,t))
 A=dict(STAND,body=(-10,0,0),chest=(-8,0,0),ua=((-.70,-.20,.62),(.60,-.35,-.60)),fa=((-.20,-.25,.94),(.20,-.95,0)),hand=((0,0,0),(0,0,0)));B_=dict(A,body=(24,0,0),at=(0,0,-.16),chest=(14,0,0),head=(-16,0,0),th=((-.24,-.62,-.75),(.24,-.62,-.75)),ca=((-.06,.70,-.70),(.06,.70,-.70)))
 F_=dict(B_,body=(62,0,0),at=(0,-.35,0),head=(-34,0,0),ua=((-.40,-.10,.90),(.72,-.20,.50)),fa=((-.10,-.10,.98),(.50,-.20,.80)),th=((-.24,.10,-.96),(.24,.25,-.92)),ca=((-.06,.45,-.88),(.06,.65,-.74)));L_=dict(F_,body=(87,0,0),at=(0,-.85,0),chest=(-2,0,0),head=(-20,0,22),ua=((-.30,-.02,.95),(.94,.05,.20)),fa=((-.06,-.05,.99),(.90,-.05,.40)),th=((-.35,.02,-.93),(.35,.02,-.93)),ca=((-.20,.05,-.97),(.20,.05,-.97)),foot=((70,0,-20),(70,0,20)))
 q=keyed(t,(0,A),(4,A),(8,B_),(14,F_),(20,L_),(51,L_));pose(arm,**dict(q,foot=(tuple(x+16*w*(i==0) for i,x in enumerate(q['foot'][0])),tuple(x-16*w*(i==0) for i,x in enumerate(q['foot'][1])))));ground(arm,.16*max(0,sin(pi*(t-9)/10)) if 9<t<19 else .05*max(0,sin(pi*(t-20)/5)) if 20<t<25 else 0)
 e=smoothstep(8,28,t)
 if e<=0:held(arm,(0,0,0),(-3,0,0))
 else:b=arm.pose.bones['board'];set_world(arm,{'board':Matrix.Translation(V((GRIP.x+.35*e,-.30-.10*e,1.0-.93*e)))@E3(0,86*e,0).to_4x4()@Matrix.Translation(-GRIP)@b.bone.matrix_local})
LEADER={'Leader_March':(19,l_march),'Leader_Command':(61,l_command),'Leader_Beaten':(51,l_beaten)}
LOOPED=('Chain_Run','Chain_Sway','Chain_Kick','Chain_Weak','Chain_Sway_Tight','Chain_Weak_Tight','Rubber_Run','Rubber_Pump','Leader_March')
def bake(arm,table):
 # writes the clips as actions, every frame, 21 bones. The crowd's own clip must not play along
 base(arm,'Run',1);arm.animation_data.use_nla=False;arm.animation_data.action=None;[setattr(p,'matrix_basis',I4.copy()) for p in arm.pose.bones];upd()
 for n,(k,fn) in table.items():
  if n in bpy.data.actions:continue
  arm.animation_data.use_nla=False;rows=[]
  for f in range(1,k+1):
   fn(arm,1 if n in LOOPED and f==k else f);rows.append({p.name:(p.location.copy(),p.rotation_quaternion.copy(),p.scale.copy()) for p in arm.pose.bones})
  arm.animation_data.action=None;a=bpy.data.actions.new(n);a.use_fake_user=True;arm.animation_data.action=a;last={}
  for f,r in enumerate(rows,1):
   for p in arm.pose.bones:
    l,q,s=r[p.name];q0=last.get(p.name)
    if q0 and q0.dot(q)<0:q=-q
    last[p.name]=q;p.location,p.rotation_quaternion,p.scale=l,q,s
    for c in('location','rotation_quaternion','scale'):p.keyframe_insert(c,frame=f,group=p.name)
  for fc in curves(a):
   for q in fc.keyframe_points:q.interpolation='LINEAR'
  arm.animation_data.action=None
