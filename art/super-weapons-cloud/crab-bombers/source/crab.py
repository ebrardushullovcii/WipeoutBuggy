# One crab for every job: pilot, jumper and tower chief. Built in his own units (half a shell wide = 1), faces -Y, middle of the shell at the origin
SHELL=V((1.,.80,.66))
JOINT={'eye_L':(.27,-.36,.50),'eye_R':(-.27,-.36,.50),'cap':(0,.06,.50),'claw_L':(.80,-.30,-.06),'claw_R':(-.80,-.30,-.06),'jaw_L':(1.26,-1.08,.14),'jaw_R':(-1.30,-1.30,.14),'legs_A':(0,0,-.10),'legs_B':(0,0,-.10)}
def front(x,z):return -SHELL.y*sqrt(max(.02,1-(x/SHELL.x)**2-(z/SHELL.z)**2))
def crab_bones(pre,M,par,legs=True):
 d={pre+'body':(M@V((0,0,0)),par)};d.update({pre+k:(M@V(p),pre+('claw'+k[3:] if k[:3]=='jaw' else 'body')) for k,p in JOINT.items() if legs or k[:4]!='legs'});return d
def crab(b,pre,M,mouth='grin',right='spanner',legs=True,goggles=False,cap=None,look=(0,0),fine=1.):
 B0=b.bone;n=lambda q:max(5,int(round(q*fine)))
 with b.on(M):
  b.bone=pre+'body';b.ball((0,0,0),tuple(SHELL),'shell',n(26),n(14),uv=lambda u,v:(u,v),phase=n(26)/2)
  for s in(-1,1):
   for i in range(4):a=radians(s*(62+22*i));p=V((sin(a)*.965,-cos(a)*.775,.17));b.lathe([(.085,-.03),(.06,.08),(0,.20)],'crabdk',n(7),aim(p,(p.x,p.y,.55)))
  # mouth right on the shell, dark lip, skin all round
  W_,T_,H_=(.40,.12,.44) if mouth=='mouthopen' else (.48,.10,.36)
  nu,nv=max(12,n(14)),max(5,n(6));lp=lambda x,z:(x,front(x,z)-(.018 if fine>.75 else .030),z);arc=lambda u:1-(2*u-1)**2
  row=lambda v:[lp((u-.5)*2*W_*(.97+.03*v),(T_+.06-H_*arc(u)**.55)*(1-v)+(T_+.07*(2*u-1)**2)*v) for u in [k/nu for k in range(nu+1)]]
  G=[row(k/nv) for k in range(nv+1)];grid(b,G,mouth,lambda v,u:(.02+.96*u,.02+.96*v),b.M.to_3x3()@-Y);b.tube(G[0]+G[-1][-2:0:-1],.036,'crabdk',6,up=Y,closed=True)
  for s,nm in((1,'eye_L'),(-1,'eye_R')):
   b.bone=pre+nm;b.tube([(s*.25,-.36,.46),(s*.30,-.42,.74)],[.135,.115],'crab',n(10));c=V((s*.325,-.46,.88));b.ball(c+V((0,.11,.0)),(.31,.27,.33),'crab',n(14),n(9))
   b.eye(c,(.285,.32),(s*.13,-1,.03),look=(-.07*s+look[0],look[1]),art='eye',n=n(18),flat=.72,rim='crabdk')
   if goggles:
    F=aim(c+V((s*.012,-.09,0)),(s*.13,-1,.03));b.ring((0,0,0),(.315,.35),(.060,.075),'leather',n(20),6,M=F);b.ring((0,0,.055),(.300,.335),.030,'brass',n(20),5,M=F)
    b.tube([c+V((s*.30,.0,.02)),c+V((s*.34,.22,.02)),c+V((s*.10,.42,-.02)),c+V((-s*.325,.46,-.04))],(.022,.060),'leatherdk',6,up=Z,sm=n(3))
   else:b.lid(c+V((0,.0,0)),(.30,.335),(s*.13,-1,.03),Z,'crabdk',.62,roll=s*8,flat=.80,n=n(12))
   b.tube([(s*.07,-.80,1.20-(.10 if not goggles else -.06)),(s*.30,-.82,1.27-(0 if not goggles else -.05)),(s*.58,-.66,1.25-(0 if not goggles else -.05))],[(.04,.05),(.062,.075),(.02,.02)],'navy',n(7),sm=2,ends=True)
  if goggles:b.bone=pre+'eye_L';b.tube([(.07,-.60,.88),(-.07,-.60,.88)],.040,'brass',6)
  b.bone=pre+'cap'
  if cap=='pilot':
   # leather flying cap with ear flaps, one of them always up
   b.ball((0,.16,.60),(.56,.50,.62),'leather',n(20),n(12),z0=.40);b.tube([(0,-.33,.72),(0,-.20,1.02),(0,.16,1.235),(0,.50,1.05),(0,.66,.62)],(.050,.032),'leatherdk',6,sm=2)
   for s in(-1,1):b.tube([(.52,.18,.62),(.68,.18,.36),(.70,.16,.08)] if s>0 else [(-.50,.18,.66),(-.76,.22,.78),(-1.04,.24,.94)],[(.06,.20),(.05,.18),(.04,.09)],'leather',n(8),up=Y,sm=2,ends=True)
   b.ring((0,.16,.52),(.575,.515),(.060,.050),'cream',n(22),6)
  if cap=='crew':
   b.ball((0,.16,.58),(.50,.46,.56),lambda i,j:'yellow' if (j//2)%2 else 'coral',n(20),n(8),z0=.45);b.prism([(-.36,.0),(.36,.0),(.34,.26),(.20,.42),(-.20,.42),(-.34,.26)],.05,'teal','teal',.015,T((0,.54,.66),(-8,0,0)));b.ball((0,.16,1.15),.07,'teal',n(8),5)
  if cap=='radio':
   # headset, and a fry for a microphone
   b.tube([(.62,-.02,.50),(.60,.06,1.05),(.34,.10,1.36),(-.34,.10,1.36),(-.60,.06,1.05),(-.62,-.02,.50)],(.05,.075),'navy',6,up=Y,sm=3)
   for s in(-1,1):b.lathe([(.20,-.06),(.24,.0),(.22,.12),(.10,.16)],'coral',n(12),aim((s*.60,-.02,.52),(s,0,0)))
   b.tube([(.66,-.10,.44),(.72,-.60,.22),(.46,-.92,.10)],.025,'navy',5,sm=3);b.box((.11,.42,.11),'fry',.02,T((.36,-.98,.08),(0,0,58)),1);b.ball((.18,-1.09,.08),.085,'ketchup',7,5)
  # left claw is his own, right claw is the tool
  for s,nm in((1,'claw_L'),(-1,'claw_R')):
   b.bone=pre+nm;b.tube([(s*.76,-.28,-.06),(s*1.10,-.42,-.12),(s*1.32,-.76,.08)],[.15,.135,.17],'crab',n(10),sm=n(3),ends=True);b.ring((0,0,0),.175,.052,'teal',n(14),6,M=aim((s*1.255,-.655,.02),(s*.5,-.8,.42)))
   if s>0 or right=='pincer':
    b.ball((s*1.40,-1.00,.14),(.35,.40,.28),'crab',n(16),n(10));b.tube([(s*1.50,-1.16,.15),(s*1.70,-1.52,.17),(s*1.52,-1.90,.19)],[(.21,.18),(.18,.15),(.03,.03)],['crab','crab','crablt'],n(10),sm=n(3),ends=True)
    for i in range(2):b.ball((s*(1.545-.0*i),-1.44-.16*i,.165),(.06,.06,.06),'crablt',6,4)
    b.bone=pre+'jaw'+nm[4:];b.tube([(s*1.26,-1.16,.13),(s*1.14,-1.48,.15),(s*1.34,-1.84,.17)],[(.16,.15),(.135,.12),(.025,.025)],['crabdk','crabdk','crablt'],n(9),sm=n(3),ends=True)
   else:
    q=T((s*1.40,-.80,.13),k_:=(0,0,0),1.25);b.box((.21,.72,.13),'chrome',.035,q@T((0,-.16,0)),1);b.box((.10,.46,.15),'navy',.02,q@T((0,-.14,0)),1)
    b.prism([(-.26,-.42),(.25,-.42),(.28,-.75),(.15,-.75),(-.11,-.75),(-.20,-.79),(-.22,-1.15),(-.39,-1.08),(-.40,-.60)],.19,'chrome','steel',.03,q);b.lathe([(.085,-.115),(.085,.115)],'brass',n(10),aim(q@V((.10,-.53,0)),X))
    b.ball((s*1.36,-.92,.10),(.27,.24,.24),'crab',n(12),7);b.bone=pre+'jaw_R';b.prism([(.01,-.73),(.26,-.73),(.33,-1.03),(.20,-1.16),(.09,-1.11),(.06,-.85)],.18,'chrome','steel',.03,q)
  if legs:
   for i,(s,y) in enumerate(((1,-.24),(1,.12),(1,.46),(-1,-.24),(-1,.12),(-1,.46))):
    b.bone=pre+('legs_A' if i in(0,2,4) else 'legs_B');w=1-.55*abs(y-.12);P_=[V(p) for p in((s*.74,y*.9,-.16),(s*1.16*w,y*1.35,.06),(s*1.42*w,y*1.75,-.48),(s*1.48*w,y*1.95,-.92))];b.tube(P_,[.13,.125,.10,.015],'crab',n(9),sm=n(2));L_=lambda t:P_[2].lerp(P_[3],t)
    b.tube([L_(-.10),L_(.42)],[.128,.112],lambda i,j:'cream' if j%2 else 'teal',n(8));b.ring((0,0,0),.125,.035,'coral',n(10),5,M=aim(L_(-.12),P_[3]-P_[2]));b.tube([L_(.42),L_(1.0)],[.105,.05],'navy',n(8),ends=True)
 b.bone=B0
def crab_pose(D,pre,M,W,eyes=(0,0),cap=0,l=(0,0,0),r=(0,0,0),jl=0,jr=0,A=(0,0),Bb=(0,0),lift=0,legs=True,eyepop=0):
 """W: how the body has moved, in model space. Everything else turns in the crab's own space. l, r: claws, negative X lifts them"""
 I_=M.inverted();loc=lambda k,R,o=(0,0,0):W@M@at(JOINT[k],R,o)@I_
 D[pre+'body']=W;e=rot('X',eyes[0])@rot('Z',eyes[1])
 for k in('eye_L','eye_R'):D[pre+k]=loc(k,e,(0,0,eyepop))
 D[pre+'cap']=loc('cap',rot('X',cap),(0,0,lift))
 for k,a,j,s in(('L',l,jl,1),('R',r,jr,-1)):
  R=rot('Z',a[2])@rot('X',a[0])@rot('Y',a[1]);D[pre+'claw_'+k]=loc('claw_'+k,R);D[pre+'jaw_'+k]=D[pre+'claw_'+k]@M@(at(JOINT['jaw_'+k],rot('Z',-s*j)) if k=='L' or abs(j)>2 else Matrix.Translation(X*.17*j))@I_
 if legs:
  for k,q in(('legs_A',A),('legs_B',Bb)):D[pre+k]=loc(k,rot('Y',q[0]),(0,0,q[1]))
