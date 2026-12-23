"""The lifeguards' moves. move(kind, clip, t) gives a matrix per bone, t in frames at 30 a second. Used by rig.py and by the pictures.
Turns are degrees about X (forward is minus for arms and legs, plus for bending over), Y (out sideways: minus for left, plus for right), Z."""
FPS=30
CLIPS=dict(Stand=(90,True),Run=(72,True),RunLook=(72,True),Block=(48,True),Flex=(96,True),Hit=(12,False),Arrive=(54,False),Repair=(40,True),Hold=(36,True),Tired=(50,False),GoHome=(36,True),Cheer=(40,True))
SPEED=dict(Run=1.25,RunLook=1.25,GoHome=.53)                  # metres a second at which the soles don't slide, for the normal lifeguard. Times the size for the others
def key(t,*k):
 for (a,x),(b,y) in zip(k,k[1:]):
  if t<=b:u=max(0,(t-a)/(b-a));u=u*u*(3-2*u);return x+(y-x)*u
 return k[-1][1]
def solve(kind,R,hip=(0,0,0),feet=None,root=None,aim=None):
 "R: turns per bone. feet: ankle targets for .L and .R (x, y, z in body units, foot pitch) keep the soles where they belong"
 # aim: a bone points somewhere, given in the chest's own directions
 J=bones(kind);h=GK[kind]['h'];A={'root':root or Matrix.Identity(4)}
 def rot(r):return Euler([radians(q) for q in r]).to_matrix().to_4x4()
 for n in ORDER:
  p=A[PARENT[n]]@Matrix.Translation(J[n]);
  if n=='hips':p=p@Matrix.Translation(V(hip)*h)
  if aim and n in aim:
   rest_=(J[SEG[n]]-J[n]) if SEG[n] else (J[n]-J[PARENT[n]]);A[n]=Matrix.Translation(A[PARENT[n]]@J[n])@(A['chest'].to_quaternion()@rest_.rotation_difference(V(aim[n]))).to_matrix().to_4x4()@Matrix.Translation(-J[n]);continue
  q=R.get(n,(0,0,0));A[n]=p@Matrix.Translation(V(q[3:6])*h if len(q)>3 else V((0,0,0)))@rot(q[:3])@Matrix.Translation(-J[n])
 for s,d in(('.L',1),('.R',-1)):
  if feet and feet.get(s):
   x,y,z,pitch=feet[s][:4];y*=.55;z=FZ+(z-FZ)*.75;out=feet[s][4] if len(feet[s])>4 else 8;T_=(A['root']@V((x*h,y*h,z*h)));a=A['hips']@J['thigh'+s];l1=(J['shin'+s]-J['thigh'+s]).length;l2=(J['foot'+s]-J['shin'+s]).length;q0=(A['root'].to_quaternion())
   k=ik(a,T_,l1,l2,a+q0@V((d*.35,-2,.1))*h);e=k+(T_-k).normalized()*l2
   for n,p0,p1,c in(('thigh',a,k,'shin'),('shin',k,e,'foot')):A[n+s]=Matrix.Translation(p0)@(J[c+s]-J[n+s]).rotation_difference(p1-p0).to_matrix().to_4x4()@Matrix.Translation(-J[n+s])
   A['foot'+s]=Matrix.Translation(e)@q0.to_matrix().to_4x4()@rot((pitch,0,-d*out*-1))@Matrix.Translation(-J['foot'+s])
 return A
FX,FZ=.14,.12                                                 # where the ankles rest
def move(kind,clip,t):
 if clip in PAIRED:return lifted(kind,paired(kind,clip,t))
 N,loop=CLIPS[clip];ph=tau*t/N;s1,c1=sin(ph),cos(ph);big=kind!='guard';h=GK[kind]['h'];wide=1.25 if big else 1.;R={};hip=[0,0,-.02];root=None
 wh=lambda a,b,sp=1:R.update({'whisker.L':(a+b*sin(ph*sp),0,8+6*sin(ph*sp+1)),'whisker.R':(a+b*sin(ph*sp),0,-8-6*sin(ph*sp+1))})
 arms=lambda L,LF,RR,RF,LH=(0,0,0),RH=(0,0,0):R.update({'upperarm.L':L,'forearm.L':LF,'flipper.L':LH,'upperarm.R':RR,'forearm.R':RF,'flipper.R':RH})
 feet={'.L':(FX*wide,0,FZ,0),'.R':(-FX*wide,0,FZ,0)};wh(0,3,2);akimbo=28 if big else 0
 if clip=='Stand':                                            # chest out, hands on hips, checking the beach
  b=.5-.5*cos(ph*2);hip=[0,.0,-.025];look=key(t,(0,0),(18,0),(30,28),(48,28),(62,-24),(78,-24),(90,0))
  R.update({'spine':(-4-2*b,0,0),'chest':(-6-3*b,0,look*.15),'neck':(5,0,look*.35),'head':(3+2*b,0,look*.6)});arms((10,-30-akimbo*.5,0),(-20,52,-40),(10,30+akimbo*.5,0),(-20,-52,40),(0,30,0),(0,-30,0))
 elif clip in('Run','RunLook','CarryRun','ArmfulRun'):                                            # slow motion: long floating bounds, everything flows
  u=t/N;fl=lambda v:max(0,sin(v))**1.0
  bound=abs(sin(ph));hip=[.012*c1,0,-.085+.31*bound**1.25];lean=13
  R.update({'hips':(lean*.4,3*c1,-9*c1),'spine':(lean*.4,-2*c1,6*c1),'chest':(-14+5*bound,-4*c1,16*c1),'neck':(-2+7*sin(2*ph-.6),5*sin(ph-.3),-6*c1),'head':(-5+13*sin(2*ph-1.2),13*sin(ph-.7),-7*c1+14*sin(ph-.8)),'tail':(12*sin(2*ph-1),0,8*s1)})
  arms((-52*c1-14,-22-8*bound,0),(-34-16*c1,0,0),(52*c1-14,22+8*bound,0),(-34+16*c1,0,0),(-20*sin(ph-.7),0,0),(20*sin(ph-.7),0,0))
  w2=lambda lag,amp:amp*sin(2*ph-lag)                         # everything soft follows late, each part at its own pace
  R['pecs']=(w2(1.5,10),6*sin(ph-.9),0,.012*sin(ph-.8),0,w2(1.4,.066));R['belly']=(w2(2.3,11),8*sin(ph-1.4),0,.024*sin(ph-1.2),0,w2(2.2,.082));R['quiff']=(-26+w2(1.1,34)+10*sin(4*ph),16*sin(ph-1.),0)
  if clip=='RunLook':                                        # is anybody watching?
   a=key(t,(0,0),(14,0),(26,1),(50,1),(62,0),(72,0));q=R['head'];R['head']=(q[0]*(1-a*.6)-5*a,q[1]*(1-a),q[2]*(1-a)+52*a);q=R['neck'];R['neck']=(q[0],q[1],q[2]+22*a)
  for s,o in(('.L',0.),('.R',.5)):                             # contact for a quarter of the cycle, then a long swing
   v=(u+o)%1;con=.14
   if v<con:y=-.38+.76*(v/con);z=FZ;p=key(v/con,(0,-16),(.35,0),(.7,4),(1,34))
   else:
    q=(v-con)/(1-con);y=.38-.76*(q*q*(3-2*q))+.22*sin(pi*q)*(1-q);z=FZ+(.29*bound**1.25)/.75+.16*sin(pi*q);p=key(q,(0,34),(.25,58),(.6,18),(1,-16))
   feet[s]=((FX*.75 if s=='.L' else -FX*.75),y,z,p,4)
  R['whisker.L']=(14*sin(2*ph-1),0,36+22*sin(ph*2-.7));R['whisker.R']=(14*sin(2*ph-1.4),0,-36-22*sin(ph*2-1.1))
 elif clip=='Block':                                          # nobody gets past: leaning in, feet digging, arms spread
  tr=1.2*sin(ph*6);push=sin(ph)*3+1.4*sin(ph*3)
  R['belly']=(4*sin(ph*6),0,0,.006*sin(ph*6),0,.008*sin(ph*6+1));R['quiff']=(5*sin(ph*6),0,4*sin(ph*3))
  hip=[.012*sin(ph*2),-.05+.02*sin(ph),-.07+.010*sin(ph*3)];R.update({'hips':(8,0,2*s1),'spine':(8+push*.5,0,0),'chest':(6+push,tr*.5,3*s1),'neck':(-14,0,0),'head':(-6-push,tr,4*sin(ph*2))})
  arms((-66+push,-46-akimbo*.3,0),(-26,-10,0),(-66-push,46+akimbo*.3,0),(-26,10,0),(-46,0,0),(-46,0,0));sl=.05*sin(ph*2);feet={'.L':(FX*2.0,-.16+sl*.3,FZ,0,18),'.R':(-FX*2.0,.30-sl*.3,FZ+.03,14,18)}
 elif clip=='Flex':
  a=key(t,(0,0),(14,1),(44,1),(54,0),(62,1),(90,1),(96,0));side=t>=54;q=a*(1+.06*sin(ph*8));hip=[.05*a*(1 if side else -1),0,-.05*a]
  if not side:R.update({'spine':(-6*a,0,0),'chest':(-9*a,0,0),'neck':(4,0,0),'head':(2,0,32*key(t,(14,0),(24,1),(34,-1),(44,0)))});R['pecs']=(0,0,0,0,-.012*a,.022*a*sin(ph*14));arms((-8*a,-74*q,0),(-10*a,-78*q,0),(-8*a,74*q,0),(-10*a,78*q,0),(0,-30*a,0),(0,30*a,0))      # double biceps
  else:R.update({'hips':(0,0,14*a),'spine':(4*a,0,8*a),'chest':(8*a,0,14*a),'neck':(0,0,-14*a),'head':(-4,0,-30*a)});arms((-44*q,-34*a,0),(-22*q,0,-58*a),(-44*q,34*a,0),(-22*q,0,58*a),(-26*a,0,0),(-26*a,0,0))    # most muscular
  feet={'.L':(FX*1.6,-.04*a,FZ,0,16),'.R':(-FX*1.6,.06*a,FZ,0,16)};wh(0,8,3)
 elif clip=='Hit':
  a=key(t,(0,0),(2.5,1),(6,.55),(12,0));hip=[0,.07*a,-.07+.04*a];R.update({'hips':(8-14*a,0,0),'spine':(8-16*a,0,8*a),'chest':(6-20*a,0,14*a),'neck':(-14+4*a,0,0),'head':(-6-22*a,12*a,-20*a)})
  arms((-66+40*a,-46-26*a,0),(-26-20*a,-10,0),(-66+40*a,46+26*a,0),(-26-20*a,10,0),(-46,0,0),(-46,0,0));feet={'.L':(FX*2,-.16+.05*a,FZ,0,18),'.R':(-FX*2,.30+.05*a,FZ+.03,14,18)}
  R['whisker.L']=(0,0,8-40*a);R['whisker.R']=(0,0,-8+40*a)
 elif clip=='Arrive':                                         # belly flop out of the sky, one bounce, up again
  z=key(t,(0,3.2),(12,.27)) if t<12 else 0;fall=(t/12)**1.7;z=3.2*(1-fall)+.27*fall if t<12 else .27+.34*max(0,sin(pi*(t-12)/9))*(t<21)+0;flat=key(t,(0,72),(10,88),(24,88),(40,0),(54,0));up=key(t,(24,0),(40,1),(54,1));sp=key(t,(0,.6),(8,1),(22,1),(34,0),(54,0));sq=max(0,1-abs(t-12.5)/2.5);jg=exp(-max(0,t-12)*.13)*sin((t-12)*1.15)*(t>12);R['belly']=(0,0,0,0,.045*jg,0);R['pecs']=(0,0,0,0,.030*sin((t-13)*1.4)*exp(-max(0,t-12)*.15)*(t>12),0);R['quiff']=(-30*(t<12)+40*jg,0,0)
  hz=(z-.62)*(1-up)+(-.02-.10*max(0,sin(pi*up)))*up;hip=[0,(-.10)*(1-up)*0,hz];R.update({'hips':(flat,0,0),'spine':(-10*sp+12*sq,0,0),'chest':(-14*sp+10*sq,0,0),'neck':(-22*sp,0,0),'head':(-34*sp+18*sq,0,10*sin(t*.5)*(t<12)),'tail':(30*sp,0,0)})
  fl_=12*sin(t*1.5)*(t<12);push_=key(t,(20,0),(28,1),(38,0));arms((-150*sp-60*push_+fl_,-38*sp-6,0),(-10*sp-30*push_,0,0),(-150*sp-60*push_-fl_,38*sp+6,0),(-10*sp-30*push_,0,0),(-20*sq,0,0),(-20*sq,0,0))
  if up<.02:feet=None;R.update({'thigh.L':(14*sp+16*sin(t*1.2)*(t<12),-8,0),'thigh.R':(14*sp-16*sin(t*1.2)*(t<12),8,0),'shin.L':(18+24*sq,0,0),'shin.R':(18+24*sq,0,0),'foot.L':(50,0,0),'foot.R':(50,0,0)})
  else:
   f=1-up;feet={'.L':(FX,.62*f**.8,FZ+.10*sin(pi*up),50*f,8),'.R':(-FX,.50*f**1.6,FZ+.05*sin(pi*up),50*f,8)}
  R['whisker.L']=(-30*sp*(t<12),0,14);R['whisker.R']=(-30*sp*(t<12),0,-14)
 elif clip=='Repair':                                         # on one knee, slapping on plasters
  hit=key(t,(0,0),(9,1),(13,-.25),(16,0),(24,.9),(28,-.2),(32,0),(40,0));hip=[0,.02,-.17-.012*max(0,-hit)];R.update({'hips':(6,0,0),'spine':(10-6*hit,0,6*hit),'chest':(8-8*hit,0,12*hit),'neck':(2,0,-6*hit),'head':(6,4*sin(ph*2),-6*hit)})
  arms((-58,-16,0),(-30,0,0),(-52-88*hit,14+10*hit,0),(-34-30*hit,0,0),(-30,0,0),(-24+20*hit,0,0));feet={'.L':(FX*1.1,-.30,FZ,0,6),'.R':(-FX*1.1,.40,FZ+.05,62,6)}
 elif clip=='Hold':                                           # flat on the car's roof, gripping its front edge, legs flapping behind. Origin: under the belly, on the roof
  f=ph*3;R['quiff']=(-46+12*sin(f*2),0,9*sin(f));hip=[0,.02,-.62+.30+.022*abs(sin(f))];R.update({'hips':(84,0,4*sin(f)),'spine':(-6+3*sin(f),0,0),'chest':(-12,0,-3*sin(f)),'neck':(-24,0,0),'head':(-34+4*sin(f*2),5*sin(f),6*sin(ph)),'tail':(30+16*sin(f),0,0)})
  arms((-172,-18,0),(4,0,0),(-172,18,0),(4,0,0),(52,0,0),(52,0,0));feet=None;R.update({'thigh.L':(-4+13*sin(f),-9,0),'thigh.R':(-4-13*sin(f),9,0),'shin.L':(12+18*sin(f-.8),0,0),'shin.R':(12-18*sin(f-.8),0,0),'foot.L':(52+20*sin(f-1.6),0,0),'foot.R':(52-20*sin(f-1.6),0,0)})
  R['whisker.L']=(10*sin(f*2),0,52+12*sin(f*2));R['whisker.R']=(10*sin(f*2+1),0,-52-12*sin(f*2+1))
 elif clip in('Tired','GoHome'):
  k=1 if clip=='GoHome' else key(t,(0,0),(30,1),(50,1));sway=(sin(ph) if clip=='GoHome' else sin(t*.42)*(1-abs(k*2-1))*1.6);st=clip=='GoHome'
  bob=abs(cos(ph)) if st else 0;hip=[.035*sway,0,-.02-.06*k+.02*bob*k];R.update({'hips':(6*k,4*sway,5*s1*st),'spine':(16*k,-3*sway,0),'chest':(18*k,-3*sway,-5*s1*st),'neck':(20*k,0,0),'head':(14*k+4*sin(ph*2)*st,8*sway,0),'tail':(-16*k,0,6*sway)})
  arms((-30*k-8*s1*st,-4,0),(-8*k,0,0),(-30*k+8*s1*st,4,0),(-8*k,0,0),(-10*k+10*sin(ph-1)*st,0,0),(-10*k-10*sin(ph-1)*st,0,0));R['whisker.L']=(34*k,0,10);R['whisker.R']=(34*k,0,-10)
  if st:
   for s,o in(('.L',0),('.R',.5)):
    v=(t/N+o)%1;con=.60
    if v<con:y=-.35+.7*v/con;z=FZ;p=key(v/con,(0,-4),(.2,0),(.8,0),(1,24))
    else:q=(v-con)/(1-con);y=.35-.7*(q*q*(3-2*q));z=FZ+.055*sin(pi*q);p=key(q,(0,24),(.4,22),(1,-4))
    feet[s]=(FX if s=='.L' else -FX,y,z,p,14)
  else:feet={'.L':(FX,-.25*key(t,(30,0),(50,1)),FZ,0,8+6*k),'.R':(-FX,.0,FZ,0,8+6*k)}
 elif clip=='Cheer':
  j=max(0,sin(ph));sq=max(0,-sin(ph));hip=[0,0,-.03+.42*j-.16*sq];R.update({'spine':(-6*j+6*sq,0,0),'belly':(0,0,0,0,0,.035*sin(ph*2-1.4)),'pecs':(0,0,0,0,0,.028*sin(ph*2-.8)),'quiff':(18*sin(ph*2-1),0,0),'chest':(-10*j+6*sq,0,0),'head':(-12*j,8*sin(ph*2),0)});arms((-150*j-20,-30,0),(-20-24*sq,0,0),(-150*j-20,30,0),(-20-24*sq,0,0),(12*sin(ph*4),0,0),(12*sin(ph*4),0,0));feet={'.L':(FX*1.2,.03*j,FZ+.42*j,38*j),'.R':(-FX*1.2,.03*j,FZ+.42*j,38*j)};wh(-10*j,10,2)
 if clip in('CarryRun','ArmfulRun'):return lifted(kind,carried_run(kind,clip,t,R,hip,feet))
 return solve(kind,R,hip,feet,root)
