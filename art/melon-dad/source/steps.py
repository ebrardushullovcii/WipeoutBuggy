import mathutils
# How he moves, 30 fps, on the crowd's 21 bones. Pose helpers come from ../../new-enemies/source/moves.py. Metres in his own space: he is drawn 1.1 times as big in the game.
def lerp(a,b,u):return a+(b-a)*u
def keys(K,t):
 # smooth between keys (time, number or tuple)
 if t<=K[0][0]:return K[0][1]
 for (a,p),(b,q) in zip(K,K[1:]):
  if t<=b:
   u=smoothstep(a,b,t);return tuple(lerp(x,y,u) for x,y in zip(p,q)) if isinstance(p,tuple) else lerp(p,q,u)
 return K[-1][1]
def snap(K,t):
 # like keys, but it starts slowly and arrives at full speed: for the throw
 for (a,p),(b,q) in zip(K,K[1:]):
  if a<=t<=b:u=((t-a)/(b-a))**2.2;return tuple(lerp(x,y,u) for x,y in zip(p,q)) if isinstance(p,tuple) else lerp(p,q,u)
 return K[0][1] if t<K[0][0] else K[-1][1]
def delta(arm,n):p=arm.pose.bones[n];return p.matrix@p.bone.matrix_local.inverted()
def trunk(arm,body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),shrug=(0,0),pivot=(0,0,.70)):
 # turns are about his own axes: x bends him forward, y tips him sideways, z turns him. body moves everything, the others only what is above
 for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=I4.copy()
 R0=E3(*body);D0=Matrix.Translation(V(at)+V(pivot))@R0.to_4x4()@Matrix.Translation(-V(pivot));B_=arm.data.bones;N={'pelvis':D0};M=D0
 for n,r in(('spine',spine),('chest',chest),('neck',tuple(.35*x for x in head)),('head',tuple(.65*x for x in head))):h=B_[n].head_local;M=M@Matrix.Translation(h)@E3(*r).to_4x4()@Matrix.Translation(-h);N[n]=M
 for i,sd in enumerate('RL'):N['clavicle.'+sd]=N['chest']@Matrix.Translation((0,0,shrug[i]));N['upperarm.'+sd]=N['clavicle.'+sd];N['forearm.'+sd]=N['clavicle.'+sd];N['hand.'+sd]=N['clavicle.'+sd];N['thigh.'+sd]=N['calf.'+sd]=N['foot.'+sd]=D0
 set_world(arm,{n:M@B_[n].matrix_local for n,M in N.items()});return N
def limb(arm,up,lo,end,target,pole,R0,most=1.35):
 # two bones towards a point. Past their length both parts slide apart a little, the skin in between stretches. No bone is scaled
 B_=arm.data.bones;S_=arm.pose.bones[up].head.copy();r0,r1,r2=B_[up].head_local,B_[lo].head_local,B_[end].head_local;a,b=(r1-r0).length,(r2-r1).length;T_=V(target);d_=T_-S_;L=d_.length;k=max(1,min(most,L/((a+b)*.992)));a*=k;b*=k;L=min(L,(a+b)*.999);w=d_.normalized();x=(a*a-b*b+L*L)/(2*L);h=sqrt(max(0,a*a-x*x));q=V(pole);q=(q-w*q.dot(w)).normalized();E=S_+w*x+q*h;W=S_+w*L
 def put(n,h0,d0,p,v):R_=(R0@d0).rotation_difference(v).to_matrix()@R0;return Matrix.Translation(p)@(R_@B_[n].matrix_local.to_3x3()).to_4x4()
 return {up:put(up,r0,r1-r0,S_,E-S_),lo:put(lo,r1,r2-r1,E,W-E)},W
def turned(arm,n,p,R_):return Matrix.Translation(p)@(R_@arm.data.bones[n].matrix_local.to_3x3()).to_4x4()
def palm(n,out,up):
 # turn of a hand whose palm looks along out and whose fingers point along up
 H_=hframe(n).to_3x3();s=1 if H_.determinant()>0 else -1;o=V(out).normalized();u=V(up);u=(u-o*u.dot(o)).normalized();return Matrix((o.cross(u)*s,o,u)).transposed()@H_.inverted()
def arm_to(arm,sd,wrist,out,up,pole=None,most=1.35):
 # hand at a place in the world, with a given palm
 s=-1 if sd=='R' else 1;R0=delta(arm,'chest').to_3x3().normalized();N,W=limb(arm,'upperarm.'+sd,'forearm.'+sd,'hand.'+sd,wrist,pole or (s*1.0,.35,-.55),R0,most);N['hand.'+sd]=turned(arm,'hand.'+sd,W,palm(sd,out,up));set_world(arm,N);return W
SOLE=[V((s_*.215+x,y,.001)) for s_ in(1,) for x,y in((0,-.270),(.085,-.225),(-.085,-.225),(.075,.150),(-.075,.150),(0,.185))]
def leg_to(arm,sd,ankle,pitch=0,yaw=None,pole=(0,-1,.1),body=I3):
 # ankle: x, y and ANK + how high the lowest edge of the sole is above the ground, whatever the pitch
 s=-1 if sd=='R' else 1;yaw=s*6 if yaw is None else yaw;h=arm.data.bones['foot.'+sd].head_local;Rf=E3(0,0,yaw)@E3(pitch,0,0);ankle=V((ankle[0],ankle[1],ankle[2]-ANK-min((Rf@(V((s*q.x,q.y,q.z))-h)).z for q in SOLE)));N,W=limb(arm,'thigh.'+sd,'calf.'+sd,'foot.'+sd,ankle,V(pole)+X*s*.18,body,1.0);N['foot.'+sd]=turned(arm,'foot.'+sd,W,E3(0,0,yaw)@E3(pitch,0,0));set_world(arm,N);return (W-V(ankle)).length
ANK=.117                       # height of the ankle when the foot is flat
STAND_=((-.205,.02,ANK),(.205,.02,ANK))
def both_feet(arm,R_=STAND_[0],L_=STAND_[1],pr=0,pl=0,yr=-8,yl=8):leg_to(arm,'R',R_,pr,yr);leg_to(arm,'L',L_,pl,yl)
def pack(arm,off=(0,0,0),r=(0,0,0)):
 # the basket hangs on his back. off and r: how far it swings, around the shoulder straps
 h=V((0,.16,1.28));set_world(arm,{'board':delta(arm,'chest')@Matrix.Translation(V(off)+h)@E3(*r).to_4x4()@Matrix.Translation(-h)@arm.data.bones['board'].matrix_local})
def carry(arm,C,n,u,sd='R',**k):
 # hand on the melon whose middle is C. n: from the palm to the middle. The melon in his hand hangs on the right one
 n=V(n).normalized();u=V(u);u=(u-n*u.dot(n)).normalized();return arm_to(arm,sd,V(C)-n*(RH+.046)-u*.075,n,u,**k)
# ================================================================ run: a heavy waddle. 24 frames for two steps, 2.9 m/s (3.2 m/s at 1.1 times the size)
SPEED=2.9;RUN_N=24
def stride(u):
 # one foot over a whole loop, u from 0 to 1. Returns y, height, pitch. On the ground for the first 38 percent, where it moves exactly as fast as the ground
 g=.38;half=SPEED*RUN_N/30*g/2
 if u<g:q=u/g;return -half+2*half*q,0,(-16*(1-q/.18) if q<.18 else 26*((q-.68)/.32)**2 if q>.68 else 0)
 q=(u-g)/(1-g);return half-2*half*smoothstep(0,1,q)+.10*sin(pi*q)*(1-q),.20*sin(pi*q)**.9,(26+34*sin(pi*min(1,q*1.6)))*(1-q)-16*q
def d_run(arm,f,hit=0,side=1):
 u=((f-1)%RUN_N)/RUN_N;a=tau*u;s=sin(a-.45);b=cos(2*a-1.5)      # s tips him over the foot he stands on
 trunk(arm,(13-3*b+hit*-20,-7*s,9*cos(a-.2)+hit*14*side),(-.045*s,-.03,-.085+.030*b),(3,3*s,-5*cos(a-.2)),(2-2*b,4*s,-6*cos(a-.2)),(-14+3*b+hit*-10,-2*s,2*cos(a)),(.02+.015*b,.02+.015*b))
 for sd,o in(('R',0),('L',.5)):
  y,z,p=stride((u+o)%1);x=-.165 if sd=='R' else .165;leg_to(arm,sd,(x,y-.04,ANK+z),p)
 # both thumbs on the straps, elbows pumping
 for sd,g in(('R',-1),('L',1)):
  D_=delta(arm,'chest');q=.05*sin(2*a+.4);arm_to(arm,sd,D_@V((g*.300,-.335,1.03+q)),D_.to_3x3()@V((-g*.55,.80,-.1)),D_.to_3x3()@V((-g*.35,-.15,1)),pole=D_.to_3x3()@V((g*1,.25,-.55+.5*q)))
 pack(arm,(0,0,.022*cos(2*a-2.6)),(-4+2.6*cos(2*a-2.4)+hit*7,3.2*sin(a-1.1),0))
def d_hit(arm,f):
 # a small hit while he runs. The legs keep going
 h=keys([(0,0),(2,1),(5,-.35),(8,.1),(9,0)],f-1);d_run(arm,f,h)
# ================================================================ aim
SWING=1.5*sin(-.7)       # how the basket hangs on the first frame of Dad_Aim, where the other clips begin and end
C0=V((-.500,-.120,2.240));UPL=dict(w=(.500,-.200,1.700),o=(-.35,-1,0),u=(.02,-.02,1));LICK=dict(w=(.235,-.500,1.170),o=(-.3,.85,.5),u=(-.74,.12,.62))
def finger(arm,k,j=0,look=0):
 # the wet finger. k: 0 up in the wind, 1 at his mouth
 m=lambda n:tuple(lerp(a,b,k) for a,b in zip(UPL[n],LICK[n]));w=V(m('w'))+V((.10*sin(pi*k),-.08*sin(pi*k),0))+V((.018*j,0,.012*abs(j)));arm_to(arm,'L',w,m('o'),V(m('u'))+V((.10*j,0,0)),pole=(1,.1,-.9),most=1.15)
def d_aim(arm,f):
 t=(f-1)%90;a=tau*t/90;k=keys([(0,0),(34,0),(44,1),(56,1),(66,0),(90,0)],t);l=keys([(0,0),(44,0),(47,1),(50,0),(53,1),(56,0),(90,0)],t);j=sin(3*a)*(1-k);sq=keys([(0,1),(30,1),(42,0),(62,0),(76,1),(90,1)],t)
 s=sin(a);trunk(arm,(-3,3.5*s,6+3*s),(.030*s,0,-.022-.008*(cos(2*a)-1)),(0,-2*s,0),(-2,-2*s,2*sq),(-3+7*k-6*l,-7*sq+3*s,-6*sq+8*k),(.07,.045*(1-k)));both_feet(arm)
 carry(arm,C0+V((.030*s,0,.012*(cos(2*a)-1))),(0,0,1),(-.45,.85,0),pole=(-1,.1,-.35),most=1.25);finger(arm,k,j);pack(arm,(0,0,0),(-1,1.5*sin(a-.7),0))
# ================================================================ take a new one from the pile, and throw
GRAB=V((-.430,.330,2.120))
UNDER=GRAB-Z*(RH+.046)-V((-.45,.85,0)).normalized()*.075      # his wrist when the palm is under it
def taken(t0,t1,t):
 # the way of the right hand from the pile to the aiming place
 return tuple(keys([(t0,tuple(GRAB)),((t0+t1)/2,(-.56,.04,2.24)),(t1,tuple(C0))],t))
def d_take(arm,f):
 # stops, reaches over his shoulder, and there it is. The melon in his hand appears on frame 13
 t=f-1;r=keys([(0,0),(12,1),(24,0)],t);s=smoothstep(0,8,t);e=smoothstep(12,24,t);trunk(arm,(lerp(10,-3,s)-5*r,4*r,lerp(0,6,e)-12*r),(0,0,-.07+.048*s),(0,0,-3*r),(-2-3*r,0,-9*r+2*e),(-3+4*r,-7*e,-26*r-6*e),(.05+.04*r,.02+.025*e));both_feet(arm,(-.205,.02-.10*(1-s),ANK+.05*sin(pi*s)),(.205,.02+.10*(1-s),ANK))
 D_=delta(arm,'chest');st=D_@V((-.30,-.335,1.03))
 if t<12:
  u=smoothstep(0,12,t);w=V(st).lerp(UNDER,u)+V((-.22,0,.05))*sin(pi*u);arm_to(arm,'R',w,V((.55,.8,-.1)).lerp(V((0,.1,1)),u),V((.3,-.1,1)).lerp(V((-.45,.85,.1)),u),pole=(-1,.1,-.4),most=1.25)
 else:carry(arm,taken(12,24,t),(0,0,1),(-.45,.85,0),pole=(-1,.1,-.35),most=1.25)
 u=smoothstep(8,24,t);w=(D_@V((.30,-.335,1.03))).lerp(V(UPL['w']),u);arm_to(arm,'L',w,V((-.55,.8,-.1)).lerp(V(UPL['o']),u) if u<.5 else V(UPL['o']),V((-.35,-.15,1)).lerp(V(UPL['u']),u),pole=(1,.1,-.9),most=1.15);pack(arm,(0,0,-.02*r),(-4*r-1,4*r+SWING*e,0))
LEAVES=28                      # the first frame without the melon in his hand
def d_throw(arm,f):
 t=f-1;aim_=1-smoothstep(0,9,t);wind=keys([(0,0),(4,0),(21,1)],t) if t<=21 else 1-snap([(21,0),(27,1)],t);go=snap([(21,0),(27,1)],t) if t>21 else 0;done=smoothstep(27,38,t);look=smoothstep(33,40,t)*(1-smoothstep(45,51,t));back=smoothstep(43,50,t)*(1-smoothstep(50,60,t));end=smoothstep(50,60,t);g=go*(1-smoothstep(29,42,t));j=keys([(27,0),(30,1),(34,-.6),(38,.3),(42,0)],t)
 trunk(arm,(-3*aim_-3*end-13*wind+24*g,3*sin(t*.3)*0+4*back,6*aim_+6*end-10*back-7*look),(0,.05*wind-.10*g,-.022*aim_-.022*end-.13*wind-.035*g-.03*(done-end)+.03*j*0),(-5*wind+7*g,0,-3*back),(-12*wind+15*g-2,0,2*aim_-8*back+2*end),(-3+9*wind-24*g-8*look,-7*aim_-7*end-6*look,-6*aim_-6*end-26*back),(.07+.05*(1-done)*(1-aim_)+.03*back,.045*aim_+.045*end+.10*(1-aim_)*(1-done)))
 # a step into the throw, and the back foot comes along
 st=smoothstep(12,20,t);bk=smoothstep(46,56,t);li=.13*sin(pi*smoothstep(11,21,t));ki=keys([(24,0),(31,1),(40,0)],t)
 leg_to(arm,'L',(.205,.02-.26*st*(1-bk)+0,ANK+li+.05*sin(pi*bk)),-18*sin(pi*smoothstep(11,21,t)),8);leg_to(arm,'R',(-.205+.02*ki,.02+.12*st*(1-bk)+.10*ki,ANK+.23*ki),48*ki+30*smoothstep(21,27,t)*(1-smoothstep(38,44,t)),-10)
 D_=delta(arm,'chest');Q=D_.to_3x3().normalized()
 over=D_@V((0,-.030+.09*wind-.42*go,2.360-.05*wind-.12*go));C=V(C0).lerp(over,1-aim_)+V((0,0,.05))*sin(pi*aim_)
 if t<LEAVES-1:
  n=V((0,0,1)).lerp(Q@V((.84,-.05-.5*go*0,.54)),1-aim_);u=V((-.45,.85,0)).lerp(Q@V((-.35,.55,.75)),1-aim_);carry(arm,C,n,u,pole=(-1,.15-.05*aim_,-.3-.05*aim_),most=1.35-.10*aim_)
  if aim_>.5:finger(arm,0)
  else:
   k=1-aim_*2;w=V(C)-V((-.84,0,.54))*(RH+.046)-V((.35,.5,.6))*.075;carry(arm,C,Q@V((-.84,-.05,.54)),Q@V((.35,.55,.75)),'L',pole=(1,.15,-.3)) if k>=.98 else arm_to(arm,'L',V(UPL['w']).lerp(w,smoothstep(0,1,k)),V(UPL['o']).lerp(Q@V((-.84,-.05,.54)),k),V(UPL['u']).lerp(Q@V((.35,.55,.75)),k),pole=(1,.15,-.4))
 else:
  # let go, arms swing down, a hand over his eyes to watch it, then the next one
  R1=D_@V((-.34,-.68,2.12));R2=D_@V((-.40,-.55,1.02));R3=D_@V((-.440,-.115,.90));dn=smoothstep(27,33,t);hp_=smoothstep(33,40,t);w=R1.lerp(R2,dn).lerp(R3,hp_);o=(Q@V((.3,-.8,.5))).lerp(Q@V((.4,.3,-1)),dn).lerp(Q@V((1,.1,-.1)),hp_);u=(Q@V((-.1,-.6,.8))).lerp(Q@V((0,-1,-.3)),dn).lerp(Q@V((.3,-.7,-.7)),hp_)
  if t<43:arm_to(arm,'R',w,o,u,pole=(-1,.4,-.2))
  elif t<50:
   k=smoothstep(43,50,t);arm_to(arm,'R',V(w).lerp(UNDER,k)+V((-.26,0,.05))*sin(pi*k),V(o).lerp(V((0,.1,1)),k)+V((0,-.3,0))*sin(pi*k),V((-.5,-.3,.3)).lerp(V((-.45,.85,.1)),k),pole=(-1,.2,-.3),most=1.25)
  else:carry(arm,taken(50,60,t),(0,0,1),(-.45,.85,0),pole=(-1,.1,-.35),most=1.25)
  L1=D_@V((.34,-.68,2.12));L2=D_@V((.40,-.55,1.02));H_=delta(arm,'head');Lv=H_@V((.330,-.430,1.700));k=smoothstep(33,40,t);m=smoothstep(47,59,t);w=L1.lerp(L2,dn).lerp(Lv,k).lerp(V(UPL['w']),m);o=(Q@V((-.3,-.8,.5))).lerp(Q@V((-.4,.3,-1)),dn).lerp(H_.to_3x3()@V((-.1,.25,-1)),k).lerp(V(UPL['o']),m);u=(Q@V((.1,-.6,.8))).lerp(Q@V((0,-1,-.3)),dn).lerp(H_.to_3x3()@V((-1,-.35,.05)),k).lerp(V(UPL['u']),m);arm_to(arm,'L',w,o,u,pole=(1,.2,-.6),most=1.2)
 pack(arm,(0,0,.03*j),(-7*wind-9*go*(1-done)+5*j-aim_-end,4*back+SWING*(aim_+end),0))
# ================================================================ nobody is watching
def d_cheer(arm,f):
 # the dance he does at every wedding. Four times disco, rolling arms, and the belly
 t=f-1;A=1-smoothstep(46,52,t);B_=smoothstep(46,52,t)*(1-smoothstep(68,74,t));C=smoothstep(68,74,t)*(1-smoothstep(90,96,t));w0=1-smoothstep(0,6,t);w1=smoothstep(90,96,t);q=t*tau/24;s=-cos(q);bt=abs(sin(t*tau/24))
 sw=sin(t*tau/12);hipx=.075*s*A+.05*sin(q)*B_+.02*sin(3*q)*C;p=keys([(0,0)]+[(6+12*i+(d_ if i or d_>0 else 1),v) for i in range(4) for d_,v in((-3,1 if i%2==0 else 0),(3,1 if i%2==0 else 0))]+[(52,0)],t)
 trunk(arm,(3*A+10*B_-9*C+6*sw*C,-6*s*A,12*s*A+14*sin(q)*B_),(hipx,-.05*sw*C,-.075-.035*bt),(0,8*s*A,-6*s*A),(-4*A+4*B_,5*s*A,-8*s*A),(-6-8*p*A+6*sw*C,8*s*A+6*sin(q)*B_,-16*p*A+10*(1-p)*A),(.03+.03*bt,.03+.05*p));l=.07*max(0,s)*A+.06*max(0,sin(q))*B_;r=.07*max(0,-s)*A+.06*max(0,-sin(q))*B_;both_feet(arm,(-.25,.02,ANK+r),(.25,-.02,ANK+l),20*(r>.02)*r/.07,20*l/.07,-16,16)
 D_=delta(arm,'chest');Q=D_.to_3x3().normalized();hipR=D_@V((-.46,-.09,.90));a=t*tau/9
 up=V((.58,-.24,1.78));dn=D_@V((-.20,-.56,.98));rl=lambda ph:D_@V((0,-.60+.085*cos(a+ph),1.10+.10*sin(a+ph)));out_=lambda g:D_@V((g*.62,-.18,1.42+.05*sw))
 wR=hipR*(A)+(rl(0)+Q@V((-.20,0,0)))*B_+out_(-1)*C;wL=(dn.lerp(up,p)+V((.10,-.10,0))*sin(pi*p))*A+(rl(pi)+Q@V((.20,0,0)))*B_+out_(1)*C;sR=D_@V((-.38,-.30,.95));sL=D_@V((.38,-.30,.95));k=w1;wR=wR+(sR)*k;wL=wL+(sL)*k
 arm_to(arm,'R',wR,(Q@V((1,.1,-.1)))*A+(Q@V((.1,1,0)))*B_+V((0,-1,.2))*C+(Q@V((1,.2,0)))*k,(Q@V((.3,-.7,-.7)))*A+(Q@V((1,0,.1)))*B_+V((-.5,0,1))*C+(Q@V((.1,-.9,.2)))*k,pole=(-1,.4,-.3),most=1.2);arm_to(arm,'L',wL,V((-.2,-1,.0))*A+(Q@V((-.1,1,0)))*B_+V((0,-1,.2))*C+(Q@V((-1,.2,0)))*k,((Q@V((-.85,-.3,-.5))).lerp(V((.45,-.1,1)),p))*A+(Q@V((-1,0,.1)))*B_+V((.5,0,1))*C+(Q@V((-.1,-.9,.2)))*k,pole=(1,.4,-.4),most=1.2);pack(arm,(0,0,.02*bt),(-3-3*bt,-4*s*A,0))
# ================================================================ the end of a holiday
SPILL=9;BURST=79               # frame where the pile on his back is swapped for the falling melons, and the one where he sits through the last one
SEAT=V((0,.330,0));SEAT_R=.300
def basket_fall(t):
 # tips off his back, lands on its bottom edge behind him and rolls onto its side
 return keys([(5,(0,0,0)),(12,(0,.24,.02)),(20,(.10,.92,-.58)),(24,(.14,1.00,-.52)),(29,(.18,1.06,-.62)),(120,(.20,1.08,-.62))],t),keys([(5,(0,0,0)),(12,(-26,3,0)),(20,(-84,8,10)),(24,(-76,8,13)),(29,(-92,8,16)),(120,(-92,8,16))],t)
def d_down(arm,f):
 t=f-1;hit=keys([(0,0),(4,1),(12,.7),(22,0)],t);wob=sin(t*.62)*smoothstep(8,14,t)*(1-smoothstep(26,36,t));hor=smoothstep(22,30,t)*(1-smoothstep(48,56,t));sit=smoothstep(54,66,t);sigh=keys([(64,0),(70,1),(78,1)],t);fall=0 if t<BURST-1 else min(1,((t-BURST+1)/5)**2);plop=keys([(83,0),(86,1),(90,-.4),(94,0)],t);taste=keys([(98,0),(107,1),(114,1),(121,0)],t);nod=sin((t-114)*.7)*smoothstep(114,117,t)*(1-smoothstep(126,130,t));flat=smoothstep(BURST-1,BURST+5,t)
 z=lerp(-.02,SEAT_R*2-.665+.030*sigh*0-.035*sin(pi*sigh),sit);z=lerp(z,-.518+.025*plop,fall);y=lerp(0,SEAT.y,sit)
 trunk(arm,(-16*hit+4*hor-4*sit+10*sigh*(1-flat)-9*flat+6*plop,8*wob,-7*wob+4*hor),(.04*wob,y+.05*hit,z-.05*hit-.03*hor),(-4*hit+4*sit+4*flat,-4*wob,0),(-6*hit+4*hor+9*sigh*(1-flat)+2*flat,-3*wob,4*wob),(-14*hit+8*hor*0+16*sigh*(1-flat)-8*flat+6*taste+7*nod,6*wob-8*hor+9*taste,(24*sin((t-22)*.24))*hor+0*taste),(.07*hor-.02*sigh+.02*hit,.07*hor-.02*sigh+.02*hit))
 # feet: stagger, then stay in front of the seat, then slide out
 sr=.10*sin(pi*smoothstep(6,14,t));sl=.10*sin(pi*smoothstep(14,22,t));br=smoothstep(6,14,t);bl=smoothstep(14,22,t);fo=smoothstep(BURST-1,BURST+6,t);k=lerp(0,1,fo);tip=28*k
 hipz=.73+z;leg_to(arm,'R',(-.215-.10*k,lerp(.02+.10*br-.20*sit,-.30,k),ANK+sr),-62*k,-10-16*k,pole=(-.3,-1,.7));leg_to(arm,'L',(.215+.10*k,lerp(.02+.02*bl-.12*sit,-.30,k),ANK+sl),-62*k,10+16*k,pole=(.3,-1,.7))
 D_=delta(arm,'chest');Q=D_.to_3x3().normalized();H_=delta(arm,'head');J=H_.to_3x3().normalized()
 for sd,g in(('R',-1),('L',1)):
  fl=D_@V((g*.66,-.18,1.46+.12*sin(t*.9+g)));ch=H_@V((g*.330,-.330,1.330));kn=V((g*.24,y-.42,.60+z*.35));gr=V((g*.52,y+.20,.135));st=D_@V((g*.300,-.335,1.03))
  a0=smoothstep(0,5,t);a1=smoothstep(20,28,t);a2=smoothstep(52,62,t);a3=smoothstep(BURST-1,BURST+5,t);w=st.lerp(fl,a0).lerp(ch,a1).lerp(kn,a2).lerp(gr,a3)+Z*.09*sin(pi*a3);o=(Q@V((-g*.55,.8,-.1))).lerp(V((0,-1,.1)),a0).lerp(J@V((-g*1,.45,0)),a1).lerp(V((0,.1,-1)),a2).lerp(V((0,-.1,-1)),a3);u=(Q@V((-g*.35,-.15,1))).lerp(V((g*.4,-.2,1)),a0).lerp(J@V((-g*.10,.2,1)),a1).lerp(V((0,-1,-.15)),a2).lerp(V((g*.6,-.8,.05)),a3)
  if sd=='L' and taste>0:    # he dips a finger into it, and has to admit that it's a good one
   li=H_@V((.235,-.520,1.150));w=w.lerp(li,taste)+V((.12,-.14,0))*sin(pi*taste);o=o.lerp(J@V(LICK['o']),taste);u=u.lerp(J@V(LICK['u']),taste)
  arm_to(arm,sd,w,o,u,pole=(g*1,.45,-.45),most=1.2)
 off,rr=basket_fall(t);pack(arm,(0,0,0),(-5*hit,0,0))
 if t>=5:
  h=V((0,.52,1.10));M=Matrix.Translation(V(off)+h)@E3(*rr).to_4x4()@Matrix.Translation(-h)@ROUND['d'];low=min((M@p).z for p in ROUND['p']);M=Matrix.Translation((0,0,-low if t>=20 else max(0,-low)))@M
  set_world(arm,{'board':M@arm.data.bones['board'].matrix_local})
ROUND={}       # where the basket was when it came off, and its points, to keep it on the ground
def d_down_(arm,f):
 if 'd' not in ROUND:ROUND['p']=[v.co.copy() for v in next(o for o in bpy.data.objects if o.name.startswith('basket_LOD')).data.vertices];ROUND['d']=I4.copy();d_down(arm,5);ROUND['d']=delta(arm,'board').copy()
 d_down(arm,f)
def softer(fn,n,times,where=lambda f:1,loop=False,sides='RL',meet=()):
 # his arms turn quickly from one job to the next. Each frame of them becomes a mix with its neighbours, the rest of the body stays as it is
 names=[b+sd for b in('clavicle.','upperarm.','forearm.','hand.') for sd in sides];rows=[]
 def go(arm,f):
  if not rows:
   for k in range(1,n+1):fn(arm,k);upd();rows.append({p.name:list(p.matrix_basis.decompose()) for p in arm.pose.bones})
   m=n-1
   for _ in range(times):
    old=[{b:r_[b] for b in names} for r_ in rows]
    for i in range(n):
     w=where(i+1)
     if w<=0:continue
     for b in names:
      l,q,s=old[i][b];K=((-1,.25),(0,.5),(1,.25));N=[(old[(i+j)%m if loop else i+j if 0<=i+j<n else i][b],k) for j,k in K] if loop or 0<i<n-1 else [(old[i][b],1)];l1=sum((x[0]*k for x,k in N),V((0,0,0)));q1=mathutils.Quaternion((0,0,0,0))
      for x,k in N:q1+=(x[1] if x[1].dot(q)>=0 else -x[1])*k
      rows[i][b]=[l.lerp(l1,w),q.slerp(q1.normalized(),w),s]
   # on these frames he stands exactly like on the first one of Dad_Aim
   for e in meet:
    DAD['Dad_Aim'][1](arm,1);A1={p.name:p.matrix_basis.decompose() for p in arm.pose.bones}
    for i in range(n):
     w=1-smoothstep(0,6,abs(i+1-e))
     if w>0:rows[i]={b:[x[0].lerp(A1[b][0],w),x[1].slerp(A1[b][1] if x[1].dot(A1[b][1])>=0 else -A1[b][1],w),x[2]] for b,x in rows[i].items()}
  for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=Matrix.LocRotScale(*rows[int(f)-1][p.name])
 return go
DAD={'Dad_Run':(25,d_run),'Dad_Hit':(10,d_hit),'Dad_Take':(25,softer(d_take,25,8,lambda f:min(1,abs(f-13)/4),meet=(25,))),'Dad_Aim':(91,softer(d_aim,91,14,loop=True,sides='L')),
 'Dad_Throw':(61,softer(d_throw,61,8,lambda f:0 if 11<f<28 else min(1,min(abs(f-11),abs(f-28)+1)/3),meet=(1,61))),'Dad_Cheer':(97,softer(d_cheer,97,8)),'Dad_Down':(131,softer(d_down_,131,8))}
LOOPED=LOOPED+('Dad_Run','Dad_Aim')
