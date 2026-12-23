"""Carrying surfers off. Lifeguard and surfer come out of one calculation, so they always fit. Runs inside guard.py after clips.py.
Paired moves share one origin: put the surfer's actor exactly on the lifeguard's, same turn, and start both at the same time."""
CLIPS.update(Grab=(32,False),CarryRun=(72,True),Toss=(96,False),ScoopUp=(44,False),ArmfulRun=(72,True),ArmfulToss=(66,False),Wrestle=(126,False))
PAIRED={'Grab','Toss','ScoopUp','ArmfulToss','Wrestle'};SMALL={'Grab','CarryRun','Toss'};BIGONE={'ScoopUp','ArmfulRun','ArmfulToss','Wrestle'}     # who has which
def clips_of(kind):return {c:v for c,v in CLIPS.items() if c not in(SMALL if kind=='hunk' else BIGONE)}
RELEASE,ALL_RELEASE=24,26                                    # frames on which the surfers leave
def spare_guard(kind):
 "a throwaway lifeguard to measure on. Whatever is being built right now stays untouched"
 keep=(G.vs,G.fs,G.uvs,G.sm,G.mi),list(TAGS),list(GROUPS),dict(PIECES);start();guard(kind,flt=False,fine=.6);r=(G.vs,G.fs,list(TAGS));G.vs,G.fs,G.uvs,G.sm,G.mi=keep[0];TAGS[:]=keep[1];GROUPS[:]=keep[2];PIECES.clear();PIECES.update(keep[3]);return r
SOLES={}
def lifted(kind,A):
 "tail flippers never dip into the sand. The surfer is placed afterwards, so he comes along"
 if kind not in SOLES:v,_,T=spare_guard(kind);SOLES[kind]=[(n,v[i]) for a,b,n in T if n in('foot.L','foot.R') for i in range(a,b)]
 z=-min(0,min((A[n]@p).z for n,p in SOLES[kind]));return {n:(T3((0,0,z))@M if n!='root' else M) for n,M in A.items()}
def T3(v):return Matrix.Translation(V(v))
def E4(x=0,y=0,z=0):return Euler((radians(x),radians(y),radians(z))).to_matrix().to_4x4()
def tween(J,PAR,ORD,keys,t):
 "glide from pose to pose, bone by bone. keys: (frame, matrices)"
 for (a,P),(b,Q) in zip(keys,keys[1:]):
  if t<=b:break
 u=max(0,min(1,(t-a)/(b-a)));u=u*u*(3-2*u);A={}
 for n in['root']+ORD:
  p=PAR.get(n);L0,L1=[(M[p].inverted()@M[n] if p else M[n]) for M in(P,Q)];j=J[n];o=(L0@j).lerp(L1@j,u);r=L0.to_quaternion().slerp(L1.to_quaternion(),u);L=Matrix.Translation(o)@r.to_matrix().to_4x4()@Matrix.Translation(-j);A[n]=(A[p]@L) if p else L
 return A
# ---- the surfer and the tower breaker: joints read from their own files
CREW_=dict(surfer=('crowd/surfer-crowd','surfer-crowd'),breaker=('animated/tower-breaker','tower-breaker'));SK={}
def skeleton(who):
 if who not in SK:
  f,a=CREW_[who]
  with bpy.data.libraries.load(D+'/../surfers/'+f+'.blend') as (x,y):y.objects=[a]
  o=y.objects[0];J={b.name:b.head_local.copy() for b in o.data.bones};PAR={b.name:b.parent.name for b in o.data.bones if b.parent};TAIL_={b.name:b.tail_local.copy() for b in o.data.bones};ORD=[]
  while len(ORD)<len(PAR):ORD+=[n for n in PAR if n not in ORD and (PAR[n]=='root' or PAR[n] in ORD)]
  SK[who]=(J,PAR,ORD,TAIL_)
 return SK[who]
def person(who,R,root,dirs=None,board=None):
 "turns per bone in the body's own directions; dirs: where arm and leg bones point; root: where the pelvis goes, as a matrix; board: its place in the world"
 J,PAR,ORD,TL=skeleton(who);A={'root':Matrix.Identity(4)};dirs=dirs or {}
 for n in ORD:
  p=A[PAR[n]]
  if n=='pelvis':A[n]=root@Matrix.Translation(-J[n]);continue
  if n=='board':A[n]=(board if board else A['pelvis'])@Matrix.Translation(-J[n]);continue
  if n in dirs:A[n]=Matrix.Translation(p@J[n])@(A['pelvis'].to_quaternion()@(TL[n]-J[n]).rotation_difference(V(dirs[n]))).to_matrix().to_4x4()@Matrix.Translation(-J[n]);continue
  A[n]=p@Matrix.Translation(J[n])@E4(*R.get(n,(0,0,0)))@Matrix.Translation(-J[n])
 return A
def kicking(who,root,ph,board,calm=0.):
 "face down over a shoulder: legs kick in front, fists drum on the lifeguard's back, head up in protest"
 s=sin(ph);k=1-calm;L_=lambda q:(-42+20*k*sin(q),0,0);R={'spine':(26,3*s*k,0),'chest':(24,0,6*s*k),'neck':(-14,0,0),'head':(-34+8*k*sin(2*ph),0,16*k*sin(ph)),'foot.L':(24,0,0),'foot.R':(24,0,0)}
 for d,n,q in((1,'.L',ph*2),(-1,'.R',ph*2+pi)):
  R['thigh'+n]=(-40+17*k*sin(q),0,-d*4);R['calf'+n]=(38+34*k*sin(q-.9),0,0)
 dr={}
 for d,n,q in((1,'.L',ph*2+.6),(-1,'.R',ph*2+.6+pi)):b=k*sin(q);dr['upperarm'+n]=(d*.42,-.80-.12*b,.42+.34*b);dr['forearm'+n]=(d*.12,-.62-.40*b,.62+.36*b)
 return person(who,R,root,dr,board)
FOLD=E4(-90)@E4(0,0,180)                                      # belly on the shoulder, looking backwards
def place_(kind,who):
 "where the surfer lies on the left shoulder and where the board goes under the right flipper, in the chest's rest space"
 key_=(kind,who)
 if key_ not in PLACE:
  from mathutils.bvhtree import BVHTree
  v_,f_,_t=spare_guard(kind);bv=BVHTree.FromPolygons(v_,f_);h=GK[kind]['h'];J=bones(kind);big=who=='breaker'
  x=abs(J['upperarm.L'].x)*(1.06 if kind=='guard' else .92)+(.13 if big else 0);z=max((bv.ray_cast(V((x+dx,y*h,3*h)),V((0,0,-1)))[0] or V((0,0,0))).z for dx in(-.05,0,.06) for y in(-.08,0,.08));side=max(abs((bv.ray_cast(V((-3*h,y,z_*h)),X)[0] or V((0,0,0))).x) for y in(-.05,.05) for z_ in(.80,.90))
  PLACE[key_]=(T3((x,(-.02 if not big else -.10),z+(.155 if not big else .36)))@FOLD, T3((-side-.075,-.10,.80*h+.02))@E4(-90)@E4(0,0,90)@E4(0,4,0))
 return PLACE[key_]
PLACE={}
def on_shoulder(kind,who,A,ph,calm=0.):
 "the carried surfer for a lifeguard in pose A"
 P,B=place_(kind,who);return kicking(who,A['chest']@P,ph,A['chest']@B,calm)
HOLD={'upperarm.L':(.42,-.80,-.10),'forearm.L':(.10,-.62,.78),'flipper.L':(-.42,-.10,.90),'upperarm.R':(-.62,-.05,-.78),'forearm.R':(-.30,-.34,-.89),'flipper.R':(.10,-.74,-.60)}
HUG={'upperarm.L':(.30,-.88,-.30),'forearm.L':(-.30,-.94,-.10),'flipper.L':(-.86,-.46,.12),'upperarm.R':(-.30,-.88,-.42),'forearm.R':(.30,-.94,-.20),'flipper.R':(.86,-.46,.02)}
def carried_run(kind,clip,t,R,hip,feet):
 R=dict(R);c=R['chest'];R['chest']=(c[0]*.7,c[1]*.5,c[2]*.45);R['spine']=tuple(.6*q for q in R['spine']);one=clip=='CarryRun'
 for n in('upperarm','forearm','flipper'):R.pop(n+'.L',None);R.pop(n+'.R',None)
 a=key(t,(0,0),(10,0),(24,1),(48,1),(62,0),(72,0));q=R['head']                        # the hero of the beach
 R['head']=(q[0]*(1-a*.7)-9*a,q[1]*.6*(1-a),q[2]*.5*(1-a)-56*a);R['neck']=(R['neck'][0]*.5-4,0,-20*a)
 if not one:R['spine']=(-7+R['spine'][0],R['spine'][1],R['spine'][2])
 return solve(kind,R,hip,feet,None,HOLD if one else HUG)
# ---- the lifeguard's paired moves
def key_poses(kind,clip):
 w=1. if kind=='guard' else 1.25;ft=lambda a=1.35,l=0,r=0:{'.L':(FX*w*a,l,FZ,0,12),'.R':(-FX*w*a,r,FZ,0,12)};S=lambda R,hip,feet=None,aim=None:solve(kind,R,hip,feet or ft(),None,aim)
 st=move(kind,'Stand',0);run=move(kind,'CarryRun' if kind!='hunk' else 'ArmfulRun',0);up={'.L':(.0,)}
 wind={**HOLD,'upperarm.L':(.70,-.10,.30),'forearm.L':(.20,.10,.95),'flipper.L':(-.35,.25,.88)}
 if clip=='Grab':
  low={'upperarm.L':(.35,-.86,-.35),'forearm.L':(-.10,-.93,-.30),'flipper.L':(-.55,-.80,-.05),'upperarm.R':(-.45,-.84,-.20),'forearm.R':(-.15,-.95,-.20),'flipper.R':(.15,-.95,-.15)}
  return [(0,st),(9,S({'hips':(10,0,0),'spine':(16,0,0),'chest':(12,0,-8),'neck':(-12,0,0),'head':(-12,0,6)},(0,.04,-.10),ft(1.5,-.35,.25),low)),
   (18,S({'spine':(-6,0,10),'chest':(-8,0,14),'neck':(0,0,-4),'head':(-4,0,-8),'pecs':(0,0,0,0,0,.02)},(0,0,.02),ft(1.5,-.2,.2),{**HOLD,'upperarm.L':(.62,-.55,.35),'forearm.L':(.20,-.35,.92),'flipper.L':(-.30,.0,.95)})),
   (23,S({'spine':(4,0,0),'chest':(2,0,0),'head':(4,0,-30),'belly':(0,0,0,0,0,-.04),'pecs':(0,0,0,0,0,-.03)},(0,0,-.09),ft(1.5),HOLD)),(32,run)]
 if clip=='Toss':
  thr={'upperarm.L':(.18,-.93,.32),'forearm.L':(.02,-.98,.18),'flipper.L':(-.05,-.99,.05),'upperarm.R':(-.30,-.92,.05),'forearm.R':(-.10,-.99,.0),'flipper.R':(.0,-.99,.05)}
  clap=lambda u:{'upperarm.L':(.22,-.80,-.55),'forearm.L':(-.35,-.92,.10+.25*u),'flipper.L':(-.62,-.62,.30+.55*u),'upperarm.R':(-.22,-.80,-.55),'forearm.R':(.35,-.92,.10-.25*u),'flipper.R':(.62,-.62,.30-.55*u)}
  D_=lambda u:S({'spine':(3,0,0),'chest':(4,0,3*u),'neck':(6,0,0),'head':(14,0,4*u)},(0,0,-.02-.015*abs(u)),ft(1.2),clap(u))
  L_=lambda z,x=0:S({'spine':(-5,0,0),'chest':(-8,0,z*.18),'neck':(3,0,z*.4),'head':(-3+x,0,z*.7)},(0,0,-.02),ft(1.1))
  hips_=[(74,42),(84,-46)];look=[]
  for f,z in hips_:
   A=move(kind,'Stand',0);B_=dict(A);q=Matrix.Translation(A['neck']@bones(kind)['neck'])@E4(-4,0,z)@Matrix.Translation(-(A['neck']@bones(kind)['neck']))
   for n in('neck','head','quiff','whisker.L','whisker.R'):B_[n]=q@A[n]
   look.append((f,B_))
  return [(0,run),(13,S({'hips':(0,0,14),'spine':(-10,0,12),'chest':(-12,0,20),'neck':(0,0,-14),'head':(4,0,-22)},(0,.09,-.10),ft(1.6,-.30,.35),wind)),
   (24,S({'hips':(8,0,-8),'spine':(12,0,-8),'chest':(10,0,-14),'neck':(-10,0,8),'head':(-16,0,8),'belly':(0,0,0,0,-.03,.02)},(0,-.12,.03),ft(1.6,-.45,.40),thr)),
   (31,S({'hips':(10,0,-8),'spine':(16,0,-8),'chest':(12,0,-12),'neck':(-14,0,8),'head':(-22,0,6)},(0,-.12,-.06),ft(1.6,-.45,.40),{**thr,'upperarm.L':(.2,-.95,-.2),'upperarm.R':(-.2,-.95,-.25)})),
   (42,D_(1)),(47,D_(-1)),(52,D_(1)),(57,D_(-1)),(66,st)]+look+[(96,st)]
 if clip=='ScoopUp':
  open_={'upperarm.L':(.80,-.55,-.25),'forearm.L':(.45,-.80,-.38),'flipper.L':(.10,-.95,-.30),'upperarm.R':(-.80,-.55,-.25),'forearm.R':(-.45,-.80,-.38),'flipper.R':(-.10,-.95,-.30)}
  return [(0,st),(12,S({'hips':(14,0,0),'spine':(24,0,0),'chest':(20,0,0),'neck':(-20,0,0),'head':(-20,0,0)},(0,.04,-.13),ft(1.9,-.2,.1),open_)),(22,S({'hips':(12,0,0),'spine':(18,0,0),'chest':(14,0,0),'neck':(-14,0,0),'head':(-14,0,0)},(0,0,-.11),ft(1.9,-.2,.1),HUG)),
   (33,S({'spine':(-10,0,0),'chest':(-8,0,0),'head':(-4,0,0),'belly':(0,0,0,0,0,.03)},(0,.04,.0),ft(1.7,-.1,.1),HUG)),(44,run)]
 if clip=='ArmfulToss':
  fling={'upperarm.L':(.42,-.80,.42),'forearm.L':(.38,-.72,.58),'flipper.L':(.42,-.50,.76),'upperarm.R':(-.42,-.80,.42),'forearm.R':(-.38,-.72,.58),'flipper.R':(-.42,-.50,.76)}
  return [(0,run),(15,S({'hips':(6,0,0),'spine':(14,0,0),'chest':(12,0,0),'neck':(-10,0,0),'head':(-10,0,0)},(0,.06,-.13),ft(1.8,-.1,.1),HUG)),(26,S({'spine':(-10,0,0),'chest':(-14,0,0),'neck':(0,0,0),'head':(-8,0,0),'belly':(0,0,0,0,-.02,.04),'pecs':(0,0,0,0,-.02,.04)},(0,-.05,.05),ft(1.8,-.1,.1),fling)),
   (36,S({'spine':(-4,0,0),'chest':(-6,0,0),'head':(-10,0,0)},(0,0,-.05),ft(1.8,-.1,.1),fling)),(66,st)]
 if clip=='Wrestle':                                         # 0 to 18 he closes in, 18 to 108 he holds on, then he pushes the other one away
  ring_={'upperarm.L':(.62,-.78,-.02),'forearm.L':(.05,-.99,.02),'flipper.L':(-.62,-.78,.0),'upperarm.R':(-.62,-.78,-.10),'forearm.R':(-.05,-.99,-.10),'flipper.R':(.62,-.78,-.10)};K=[(0,st),(10,S({'spine':(-6,0,0),'chest':(-8,0,0),'head':(2,0,0)},(0,.05,-.06),ft(1.9,-.2,.3),{**ring_,'upperarm.L':(.92,-.35,.1),'upperarm.R':(-.92,-.35,.1),'forearm.L':(.6,-.8,.1),'forearm.R':(-.6,-.8,.1)}))]
  for i in range(7):                                         # to and fro, nobody gives in
   u=1 if i%2 else -1;m=.6+.4*sin(i*2.1);K.append((18+15*i,S({'hips':(9+3*u,5*u*m,0),'spine':(9+3*u,5*u,5*u),'chest':(7,4*u,8*u*m),'neck':(-16,0,-4*u),'head':(-10,9*u,-7*u),'belly':(0,0,0,0,0,.03*u),'pecs':(0,0,0,0,0,-.02*u)},(.035*u,-.06+.03*u*m,-.11+.02*u*m),ft(2.0,-.35,.45),ring_)))
  return K+[(116,S({'hips':(4,0,0),'spine':(8,0,0),'chest':(6,0,0),'neck':(-10,0,0),'head':(-10,0,0)},(0,-.10,-.03),ft(1.9,-.45,.45),{'upperarm.L':(.25,-.96,.05),'forearm.L':(.05,-.99,.05),'flipper.L':(.05,-.90,.42),'upperarm.R':(-.25,-.96,.05),'forearm.R':(-.05,-.99,.05),'flipper.R':(-.05,-.90,.42)})),(126,st)]
KEYS={}
def paired(kind,clip,t):
 if (kind,clip) not in KEYS:KEYS[(kind,clip)]=key_poses(kind,clip)
 return tween(bones(kind),PARENT,ORDER,KEYS[(kind,clip)],t)
# ---- and what the surfer does meanwhile
FAR=dict(surfer=1.02,breaker=1.45)
def standing(who,at_,turn,wave=0.,board=None):
 J=skeleton(who)[0];return person(who,{'chest':(-4,0,0),'head':(-10-12*wave,0,0),'thigh.L':(-6,0,0),'thigh.R':(4,0,0)},T3(at_)@T3((0,0,J['pelvis'].z))@E4(0,0,turn),{'upperarm.L':(.75,-.25,-.30+.9*wave),'forearm.L':(.45,-.65,.35+.5*wave),'upperarm.R':(-.75,-.25,-.30+.9*wave),'forearm.R':(-.45,-.65,.35+.5*wave)} if wave else {},board)
def surfer_keys(kind,who,clip):
 h=GK[kind]['h'];J=skeleton(who)[0];d=FAR[who]*(.55+.45*h)
 if clip=='Grabbed':
  A18=paired(kind,'Grab',18);hasb=who=='surfer';b0=T3((-.70,-d-.12,J['board'].z))@E4(0,0,180) if hasb else None;P,B=place_(kind,who);A9=paired(kind,'Grab',9);mid=T3((.30*h,-d*.86,1.30*h))@E4(-34,0,180)@E4(0,0,0);hi=A18['chest']@T3((0,-.10*h,.26*h))@P
  flat_=A18['chest']@T3((-.10,-.30,.12))@B
  return [(0,standing(who,(0,-d,0),180,0,b0)),(8,standing(who,(0,-d,0),180,1.,b0)),(13,kicking(who,mid,1.2,T3((-.75,-d*.8,1.05*h))@E4(-20,0,180) if hasb else None,.5)),(18,kicking(who,hi,2.2,flat_,.2)),(23,on_shoulder(kind,who,paired(kind,'Grab',23),2.6,.2)),(32,on_shoulder(kind,who,move(kind,'CarryRun',0),0))]
 if clip=='Tossed':
  A13=paired(kind,'Toss',13);fly_=flying(who,0);out=T3(release(kind,who))
  K=[(0,on_shoulder(kind,who,move(kind,'CarryRun',0),0)),(13,on_shoulder(kind,who,A13,2.0)),(19,kicking(who,T3((.18*h,-.10*h,(1.98 if who=='surfer' else 2.15)*h))@E4(-62)@E4(0,0,180),3.0,T3((-.62*h,-.75*h,1.25*h))@E4(-80)@E4(0,0,90),.2))]
  return K+[(RELEASE,{n:out@M for n,M in fly_.items()} if True else None)]
def release(kind,who):h=GK[kind]['h'];return (.10*h,-(.98 if who=='surfer' else 1.15)*h,(1.86 if who=='surfer' else 2.05)*h)
def flying(who,t):
 "tumbling head over heels. The origin is the middle of the body, because now the game throws him"
 N=26;u=t/N;ph=tau*u;R={'spine':(-10+8*sin(ph*2),0,8*sin(ph)),'chest':(-12,0,10*sin(ph)),'head':(-16+10*sin(ph*2),0,14*sin(ph))};J=skeleton(who)[0]
 for d,n,q in((1,'.L',ph*2),(-1,'.R',ph*2+2.2)):R['thigh'+n]=(-28+34*sin(q),0,-d*14);R['calf'+n]=(46+30*sin(q-1),0,0);R['foot'+n]=(20,0,0)
 dr={}
 for d,n,q in((1,'.L',ph*2+1),(-1,'.R',ph*2+3.4)):dr['upperarm'+n]=(d*.86,-.30*sin(q),.50+.35*cos(q));dr['forearm'+n]=(d*.62,-.50*sin(q+.6),.62+.3*cos(q+.6))
 A=person(who,R,E4(-25-360*u)@E4(0,0,180),dr,T3((-1.15,-.25+.35*sin(ph),.10+.30*cos(ph)))@E4(-90-360*u,0,0)@E4(0,0,90) if 'board' in J else None);return A
# ---- the big armful: seven places in front of the Big Hunk's chest
def armful(kind='hunk'):
 h=GK[kind]['h'];J=bones(kind);y=-(.045+.300*GK[kind]['top']**.52)*h-.30;out=[]
 for x,z,lean,tilt,yaw,dy in((-1.32,3.05,4,-13,-26,.22),(-.46,2.82,2,-5,-8,-.02),(.42,2.86,2,6,9,-.02),(1.30,3.02,4,14,27,.20),(-.92,4.02,-6,-15,-18,.10),(.02,4.16,-8,3,0,-.06),(.96,3.98,-6,17,19,.12)):out.append(T3((x,y+dy,z))@E4(lean,tilt,yaw))
 return out
def hugged(who,t,N=40):
 "squeezed upright, arms and legs sticking out, the board stuck behind the back. The origin is the middle of the body"
 ph=tau*t/N;R={'spine':(-4,3*sin(ph),0),'chest':(-4,0,6*sin(ph)),'neck':(-4,0,0),'head':(-10+5*sin(ph*2),6*sin(ph),18*sin(ph))};dr={}
 for d,n,q in((1,'.L',ph*2),(-1,'.R',ph*2+pi)):R['thigh'+n]=(-24+20*sin(q),0,-d*8);R['calf'+n]=(40+26*sin(q-.8),0,0);dr['upperarm'+n]=(d*.70,-.45,.35+.35*sin(q));dr['forearm'+n]=(d*.30,-.60,.72+.25*sin(q+.7))
 return person(who,R,Matrix.Identity(4),dr,T3((.10,.13,.46))@E4(4,9,0) if 'board' in skeleton(who)[0] else None)
def armful_move(who,i,clip,t):
 "one of the seven, in the Big Hunk's own space. They wriggle out of step"
 lag=i*11;m=armful()[i];x=(i-3)*.95;st=T3((x,-3.25-.55*(i%2),skeleton(who)[0]['pelvis'].z));H=hugged(who,(t+lag)%40 if clip!='Armful' else ((t*40*2/72)+lag)%40)
 A=move('hunk',dict(Scooped='ScoopUp',Armful='ArmfulRun',Flung='ArmfulToss')[clip],t%72 if clip=='Armful' else t);e=A['chest']@m
 if clip=='Scooped':k=max(0,min(1,(t-13-i*.8)/9));k=k*k*(3-2*k);p=st.translation.lerp(e.translation,k)+V((0,0,1.2*sin(pi*k)));e=Matrix.Translation(p)@st.to_quaternion().slerp(e.to_quaternion(),k).to_matrix().to_4x4()
 return {n:e@q for n,q in H.items()}
SKEYS={}
def surfer_move(kind,who,clip,t):
 "in the lifeguard's own space for Grabbed, Carried and Tossed, around the middle of the body for Flying and Hugged"
 if clip=='Carried':return on_shoulder(kind,who,move(kind,'CarryRun',t%72),tau*3*t/72)
 if clip=='Flying':return flying(who,t)
 if clip=='Hugged':return hugged(who,t)
 k=(kind,who,clip)
 if k not in SKEYS:SKEYS[k]=surfer_keys(kind,who,clip)
 J,PAR,ORD,_=skeleton(who);return tween(J,PAR,ORD,SKEYS[k],t)
