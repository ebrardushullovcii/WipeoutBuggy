# The sneak's own moves, 30 fps, on the crowd's 21 bones. The helpers (pose, ground, keyed ...) come from ../../new-enemies/source/moves.py
exec(compile(open(NE+'/moves.py').read(),'ne_moves.py','exec'))
def moves_ready():
 # a light body that measures where the ground is
 global FEET
 if FEET is None:FEET=body(2,'coast');FEET.name='feet';FEET.hide_viewport=False;FEET.hide_set(False);FEET.hide_render=True
PV=V((0,card.PLANE,1.0));EY=V((0,-.35,card.EYE[1]-.040))       # the height of his hands on the cardboard, and his eyes
GL=T((card.GRIP[0]+card.GRIPR[0]+.075-.415,card.PLANE-.029+.300,0))        # from the edge of a surfboard to the edge of the hole in the cardboard
def limb(arm,sd,wrist,pole):
 upd();S=arm.pose.bones['upperarm.'+sd].head.copy();a=arm.data.bones['upperarm.'+sd].length;b=arm.data.bones['forearm.'+sd].length;W_=V(wrist);d=W_-S;L=min(d.length,(a+b)*.999);w=d.normalized();x=(a*a-b*b+L*L)/(2*L);h=sqrt(max(0,a*a-x*x));q=V(pole);q=(q-w*q.dot(w)).normalized();E=S+w*x+q*h;bone_to(arm,'upperarm.'+sd,E-S);bone_to(arm,'forearm.'+sd,S+w*L-E);return max(0,d.length-L)
REACH=[(0,'')];NOW=['']
def fist(arm,sd,M,pole=None):
 # puts a fist where M (movement of the left fist from rest, or for the right one of its mirror image) says
 pole=pole or ((-.75,.25,-.75) if sd=='R' else (.75,.25,-.75));Q=M if sd=='L' else M@MX@CR.inverted();H=HL if sd=='L' else HR
 if sd=='R':Q=M@CR.inverted()
 REACH.append((limb(arm,sd,Q@H,pole),NOW[0]));world_turn(arm,'hand.'+sd,Q.to_3x3().normalized())
def hold(arm,Dm,sides='LR'):
 # both hands through the holes of the cardboard, wherever it is
 if 'L' in sides:fist(arm,'L',Dm@GL)
 if 'R' in sides:fist(arm,'R',Dm@(MX@GL@MX))
def move(d=(0,0,0),r=(0,0,0),about_=PV):c=V(about_);return Matrix.Translation(c+V(d))@E3(*r).to_4x4()@Matrix.Translation(-c)
def place(arm,Dm):b=arm.pose.bones['board'];upd();set_world(arm,{'board':Dm@b.bone.matrix_local})
def eyes(arm):upd();h=arm.pose.bones['head'];return h.matrix@h.bone.matrix_local.inverted()@EY-EY
def carry(arm,d=(0,0,0),r=(0,0,0),k=1,sides='LR'):
 # the holes stay in front of his eyes
 e=eyes(arm);Dm=move(e*k+V(d),r,(0,card.PLANE,card.EYE[1]));place(arm,Dm);hold(arm,Dm,sides);return Dm
UA=((-.60,-.20,-.70),(.60,-.20,-.70));FA=((.2,-.9,.1),(-.2,-.9,.1))
READY=dict(body=(6,0,0),at=(0,0,0),spine=(4,0,0),chest=(8,0,0),head=(-15,0,0),ua=UA,fa=FA,th=((-.16,-.34,-.92),(.16,-.34,-.92)),ca=((-.05,.40,-.91),(.05,.40,-.91)),foot=((24,0,-8),(24,0,8)))
def ready(arm):pose(arm,**READY);ground(arm)
def leg(u):
 # one leg over a step, u from 0 to 1: thigh forward, knee bent, toes down (degrees). Down on the toes, a long slide back, then the knee goes up to the chest
 a=ease([(0,34),(.46,-30),(.58,-22),(.78,84),(.90,70),(1,34)],u);k=ease([(0,16),(.12,26),(.46,24),(.62,96),(.78,112),(.92,44),(1,16)],u);f=ease([(0,34),(.12,26),(.40,46),(.52,62),(.78,38),(1,34)],u);return a,k,f
def m_run(arm,f):
 # tiptoes, knees high, like a cartoon burglar in his socks. Two steps in 20 frames
 t=(f-1)/20;a=tau*t;q=sin(a);TH,CA,FT=[],[],[]
 for s,ph in((-1,0),(1,.5)):
  h,k,g=leg((t+ph)%1);A_h=radians(h);K_=radians(h-k);TH.append((s*.13,-sin(A_h),-cos(A_h)));CA.append((s*.05,-sin(K_),-cos(K_)));FT.append((g+max(0,k-h)*.35,0,s*8))
 pose(arm,(5,3*q,3*q),(0,0,0),(5,0,-2*q),(9,-2*q,-3*q),(-17,-4*q,2*q),ua=UA,fa=FA,th=TH,ca=CA,foot=FT);ground(arm,.028*abs(sin(a+.5)))
 carry(arm,(0,0,.012*cos(2*a-.8)),(5,3.4*sin(a-.5),2.2*sin(a-.9)),.92)
def soft(arm,w,fn):
 # goes over from the pose underneath into what fn does with the arms, w from 0 to 1, so nothing jumps
 upd();A={p.name:p.rotation_quaternion.copy() for p in arm.pose.bones};fn()
 for p in arm.pose.bones:
  a,b=A[p.name],p.rotation_quaternion.copy()
  if a.dot(b)<0:b.negate()
  p.rotation_quaternion=a.slerp(b,w)
 upd()
def m_hit(arm,f):
 # something hit the tree. Trees don't say ouch. As long as one loop of the run
 t=f-1;m_run(arm,(f-1)%20+1);k=ease([(0,0),(2,1),(5,-.6),(8,.35),(12,-.12),(16,0),(20,0)],t);j=sin(t*2.6)*(1-smoothstep(2,15,t))*smoothstep(0,1,t);a=tau*(f-1)/20
 p=arm.pose.bones['head'];m=p.bone.matrix_local.to_3x3();p.rotation_quaternion=p.rotation_quaternion@(m.transposed()@E3(-10*k,0,8*j)@m).to_quaternion();carry(arm,(0,.04*k,.012*cos(2*a-.8)+.02*max(0,k)),(5-9*k,3.4*sin(a-.5)+5*j,2.2*sin(a-.9)+7*j),.92)
def m_freeze(arm,f):
 # nobody here but us trees. Holds his breath, looks around the edge on his right, sees you, and is gone again
 t=f-1;a=tau*t/90;p=ease([(0,0),(20,0),(33,1),(61,1),(65,0),(90,0)],t);lk=ease([(0,0),(33,0),(38,-1),(44,-1),(49,1),(58,1),(65,0),(90,0)],t);br=sin(3*a);tr=sin(t*2.9)*(ease([(0,.0),(65,0),(67,1),(80,.35),(90,0)],t));up=ease([(0,0),(56,0),(59,1),(61,1),(65,0),(90,0)],t)
 K=dict(READY);K.update(body=(6-3*p,-16*p,0),at=(-.15*p,0,0),spine=(4,-9*p,0),chest=(8+1.2*br,-10*p,0),head=(-15+4*up,-2*p+3*tr,20*lk+3*tr),th=((-.16-.14*p,-.34-.10*p,-.92),(.16+.30*p,-.34+.16*p,-.92)),ca=((-.05,.40+.08*p,-.91),(.05+.24*p,.40-.2*p,-.91)));pose(arm,**K);ground(arm)
 e0=V((0,0,0));Dm=move(EASE0(arm)+V((.075*p,0,.004*br)),(3+.6*br,8*p+1.6*tr,1.6*tr),(0,card.PLANE,card.EYE[1]));place(arm,Dm);hold(arm,Dm,'R')
 # his left arm is too short for that, so this hand lets go of the hole and holds on behind the cardboard
 fist(arm,'L',Dm@T((-.21*smoothstep(.25,1,p),.085*smoothstep(0,.3,p),0))@GL)
E0=[None]
def EASE0(arm):
 # where his eyes are when he stands still: the cardboard stays there while he leans out
 if E0[0] is None:
  M={p.name:p.matrix_basis.copy() for p in arm.pose.bones};ready(arm);E0[0]=eyes(arm)
  for p in arm.pose.bones:p.matrix_basis=M[p.name]
  upd()
 return E0[0]
def still(arm,d=(0,0,0),r=(3,0,0)):Dm=move(EASE0(arm)+V(d),r,(0,card.PLANE,card.EYE[1]));return Dm
def m_shiver(arm,f):
 # frozen or stunned: still a tree, but a cold one
 t=f-1;a=tau*t/12;j=sin(4*a);K=dict(READY,head=(-15,0,6*sin(4*a+1)),body=(6,1.5*j,0),chest=(12,0,1.5*j),th=((-.05,-.34,-.94),(.05,-.34,-.94)),ca=((-.10+.03*j,.40,-.91),(.10+.03*j,.40,-.91)));pose(arm,**K);ground(arm);Dm=still(arm,(.010*sin(4*a+.6),0,0),(3,2.4*j,3*sin(4*a+.8)));place(arm,Dm);hold(arm,Dm)
def m_attack(arm,f):
 # leans back and hits the water tank with the tree. Hits on frame 18. After that nobody believes in the tree any more
 t=f-1;A=dict(READY,body=(-10,0,0),at=(0,.03,0),spine=(-4,0,0),chest=(-8,0,0),head=(4,0,0),th=((-.18,-.40,-.89),(.18,.10,-.97)),ca=((-.05,.20,-.97),(.06,.50,-.86)),foot=((10,0,-8),(30,0,8)))
 H=dict(READY,body=(22,0,0),at=(0,-.13,0),spine=(8,0,0),chest=(14,0,0),head=(-34,0,0),th=((-.18,-.56,-.80),(.18,.42,-.89)),ca=((-.05,.10,-.99),(.06,.72,-.68)),foot=((0,0,-8),(46,0,8)))
 pose(arm,**keyed(t,(0,READY),(10,A),(12,A),(17,H),(23,H),(40,READY)));ground(arm);rx=ease([(0,3),(10,-20),(12,-21),(17,46),(20,37),(23,41),(40,3)],t);dz=ease([(0,0),(10,.10),(12,.11),(17,.04),(23,.03),(40,0)],t);dy=ease([(0,0),(10,.10),(12,.10),(17,-.40),(23,-.38),(40,0)],t)
 e=EASE0(arm);c=V((0,card.PLANE,card.EYE[1]));D0=move(e,(3,0,0),c);pv=D0@PV;Dm=Matrix.Translation(V((0,dy,dz)))@Matrix.Translation(pv)@E3(rx-3,0,2.5*sin(t*1.7)*(17<=t<=30)*(1-smoothstep(17,30,t))).to_4x4()@Matrix.Translation(-pv)@D0;place(arm,Dm);hold(arm,Dm)
CAUGHT=dict(lets=4,flat=17)
def falling(arm,t):
 # the cardboard drops onto its edge, thinks about it, and falls flat on its painted face. t: frames since he lost it
 e=EASE0(arm);D0=move(e,(3,0,0),(0,card.PLANE,card.EYE[1]));foot_=D0@V((0,card.PLANE,card.BOTTOM));z=max(0,foot_.z-.5*9.8*(t/30)**2*1.6);u=max(0,min(1,(t-1)/12));a=3+(90-3)*u**2.3;b=5*max(0,sin(pi*(t-13)/5)) if 13<t<18 else 0;th=card.THICK/2+.04;ang=a-b;return Matrix.Translation(V((foot_.x,foot_.y,z+th*sin(radians(ang)))))@E3(ang,0,0).to_4x4()@Matrix.Translation(-V((0,card.PLANE,card.BOTTOM)))
COVER=dict(body=(12,0,0),at=(0,.03,0),spine=(8,0,0),chest=(12,0,0),head=(-20,0,0),ua=((-.50,.0,-.86),(.50,.0,-.86)),fa=((.55,-.55,-.62),(-.55,-.55,-.62)),th=((.02,-.40,-.92),(-.02,-.40,-.92)),ca=((-.20,.44,-.87),(.20,.44,-.87)),foot=((6,0,16),(6,0,-16)))
def cover(arm,w=1,dz=0,j=0):
 # both hands where the hearts are
 p=arm.pose.bones['pelvis'];Q=(p.matrix@p.bone.matrix_local.inverted())
 def fn():
  g=V((.415,-.340,.960))
  for sd,s,t in(('L',1,V((.050,-.238,.640+dz))),('R',-1,V((-.050,-.262,.670+dz)))):
   R_=(Q.to_3x3().normalized()@E3(58,0,0)@E3(0,s*-38,0));M=Matrix.Translation(Q@(t+V((s*j,0,0))))@R_.to_4x4()@Matrix.Translation(-(g if s>0 else V((-g.x,g.y,g.z))));fist(arm,sd,M,(s*.9,.55,-.2))
 soft(arm,w,fn)
def m_caught(arm,f):
 # it's gone. On frame 4 it slips out of his hands, on frame 17 it lies flat. He needs a moment. Then he remembers what he is wearing
 t=f-1;sh=ease([(0,0),(3,0),(5,1),(60,1)],t);dn=ease([(0,0),(15,0),(19,1),(23,1),(27,0),(60,0)],t);cv=ease([(0,0),(23,0),(27,1),(60,1)],t);no=sin((t-30)*.75)*smoothstep(29,32,t)*(1-smoothstep(44,49,t));q=sin(t*2.4)*smoothstep(27,29,t)*(1-smoothstep(46,52,t))
 G=dict(READY,body=(-2,0,0),spine=(0,0,0),chest=(-4,0,0),head=(-4,0,0),th=((-.17,-.18,-.96),(.17,-.18,-.96)),ca=((-.05,.22,-.97),(.05,.22,-.97)),foot=((4,0,-10),(4,0,10)))
 LD=dict(G,head=(30,0,0),chest=(8,0,0));J=dict(COVER,body=(-6,0,0),head=(-14,0,0),th=((-.02,-.62,-.78),(.02,-.62,-.78)),ca=((-.16,.60,-.78),(.16,.60,-.78)))
 K=keyed(t,(0,READY),(3,READY),(7,G),(15,G),(19,LD),(22,LD),(26,J),(30,COVER),(60,COVER));K=dict(K,head=(K['head'][0],3*no,26*no),body=(K['body'][0],2*q,0),th=tuple((a[0]+.02*q,a[1],a[2]) for a in K['th']))
 pose(arm,**K);ground(arm,.11*max(0,sin(pi*(t-23)/6)) if 23<t<29 else 0)
 if t<3:Dm=still(arm,(0,0,.012*sin(t*3)),(3,3*sin(t*2.6),0))
 else:Dm=falling(arm,t-3)
 place(arm,Dm);D1=still(arm)
 if cv<1:
  op=ease([(0,0),(3,0),(7,.05),(60,.05)],t);soft(arm,1-cv,lambda:(fist(arm,'L',Matrix.Translation(V((op,.04*sh,0)))@D1@GL),fist(arm,'R',Matrix.Translation(V((-op,.04*sh,0)))@D1@(MX@GL@MX))))
 if cv>0:cover(arm,cv)
 place(arm,Dm)
def m_shame(arm,f):
 # knees together, very small steps, very fast. Please don't look
 t=(f-1)/14;a=tau*t;q=sin(a);l,r=max(0,q),max(0,-q);b2=abs(cos(a))
 pose(arm,(17,4*q,9*q),(0,0,0),(8,0,-5*q),(11,0,-8*q),(-32,-5*q,5*q+9*sin(a)),ua=COVER['ua'],fa=COVER['fa'],th=((.03,-.72*r+.26*l-.10,-.90+.18*r),(-.03,-.72*l+.26*r-.10,-.90+.18*l)),ca=((-.22,.40*r+.86*l+.05,-.80+.25*l),(.22,.40*l+.86*r+.05,-.80+.25*r)),foot=((40*l-6*r,0,14),(40*r-6*l,0,-14)));ground(arm,.040*b2);cover(arm,1,.008*cos(2*a),.012*q)
def m_down(arm,f):
 # beaten. One last idea: he IS the tree. Arms up, one leg, very still. Then: timber
 t=f-1;TREE=dict(body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=((-.86,-.05,.42),(.80,-.05,.55)),fa=((-.22,-.12,.96),(.50,-.10,.85)),th=((-.62,-.42,-.62),(.03,0,-1)),ca=((.86,.20,-.44),(-.03,.02,-1)),foot=((40,0,0),(0,0,4)))
 LIE=dict(TREE,ua=(TREE['ua'][0],(.16,-.95,.12)),fa=(TREE['fa'][0],(.10,-.98,.05)),th=(TREE['th'][0],(.24,-.10,-1)),ca=(TREE['ca'][0],(.10,.25,-1)))      # on the ground: the lower arm lies in front of him
 HOP=dict(COVER,body=(-4,0,0),head=(-6,0,0));sw=ease([(0,0),(14,0),(22,-3),(30,4),(36,-1),(40,1),(53,1),(72,1)],t)
 fall=ease([(0,0),(37,0),(41,3),(72,3)],t)+(max(0,min(1,(t-38)/14))**2.2)*85-(5*max(0,sin(pi*(t-52)/6)) if 52<t<58 else 0)-(2*max(0,sin(pi*(t-58)/4)) if 58<t<62 else 0);roll=sw*(t<40)+fall
 K=keyed(t,(0,COVER),(3,COVER),(8,HOP),(13,TREE),(41,TREE),(51,LIE),(72,LIE));h=smoothstep(10,14,t);b=arm.data.bones;K=dict(K,body=(K['body'][0],K['body'][1]+roll*h,K['body'][2]),head=(K['head'][0],K['head'][1],K['head'][2]+(14*ease([(0,0),(24,0),(27,-1),(32,-1),(35,1),(38,1),(41,0),(72,0)],t))))
 w=radians(roll*h);x0=.15;K['at']=(K['at'][0]-.05*h+x0*(1-cos(w))+.69*sin(w),K['at'][1],0);pose(arm,**K);ground(arm,.16*max(0,sin(pi*(t-4)/8)) if 4<t<12 else 0)
 c=1-smoothstep(4,9,t)
 if c>0:cover(arm,c)
MOVES={'Sneak_Run':(21,m_run),'Sneak_Hit':(21,m_hit),'Sneak_Freeze':(91,m_freeze),'Sneak_Shiver':(13,m_shiver),'Sneak_Attack':(41,m_attack),'Sneak_Caught':(61,m_caught),'Sneak_Shame':(15,m_shame),'Sneak_Down':(73,m_down)}
LOOPED=('Sneak_Run','Sneak_Freeze','Sneak_Shiver','Sneak_Shame')
def named(n,fn):
 def g(arm,f):NOW[0]=(n,f);fn(arm,f)
 return g
MOVES={n:(k,named(n,fn)) for n,(k,fn) in MOVES.items()}
