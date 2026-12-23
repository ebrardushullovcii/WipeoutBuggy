# The mum's own moves, 30 fps, on the crowd's 21 bones. The helpers (pose, grab, held, ground ...) come from ../../new-enemies/source/moves.py
exec(compile(open(NE+'/moves.py').read(),'ne_moves.py','exec'))
def moves_ready():
 # a light body that measures where the ground is
 global FEET
 if FEET is None:b=B();feet(b,2,'coast');FEET=one('feet',[body(2,'coast'),b.make('g',None,rig=ARM)]);FEET.hide_viewport=False;FEET.hide_set(False)
GR_L=V((.415,-.300,1.0))
def turn_hand(arm,sd,w,r=(0,0,0)):
 # turns the hand towards a direction in the world, w from 0 to 1, so that what it holds stays level
 if w<=0:return
 p=arm.pose.bones['hand.'+sd];upd();q=(p.matrix.to_3x3().normalized()@p.bone.matrix_local.to_3x3().transposed()).to_quaternion();world_turn(arm,'hand.'+sd,q.slerp(E3(*r).to_quaternion(),w).to_matrix())
READY=dict(body=(3,0,0),at=(0,0,0),spine=(1,0,0),chest=(3,0,0),head=(-3,0,0),ua=((-.62,-.28,-.60),(.52,.02,-.84)),fa=((-.34,-.62,.70),(.30,-.80,-.28)),th=((-.24,-.06,-.96),(.24,-.06,-.96)),ca=((-.06,.08,-.99),(.06,.08,-.99)),foot=((0,0,-14),(0,0,14)))
def m_run(arm,f):
 # quick small steps, two in 12 frames. The tissue is already out: wait! WAIT!
 a=tau*(f-1)/12;q=sin(a);l,r=max(0,q),max(0,-q);w=sin(a*1);b2=abs(cos(a))
 pose(arm,(9,3.5*q,7*q),(0,0,0),(2,0,-3*q),(3,0,-7*q),(-9,-3*q,6*q),ua=((-.66,-.44-.12*q,-.30),(.60,-.02+.10*q,-.80)),fa=((-.30+.16*q,-.52,.82),(.34,-.80+.10*q,-.02)),hand=((-6,22*q,0),(0,0,0)),
  th=((-.17,-.78*r+.40*l-.03,-.88+.25*r),(.17,-.78*l+.40*r-.03,-.88+.25*l)),ca=((-.06,.46*r+.80*l+.04,-.86+.25*l),(.06,.46*l+.80*r+.04,-.86+.25*r)),foot=((38*l-10*r,0,-10),(38*r-10*l,0,10)))
 ground(arm,.050*b2);held(arm,(0,0,.030*cos(2*a-.9)),(5*q+4,3*sin(2*a),4*q))
def m_hit(arm,f):
 # a small hit while she runs: the hat nods over her eyes and the bag jumps. As long as one loop of the run
 t=f-1;m_run(arm,(f-1)%12+1);d=ease([(0,0),(2,1),(5,-.45),(8,.2),(12,0)],t)
 for n,v in(('chest',(-12*d,6*d,0)),('head',(26*d,-8*d,0))):p=arm.pose.bones[n];m=p.bone.matrix_local.to_3x3();p.rotation_quaternion=p.rotation_quaternion@(m.transposed()@E3(*v)@m).to_quaternion()
 upd();a=tau*(f-1)/12;q=sin(a);held(arm,(0,0,.030*cos(2*a-.9)+.10*max(0,d)),(5*q+4-16*d,3*sin(2*a)+10*d,4*q))
def at_front(p,q,u):return V(p).lerp(V(q),u)
def way(t,*K):
 # a smooth path through points at given times
 return V(ease([(k[0],*k[1]) for k in K],t))
def soft(arm,w,fn):
 # goes over from the pose underneath into what fn does with the arms, w from 0 to 1, so nothing jumps
 upd();A={p.name:p.rotation_quaternion.copy() for p in arm.pose.bones};fn()
 for p in arm.pose.bones:
  a,b=A[p.name],p.rotation_quaternion.copy()
  if a.dot(b)<0:b.negate()
  p.rotation_quaternion=a.slerp(b,w)
 upd()
def ends(t,n,a=6,b=6):return smoothstep(0,a,t)*(1-smoothstep(n-b,n,t))
DRESS=dict(appear=12,clap=34)
def m_dress(arm,f):
 # dives into the bag, holds it up like a trophy, and claps it onto whoever stands in front of her. Then two pats, there there
 t=f-1
 G=dict(READY,body=(12,0,16),chest=(14,4,16),head=(10,0,12),spine=(4,0,6),th=((-.24,-.22,-.94),(.24,-.22,-.94)),ca=((-.06,.30,-.94),(.06,.30,-.94)))
 U=dict(READY,body=(-3,0,-8),chest=(-5,0,-8),head=(-6,-6,-18),th=((-.26,-.02,-.96),(.26,-.02,-.96)),ca=((-.06,.04,-.99),(.06,.04,-.99)))
 C=dict(READY,body=(17,0,4),at=(0,-.06,0),chest=(14,0,8),head=(-6,0,-4),spine=(4,0,2),th=((-.24,-.34,-.90),(.26,.10,-.95)),ca=((-.06,.44,-.90),(.08,.34,-.92)))
 pose(arm,**keyed(t,(0,READY),(8,G),(12,G),(20,U),(26,U),(33,C),(39,C),(44,READY)));ground(arm)
 lh=way(t,(0,(.46,-.27,.96)),(8,(.26,-.52,.98)),(13,(.27,-.50,.97)),(21,(.50,-.24,.96)),(44,(.46,-.27,.96)));soft(arm,ends(t,44),lambda:grab(arm,'L',lh,(.6,.6,-.4)));k=ease([(0,0),(8,1),(13,1),(21,0),(44,0)],t)
 held(arm,(0,0,0),(-6*k+5*sin(t*1.9)*ease([(0,0),(7,0),(9,1),(12,1),(15,0),(44,0)],t),6*sin(t*1.5)*(8<t<14),-34*k))
 # the free hand
 u0=arm.pose.bones['hand.R'].head.copy();rh=way(t,(0,(-.47,-.48,1.10)),(6,(.18,-.62,1.36)),(10,(.44,-.66,1.00)),(12,(.44,-.66,1.00)),(16,(.20,-.72,1.42)),(21,(-.44,-.74,1.42)),(27,(-.42,-.72,1.46)),(30,(-.12,-.76,1.74)),(33,(.03,-.80,1.34)),(35,(.03,-.80,1.47)),(37,(.03,-.80,1.36)),(39,(.02,-.78,1.46)),(40,(.0,-.77,1.42)),(44,(-.47,-.48,1.10)))
 soft(arm,ends(t,44,5,7),lambda:(grab(arm,'R',rh,(-.8,.3,-.6)),turn_hand(arm,'R',ease([(0,0),(6,0),(11,1),(34,1),(40,.3),(44,0)],t))))
def m_spit(arm,f):
 # wets the tissue, and then the face in front of her gets it. Nobody has ever escaped this
 t=f-1;q=t-26;c=smoothstep(24,28,t)*(1-smoothstep(45,49,t));a=tau*q/7
 L=dict(READY,body=(4,0,0),chest=(8,0,0),head=(12,0,-4));N=dict(L,head=(22,0,-4),chest=(11,0,0))
 W=dict(READY,body=(16,0,4),at=(0,-.05,0),chest=(13,0,7),head=(-2,8,0),fa=((-.34,-.62,.70),(.34,-.80,.0)),th=((-.24,-.32,-.91),(.26,.10,-.95)),ca=((-.06,.42,-.90),(.08,.32,-.93)))
 pose(arm,**keyed(t,(0,READY),(8,L),(11,N),(14,L),(17,N),(20,L),(27,W),(45,W),(54,READY)));ground(arm)
 rh=way(t,(0,(-.47,-.48,1.10)),(8,(-.10,-.60,1.27)),(11,(-.07,-.58,1.22)),(14,(-.11,-.64,1.26)),(17,(-.07,-.60,1.22)),(20,(-.16,-.68,1.28)),(27,(.0,-.88,1.24)),(45,(.0,-.88,1.24)),(54,(-.47,-.48,1.10)))+V((.115*sin(a)*c,-.02*c,.095*cos(a)*c));soft(arm,ends(t,54,7,8),lambda:(grab(arm,'R',rh,(-.8,.3,-.6)),turn_hand(arm,'R',.8*c,(38,0,18*sin(a)))));held(arm,(0,0,0),(3*sin(a)*c,0,4*sin(a)*c))
def m_attack(arm,f):
 # the handbag. Winds up behind her, and hits on frame 19
 t=f-1
 A=dict(READY,body=(-2,0,46),chest=(0,0,20),head=(0,0,-46),th=((-.30,-.24,-.92),(.26,.14,-.95)),ca=((-.08,.30,-.95),(.08,.26,-.96)),ua=((-.70,-.50,.10),(.7,.3,-.5)))
 H=dict(READY,body=(12,0,-6),at=(0,-.08,0),chest=(12,0,-10),head=(-6,0,8),th=((-.28,.12,-.95),(.26,-.46,-.85)),ca=((-.08,.34,-.93),(.08,.44,-.89)),ua=((-.80,.20,-.30),(.5,-.7,0)))
 E=dict(READY,body=(10,0,-52),at=(0,-.08,0),chest=(10,0,-26),head=(0,0,34),th=((-.28,.10,-.95),(.26,-.36,-.89)),ca=((-.08,.30,-.95),(.08,.38,-.92)),ua=((-.70,.4,-.40),(0,-.8,0)))
 pose(arm,**keyed(t,(0,READY),(11,A),(13,A),(18,H),(24,E),(28,E),(40,READY)));ground(arm)
 lh=way(t,(0,(.46,-.27,.96)),(6,(.66,.02,1.02)),(12,(.56,.42,1.16)),(15,(.74,-.22,1.18)),(18,(.36,-.74,1.12)),(21,(-.10,-.76,1.14)),(25,(-.36,-.56,1.12)),(29,(-.30,-.56,1.04)),(40,(.46,-.27,.96)));soft(arm,ends(t,40,6,8),lambda:grab(arm,'L',lh,(.5,.4,-.7)))
 held(arm,(0,0,0),tuple(way(t,(0,(0,0,0)),(6,(20,0,30)),(12,(62,0,78)),(15,(-10,-50,36)),(18,(-72,0,-34)),(21,(-74,0,-92)),(25,(-58,0,-132)),(29,(-14,0,-110)),(40,(0,0,0)))))
DOWN=dict(swap=25)
BC_=V((.880,-.215,.330))+V((0,0,.335));BN=V((cos(radians(-52)),sin(radians(-52)),0));BA=Z.cross(BN)      # middle of the bag, where its label looks, and the axis it tips over
def bag_at(arm,p,ang,yaw=0):
 upd();b=arm.pose.bones['board'];set_world(arm,{'board':Matrix.Translation(V(p))@Matrix.Rotation(radians(yaw),4,'Z')@Matrix.Rotation(radians(ang),4,BA)@Matrix.Translation(-BC_)@b.bone.matrix_local})
def m_down(arm,f):
 # beaten: she sits down hard, the bag goes up, and on frame 25 everything in it comes down on her. Just in case. She waves the white tissue
 t=f-1
 J=dict(READY,body=(-14,0,0),at=(0,.05,0),chest=(-12,0,0),head=(-10,0,0),ua=((-.86,-.30,.30),(.80,-.34,.44)),fa=((-.60,-.40,.70),(.40,-.40,.84)),th=((-.30,-.40,-.86),(.30,-.40,-.86)),ca=((-.10,-.10,-.98),(.10,-.10,-.98)))
 SIT=dict(READY,body=(-6,0,0),at=(0,.34,0),spine=(4,0,0),chest=(6,0,0),head=(-8,0,0),ua=((-.72,-.30,-.40),(.72,-.30,-.40)),fa=((-.30,-.60,-.55),(.30,-.60,-.55)),th=((-.36,-.92,-.02),(.36,-.92,-.02)),ca=((-.10,-.90,-.40),(.10,-.90,-.40)),foot=((-58,0,-16),(-58,0,16)))
 LU=dict(SIT,head=(-24,0,0),body=(-8,0,0));SQ=dict(SIT,body=(8,0,0),spine=(12,0,0),chest=(16,0,0),head=(20,0,0),ua=((-.80,-.30,.30),(.80,-.30,.30)),fa=((-.30,-.30,.90),(.30,-.30,.90)))
 w=sin((t-28)*.52)*smoothstep(28,31,t)*(1-smoothstep(44,50,t));v=smoothstep(50,56,t)
 END=dict(SIT,head=(2,7,0),chest=(9,0,0),ua=((-.62,-.52,.10),(.60,-.20,-.70)),fa=((-.18,-.34,.92),(.05,-.90,-.30)))
 k=keyed(t,(0,READY),(5,J),(14,SIT),(18,LU),(23,LU),(28,SQ),(34,SIT),(48,SIT),(56,END),(76,END));wv=sin((t-56)*tau/10)*v
 k=dict(k,head=(k['head'][0]+5*w,k['head'][1]+11*w,k['head'][2]+8*w),body=(k['body'][0],k['body'][1]+5*w,k['body'][2]),fa=((k['fa'][0][0]+.42*wv,k['fa'][0][1],k['fa'][0][2]),k['fa'][1]))
 pose(arm,**k);ground(arm,.10*max(0,sin(pi*(t-14)/4)) if 14<t<18 else .10*sin(pi*(t-5)/9)*(5<t<14));turn_hand(arm,'R',.7*v,(0,24*wv,0))
 if t<=4:held(arm,(0,0,.02*t),(-6*t,0,0));return
 h=arm.pose.bones['head'];hd=h.matrix@h.bone.matrix_local.inverted();top=hd@HAT@V((0,0,.36))
 u=(t-4)/20
 if u<=1:p0=V((.95,-.36,.85));p1=V((.02,.27,1.98));p=p0.lerp(p1,smoothstep(0,1,u)*.5+u*.5)+Z*(4*1.15*u*(1-u));bag_at(arm,p,-24+204*smoothstep(.05,.95,u),20*u);return
 e=min(1,(t-24)/11);p1=V((.02,.27,1.98));p2=V((.98,.40,.225));p=p1.lerp(p2,e);p.z=p1.z+(p2.z-p1.z)*e*e+.55*e*(1-e);bn=.09*max(0,sin(pi*(t-35)/5)) if 35<t<40 else 0;bag_at(arm,p+Z*bn,180+90*smoothstep(0,1,e),20+30*e)
MOVES={'Mum_Run':(13,m_run),'Mum_Hit':(13,m_hit),'Mum_Dress':(45,m_dress),'Mum_Spit':(55,m_spit),'Mum_Attack':(41,m_attack),'Mum_Down':(77,m_down)}
LOOPED=('Mum_Run',)
