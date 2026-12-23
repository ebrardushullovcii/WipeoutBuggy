# All movements of the hitchhiker, 30 fps, on the crowd's 21 bones. He faces -Y. HITCH: name -> (frames, function)
RIDE_K=.62       # how small the luggage folds while he rides
def load_on(arm,rx=0,ry=0,k=1,lift=0):
 # the luggage hangs on the back, whatever the back does. It sways around its lower end, a little later than he does
 upd();c=arm.pose.bones['chest'];D_=c.matrix@c.bone.matrix_local.inverted();b=arm.pose.bones['board'];p=V((0,.24,1.12));set_world(arm,{'board':D_@Matrix.Translation(p+V((0,0,lift)))@E3(rx,ry,0).to_4x4()@Matrix.Scale(max(k,.001),4)@Matrix.Translation(-p)@b.bone.matrix_local})
HEROM=HERO
def thumb_up(arm,rx=0,ry=0,rz=0):world_turn(arm,'hand.R',E3(rx,ry,rz)@HEROM)
def stick(arm,d):
 # which way the cup of the plunger points
 upd();world_turn(arm,'hand.L',LEAN.rotation_difference(V(d).normalized()).to_matrix())
CUP=.62          # from the middle of the left fist to the rim of the cup
def hold_at_cup(arm,p,d,pole=(.6,.3,-.6)):
 # left hand on the handle, cup on the point p, pointing along d. Returns how far the hand is from where it should be
 d=V(d).normalized();e=grab(arm,'L',V(p)-d*CUP,pole);stick(arm,d);return e
def h_run(arm,f):
 # the crowd's run, bent under the load, thumb out, and the tower above him arrives a little later
 base(arm,'Run',(f-1)%18+1);a=tau*(f-1)/18
 grab(arm,'R',(-.74,-.30,1.14+.035*sin(2*a)),(-.3,.3,-1));thumb_up(arm,6*sin(2*a),-6+7*sin(2*a+.8),8)
 grab(arm,'L',(.46,-.30,1.02+.03*sin(2*a+.5)),(.5,.5,-1));stick(arm,(.10+.10*sin(a),-.16,1));load_on(arm,3+2.5*sin(2*a-.9),4.5*sin(a-.7),1,.012*sin(2*a-.6))
S0=dict(body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=((-.80,-.10,-.35),(.62,-.35,-.62)),fa=((-.62,-.50,.35),(.25,-.95,-.05)),th=((-.24,-.10,-.96),(.24,-.10,-.96)),ca=((-.06,.12,-.99),(.06,.12,-.99)),foot=((0,0,-14),(0,0,14)))
def h_wave(arm,f):
 # stands at the side of the road and bounces. This one will stop, he can feel it
 a=tau*(f-1)/48;q=sin(a);b_=abs(sin(2*a));pose(arm,**dict(S0,body=(3,5*q,0),at=(.05*q,0,0),chest=(4,-4*q,0),head=(-4+3*sin(2*a),-9*q,-14+10*sin(a+.6)),th=((-.24-.05*q,-.16-.22*b_,-.93),(.24-.05*q,-.16-.22*b_,-.93)),ca=((-.08,.14+.30*b_,-.96),(.08,.14+.30*b_,-.96))));ground(arm,.035*max(0,-cos(4*a)))
 grab(arm,'R',(-.80+.04*q,-.34,1.10+.12*sin(2*a)),(-.3,.3,-1));thumb_up(arm,8*sin(2*a+.6),-4+10*sin(2*a),12+6*q);grab(arm,'L',(.46,-.30,1.04+.03*b_),(.5,.5,-1));stick(arm,(.15,-.1,1));load_on(arm,2+2*sin(2*a-.8),4*sin(a-.6))
def seat(arm,h=0):
 # his seat on the place, legs may hang lower
 upd();p=arm.pose.bones['pelvis'];z=(p.matrix@p.bone.matrix_local.inverted()@V((0,.02,.635))).z;p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,0,h-z));upd()
SIT=dict(S0,body=(-3,0,0),spine=(4,0,0),chest=(4,0,0),head=(-4,0,0),th=((-.80,-.62,.06),(.80,-.62,.06)),ca=((.86,-.42,.0),(-.86,-.48,.07)),foot=((16,0,40),(16,0,-40)))
def h_ride_a(arm,f):
 # sits like a queen in her carriage. The people love him. The plunger holds him
 a=tau*(f-1)/60;q=sin(a);j=.012*sin(6*a)
 pose(arm,**dict(SIT,body=(-3+1.2*sin(6*a+.5),4*q,0),chest=(4,-3*q,-5*sin(a-.4)),head=(-5+3*sin(2*a),-7*q,-34*sin(a-.5))));seat(arm,.05+j)
 w=sin(4*a);grab(arm,'R',(-.60-.03*w,-.26,.78+.02*w),(-.8,.2,-.6));thumb_up(arm,0,-12+7*w,16+20*w);hold_at_cup(arm,(.46,-.12,.09),(.02,0,-1),(.9,.4,.1));load_on(arm,2+2.5*sin(6*a-.8),3.5*sin(a-.8),RIDE_K)
def facing(thumb,fingers):
 # turns the glove so that the thumb and the fingers point there
 z=V(thumb).normalized();x=-V(fingers);x=(x-z*x.dot(z)).normalized();return Matrix((x,z.cross(x),z)).transposed()
WING=facing((-.10,-.06,1),(-.10,1,.02))       # while he flaps, the thumb stands up close beside him, clear of head and luggage
def flag(arm,f,s=1.):
 # flat in the wind behind the car. The cup sticks at the root, one hand on the handle, everything behind it flaps
 a=tau*(f-1)/24;w=lambda ph:sin(a-ph);pose(arm,**dict(S0,body=(74+7*w(1.0)*s,5*sin(a*1-.4)*s,0),at=(0,0,0),spine=(4*w(1.4)*s,0,0),chest=(-8+6*w(.6)*s,0,0),head=(-44+5*w(.2)*s,6*w(2)*s,0),
  th=((-.20,.12+.30*w(1.9)*s,-.95),(.20,.12+.30*w(2.5)*s,-.95)),ca=((-.08,.30+.42*w(2.9)*s,-.92),(.08,.30+.42*w(3.5)*s,-.92)),foot=((46+16*w(3.6)*s,0,0),(46+16*w(4.2)*s,0,0))))
 h=V((0,.60,.10+.025*w(0)*s));upd();c=arm.pose.bones['chest'];m=(arm.pose.bones['upperarm.R'].head+arm.pose.bones['upperarm.L'].head)/2;p=arm.pose.bones['pelvis'];p.location+=p.bone.matrix_local.to_3x3().transposed()@(h+V((0,.47,.05+.05*w(.5)*s))-m);upd()
 d=(-h).normalized();e=grab(arm,'L',h+V((.012,0,0)),(1,.2,-.2));stick(arm,d);grab(arm,'R',h+V((-.40,.09,-.02+.03*w(.4)*s)),(-1,.2,-.2));world_turn(arm,'hand.R',WING@HEROM);load_on(arm,-10+5*w(1.2)*s,5*w(1.7)*s,RIDE_K);return e
def blend(arm,A,B,u):
 # between two finished poses, bone by bone in the world
 A();upd();M={p.name:p.matrix.copy() for p in arm.pose.bones};B();upd();N={}
 for p in arm.pose.bones:
  l0,q0,s0=M[p.name].decompose();l1,q1,s1=p.matrix.decompose();N[p.name]=Matrix.LocRotScale(l0.lerp(l1,u),q0.slerp(q1 if q0.dot(q1)>=0 else -q1,u),s0.lerp(s1,u))
 # lengths stay right: only the hips move freely, everything else hangs on its parent
 for p in arm.pose.bones:p.matrix_basis=I4.copy()
 upd();todo=[p for p in arm.pose.bones if not p.parent]
 while todo:
  p=todo.pop(0);todo+=list(p.children);r=p.bone.matrix_local;l=p.parent.bone.matrix_local.inverted()@r if p.parent else r;P=p.parent.matrix if p.parent else I4
  if p.name in('pelvis','board','root'):m=l.inverted()@P.inverted()@N[p.name];p.location,p.rotation_quaternion,p.scale=m.decompose()
  else:p.rotation_quaternion=((P@l).to_quaternion().inverted()@N[p.name].to_quaternion())
  upd()
def crouch(arm,u,k=1,up=0):
 # u: how deep. Arms swing back
 pose(arm,**dict(S0,body=(10+26*u,0,0),chest=(6+8*u,0,0),head=(-10-24*u,0,0),th=((-.24,-.10-.80*u,-.96+.42*u),(.24,-.10-.80*u,-.96+.42*u)),ca=((-.06,.12+.70*u,-.98+.32*u),(.06,.12+.70*u,-.98+.32*u))));ground(arm,up);grab(arm,'R',(-.62,.05+.30*u,.86),(-.5,1,0));thumb_up(arm,-30*u,-20,10);grab(arm,'L',(.52,.05+.25*u,.80),(.6,1,0));stick(arm,(.3,.4*u,1));load_on(arm,4-10*u,0,k)
def leap(arm,k=.85,up=.30):
 # in the air: everything forward
 pose(arm,**dict(S0,body=(24,0,0),chest=(4,0,0),head=(-24,0,0),th=((-.30,-.86,-.36),(.28,-.40,-.86)),ca=((-.08,.62,-.76),(.06,.86,-.45)),foot=((20,0,0),(40,0,0))));p=arm.pose.bones['pelvis'];p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,0,up));upd();grab(arm,'R',(-.56,-.62,1.52+up),(-1,.2,-.6));thumb_up(arm,-14,-8,-20);grab(arm,'L',(.30,-.62,1.46+up),(1,.2,-.6));stick(arm,(0,-1,.35));load_on(arm,-12,0,k)
def h_jump(end,land):
 # frames 1 to 8 on the ground, 9 to land in the air. The game carries the root to the place meanwhile
 def fn(arm,f):
  t=f-1
  if t<=5:blend(arm,lambda:h_wave(arm,1),lambda:crouch(arm,1),smoothstep(0,5,t))
  elif t<=10:blend(arm,lambda:crouch(arm,1),lambda:leap(arm),smoothstep(5,10,t))
  elif t<=land-1:blend(arm,lambda:leap(arm),lambda:end(arm,1),smoothstep(11,land-1,t)**1.4)
  else:
   end(arm,1);q=t-land+1;e=sin(q*1.25)*exp(-q*.38);p=arm.pose.bones['pelvis']
   if end is h_ride_a:p.location.y+=0;p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,0,.045*e));upd();hold_at_cup(arm,(.46,-.12,.09),(.02,0,-1),(.9,.4,.1));load_on(arm,2-14*e,0,RIDE_K*(1-.10*e))
   else:load_on(arm,-10-16*e,0,RIDE_K*(1-.06*e))
   if f>=LANDS[end.__name__]+12:end(arm,1)
 return fn
LANDS={'h_ride_a':20,'flag':19}
BOW=dict(S0,body=(46,0,0),at=(0,.10,0),chest=(14,0,0),head=(-12,0,0),th=((-.20,.18,-.96),(.22,-.30,-.93)),ca=((-.05,.10,-.99),(.05,-.06,-.99)),foot=((-4,0,-16),(-4,0,14)))
def h_thanks(arm,f):
 # hops off on frame 12, bows so low that the luggage nearly wins, and the driver gets five stars
 t=f-1
 def stand(arm,z=0):pose(arm,**dict(S0,body=(-3,0,0),head=(-6,0,0)));ground(arm);grab(arm,'R',(-.62,-.40,1.12),(-.6,.4,-1));thumb_up(arm,0,-6,6);grab(arm,'L',(.46,-.28,1.0),(.5,.5,-1));stick(arm,(.12,-.1,1));load_on(arm,2)
 def bow(arm):pose(arm,**BOW);ground(arm);grab(arm,'R',(-.62,.34,.96),(-.5,.5,1));thumb_up(arm,36,-20,40);grab(arm,'L',(.16,-.50,.80),(1,0,-.4));stick(arm,(.7,-.35,.3));load_on(arm,7)
 if t<=3:h_ride_a(arm,1)
 elif t<=7:blend(arm,lambda:h_ride_a(arm,1),lambda:leap(arm,.8,.10),smoothstep(3,7,t))
 elif t<=11:blend(arm,lambda:leap(arm,.8,.10),lambda:crouch(arm,.8),smoothstep(7,11,t))
 elif t<=18:blend(arm,lambda:crouch(arm,.8),lambda:stand(arm),smoothstep(12,18,t))
 elif t<=27:blend(arm,lambda:stand(arm),lambda:bow(arm),smoothstep(19,27,t))
 elif t<=34:bow(arm);load_on(arm,7+7*sin((t-27)*.9)*exp(-(t-27)*.16))
 elif t<=43:blend(arm,lambda:bow(arm),lambda:stand(arm),smoothstep(34,43,t))
 else:
  e=sin((t-43)*.95)*exp(-(t-43)*.20);stand(arm);u=1-smoothstep(54,60,t);grab(arm,'R',(-.62-.06*u,-.40-.22*u,1.12+.16*u+.06*e),(-.6,.4,-1));thumb_up(arm,-8*u+10*e,-6,-10*u+6)
def h_attack(arm,f):
 # PLOP on frame 13. Then it won't come off. It comes off on frame 34, and he nearly goes with it
 t=f-1;P=V((.10,-.98,1.12));pull=ease([(0,0),(12,0),(16,.35),(20,.15),(24,.75),(27,.45),(32,1),(33,1),(34,0)],t);sh=.02*sin(t*2.6)*(14<t<33)
 A=dict(S0,body=(4,0,14),chest=(4,0,16),head=(-8,0,-18));B_=dict(S0,body=(20,0,-12),at=(0,-.12,0),chest=(12,0,-16),head=(-22,0,14),th=((-.22,.30,-.93),(.22,-.62,-.75)),ca=((-.06,.36,-.93),(.05,.34,-.94)),foot=((26,0,-14),(0,0,10)))
 C_=dict(S0,body=(-26,0,0),at=(0,.16,0),chest=(-12,0,0),head=(14,0,8),th=((-.26,-.62,-.74),(.26,-.80,-.54)),ca=((-.05,-.10,-.99),(.05,-.40,-.91)),foot=((-16,0,-10),(-30,0,10)));E_=dict(S0,body=(-22,0,0),at=(0,.24,0),chest=(-10,0,0),head=(-20,0,0),th=((-.30,-.70,-.64),(.30,-.20,-.93)),ca=((-.05,-.30,-.95),(.08,.30,-.95)),foot=((-34,0,-8),(0,0,14)))
 q=keyed(t,(0,A),(7,dict(A,body=(-8,0,26),chest=(-4,0,24))),(12,B_),(14,B_));
 if t>14:
  q={k:tuple(tuple(x+(y-x)*pull for x,y in zip(a,b)) if isinstance(a,tuple) else a+(b-a)*pull for a,b in zip(B_[k],C_[k])) for k in B_}
  if t>=33:q=keyed(t,(33,C_),(37,E_),(41,E_),(49,A))
 pose(arm,**q);ground(arm,.05*max(0,sin(pi*(t-33)/5)) if 33<t<38 else 0)
 if t<8:u=smoothstep(0,7,t);grab(arm,'L',V((.46,-.28,1.02)).lerp(V((.50,.10,1.52)),u),(.8,.5,-.4));stick(arm,V((.12,-.1,1)).lerp(V((.2,.35,.9)),u));grab(arm,'R',(-.66,-.34,1.08),(-.4,.4,-1));thumb_up(arm,0,-6,8)
 elif t<12:u=smoothstep(7,12,t);h=V((.50,.10,1.52)).lerp(P+V((0,CUP,0)),u);grab(arm,'L',h,(.8,.3,-.6));stick(arm,V((.2,.35,.9)).lerp(V((0,-1,0)),u));grab(arm,'R',V((-.66,-.34,1.08)).lerp(V((-.62,.05,1.02)),u),(-.4,.4,-1));thumb_up(arm,0,-6,20*u)
 elif t<33:
  # both hands on the handle, foot against the wall
  s=.05*pull;d=V((sh,-1,.10*pull)).normalized();h=P-d*(CUP+s);grab(arm,'L',h,(.8,.3,-.8));stick(arm,d);w=smoothstep(13,17,t);grab(arm,'R',V((-.62,.05,1.02)).lerp(h+V((-.10,.10,.05)),w),(-.8,.3,-.6));world_turn(arm,'hand.R',E3(-10*w,-10*w,-40*w+20*(1-w))@HEROM)
 else:
  u=smoothstep(33,37,t);v=smoothstep(41,49,t);h=(P+V((0,CUP+.05,0))).lerp(V((.52,.02,1.62)),u).lerp(V((.46,-.28,1.02)),v);grab(arm,'L',h,(.8,.4,-.5));stick(arm,V((0,-1,.1)).lerp(V((.3,-.2,1)),u).lerp(V((.12,-.1,1)),v));grab(arm,'R',(P+V((-.10,CUP+.15,.05))).lerp(V((-.72,-.10,1.40)),u).lerp(V((-.66,-.34,1.08)),v),(-.4,.4,-1));thumb_up(arm,0,-6-20*u*(1-v),8)
 load_on(arm,2+10*pull*(t<33)+(12*sin((t-33)*.7)*exp(-(t-33)*.18) if t>=33 else 0),3*sin(t*.5))
def h_hit(arm,f):
 # keeps running. The luggage has its own opinion
 t=f-1;h_run(arm,f);d=ease([(0,0),(2,1),(4,-.7),(6,.4),(8,-.15),(9,0)],t);upd();p=arm.pose.bones['chest'];world_turn(arm,'chest',E3(-14*d,6*d,0)@(p.matrix.to_3x3().normalized()@p.bone.matrix_local.to_3x3().transposed()));grab(arm,'R',(-.74,-.30+.10*d,1.16+.14*max(d,0)),(-.3,.3,-1));thumb_up(arm,-20*d,-6+20*d,8);load_on(arm,3-20*d,11*d,1-.05*d,.03*max(0,d))
TENT=(38,44)     # the tent is there from the first of these frames, and fully open on the second
def h_off(arm,f):
 # thrown off: two somersaults, lands on frame 22, slides on his belly, and then the tent decides that this is the place
 t=f-1;S1=dict(S0,ua=((-.9,-.1,.2),(.9,-.1,.2)),fa=((-.8,-.3,.4),(.8,-.3,.4)),th=((-.35,-.30,-.88),(.40,.10,-.90)),ca=((-.10,.40,-.90),(.10,.50,-.85)))
 TUCK=dict(S1,th=((-.30,-.85,-.40),(.35,-.70,-.60)),ca=((-.10,.70,-.70),(.10,.85,-.50)),head=(20,0,0),chest=(16,0,0));LIE=dict(S0,body=(88,0,0),head=(-56,0,12),chest=(-3,0,0),th=((-.32,.02,-.93),(.36,.02,-.93)),ca=((-.20,.06,-.97),(.22,.04,-.97)),foot=((62,0,-24),(62,0,24)))
 q=keyed(t,(0,S1),(5,TUCK),(15,TUCK),(20,LIE),(70,LIE));spin=88+720 if t>=21 else (88+720)*(.12*t/21+.88*smoothstep(0,21,t));k=ease([(0,.62),(6,1),(24,1),(30,.95),(33,1.12),(38,.02),(70,.02)],t);z=ease([(0,.0),(9,1.05),(14,.95),(21,0)],t) if t<21 else .13*max(0,sin(pi*(t-21)/6)) if t<27 else 0
 w=sin(t*1.9)*smoothstep(46,50,t)*(1-smoothstep(58,64,t));pose(arm,**dict(q,body=(spin%360,0,14*sin(t*.3)*(t<21)),foot=((q['foot'][0][0]+20*w,0,q['foot'][0][2]),(q['foot'][1][0]-20*w,0,q['foot'][1][2]))));ground(arm,z);p=arm.pose.bones['pelvis']
 # lies so that boot, flip-flop and thumb stay outside the tent. Slides on while he brakes
 y=ease([(0,0),(21,-.10),(34,-.62),(70,-.62)],t);p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,y+(.0 if t<21 else 0),0));upd()
 u=smoothstep(17,22,t);H_=arm.pose.bones['chest'].head.copy()
 if t<21:thumb_up(arm,40*sin(t*.6),t*22,0)
 else:
  # the thumb comes up again. He's fine, and he still needs a ride
  g=smoothstep(47,54,t);m=(1-.35*sin((t-54)*.9)*exp(-(t-54)*.18)) if t>54 else 1;grab(arm,'R',H_+V((-.52,-.42,.10)).lerp(V((-.62,-.66,.34*m)),g),(-.8,.2,.6));world_turn(arm,'hand.R',E3(0,0,0).lerp(E3(0,0,0),0)@E3(-84*(1-g),0,-10)@HEROM);grab(arm,'L',H_+V((.55,-.35,.02)),(.8,.2,.6));stick(arm,(.7,-.7,.06))
 if t>=14:   # now that the arms are out of the way he lies flat
  p=arm.pose.bones['pelvis'];a=p.location.copy();ground(arm,z-.01);p.location=a.lerp(p.location,smoothstep(14,20,t));upd()
 load_on(arm,-12*sin(t*.7)*(t<24),10*sin(t*.5)*(t<24),k)
def kept(clip_):
 # a clip of the crowd with the luggage on his back instead of a board in his hand
 def fn(arm,f):base(arm,clip_,f);load_on(arm,2)
 return fn
HITCH={'Hitch_Run':(19,h_run),'Hitch_Wave':(49,h_wave),'Hitch_Jump_A':(33,h_jump(h_ride_a,20)),'Hitch_Jump_B':(31,h_jump(flag,19)),'Hitch_Ride_A':(61,h_ride_a),'Hitch_Ride_B':(25,flag),'Hitch_Thanks':(61,h_thanks),'Hitch_Attack':(50,h_attack),'Hitch_Hit':(10,h_hit),'Hitch_Off':(71,h_off),'Hitch_Idle':(67,kept('Idle')),'Hitch_Cheer':(37,kept('Cheer')),'Hitch_Slide':(25,kept('Slide')),'Hitch_GetUp':(19,kept('GetUp'))}
LOOPED=('Hitch_Run','Hitch_Wave','Hitch_Ride_A','Hitch_Ride_B','Hitch_Idle')
