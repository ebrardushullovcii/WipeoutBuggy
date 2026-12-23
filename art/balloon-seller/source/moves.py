# The seller's own moves, 30 fps, on the crowd's 21 bones. The helpers (pose, grab, ground ...) come from ../../new-enemies/source/moves.py
# In the air the bone board leads: it carries the bunch, his hands are on the two bundles of string, and he hangs below.
exec(compile(open(NE+'/moves.py').read(),'ne_moves.py','exec'))
def moves_ready():
 # a light body that measures where the ground is
 global FEET
 if FEET is None:b=B();clothes(b,2,'coast');FEET=b.make('feet',None,rig=ARM);FEET.hide_viewport=False;FEET.hide_set(False)
def dirn(a,x):a=radians(a);return (x,-sin(a),-cos(a))      # a limb that points down and a degrees to the front
def soft(arm,w,fn):
 # goes over from the pose underneath into what fn does with the arms, w from 0 to 1, so nothing jumps
 upd();A={p.name:p.rotation_quaternion.copy() for p in arm.pose.bones};fn()
 for p in arm.pose.bones:
  a,b=A[p.name],p.rotation_quaternion.copy()
  if a.dot(b)<0:b.negate()
  p.rotation_quaternion=a.slerp(b,w)
 upd()
def bunch(arm,p,r):
 # the bunch: the point between his hands to p, turned by r. Gives back where the two bundles of string end, right and left
 M=Matrix.Translation(V(p))@E3(*r).to_4x4()@Matrix.Translation(-MID);set_world(arm,{'board':M@arm.pose.bones['board'].bone.matrix_local});return M@GRIP_R,M@GRIP
UP=V((0,-.085,1.835))
OUT_=((-1,.55,-.25),(1,.55,-.25))       # where the elbows go
def legs(p,a=30,b=34,c=62,k=30,spread=.15):
 # pedalling through the air. p: angle of the right pedal
 th=[];ca=[];ft=[]
 for s,q in((-1,p),(1,p+pi)):h=a+b*cos(q);th.append(dirn(h,s*spread));ca.append(dirn(h-c-k*sin(q),s*spread*.5));ft.append((26+14*sin(q+1),0,s*12))
 return dict(th=tuple(th),ca=tuple(ca),foot=tuple(ft))
def flying(t):
 # everything about frame t of the flight, so that the other clips can start and end in it
 a=tau*t/60;w=sin(a)
 return dict(p=UP+V((.055*w,.030*cos(a),.020*cos(2*a))),r=(2.5*cos(a),4.5*sin(a-.5),5*sin(a)),body=(-4+3*cos(a-.7),-5*sin(a-1.0),4*sin(a-.8)),at=(-.075*sin(a-1.0),.03+.03*cos(a-.9),.055+.018*cos(2*a-.6)),spine=(0,-2*w,0),chest=(-2,-3*w,0),head=(15+5*cos(2*a),3*w,20*sin(a+.5)),**legs(tau*3*t/60))
def hang(arm,k,hands=(1,1),free=None):
 # k: like flying(). hands: how firmly each hand holds its strings. free: where a hand is that let go
 k=dict(k);p,r=k.pop('p'),k.pop('r');pose(arm,**k);ends=bunch(arm,p,r)
 for i,sd in enumerate('RL'):
  tg=ends[i] if hands[i]>=1 else V(free[i]).lerp(ends[i],hands[i]);grab(arm,sd,tg,OUT_[i])
  h=arm.pose.bones['hand.'+sd];q=(h.matrix.to_3x3().normalized()@h.bone.matrix_local.to_3x3().transposed()).to_quaternion()
def f_run(arm,f):
 # pulled down to the road: short quick steps on tiptoe, still hanging on. He would like to go up again
 t=f-1;a=tau*t/12;K=dict(flying(0),r=(-7+3*sin(2*a),3*sin(a),3*sin(a)),body=(9,3*sin(a),5*sin(a)),head=(2+3*cos(2*a),0,-4*sin(a)),**legs(a,16,42,44,36,.10));p=UP+V((.02*sin(a),-.02,-.045+.035*cos(2*a+.6)));r=K.pop('r');K.pop('p');K['at']=(0,.05,0)
 pose(arm,**K);ground(arm,.05*max(0,cos(2*a+.6)));e=bunch(arm,p,r);[grab(arm,sd,e[i],OUT_[i]) for i,sd in enumerate('RL')]
def f_fly(arm,f):hang(arm,flying(f-1))
def mixk(a,b,u):
 m=lambda x,y:tuple(m(i,j) for i,j in zip(x,y)) if isinstance(x,(tuple,list,V)) else x+(y-x)*u
 return {k:m(tuple(a[k]) if isinstance(a[k],V) else a[k],tuple(b[k]) if isinstance(b[k],V) else b[k]) for k in a}
def f_pop(arm,f):
 # POP. A jolt, he drops 35 cm, and looks up to count what is left
 t=f-1;A=flying(0);d=ease([(0,0),(3,1),(8,.55),(13,.75),(24,0)],t);j=ease([(0,0),(2,1),(5,-.6),(8,.3),(12,0)],t);l=ease([(0,0),(5,1),(16,1),(24,0)],t);u=smoothstep(0,3,t)*(1-smoothstep(12,24,t))
 B_=dict(A,body=(-8,0,0),chest=(-6,0,0),head=(-24,8,-10),**legs(.4,42,46,50,26,.30));K=mixk(A,B_,u);K['head']=tuple(x+(y-x)*l for x,y in zip(A['head'],(-26,9*sin(t*.6),-14)))
 K['p']=tuple(V(K['p'])+V((.03*j,0,-.35*d)));K['at']=tuple(V(K['at'])+V((-.03*j,.02*j,-.35*d-.03*j+.085*u)));K['r']=(A['r'][0]+9*j,A['r'][1]-10*j,A['r'][2]+8*j);hang(arm,K)
def one_left(t):
 # one balloon. It hangs above his right hand, and so does he. The other hand holds the hat
 a=tau*t/60;w=sin(a);G=V((-.235+.03*w,-.115,1.905));r=(3*cos(a),2+6*sin(a-.4),-8+10*sin(a));R3=E3(*r);p=G-R3@(GRIP_R-MID)
 return dict(p=tuple(p),r=r,body=(-3+4*cos(a-.6),13+6*sin(a-1.1),14*sin(a-.5)),at=(.065-.07*sin(a-1.1),.045,.040+.012*cos(2*a)),spine=(0,-3,0),chest=(-2,-6-3*w,0),head=(-10+7*cos(a),-13,-8+16*sin(a+.4)),**legs(tau*2*t/60+.5,24,30,42,24,.24))
def hat_hold(arm):h=arm.pose.bones['head'];return h.matrix@h.bone.matrix_local.inverted()@V((.365,-.150,1.700))
def f_one(arm,f,k=None,w=1):
 k=k or one_left(f-1);kk={q:v for q,v in k.items() if q not in('p','r')};pose(arm,**kk);e=bunch(arm,k['p'],k['r']);grab(arm,'R',e[0],OUT_[0]);grab(arm,'L',hat_hold(arm),(1,.35,-.5))
def f_last(arm,f):
 # the last but one is gone: his left hand is empty. He swings over to the other side and grabs his hat. Ends on frame 1 of Float_One
 t=f-1;u=ease([(0,0),(3,.10),(16,1.12),(22,.95),(30,1)],t);j=ease([(0,0),(3,1),(8,-.4),(13,.15),(18,0)],t);d=ease([(0,0),(4,1),(11,.4),(17,.7),(30,0)],t);A,B_=flying(0),one_left(0);K=mixk(A,B_,u)
 K['p']=tuple(V(K['p'])+V((0,0,-.30*d)));K['at']=tuple(V(K['at'])+V((0,.02*j,-.30*d)));K['r']=tuple(x+y for x,y in zip(K['r'],(6*j,-9*j,6*j)));L=legs(tau*2*t/30+0,34,42,44,28,.30);q=sin(pi*t/30)
 for n in('th','ca','foot'):K[n]=tuple(tuple(x+(y-x)*q for x,y in zip(a,b)) for a,b in zip(K[n],L[n]))
 kk={x:v for x,v in K.items() if x not in('p','r')};pose(arm,**kk);e=bunch(arm,K['p'],K['r']);grab(arm,'R',e[0],OUT_[0]);h=hat_hold(arm)
 tg=way(t,(0,e[1]),(3,e[1]),(9,V((.70,-.30,1.52-.3*d))),(15,V((.66,-.10,1.95-.3*d))),(22,h),(30,h));grab(arm,'L',tg,OUT_[1] if t<4 else (1,.35,-.5))
def way(t,*K):
 # a smooth path through points at given times
 return V(ease([(k[0],*k[1]) for k in K],t))
KICK=dict(hit=17)
def f_kick(arm,f):
 # swings back, swings forward, and both shoes hit the tank on frame 17
 t=f-1;A=flying(0);st=lambda h,c,s=.13,ft=20:dict(th=(dirn(h,-s),dirn(h,s)),ca=(dirn(c,-s*.6),dirn(c,s*.6)),foot=((ft,0,-8),(ft,0,8)))
 Bk=dict(A,p=UP+V((0,-.03,0)),r=(-9,0,0),body=(24,0,0),at=(0,.26,.10),spine=(4,0,0),chest=(6,0,0),head=(-20,0,0),**st(-22,-98,ft=50));Tk=dict(Bk,body=(-6,0,0),at=(0,.08,.10),head=(6,0,0),chest=(0,0,0),r=(4,0,0),**st(66,-10,ft=10))
 Ht=dict(A,p=UP+V((0,.05,0)),r=(12,0,0),body=(-34,0,0),at=(0,-.14,.17),spine=(-4,0,0),chest=(-4,0,0),head=(30,0,0),**st(68,72,.11,-14));Rb=dict(A,p=UP,r=(3,0,0),body=(-14,0,0),at=(0,.12,.08),head=(4,0,0),**st(58,-20,.24,20))
 K=[(0,A),(8,Bk),(11,Bk),(14,Tk),(16,Ht),(19,Ht),(26,Rb),(40,A)]
 for (a,p),(b,q) in zip(K,K[1:]):
  if t<=b:hang(arm,mixk(p,q,smoothstep(a,b,t)));return
def hat_to(arm,M):set_world(arm,{'board':M@HAT.inverted()@arm.pose.bones['board'].bone.matrix_local})       # puts the loose hat somewhere
def on_head(arm):h=arm.pose.bones['head'];return h.matrix@h.bone.matrix_local.inverted()@HAT
FALL=dict(body=(-10,0,0),at=(0,0,.10),spine=(-4,0,0),chest=(-6,0,0),head=(20,0,0))
def falling(t):
 a=tau*t/15;w=sin(a);u=lambda s,q:((s*(.66+.10*cos(q)),-.12+.30*sin(q),.68+.12*cos(q)));f_=lambda s,q:((s*(.30+.25*cos(q+.8)),-.20+.35*sin(q+.8),.86))
 return dict(FALL,body=(-10+4*w,6*w,0),head=(20+5*w,-6*w,0),ua=(u(-1,2*a),u(1,2*a+2.2)),fa=(f_(-1,2*a),f_(1,2*a+2.2)),**legs(2*a,38,44,66,36,.24))
def f_fall(arm,f):
 # nothing left to hold on to. The hat falls a little slower than he does
 t=f-1;a=tau*t/15;pose(arm,**falling(t));hat_to(arm,Matrix.Translation((0,.02,.27+.035*sin(a)))@on_head(arm)@T(r=(9*sin(a+1),8*cos(a),0)))
LAND=dict(seat=5,hat=47)
def f_land(arm,f):
 # lands on his seat on frame 5, bounces once, and sits there. Then the hat comes down like a leaf and is back on his head on frame 47. Phew. He shrugs: sold out
 t=f-1;S0=dict(body=(-12,0,0),at=(0,.10,0),spine=(2,0,0),chest=(4,0,0),head=(4,0,0),ua=((-.60,.42,-.68),(.60,.42,-.68)),fa=((-.30,.10,-.95),(.30,.10,-.95)),th=((-.40,-.90,.05),(.40,-.90,.05)),ca=((-.16,-.94,-.30),(.16,-.94,-.30)),foot=((-46,0,-20),(-46,0,20)))
 A=dict(falling(0),**{});SQ=dict(S0,body=(4,0,0),spine=(12,0,0),chest=(16,0,0),head=(16,0,0),th=((-.44,-.80,.40),(.44,-.80,.40)),ca=((-.18,-.86,-.45),(.18,-.86,-.45)))
 AI=dict(S0,body=(-14,0,0),head=(-6,0,0),th=((-.40,-.80,.45),(.40,-.80,.45)),ca=((-.16,-.95,.25),(.16,-.95,.25)));DZ=dict(S0);LU=dict(S0,head=(-26,0,0),chest=(-4,0,0));HT=dict(S0,head=(17,0,0),chest=(9,0,0),spine=(5,0,0))
 SH=dict(S0,head=(0,12,0),chest=(0,0,0),ua=((-.70,-.18,-.62),(.70,-.18,-.62)),fa=((-.62,-.50,.60),(.62,-.50,.60)));SG=dict(S0,body=(-4,0,0),spine=(9,0,0),chest=(13,0,0),head=(20,0,6),ua=((-.52,-.10,-.85),(.52,-.10,-.85)),fa=((.10,-.80,-.55),(-.10,-.80,-.55)))
 k=keyed(t,(0,A),(4,SQ),(8,AI),(12,SQ),(17,DZ),(30,LU),(44,LU),(47,HT),(52,S0),(58,SH),(68,SH),(76,SG),(84,SG));w=smoothstep(14,18,t)*(1-smoothstep(26,32,t));q=sin(t*.55)
 k=dict(k,head=(k['head'][0],k['head'][1]+12*q*w,k['head'][2]+10*cos(t*.55)*w),body=(k['body'][0],k['body'][1]+4*q*w,k['body'][2]));pose(arm,**k)
 on=max(smoothstep(1,4,t)*(1-smoothstep(52,57,t)),smoothstep(70,76,t))
 h=.55*(1-t/4) if t<4 else .17*max(0,sin(pi*(t-4)/8)) if t<12 else 0;ground(arm,h);soft(arm,on,lambda:[grab(arm,sd,(s*(.50+.02*(t>60)),.02-.10*(t>60),.085+h),(s*.8,.6,.3)) for sd,s in(('R',-1),('L',1))])
 HD=on_head(arm);e=min(1,t/46);z=.27+1.05*sin(pi*min(1,(t/46)**.62))*(1-e)**.35 if t<46 else 0;z=ease([(0,.27),(12,1.05),(20,1.02),(46,0)],t) if t<46 else 0
 sw_=sin((t-12)*tau/17)*smoothstep(8,16,t)*(1-smoothstep(38,46,t));kn=.06*max(0,sin(pi*(t-46)/5)) if 46<t<51 else 0
 hat_to(arm,Matrix.Translation(V((.34*sw_,.10*sw_*0,z+kn)))@HD@T(r=(6*(1-e),26*sw_,40*(1-e))))
MOVES={'Float_Fly':(61,f_fly),'Float_Run':(13,f_run),'Float_Pop':(25,f_pop),'Float_Last':(31,f_last),'Float_One':(61,f_one),'Float_Kick':(41,f_kick),'Float_Fall':(16,f_fall),'Float_Land':(85,f_land)}
LOOPED=('Float_Fly','Float_Run','Float_One','Float_Fall')
