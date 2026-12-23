# Moves of the lullaby singer, 30 fps, on the crowd's 21 bones. The helpers at the top are from new-enemies. Right side first, limb directions in his own space.
from mathutils import Quaternion
I3=Matrix.Identity(3)
def upd():bpy.context.view_layer.update()
def world_turn(arm,tag,R3):
 p=arm.pose.bones[tag];m=p.bone.matrix_local.to_3x3();q=p.parent;rp=q.matrix.to_3x3().normalized()@q.bone.matrix_local.to_3x3().transposed() if q else I3;p.rotation_quaternion=(m.transposed()@rp.transposed()@R3@m).to_quaternion();upd()
def bone_to(arm,tag,d,R0=I3):b=arm.pose.bones[tag].bone;world_turn(arm,tag,(R0@(b.tail_local-b.head_local)).rotation_difference(R0@V(d)).to_matrix()@R0)
def pose(arm,body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=None,fa=None,th=None,ca=None,foot=((0,0,0),(0,0,0)),hand=None):
 for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=I4.copy()
 R0=body if isinstance(body,Matrix) else E3(*body);p=arm.pose.bones['pelvis'];p.location=p.bone.matrix_local.to_3x3().transposed()@V(at);world_turn(arm,'pelvis',R0);world_turn(arm,'spine',R0@E3(*spine));world_turn(arm,'chest',R0@E3(*chest));world_turn(arm,'head',R0@E3(*chest)@E3(*head))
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

# ---------------------------------------------------------------- hands, ukulele, rod and moon
def limb(arm,sd,W,pole):
 # wrist to a point, the elbow goes towards pole
 upd();S=arm.pose.bones['upperarm.'+sd].head.copy();a=arm.data.bones['upperarm.'+sd].length;b=arm.data.bones['forearm.'+sd].length;d=V(W)-S;L=max(abs(a-b)+.02,min(d.length,(a+b)*.998));w=d.normalized();x=(a*a-b*b+L*L)/(2*L);h=sqrt(max(0,a*a-x*x));q=V(pole);q=(q-w*q.dot(w)).normalized();E=S+w*x+q*h
 bone_to(arm,'upperarm.'+sd,E-S);bone_to(arm,'forearm.'+sd,S+w*L-E);upd();return arm.pose.bones['forearm.'+sd].tail.copy()
def turned(a0,b0,a1,b1):
 # the turn that brings direction a0 to a1, and b0 as close as possible to b1
 def fr(a,b):a=V(a).normalized();b=V(b);b=(b-a*b.dot(a)).normalized();return Matrix((a,b,a.cross(b))).transposed()
 return fr(a1,b1)@fr(a0,b0).transposed()
def place(arm,bone,R3,at):
 # a bone turned by R3 from rest, its head at a point
 b=arm.data.bones[bone];return Matrix.Translation(V(at))@R3.to_4x4()@Matrix.Translation(-b.head_local)@b.matrix_local
def hold(arm,grip,axis,front,pole=(.5,.3,-1),off=(0,0,0)):
 # left fist round the neck of the ukulele: where, where its head points, where its strings look. The ukulele goes with it
 R3=turned(LEAN,-Y,axis,front);h=arm.data.bones['hand.L'].head_local;W=limb(arm,'L',V(grip)-R3@(GRIP-h),pole);g=W+R3@(GRIP-h);set_world(arm,{'hand.L':place(arm,'hand.L',R3,W),'board':Matrix.Translation(g+V(off))@R3.to_4x4()@Matrix.Translation(-GRIP)@arm.data.bones['board'].matrix_local})
FT=V((-.440,-.443,1.495))
def point(arm,tip,way,palm,pole=(-.6,.3,-1)):
 # tip of the long finger to a point, which way it points and where the palm looks
 R3=turned(Z,-Y,way,palm);h=arm.data.bones['hand.R'].head_local;W=limb(arm,'R',V(tip)-R3@(FT-h),pole);set_world(arm,{'hand.R':place(arm,'hand.R',R3,W)})
def delta(arm,b):p=arm.pose.bones[b];return p.matrix@p.bone.matrix_local.inverted()
ROOTP=V((.095,.165,1.30))
SWAY=[0,0]
def once(fn,n,end=True):
 # clips that are played in the middle of the song pick up the moon where the song leaves it, and hand it back the same way
 def f_(arm,f):
  t=f-1;w=min(20,(n-1)/2);a=(1-smoothstep(0,w,t)) if n>20 else 1;b=smoothstep(n-1-w,n-1,t) if end and n>20 else 0;x,y=tau*t/60*(n>20),tau*(t-n+1)/60;SWAY[:]=[11*(a*sin(x-1.1)+b*sin(y-1.1)),7*(a*sin(x-.6)+b*sin(y-.6))];fn(arm,f);SWAY[:]=[0,0]
 return f_
def sky(arm,side=0,fwd=0,twist=0,bend=0,bend2=0,yaw=0):
 # the rod rides on his back and gives a little, the moon hangs straight down from its tip and swings
 side+=SWAY[0];twist+=SWAY[1];upd();D_=delta(arm,'chest')@about(ROOTP,E3(bend,bend2,0));t=D_@TIP;set_world(arm,{'clavicle.L':D_@arm.data.bones['clavicle.L'].matrix_local,'clavicle.R':Matrix.Translation(t)@(E3(0,0,yaw)@E3(fwd,side,twist)).to_4x4()@Matrix.Translation(-TIP)@arm.data.bones['clavicle.R'].matrix_local})
def head_at(arm,p):return delta(arm,'head')@V(p)
MO=V((.02,-.140,3.150))      # the middle of the moon
def moon_to(arm,p,R3,k=1):upd();set_world(arm,{'clavicle.R':Matrix.Translation(V(p))@R3.to_4x4()@Matrix.Scale(k,4)@Matrix.Translation(-MO)@arm.data.bones['clavicle.R'].matrix_local})
LIPS=V((-.012,-.385,1.375))
S0=dict(body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),th=((-.24,-.06,-.97),(.24,-.10,-.96)),ca=((-.06,.10,-.99),(.06,.12,-.99)),foot=((0,0,-16),(0,0,16)))
# ---------------------------------------------------------------- the clips
def stride(u):
 # one leg through one step on tiptoe: touches down in front at 0, leaves behind at .45, and comes forward with a high knee
 u%=1;K=[(0,-.62,-.78,-.30,-.95,30),(.22,-.05,-1,.16,-.99,40),(.45,.50,-.87,.70,-.71,52),(.62,-.10,-.99,.97,-.25,46),(.80,-.98,-.22,.42,-.90,34),(1,-.62,-.78,-.30,-.95,30)];v=[]
 P=[(p[0]-1,*p[1:]) for p in K[-3:-1]]+K+[(p[0]+1,*p[1:]) for p in K[1:3]]
 n=max(i for i in range(2,len(P)-2) if P[i][0]<=u+1e-9);a,b,c,d=P[n-1],P[n],P[n+1],P[n+2];h=c[0]-b[0];t=(u-b[0])/h
 for i in range(1,6):
  m0,m1=(c[i]-a[i])/(c[0]-a[0])*h,(d[i]-b[i])/(d[0]-b[0])*h;v.append((2*t**3-3*t*t+1)*b[i]+(t**3-2*t*t+t)*m0+(3*t*t-2*t**3)*c[i]+(t**3-t*t)*m1)
 return (v[0],v[1]),(v[2],v[3]),v[4]
def run(arm,f):
 # on tiptoe, knees high, a finger on his lips. As fast as the crowd runs
 a=tau*(f-1)/18;q=sin(a);u=(f-1)/18;tl,cl,al=stride(u);tr,cr,ar=stride(u+.5);c=smoothstep(.40,.46,u%.5)*(1-smoothstep(.47,.5,u%.5))
 pose(arm,(13,3*q,4*q),(0,0,0),(5,0,-3*q),(9,0,-5*q),(-13,-4*q,5*q),th=((-.10,*tl),(.10,*tr)),ca=((-.02,*cl),(.02,*cr)),foot=((al,0,-4),(ar,0,4)));ground(arm,.035*c)
 p=head_at(arm,LIPS);point(arm,p+V((0,-.004,.075)),delta(arm,'head').to_3x3()@V((.10,.04,1)),(.95,.25,0),(-1,.0,-.35));s=delta(arm,'chest')@V((.40,-.20+.05*q,.80+.02*c));hold(arm,s,(.18,-.50,.85),(.35,-1,-.4),(1,.6,-.2));sky(arm,6*sin(a-.9),-9+5*sin(2*a-.6),5*sin(a-1.2),3*sin(2*a-.4),0)
def strum(arm,t,lift=0):
 # his right hand over the strings. t in beats
 upd();D_=delta(arm,'board');u=sin(tau*t);c=GRIP+LEAN*-.300;p=D_@(c+V((-.030-.02*u,-.075-.02*max(0,cos(tau*t)),.0)));d3=D_.to_3x3();point(arm,p+d3@(LEAN*(-.055*u)),d3@V((.95,-.16,.10-.35*u)),d3@V((0,1,0)),(-1,.1,-.45))
def lay(arm,x=0,z=0):
 # the ukulele across his belly
 D_=delta(arm,'chest');q=D_.to_3x3();hold(arm,D_@V((.300+x,-.330,1.055+z)),q@V((.88,-.10,.42)),q@V((.05,-1,.16)),(.9,.2,-.7))
def song_pose(a):
 q=sin(a);l,r=max(0,q),max(0,-q);return dict(body=(-2,7*q,4*q),at=(.085*q,0,0),spine=(0,3*q,0),chest=(-5,-5*q,-5*q),head=(-11-3*cos(2*a),13*q,-9*q),th=((-.22-.09*q,-.08-.22*l,-.96),(.22-.09*q,-.08-.22*r,-.96)),ca=((-.07-.04*q,.12+.30*l,-.98),(.07-.04*q,.12+.30*r,-.98)),foot=((24*l,0,-16),(24*r,0,16)))
def song(arm,f):
 # sways, strums, and is moved to tears
 a=tau*(f-1)/60;pose(arm,**song_pose(a));ground(arm);lay(arm,0,.010*(cos(2*a)-1));strum(arm,4*(f-1)/60);sky(arm,11*sin(a-1.1),4*sin(2*a),7*sin(a-.6),1.5*sin(2*a),0)
def high(arm,f):
 # the long high note. Breath, up on his toes, hand on his heart, the ukulele far out. The tower is asleep on frame 56
 t=f-1;b=ease([(0,0),(12,1),(18,0),(90,0)],t);u=ease([(0,0),(12,0),(24,1),(62,1),(78,0),(90,0)],t);tr=sin(t*1.9)*u*smoothstep(24,40,t);w=ease([(0,0),(24,0),(44,1),(62,1),(80,0),(90,0)],t)
 A=song_pose(0);Q=dict(A,body=(9,0,0),spine=(6,0,0),chest=(7,0,0),head=(16,0,0),th=((-.24,-.36,-.90),(.24,-.36,-.90)),ca=((-.06,.42,-.90),(.06,.42,-.90)));H=dict(A,body=(-11,-5,8),at=(0,-.05,0),spine=(-5,-2,0),chest=(-11,-4,0),head=(-29,-9,-6),th=((-.10,.02,-.99),(.17,-.16,-.97)),ca=((-.03,.07,-1),(.05,.20,-.98)),foot=((44,0,-10),(47,0,14)))
 mx=lambda p,q,k:{i:tuple(mix3(x,y,k) for x,y in zip(p[i],q[i])) for i in p};P=mx(mx(A,Q,b),H,u);P['head']=(P['head'][0]+1.6*tr-4*w,P['head'][1]+1.5*tr,P['head'][2]);pose(arm,**P);ground(arm,.012*tr*u)
 D_=delta(arm,'chest');q=D_.to_3x3();s=smoothstep(12,24,t)*(1-smoothstep(62,78,t))
 g0,g1=V((.300,-.330,1.055)),V((.66,-.16+.02*tr,1.36+.05*w));a0,a1=V((.88,-.10,.42)),V((.55,-.25,.80));hold(arm,D_@g0.lerp(g1,s),q@a0.lerp(a1,s),q@V((.05,-1,.16)),(.9,.2,-.7))
 if s<.001:strum(arm,0 if t<30 else 0)
 else:
  B=delta(arm,'board');c=B@(GRIP+LEAN*-.300+V((-.030,-.075,0)));h=D_@V((.075,-.245,1.110+.006*tr));d3=B.to_3x3();point(arm,c.lerp(h,s)+V((0,-.10*sin(pi*s),0)),(d3@V((.95,-.16,.10))).lerp(q@V((.93,-.10,.34)),s),(d3@Y).lerp(q@Y,s),(-1,.1,-.45))
 sky(arm,5*tr,7*u-3*b,6*tr,-5*u+3*b+1.2*tr,0)
def mix3(a,b,u):return tuple(mix3(x,y,u) for x,y in zip(a,b)) if isinstance(a,(tuple,list)) else a+(b-a)*u
def bow(arm,f):
 # thank you, thank you. The moon bows too
 t=f-1;u=ease([(0,0),(8,-.10),(22,1),(36,1),(52,-.04),(60,0)],t);s=ease([(0,0),(12,1),(46,1),(60,0)],t);A=song_pose(0);H=dict(A,body=(48,0,0),at=(0,.12,0),spine=(10,0,0),chest=(14,0,0),head=(6,0,0),th=((-.20,.05,-.98),(.20,-.62,-.78)),ca=((-.05,.18,-.98),(.06,-.10,-.99)),foot=((0,0,-16),(-14,0,14)));P={i:tuple(mix3(x,y,u) for x,y in zip(A[i],H[i])) for i in A};pose(arm,**P);ground(arm)
 D_=delta(arm,'chest');q=D_.to_3x3();hold(arm,D_@V((.300,-.330,1.055)).lerp(V((.66,.06,1.18)),s),q@V((.88,-.10,.42)).lerp(V((.70,.30,.60)),s),q@V((.05,-1,.16)),V((.9,.2,-.7)).lerp(V((.6,.8,-.5)),s))
 if s<.001:strum(arm,0)
 else:B=delta(arm,'board');d3=B.to_3x3();point(arm,(B@(GRIP+LEAN*-.300+V((-.030,-.075,0)))).lerp(D_@V((.075,-.240,1.110)),s)+V((0,-.09*sin(pi*s),0)),(d3@V((.95,-.16,.10))).lerp(q@V((.93,-.10,.34)),s),(d3@Y).lerp(q@Y,s),(-1,.1,-.45))
 k=ease([(0,0),(26,1),(38,-.5),(48,.3),(60,0)],t);sky(arm,0,-14*k,0,-34*max(0,u)+3*k,0)
def attack(arm,f):
 # bonk. The same length and the same frame as the crowd's attack: it lands on frame 21
 t=f-1;u=ease([(0,0),(13,1),(20,-1),(25,-.80),(28,-.92),(45,0)],t);hi,lo=max(0,u),max(0,-u);k=ease([(0,0),(9,1),(34,1),(45,0)],t);A=song_pose(0)
 HI=dict(A,body=(-13,0,-24),at=(0,.06,0),spine=(-6,0,0),chest=(-12,0,-14),head=(4,0,30),th=((-.22,.10,-.97),(.22,-.34,-.92)),ca=((-.06,.22,-.97),(.06,.14,-.99)),foot=((22,0,-20),(0,0,8)));LO=dict(A,body=(24,0,20),at=(0,-.16,0),spine=(8,0,4),chest=(16,0,12),head=(-20,0,-22),th=((-.22,.34,-.92),(.20,-.62,-.76)),ca=((-.08,.40,-.92),(.06,.16,-.98)),foot=((34,0,-16),(0,0,12)))
 P={i:tuple(x+(y-x)*hi+(z-x)*lo if not isinstance(x,tuple) else tuple(a+(b-a)*hi+(c-a)*lo for a,b,c in zip(x,y,z)) for x,y,z in zip(A[i],HI[i],LO[i])) for i in A};pose(arm,**P);ground(arm)
 D_=delta(arm,'chest');q=D_.to_3x3();g=V((.300,-.330,1.055))+(V((.34,.02,1.74))-V((.300,-.330,1.055)))*hi+(V((.16,-.62,1.10))-V((.300,-.330,1.055)))*lo;ax=(q@V((.88,-.10,.42))).lerp(q@V((.10,-.62,-.72)),hi) if u>=0 else (q@V((.88,-.10,.42))).lerp(V((.06,.985,.10)),lo)
 if t in range(14,21):ax=(q@V((.10,-.62,-.72))).lerp(V((.06,.985,.10)),smoothstep(13,20,t)).normalized() if t>16 else (q@V((.10,-.62,-.72)));g=V((.34,.02,1.74)).lerp(V((.16,-.62,1.10)),smoothstep(13,20,t))+V((0,-.20,.12))*sin(pi*smoothstep(13,20,t))
 fr=(q@V((.05,-1,.16))).lerp(V((0,.12,-1)),lo).lerp(q@V((0,-.7,.7)),hi) if not 14<=t<=20 else (q@V((0,-.7,.7))).lerp(V((0,.12,-1)),smoothstep(13,20,t));hold(arm,D_@g,ax,fr,V((.9,.2,-.7)).lerp(V((.9,.3,-.4)),k))
 B=delta(arm,'board');d3=B.to_3x3();s=smoothstep(0,8,t)*(1-smoothstep(36,45,t))
 if s<.001:strum(arm,0)
 else:point(arm,(B@(GRIP+LEAN*-.300+V((-.030,-.075,0)))).lerp(D_@V((-.56,-.22,1.16)),s)+V((0,-.08*sin(pi*s),0)),(d3@V((.95,-.16,.10))).lerp(q@V((-.35,-.55,.75)),s),(d3@Y).lerp(q@V((0,-1,-.3)),s),(-1,.2,-.45))
 sky(arm,0,20*ease([(0,0),(12,-.5),(23,1),(33,-.5),(45,0)],t),0,-9*ease([(0,0),(12,-.6),(22,1),(31,-.4),(45,0)],t),0)
def hit(arm,f):
 # a small hit: a wrong note. Begins and ends on the first frame of the song
 t=f-1;k=ease([(0,0),(3,1),(6,-.35),(9,.2),(12,0)],t);P=dict(song_pose(0));P.update(body=(-2-13*k,5*k,0),at=(0,.07*k,0),chest=(-5-8*k,-4*k,8*k),head=(-14+20*k,-10*k,12*k));pose(arm,**P);ground(arm);lay(arm,0,.05*k);strum(arm,0);sky(arm,12*ease([(0,0),(4,1),(8,-.7),(12,0)],t),-13*k,0,-6*k,0)
LIE=Matrix(((0,1,0),(0,0,1),(1,0,0)))      # on his right side, head to the back, looking to his right
FLAT=E3(-90,0,0)                            # the moon on its back, looking up, its hollow side round him
def down(arm,f):
 # beaten: the line snaps on frame 7, the moon lands on his hair on 11, jumps, falls into his arms on 26, and he takes it to bed. It lies on the ground and he on top of it from frame 58
 t=f-1;sn=6;tip=smoothstep(40,57,t);br=sin(tau*(t-57)/38)*smoothstep(57,66,t);wob=sin((t-25)*.55)*smoothstep(26,30,t)*(1-smoothstep(38,46,t));bonk=ease([(0,0),(9,0),(11,1),(16,.25),(21,0),(25,.0),(28,.7),(34,.1),(90,.1)],t)
 A=song_pose(0);UP=dict(A,body=(-6,0,0),chest=(-9,0,0),head=(-30,0,0));CA=dict(A,body=(5,7*wob,0),at=(.05*wob,0,0),spine=(4,0,0),chest=(6,0,0),head=(14,-14,-6),th=((-.24,-.22,-.94),(.24,-.22,-.94)),ca=((-.06,.34,-.93),(.06,.34,-.93)));SL=dict(A,spine=(6,0,0),chest=(8,0,0),head=(12,9,0),th=((-.22,-.42,-.88),(.16,-.84,-.42)),ca=((-.50,.45,-.74),(-.22,-.10,-.97)),foot=((38,0,0),(30,0,0)))
 k=keyed(t,(0,A),(5,UP),(20,UP),(27,CA),(42,CA),(57,SL),(95,SL));k={i:v for i,v in k.items()}
 k['th']=tuple((x,y-.42*bonk,z) for x,y,z in k['th']);k['ca']=tuple((x,y+.40*bonk,z) for x,y,z in k['ca']);k['head']=(k['head'][0]+16*bonk*(t<20)+2*br,k['head'][1],k['head'][2]);k['chest']=(k['chest'][0]-1.5*br,k['chest'][1],k['chest'][2])
 b0=E3(*k['body']).to_quaternion();k['body']=b0.slerp(LIE.to_quaternion(),tip**1.4).to_matrix();pose(arm,**k);ground(arm,.10*sin(pi*tip)*(tip<1));p=arm.pose.bones['pelvis'];p.location+=p.bone.matrix_local.to_3x3().transposed()@V((.20*tip,-.36*tip,.085*smoothstep(44,55,t)));upd()
 D_=delta(arm,'chest');q=D_.to_3x3()
 # where the moon is
 hang=D_@about(ROOTP,E3(-4*smoothstep(0,5,t)+0,0,0))@(TIP)+(MO-TIP);top=V((0,-.10,3.10-.17*bonk));arms=D_@V((.02,-.50,1.02));bed=V((-.12,.40,.185))
 if t<=sn:P_,R_=hang,I3
 elif t<=10:u=(t-sn)/4;P_=hang.lerp(top,u*u);R_=E3(0,-6*u,0)
 elif t<=25:u=(t-10)/15;P_=top.lerp(arms,u)+V((0,-.30,1.45))*(4*u*(1-u))*.75;R_=E3(0,-6+366*smoothstep(0,1,u),0)
 else:
  u=smoothstep(44,57,t);yw=E3(0,0,-80*sin(pi*smoothstep(39,58,t))*.55);P_=arms.lerp(bed,u);P_.z=max(P_.z,.185+.62*abs(cos(u*pi/2)));R_=(E3(0,7*wob,0).to_quaternion().slerp(FLAT.to_quaternion(),u)).to_matrix();R_=yw@R_;P_=P_+V((0,0,.006*br))
 # rod: jumps back when the line snaps, then it lies beside him
 rb=ease([(0,0),(5,-4),(6,-5),(9,9),(13,-4),(18,2),(24,0),(57,0),(90,0)],t);set_world(arm,{'clavicle.L':D_@about(ROOTP,E3(rb,0,0))@arm.data.bones['clavicle.L'].matrix_local});moon_to(arm,P_,R_)
 # hands: song, up in horror, round the moon
 M_=lambda v:P_+R_@(V(v)-MO);c=ease([(0,0),(20,0),(27,1),(95,1)],t);h=ease([(0,0),(5,1),(20,1),(27,0),(95,0)],t)
 lg=V((.300,-.330,1.055));gr=D_@lg.lerp(V((.52,-.30,1.55)),h);ax=(q@V((.88,-.10,.42))).lerp(q@V((.6,-.2,.8)),h)
 # the ukulele flies off when he needs both hands
 fl=smoothstep(20,34,t)
 if c<=0:
  hold(arm,gr,ax,q@V((.05,-1,.16)),(.9,.2,-.7));UK['m']=delta(arm,'board').copy();s=h;B=delta(arm,'board');d3=B.to_3x3();a_=(B@(GRIP+LEAN*-.300+V((-.030,-.075,0)))).lerp(D_@V((-.50,-.30,1.85)),s);point(arm,a_,(d3@V((.95,-.16,.10))).lerp(q@V((-.1,-.1,1)),s),(d3@Y).lerp(q@-Y,s),(-1,.2,-.4))
 else:
  hu=smoothstep(20,27,t);LH=(D_@V((.52,-.30,1.55))).lerp(M_((-.02,-.36,3.30) if t<45 else (-.10,-.34,3.42)),hu);RH=(D_@V((-.50,-.30,1.66))).lerp(M_((-.32,-.36,3.02) if t<45 else (-.32,-.34,3.00)),hu)
  LH=LH.lerp(D_@V((.10,-.62,1.12)),0);u=smoothstep(40,57,t)
  LT=(D_@V((.20,-.66,1.16)));RT=(D_@V((-.18,-.66,.96)));LH=(D_@V((.52,-.30,1.55))).lerp(LT,hu);RH=(D_@V((-.50,-.30,1.66))).lerp(RT,hu)
  limb(arm,'L',LH,q@V((1,.1,-.3)));fo=arm.pose.bones['forearm.L'];upd();set_world(arm,{'hand.L':place(arm,'hand.L',turned((.35,-.53,.75),-X,q@V((-.75,-.35,.10)),q@V((0,1,0))),fo.tail)});limb(arm,'R',RH,q@V((-1,.1,-.4)));fo=arm.pose.bones['forearm.R'];upd();set_world(arm,{'hand.R':place(arm,'hand.R',turned(Z,-Y,q@V((.85,-.30,.25)),q@V((0,1,0))),fo.tail)})
 if t>=20:
  # it lands beside him and stays there
  u=smoothstep(20,38,t);m0=UK.get('m') or Matrix.Identity(4);p0=m0@GRIP;p1=V((.98,-.30,.075));R1=turned(LEAN,-Y,(.55,.80,.02),(0,0,1));pz=p0.lerp(p1,u)+V((0,0,.55*sin(pi*u)));Rq=m0.to_quaternion().slerp(R1.to_quaternion(),u).to_matrix()@Matrix.Rotation(tau*u,3,'X');set_world(arm,{'board':Matrix.Translation(pz)@Rq.to_4x4()@Matrix.Translation(-GRIP)@arm.data.bones['board'].matrix_local})
UK={}
CLIPS={'Sing_Run':(19,run),'Sing_Song':(61,song),'Sing_High':(91,once(high,91)),'Sing_Bow':(61,once(bow,61)),'Sing_Attack':(46,once(attack,46)),'Sing_Hit':(13,once(hit,13)),'Sing_Down':(96,once(down,96,False))}
LOOPS=('Sing_Run','Sing_Song')
def feet_of(look='kip'):
 # a light body without its board measures where the ground is
 global FEET
 src=bpy.data.objects['surfer-%s_LOD3'%look];FEET=src.copy();FEET.data=src.data.copy();bpy.context.scene.collection.objects.link(FEET);bm=bmesh.new();bm.from_mesh(FEET.data);dl=bm.verts.layers.deform.active;gb=FEET.vertex_groups['board'].index;bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[dl].get(gb,0)>.5],context='VERTS');bm.to_mesh(FEET.data);bm.free();FEET.hide_viewport=False;FEET.hide_set(False)
def bake(arm,clips):
 for n,(N,fn) in clips.items():
  a=bpy.data.actions.new(n);arm.animation_data_create();arm.animation_data.use_nla=False;arm.animation_data.action=a;last={}
  M=[]
  for f in range(1,N+1):
   arm.animation_data.action=None;fn(arm,f);upd();M.append({p.name:p.matrix_basis.copy() for p in arm.pose.bones})
  if n in LOOPS:M[-1]=M[0]
  arm.animation_data.action=a
  for f,m in enumerate(M,1):
   for p in arm.pose.bones:
    l,q,s=m[p.name].decompose()
    if p.name in last and last[p.name].dot(q)<0:q.negate()
    last[p.name]=q.copy();p.location,p.rotation_quaternion,p.scale=l,q,s
    for c in('location','rotation_quaternion','scale'):p.keyframe_insert(c,frame=f,group=p.name)
  for fc in curves(a):
   for k in fc.keyframe_points:k.interpolation='LINEAR'
  a.use_fake_user=True
