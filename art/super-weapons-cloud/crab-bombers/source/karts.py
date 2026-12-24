# Racing cars for everybody who hasn't got the crowd's body: tower breaker, car hunter, kite surfer, small surfer, crowd carrier. And parts that make a car of a boss.
# Each kart is a mesh on a small skeleton of its own. Its clips have the same names and lengths as those of its driver, who keeps his own skeleton. Both stand on the same spot.
# karts.py [folder] -> enemy-karts.blend and one GLB per kart, driver and boss part.  Shapes and drives: one function each, near the end of this file
import os,sys
D_=os.path.dirname(os.path.abspath(__file__));exec(open(D_+'/kit.py',encoding='utf8').read())
sys.path.insert(0,ART+'/big-enemy-moves/source');import rigs as RG,guilty as GU
Aim=RG.Aim
CLIPS={'Kart':16,'KartWheelie':24,'KartPitStop':24}      # loops, 30 fps, frame n+1 repeats frame 1
LITE=0
n_=lambda a,b:b if LITE else a
# ------------------------------------------------------------------ parts every pit crew has lying around
def tyre(b,bone,c,r,w,n=None):
 s=1 if c[0]>0 else -1;b.bone=bone;wheel(b,Matrix.Translation(V(c))@(frame(Y,Z,X) if s>0 else frame(-Y,Z,-X)),r,w,n or n_(11,9),LITE)
def pipe(b,P_,r,sw,n=8,sm=2,**k):b.tube(P_,r,sw,n_(n,5),sm=0 if LITE else sm,**k)
def flame(b,p,d,l,r):
 p,d=V(p),V(d).normalized();b.mat='glow';b.tube([p,p+d*l*.4,p+d*l],[r,r*1.15,.004],'glowgold',n_(7,5));b.tube([p+d*.01,p+d*l*.55],[r*.62,.004],'glowwhite',5) if not LITE else None;b.mat='paint'
def lamp(b,p,r,d=(0,-1,.05)):
 b.lathe([(r*.42,-r*.95),(r*.93,-r*.16),(r,r*.24),(r*.84,r*.32)],['navy','chrome','chrome'],n_(14,8),aim(p,d),cap=False);b.mat='glow';b.disc(V(p)-V(d).normalized()*r*-.02,d,r*.85,'glowwhite',n_(14,8),bulge=r*.28);b.mat='paint'
def flag(b,p,h,w=.72,k=.46,lean=.30):
 p=V(p);top=p+V((.04,lean,h));pipe(b,[p,p.lerp(top,.5)+V((0,-.06,0)),top],[.020,.016,.012],'coral',6)
 G=[[(top+V((.05*sin(3.2*t+j*.4),.02+w*t,-k*j/3-.06*t-.02*sin(4*t))),b.bone) for j in range(4)] for t in([i/6 for i in range(7)] if not LITE else [0,.5,1])]
 if LITE:G=[[r[0],(r[0][0]-Z*k,b.bone)] for r in G]
 cloth(b,G,'flag','coral',lambda u,v:(.02+.96*u,.98-.64*v),.025)
def spoiler(b,c,w,d,tilt,art,plate='coral',five=True):
 """w: half the width, d: half the depth"""
 M=T(c,(tilt,0,0));b.prism([(-w,-d*.6),(-w*.92,-d),(w*.92,-d),(w,-d*.6),(w,d),(-w,d)],.06 if w<1.5 else .06*w,art,plate,0 if LITE else .018,M,art=(art,-w,-d*1.02,w,d*1.02))
 q=d*1.35
 for s in(-1,1):
  E_=frame(Y,Z,X,V(c)+X*s*(w+.02));b.prism([(-q,-q*.85),(q*.95,-q*.85),(q*1.2,q*.75),(-q*.75,q*.95)],.05 if w<1.5 else .05*w,plate,'navy',0 if LITE else .012,E_)
  if five:b.disc(V(c)+V((s*(w+.05*max(1,w/1.5)),q*.08,0)),(s,0,0),q*.62,'five',n_(16,9))
def engine(b,M):
 # a V8 with more chrome than sense. Block 0.9 wide, 0.9 long, standing on z 0
 with b.on(M):
  b.box((.44,.86,.30),'navy',.04 if not LITE else 0,T((0,0,.15)),1)
  for s in(-1,1):
   with b.on(T((s*.24,0,.30),(0,s*38,0))):
    b.box((.26,.84,.26),'coral',.03 if not LITE else 0,T((0,0,.06)),1);b.box((.18,.74,.05),'chrome',0,T((0,0,.215)),1)
   for i in range(4):
    y=-.32+.215*i;pipe(b,[(s*.36,y,.26),(s*.60,y+.02,.22),(s*.70,y+.12,.44),(s*.70,y+.20,.68)],[.050,.056,.060,.070],'chrome',7);flame(b,(s*.70,y+.21,.67),(s*.1,.35,1),.24,.050) if i in((0,2) if not LITE else (1,)) else None
  b.box((.30,.66,.20),'chrome',.03 if not LITE else 0,T((0,0,.46)),1)
  for y in((-.20,0,.20) if not LITE else (0,)):b.lathe([(.075,.0),(.075,.10),(.125,.20),(.105,.20),(.05,.08)],['gold','gold','gold','ink'],n_(12,7),T((0,y,.54)) if not LITE else T((0,y,.54),s=(1.1,2.6,1)),cap=False)
def jack(b,h,w=.46):
 # scissors under the load. Its bone shrinks to nothing whenever nobody is being fixed
 b.bone='jack';b.box((w,w*1.5,.10),'red',0 if LITE else .03,T((0,0,.10)),1)
 for s in(-1,1):
  for y in(-w*.6,w*.6):b.lathe([(.085,-.03),(.085,.03)],'rubber',n_(10,7),aim((s*w*.55,y,.085),X))
  a,c=.16,h-.12;pipe(b,[(s*w*.24,w*.5,a),(s*w*.2,-w*.35,(a+c)/2),(s*w*.17,w*.4,c)],.045,'steel',6,0);pipe(b,[(s*w*.24,-w*.5,a),(s*w*.2,w*.35,(a+c)/2),(s*w*.17,-w*.4,c)],.045,'steel',6,0)
 b.lathe([(w*.36,h-.13),(w*.40,h-.10),(w*.40,h)],['navy','coral'],n_(12,8),I4);pipe(b,[(0,w*.8,.16),(0,w*1.9,.50),(0,w*3.2,1.15)],.034,'chrome',7,0);pipe(b,[(0,w*2.9,1.0),(0,w*3.3,1.20)],.055,'coral',6,0)
# ------------------------------------------------------------------ how a car moves
class Car:
 """HUB: name -> centre of the wheel. R: radius of each. Turns once in a loop of Kart"""
 def __init__(s,HUB,R,rear,lift=.45,tip=-32):s.HUB={k:V(c) for k,c in HUB.items()};s.R=R;s.rear=rear;s.lift=lift;s.tip=tip
 def at(s,clip,f):
  """F: where the body is, W: wheel -> matrix, a: 0 to tau once per loop, up: 1 while the jack holds"""
  N=CLIPS[clip];a=tau*(f-1)/N;W={}
  if clip=='Kart':
   F=at((0,0,.5),rot('Y',2.0*sin(a))@rot('X',1.2*sin(2*a)),(0,0,.030*sin(2*a)));W={k:at(c,rot('X',degrees(a))) for k,c in s.HUB.items()}
  elif clip=='KartWheelie':
   p=V((0,s.HUB[s.rear].y,s.R[s.rear]));F=at(p,rot('Z',5*sin(a))@rot('X',s.tip+6*sin(a))@rot('Y',4*sin(2*a)))
   for k,c in s.HUB.items():
    back=abs(c.y-p.y)<.05;W[k]=(at(p,rot('Z',5*sin(a))) if back else F)@at(c,rot('X',degrees(a)*(2 if back else 1)),(0,0,0) if back else (0,-.02,.08*sin(2*a+c.x)))
  else:
   F=at((0,0,.5),rot('Y',4*sin(4*a)),(0,0,s.lift+.05*sin(4*a)))
   for i,(k,c) in enumerate(s.HUB.items()):W[k]=F@at(c,rot('X',degrees(a)*(1 if i%2 else -1)),((.10 if c.x>.01 else -.10 if c.x<-.01 else 0),0,-.04+.09*sin(4*a+i*1.7)))
  return F,W,a
def put_wheel(F,W,k,c):return W[k]@V(c)
# ------------------------------------------------------------------ 1. tower breaker: a muscle car. What else
class Breaker(Car):
 who='tower-breaker'
 def __init__(s):s.F_=(.98,-.80,.62);s.B_=(.80,.86,.70);Car.__init__(s,{'wheel_FL':s.F_,'wheel_FR':(-.98,-.80,.62),'wheel_RL':s.B_,'wheel_RR':(-.80,.86,.70)},{'wheel_FL':.62,'wheel_RL':.70},'wheel_RL',.50,-30)
 bones={}
 def build(s,b):
  for k,c in s.HUB.items():tyre(b,k,c+X*(.05 if c.x>0 else -.05),s.R['wheel_FL' if '_F' in k else 'wheel_RL'],.62 if '_F' in k else .66,n_(13,9))
  b.bone='body';engine(b,T((0,.22,1.66),(4,0,0),1.0))
  for y in(-.06,.50):b.tube([(.62*sin(t),y,1.22+.50*-cos(t)) for t in(tau*i/n_(18,9) for i in range(n_(18,9)))],(.040,.085),'leather',5,up=Y,closed=True)
  # grille with his job title on it, lamps, and side pipes as thick as his arms
  P_=[(-.62,-.98,.66),(-.40,-1.34,.60),(0,-1.42,.60),(.40,-1.34,.60),(.62,-.98,.66)];pipe(b,P_,.075,'chrome',9);decal(b,(0,-1.50,.66),(0,-1,.10),1.06,.24,'muscle',back='gold')
  for q in(-1,1):
   pipe(b,[(q*.22,-.40,.98),(q*.26,-1.0,.72),(q*.30,-1.34,.62)],.045,'navy',6);lamp(b,(q*.66,-1.34,.78),.17)
   pipe(b,[(q*.34,.70,.92),(q*.34,1.16,.86),(q*.36,1.52,.98)],[.09,.115,.135],'chrome',10);flame(b,(q*.36,1.50,.97),(0,1,.25),.52,.105)
   pipe(b,[(q*.24,.78,1.18),(q*.42,1.16,1.52),(q*.44,1.30,1.90)],.055,'navy',7)
  spoiler(b,(0,1.32,1.94),1.05,.27,20,'deck');flag(b,(.28,.92,1.20),1.86)
  jack(b,.98,.60)
 def drive(s,r,clip,f):
  F,W,a=s.at(clip,f);sn=sin;up=clip=='KartPitStop';wh=clip=='KartWheelie'
  look=-34 if not wh else -14
  p={'all':F,'pelvis':(76,0,0,0,.66,.30),'spine':(2*sn(2*a),0,0),'chest':(-6,0,0),'neck':(-20,0,0),'head':(look-(6 if up else 0)+4*sn(2*a+1),5*sn(a),(5 if not up else 22)*sn(a)),
   'ik':[('upperarm'+q,'forearm'+q,'hand'+q,W['wheel_F'+q[1]]@V((e*.90,-.80,.62)),F.to_3x3()@V((e*.8,.5,.35)),None) for e,q in((1,'.L'),(-1,'.R'))]+[('thigh'+q,'calf'+q,'foot'+q,W['wheel_R'+q[1]]@V((e*.74,.86,.70)),F.to_3x3()@V((e*.7,-.6,.8)),None) for e,q in((1,'.L'),(-1,'.R'))]}
  return p,F,W,{}
# ------------------------------------------------------------------ 2. car hunter: a dragster, and nobody told the goose what the parachute is for
class Hunter(Car):
 who='car-hunter';bones={'chute1':((0,1.62,.98),'body'),'chute2':((0,2.55,1.02),'chute1')}
 def __init__(s):Car.__init__(s,{'wheel_FL':(.58,-1.95,.36),'wheel_FR':(-.58,-1.95,.36),'wheel_RL':(.92,.72,.86),'wheel_RR':(-.92,.72,.86)},{'wheel_FL':.36,'wheel_RL':.86},'wheel_RL',.46,-24)
 def build(s,b):
  for k,c in s.HUB.items():tyre(b,k,c,s.R['wheel_FL' if '_F' in k else 'wheel_RL'],.22 if '_F' in k else .72,n_(14,10) if '_R' in k else n_(9,7))
  b.bone='body'
  for q in(-1,1):   # rails, as long as they are pointless
   pipe(b,[(q*.42,1.10,.72),(q*.44,.2,.50),(q*.24,-1.0,.44),(q*.16,-2.02,.40)],.060,'coral',7);pipe(b,[(q*.42,.55,.98),(q*.42,-.35,.80),(q*.20,-1.9,.46)],.040,'coral',6)
   decal(b,(q*.375,-1.02,.60),(q,-.16,.12),1.36,.255,'honk',back='coral')
   b.prism([(-.68,-.128),(.68,-.128),(.68,.128),(-.68,.128)],.012,'coral',M=aim((q*.352,-1.016,.597),(q,-.16,.12)))   # its plain inside
   for i in range(n_(4,2)):
    y=-.02-(.17 if not LITE else .40)*i;pipe(b,[(q*.34,y,.92),(q*.62,y+.02,.88),(q*.86,y+.16,1.16)],[.050,.060,.078],'chrome',7);flame(b,(q*.85,y+.155,1.15),(q*.75,.45,1),.30,.058)
  b.tube([(-.58,-1.95,.36),(.58,-1.95,.36)],.040,'chrome',6);b.tube([(-.92,.72,.86),(.92,.72,.86)],.075,'chrome',7);pipe(b,[(-.20,-2.02,.42),(0,-2.30,.44),(.20,-2.02,.42)],[(.10,.06)]*3,'navy',7)
  b.box((.70,.60,.12),'navy',0 if LITE else .03,T((0,.62,.62)),1);pipe(b,[(0,1.05,.70),(0,1.40,.86),(0,1.62,.98)],.050,'chrome',6)
  flag(b,(-.36,1.05,.90),2.05)
  # the brake chute, packed by the pit crew and opened at the start
  b.bone='chute1';C=V((0,3.62,1.06));m=n_(16,8);rr=.86
  b.ball((0,1.64,.98),.09,'gold',n_(9,6),n_(6,4))
  for i in range(n_(8,5)):
   t=tau*(i+.5)/n_(8,5);b.tube([(0,1.64,.98),C+V((rr*.97*sin(t),-.40,rr*.97*cos(t)))],.014,'cream',4,ws=['chute1','chute2'])
  b.bone='chute2';prof=[(rr,-.42),(rr*.99,-.28),(rr*.86,.02),(rr*.58,.24),(rr*.16,.34)];b.lathe(prof,'carton',m,frame(-X,Z,Y,C),uv=lambda u,v:(1-abs(1-2*u),.05+.9*v),cap=False)
  b.lathe([(q-.03,z-.02) for q,z in prof[::-1]],'cream',m,frame(-X,Z,Y,C),cap=False);b.ring((0,0,-.42),rr,.030,'cream',m,4,M=frame(-X,Z,Y,C))
  jack(b,.86,.52)
 def drive(s,r,clip,f):
  F,W,a=s.at(clip,f);sn=sin;up=clip=='KartPitStop';wh=clip=='KartWheelie';fl=sn(2*a);w=20 if wh else 0
  p={'all':F,'body':(-4,0,0,0,.10,-.06),'tail':(8*fl,0,8*sn(a)),'neck_1':(12+3*fl+w*.6,0,3*sn(a)),'neck_2':(2-3*sn(2*a-.6)+w*.3,0,4*sn(a)),'beak':(-6+4*fl+(-14 if up else 0),6*sn(a),5*sn(a)+(16*sn(a) if up else 0)),'jaw':(16+10*fl,0,0),
   # he has brought his own spoiler
   'wing_1.L':(0,-34-5*fl,-6),'wing_2.L':(0,34+9*sn(2*a-.7),-10),'wing_1.R':(0,34+5*fl,6),'wing_2.R':(0,-34-9*sn(2*a-.7),10),
   'rider':(-10+4*fl,3*sn(a),0),'rider_head':(6-5*fl,0,(24 if up else 8)*sn(a)),'arm_lance':(4*fl,0,0),'noodle_1':(-6-4*sn(2*a-.5),0,0),'noodle_2':(-8-7*sn(2*a-1),0,3*sn(a)),'noodle_3':(-10-10*sn(2*a-1.5),0,5*sn(a)),
   'ik':[('thigh'+q,'shin'+q,'foot'+q,F@V((e*.62,.60,.80)),F.to_3x3()@V((e*.3,-1,.2)),None) for e,q in((1,'.L'),(-1,'.R'))]}
  c=1 if not up else .0;ex={'chute1':F@at((0,1.62,.98),rot('X',4*sn(2*a)+(46 if wh else 0)-(62 if up else 0))@rot('Z',9*sn(a)))};ex['chute2']=ex['chute1']@at((0,2.55,1.02),rot('X',5*sn(2*a-1))@rot('Z',12*sn(a-1)))@(I4 if c else at((0,2.55,1.02),scl(.55,1.05,.55)));return p,F,W,ex
# ------------------------------------------------------------------ 3. kite surfer: a kite buggy. The manta is the engine
class Kiter(Car):
 who='kite-surfer';bones={'fork':((0,-.62,.80),'body')}
 def __init__(s):Car.__init__(s,{'wheel_F':(0,-1.08,.44),'wheel_L':(.86,.62,.52),'wheel_R':(-.86,.62,.52)},{'wheel_F':.44,'wheel_L':.52},'wheel_L',.46,-26)
 def build(s,b):
  tyre(b,'wheel_L',s.HUB['wheel_L'],.52,.46,n_(12,9));tyre(b,'wheel_R',s.HUB['wheel_R'],.52,.46,n_(12,9))
  # front wheel, painted on both sides
  b.bone='wheel_F';c=s.HUB['wheel_F'];wheel(b,Matrix.Translation(c)@frame(Y,Z,X),.44,.26,n_(12,9),LITE);b.disc(c-X*.125,-X,.40,'wheel',n_(12,9),bulge=.01)
  b.bone='fork'
  for q in(-1,1):pipe(b,[(q*.20,-1.08,.44),(q*.21,-.96,.86),(q*.08,-.66,.98)],.036,'chrome',7);b.tube([(q*.19,-1.08,.44),(q*.42,-1.08,.44)],.042,'navy',6,ends=not LITE)
  b.tube([(0,-.60,.72),(0,-.68,1.06)],.060,'coral',8);lamp(b,(0,-.86,1.16),.15,(0,-1,.06));decal(b,(0,-1.13,.985),(0,-1,.30),.40,.20,'splash')
  b.bone='body'
  pipe(b,[(0,-.60,.80),(0,-.10,.40),(0,.62,.40)],.060,'coral',8);b.tube([(-.86,.62,.52),(-.3,.62,.42),(.3,.62,.42),(.86,.62,.52)],.055,'coral',7)
  # half a bucket for a seat, with a number on the back
  b.loft([((0,.44,.42),X*.30,Y*.30),((0,.46,.52),X*.38,Y*.36),((0,.52,.74),X*.42,Y*.38),((0,.60,1.02),X*.42,Y*.34)],'navy',n_(14,8),cap=False,ring=lambda i,x,y:(x,max(y,-.35 if i>1 else -1)));b.loft([((0,.60,1.02),X*.38,Y*.30),((0,.52,.74),X*.38,Y*.34),((0,.46,.55),X*.32,Y*.30)],'coral',n_(14,8),ring=lambda i,x,y:(x,max(y,-.40 if i<2 else -1)),cap=False)
  b.disc((0,.955,.90),(0,1,-.18),.20,'five',n_(16,9));spoiler(b,(0,1.24,1.02),.66,.17,16,'deck',five=False)
  for q in(-1,1):pipe(b,[(q*.24,.80,.52),(q*.28,1.12,.66),(q*.28,1.22,.98)],.030,'navy',6)
  flag(b,(.34,.86,.58),1.75);jack(b,.78,.44)
 def drive(s,r,clip,f):
  F,W,a=s.at(clip,f);sn=sin;up=clip=='KartPitStop';wh=clip=='KartWheelie';fl=sn(2*a);st=9*sn(a);K=at((0,-.35,4.15),rot('X',14+4*sn(a) if not up else -4+4*sn(a))@rot('Y',7*sn(a)),(.10*sn(a),-1.75 if not up else -.35,(-.70 if not up else -.35)+.08*fl))
  Fi=F.inverted();q=(Fi@K@V((0,-.35,4.15)))-V((0,-.35,4.15));e=(Fi@K).to_3x3().to_euler();fs=a*(1 if clip=='Kart' else 2)
  p={'all':F,'kite':(degrees(e.x),degrees(e.y),degrees(e.z),q.x,q.y,q.z),'hips':(-14+2*fl,2*sn(a),0,0,.36,-.24),'chest':(4+3*fl,0,3*sn(a)),'head':(8-3*fl,3*sn(a),(22 if up else 7)*sn(a)),'wedgie':(0,0,0,0,-.10,-.10),
   'arm_1.L':Aim((.75,-.45,.35),'chest'),'arm_2.L':Aim((.35+.2*fl,-.2,1),'chest'),'arm_1.R':Aim((-.70,-.60,.15),'chest'),'arm_2.R':Aim((-.05,-.7,.7+.2*fl),'chest'),
   'thigh.L':Aim((.20,-1,.22),'hips'),'thigh.R':Aim((-.20,-1,.22),'hips'),'shin.L':Aim((.10,-1,-.62+.04*sn(a)),'hips'),'shin.R':Aim((-.10,-1,-.62-.04*sn(a)),'hips'),'board':(0,0,0,0,.44,.12),'tail_1':(-6+8*sn(a-1),0,8*sn(a)),'tail_2':(-6+10*sn(a-2),0,14*sn(a-.8))}
  for d,k in((1,'.L'),(-1,'.R')):p['fin_1'+k]=(0,-d*(4+13*sn(fs)),0);p['fin_2'+k]=(0,-d*(2+17*sn(fs-.9)),0)
  fk=F@at((0,-.62,.80),rot('Z',st if not up else 26*sn(a)));W=dict(W);W['wheel_F']=fk@Fi@W['wheel_F'] if clip!='Kart' else at((0,-.62,.80),rot('Z',st))@W['wheel_F'];return p,F,W,{'fork':fk}
# ------------------------------------------------------------------ 4. small surfer: a wind-up toy with the biggest key on the beach
class Small(Car):
 who='small-surfer';bones={'key':((0,.40,.62),'body')}
 def __init__(s):Car.__init__(s,{'wheel_FL':(.62,-.24,.35),'wheel_FR':(-.62,-.24,.35),'wheel_RL':(.44,.60,.42),'wheel_RR':(-.44,.60,.42)},{'wheel_FL':.35,'wheel_RL':.42},'wheel_RL',.36,-30)
 def build(s,b):
  for k,c in s.HUB.items():tyre(b,k,c,s.R['wheel_FL' if '_F' in k else 'wheel_RL'],.28 if '_F' in k else .36,n_(10,8))
  b.bone='body'
  b.box((.34,.74,.10),'coral',0 if LITE else .03,T((0,.14,.27)),1);b.box((.26,.30,.12),'gold',0 if LITE else .03,T((0,.52,.46)),1);b.tube([(-.44,.60,.42),(.44,.60,.42)],.045,'chrome',6)
  pipe(b,[(-.40,-.30,.30),(-.24,-.66,.26),(0,-.72,.26),(.24,-.66,.26),(.40,-.30,.30)],.045,'chrome',7)
  for q in(-1,1):lamp(b,(q*.25,-.74,.32),.095);pipe(b,[(q*.13,.62,.40),(q*.14,.80,.42)],[.045,.062],'chrome',7);flame(b,(q*.14,.79,.42),(0,1,.2),.26,.05);pipe(b,[(q*.15,.50,.50),(q*.20,.60,.80),(q*.20,.56,1.17)],.026,'navy',6)
  flag(b,(.24,.62,.50),1.72,.62,.42)
  b.bone='key';K=aim((0,.44,.54),(0,.62,.80),X)
  with b.on(K):
   b.lathe([(.035,-.06),(.035,.30)],'gold',7);b.lathe([(.075,.02),(.075,.09)],'chrome',n_(10,6))
   for q in(-1,1):b.loft([((0,q*(.17+.135*cos(t)),.43+.135*sin(t)),V((.055,0,0)),V((0,cos(t),sin(t)))*.055) for t in(tau*i/n_(12,7) for i in range(n_(12,7)))],'gold',n_(6,4),cap=False,closed=True)
  jack(b,.56,.30)
 def drive(s,r,clip,f):
  F,W,a=s.at(clip,f);sn=sin;up=clip=='KartPitStop';wh=clip=='KartWheelie';fl=sn(2*a);R3=F.to_3x3()
  p={'all':F,'body':(82,0,0,0,.24,.22),'head':(-70-(4 if up else 0)+(26 if wh else 0)+6*fl,4*sn(a),(26 if up else 9)*sn(a)),'board':(0,0,90,0,.56,.055+.005*fl)}
  for e,q in((1,'.L'),(-1,'.R')):
   for n,k,t in(('arm','wheel_F',(e*.62,-.24,.35)),('leg','wheel_R',(e*.44,.60,.42))):p[n+q]=('hub',W[k+q[1]]@V(t),k+q[1])
  ax=(R3@V((0,.62,.80))).normalized();key=F@at((0,.44,.54),Matrix.Rotation(-a*(1 if not up else -2),4,V((0,.62,.80)).normalized()));return p,F,W,{'key':key}
# ------------------------------------------------------------------ 5. crowd carrier: the family car. Nine children, two steering wheels
class Family(Car):
 who='crowd-carrier';UP=.62;bones={'steer_L':((.62,-1.36,1.92),'body'),'steer_R':((-.62,-1.36,1.92),'body'),'bags':((0,1.62,1.10),'body')}
 def __init__(s):Car.__init__(s,{'wheel_FL':(1.42,-1.42,.66),'wheel_FR':(-1.42,-1.42,.66),'wheel_RL':(1.46,1.30,.74),'wheel_RR':(-1.46,1.30,.74)},{'wheel_FL':.66,'wheel_RL':.74},'wheel_RL',.50,-20)
 def build(s,b):
  for k,c in s.HUB.items():tyre(b,k,c,s.R['wheel_FL' if '_F' in k else 'wheel_RL'],.50 if '_F' in k else .62,n_(13,9))
  b.bone='body'
  # a tub on wheels: long nose, open top, no seats left
  S_=[(-2.55,.30,.62,.16),(-2.30,.66,.66,.26),(-1.60,1.00,.72,.34),(-.60,1.16,.74,.38),(.80,1.16,.74,.38),(1.70,.98,.76,.36),(1.95,.80,.78,.28)]
  b.loft([((0,y,z),X*w,Z*h) for y,w,z,h in S_],'teal',n_(18,10),k=.62)
  b.tube([(1.10*sin(t),.02-1.16*cos(t),1.10) for t in(tau*i/n_(22,12) for i in range(n_(22,12)))],(.085,.085),'cream',n_(7,5),up=Z,closed=True)
  for q in(-1,1):
   for y,ww in((-1.42,1.42),(1.30,1.46)):b.tube([(q*.6,y,.70),(q*ww,y,.66 if y<0 else .74)],.075,'navy',6)
   decal(b,(q*1.20,-.10,.70),(q,0,-.02),1.34,.251,'there');lamp(b,(q*.46,-2.42,.80),.17);pipe(b,[(q*.40,1.80,.60),(q*.42,2.14,.60),(q*.44,2.40,.74)],[.08,.10,.12],'chrome',9);flame(b,(q*.44,2.38,.73),(0,1,.35),.46,.095)
   pipe(b,[(q*.52,-1.86,.96),(q*.60,-1.52,1.62),(q*.62,-1.38,1.90)],.040,'navy',6)
   b.bone='steer_'+('L' if q>0 else 'R')
   with b.on(aim((q*.62,-1.36,1.92),(0,.55,.80))):
    b.ring((0,0,0),.27,.042,'red',n_(18,10),n_(6,4));b.lathe([(.07,-.04),(.09,.03),(0,.05)],'gold',n_(9,6))
    for i in range(3):b.tube([(0,0,0),(.27*sin(tau*i/3),.27*cos(tau*i/3),0)],.026,'chrome',5)
   b.bone='body'
  pipe(b,[(-.95,-2.28,.52),(-.55,-2.64,.50),(.55,-2.64,.50),(.95,-2.28,.52)],.075,'chrome',9)
  decal(b,(0,2.06,.92),(0,1,.12),1.50,.281,'there')
  # luggage for one weekend
  b.bone='bags';b.box((1.30,.62,.36),'leather',0 if LITE else .05,T((0,1.62,1.26)),1);b.box((1.02,.54,.32),'coral',0 if LITE else .05,T((.06,1.64,1.60),(0,0,6)),1);b.box((.66,.46,.28),'yellow',0 if LITE else .05,T((-.10,1.62,1.90),(0,0,-9)),1)
  for x in(-.36,.36):b.box((.07,.66,1.00),'navy',0,T((x,1.62,1.56)),1) if not LITE else None
  b.ball((.18,1.60,2.20),.20,lambda i,j:('red','white')[(j//2)%2],n_(12,8),n_(8,5))
  b.bone='body'
  for q in(-1,1):pipe(b,[(q*.80,1.86,.92),(q*.98,2.10,1.60),(q*.98,2.10,2.52)],.055,'navy',7)
  spoiler(b,(0,2.12,2.56),1.34,.32,18,'deck');flag(b,(-.84,1.90,1.00),3.20,.95,.60);jack(b,.52,.80)
 def drive(s,r,clip,f):
  F,W,a=s.at(clip,f);sn=sin;up=clip=='KartPitStop';wh=clip=='KartWheelie';fl=sn(2*a);R3=F.to_3x3();lean=(10 if clip=='Kart' else -2 if wh else 0)
  p={'all':F@Matrix.Translation(Z*s.UP),'hem':(0,0,0),'base':(-lean*.4+1.5*fl,2.5*sn(a),0),'mid':(-lean*.6-2*sn(2*a-.5),3.5*sn(a-.5),0),'top':(-lean*.2+(8 if wh else 2)-3*sn(2*a-1),4*sn(a-1),0),'head':(4+(12 if wh else 0)-5*sn(2*a-1.4),6*sn(a-1.4),(18 if up else 6)*sn(a))}
  t={}
  for e,q,k in((1,'L',1),(-1,'R',-1)):
   st=k*(26*sn(a)+(10*sn(2*a)));c=V((e*.62,-1.36,1.92));m=F@at(c,Matrix.Rotation(radians(st),4,V((0,.55,.80)).normalized()));t['steer_'+q]=m;g=m@(c+V((e*.20,.06,.12)));p.setdefault('ik',[]).append(('arm.'+q,'cuff.'+q,'hands' if e>0 else 'kid_cuff',g,R3@V((e*1,.35,-.3)),None))
  for i,n in enumerate(GU.ORDER):p[n]=(5*sn(2*a+i),0,16*sn(a+i*1.3)*(1.4 if up else 1),0,0,.02*sn(2*a+i*1.9))
  p['feet_A']=(0,0,0,0,0,0);p['feet_B']=(0,0,0,0,0,0)
  t['bags']=F@at((0,1.62,1.10),rot('X',4*sn(2*a-.6)),(0,0,.03*abs(sn(2*a))));p['_hat']=((-12 if clip=='Kart' else 0)+4*sn(2*a-1.8),0,0);return p,F,W,t
KARTS=[Breaker,Hunter,Kiter,Small,Family]
# ------------------------------------------------------------------ putting drivers and karts together
def solve(car,r,p):
 """A pose of the driver. ('hub', point, wheel): a limb that is the axle itself, so it turns with its wheel"""
 hub={k:v for k,v in p.items() if isinstance(v,tuple) and v and v[0]=='hub'};hat=p.pop('_hat',None);p={k:v for k,v in p.items() if k not in hub}
 if hub:
  r.solve({**p})
  for k,(_,t,w) in hub.items():
   j=r.M[k].translation.copy();p[k]=Aim(V(t)-j)
 out=GU.wear(r,p,hat) if hat else r.solve(p)
 return out,hub
def driver_clip(car,r,clip):
 def fn(t):
  f=t%CLIPS[clip]+1;p,F,W,_=car.drive(r,clip,f);out,hub=solve(car,r,p)
  for k,(_,q,w) in hub.items():
   M=r.M[k];j=M.translation;d=(V(q)-j).normalized();a=tau*(f-1)/CLIPS[clip];n=2 if clip=='KartWheelie' and 'R' in w[6:7] else 1
   if clip=='KartPitStop':n=1 if list(car.HUB).index(w)%2 else -1
   ang=a*n*(1 if d.x>0 else -1);M2=at(j,Matrix.Rotation(ang,4,d))@M;out[k]=(M@out[k].inverted()).inverted()@M2
  return out
 return r.clip(clip,CLIPS[clip],fn)
def kart(car):
 """Mesh, lighter mesh, skeleton and clips of one kart"""
 global LITE
 collection('Kart '+car.who);h={'root':((0,0,0),None),'body':((0,0,.5),'root'),'jack':((0,0,0),'root')};h.update(car.bones);h.update({k:(c,'fork' if k=='wheel_F' else 'root') for k,c in car.HUB.items()})
 if 'wheel_F' in h:h['wheel_F']=(h['wheel_F'][0],'fork')
 rig=armature('KartRig_'+car.who,bone_table(h));ob=[]
 for LITE in(0,1):b=B();car.build(b);ob.append(b.make('Kart_'+car.who+('_LOD1' if LITE else ''),rig=rig,sharp=48))
 LITE=0
 def pose(clip,f):
  _,F,W,t=car.drive(None,clip,f);D={'root':I4,'body':F,'jack':I4 if clip=='KartPitStop' else Matrix.Scale(.002,4)};D.update(W);D.update(t);move(rig,D)
 for c,n in CLIPS.items():
  if rig.animation_data:
   for t in rig.animation_data.nla_tracks:t.mute=True
  clip(rig,c,n+1,lambda f:pose(c,(f-1)%n+1),1)
 rest(rig);return rig,ob
# ------------------------------------------------------------------ for whoever is too big for a pit stop: four wheels and a wing, one mesh each. Made for a boss of 8 m
def boss_parts():
 global LITE
 collection('Boss parts');out=[]
 for LITE in(0,1):
  x=0
  for n,s in(('FL',1),('FR',-1),('RL',1),('RR',-1)):
   k=1.5 if n[0]=='F' else 1.7;b=B();M=frame(Y,Z,X) if s>0 else frame(-Y,Z,-X);wheel(b,M,k,1.25 if n[0]=='F' else 1.45,n_(18,11),LITE)
   # the bolt that holds it, with a nut as big as a crab. It reaches 1.2 m into the boss
   with b.on(M):
    b.lathe([(.24,-1.9),(.24,.60)],'steel',n_(12,7));q=k*(.37 if n[0]=='F' else .38)
    b.lathe([(.46,.56),(.52,.62),(.52,.98),(.42,1.06),(0,1.06)],['gold','gold','gold','brass'],6);b.lathe([(.60,-1.0),(.70,-.94),(.70,-.70),(.56,-.64)],'chrome',n_(16,9),cap=False)
   out.append(b.make('BossKart_Wheel_'+n+('_LOD1' if LITE else ''),sharp=48))
  b=B();sg=2.9
  for q in(-1,1):b.tube([(q*.9,-.55,.0),(q*1.2,.35,.75),(q*1.35,.62,1.75)],[.17,.15,.14],'navy',n_(9,6),sm=0 if LITE else 3);b.box((.62,.50,.18),'chrome',0 if LITE else .05,T((q*.9,-.55,.0)),1);[b.lathe([(.10,.0),(.10,.12),(0,.12)],'gold',6,T((q*.9+x_,-.55+y_,.09))) for x_ in(-.2,.2) for y_ in(-.15,.15)] if not LITE else None
  spoiler(b,(0,.70,1.95),3.05,.62,20,'heavy')
  for q in(-1,1):   # two exhausts, so the last crab has something to light
   b.tube([(q*.38,-.35,.05),(q*.42,.60,.22),(q*.46,1.30,.62)],[.18,.24,.30],'chrome',n_(12,7),sm=0 if LITE else 3);flame(b,(q*.46,1.26,.60),(0,1,.55),1.25,.24)
  out.append(b.make('BossKart_Wing'+('_LOD1' if LITE else ''),sharp=48))
 LITE=0
 for i,o in enumerate(out):o.location=(((-4,-8,4,8,0)[i%5]),16,1.7 if i%5<4 else 0)
 return out
def rows():return CLIPS
# ------------------------------------------------------------------ the file
def light_driver(who):
 with bpy.data.libraries.load(ART+'/'+RG.WHO[who][0]) as (src,_):lod=max(i for i in range(5) if RG.WHO[who][3]%i in src.objects)
 return RG.Rig(who,lod)
def build(names=None,lod=None):
 """Everything in the open scene: [(car, driver, kart skeleton, [mesh, light mesh], {clip: action})]"""
 begin();out=[]
 for k in KARTS:
  if names and k.who not in names:continue
  car=k();rig,ob=kart(car);r=RG.Rig(car.who,lod) if lod is not None else light_driver(car.who);acts={c:driver_clip(car,r,c) for c in CLIPS};out.append((car,r,rig,ob,acts))
 return out
def main(folder):
 S=build();P_=boss_parts();sc=bpy.context.scene;x=0
 COLOUR={'tower-breaker':(.75,.12,.10),'crowd-carrier':(.36,.16,.62),'car-hunter':(.92,.80,.55),'kite-surfer':(.95,.35,.55),'small-surfer':(.95,.62,.20)};keep=set(P_)
 used={id(a) for s in S for a in s[4].values()}|{id(st.action) for s in S for t in s[2].animation_data.nla_tracks for st in t.strips}
 mine=[a for s in S for a in s[4].values()]+[st.action for s in S for t in s[2].animation_data.nla_tracks for st in t.strips]
 for a in list(bpy.data.actions):
  if a not in mine:bpy.data.actions.remove(a)
 for (car,r,rig,ob,acts) in S:
  # drivers only as light previews in one colour. In the game the clips go on the finished characters, whatever they wear
  m=bpy.data.materials.new('Preview_'+car.who);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*COLOUR[car.who],1);m.diffuse_color=(*COLOUR[car.who],1)
  for o in r.meshes:o.name=car.who+'-preview';o.data.materials.clear();o.data.materials.append(m);[setattr(p,'material_index',0) for p in o.data.polygons]
  r.arm.name=car.who;r.arm.animation_data.action=None
  for q in r.arm.pose.bones:q.matrix_basis=I4.copy()
  for t in rig.animation_data.nla_tracks:
   t.mute=t.name!='Kart';a=t.strips[0].action;a.name='%s-kart_%s'%(car.who,t.name);a.use_fake_user=True
  for c,a in acts.items():a.name='%s_%s'%(car.who,c);t=r.arm.animation_data.nla_tracks.new();t.name=c;st=t.strips.new(c,1,a);st.action_slot=a.slots[0];t.mute=c!='Kart'
  r.arm.location=rig.location=(x,0,0);x+=5.5;keep|={r.arm,rig,*ob,*r.meshes};ob[1].hide_render=True;ob[1].hide_set(True)
  print('OUT',car.who,'|',tris(ob[0]),'|',tris(ob[1]),'|',len(rig.data.bones),'bones')
 for o in P_:
  if o.name.endswith('_LOD1'):o.hide_render=True;o.hide_set(True)
 for o in P_[:5]:print('OUT',o.name,tris(o),tris(bpy.data.objects[o.name+'_LOD1']),[round(q,2) for q in o.dimensions])
 for o in list(bpy.data.objects):
  if o not in keep:bpy.data.objects.remove(o)
 collection('Studio (not exported)')
 for n,e,r_ in(('Key',3.6,(.8,0,-.6)),('Rim',2,(-1,0,.35))):l=bpy.data.lights.new(n,'SUN');l.energy=e;l.angle=.2;q=bpy.data.objects.new(n,l);COL.objects.link(q);q.rotation_euler=r_
 sc.frame_start,sc.frame_end=1,17;sc.frame_set(1)
 for m in list(bpy.data.materials):
  if not m.users:bpy.data.materials.remove(m)
 for i in list(bpy.data.images):
  if 'Crab' not in i.name:bpy.data.images.remove(i)
 bpy.data.orphans_purge(do_recursive=True);bpy.ops.file.pack_all();TD={'__name__':'tidy','__file__':'x'};exec(open(os.path.join(ART,'super-weapons','source','tidy.py'),encoding='utf8').read(),TD);TD['tidy_save'](folder+'/enemy-karts.blend')
 # one GLB each
 os.makedirs(folder+'/glb',exist_ok=True)
 def out(name,obs,anim):
  bpy.ops.object.select_all(action='DESELECT')
  for o in obs:o.hide_set(False);o.select_set(True)
  bpy.ops.export_scene.gltf(filepath='%s/glb/%s.glb'%(folder,name),export_format='GLB',use_selection=True,export_animations=anim,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_image_format='AUTO')
 for (car,r,rig,ob,acts) in S:
  for o in(r.arm,rig):
   o.location=(0,0,0)
   for t in o.animation_data.nla_tracks:t.mute=False
  out('kart-'+car.who,[rig,ob[0]],True);out('kart-%s-lod1'%car.who,[rig,ob[1]],False);out('driver-'+car.who,[r.arm]+r.meshes,True)
 for o in P_:o.location=(0,0,0)
 out('boss-kart',P_[:5],False);out('boss-kart-lod1',P_[5:],False);print('OUT saved karts')
if __name__=='__main__':main(os.path.abspath(sys.argv[-1]) if len(sys.argv)>1 and not sys.argv[-1].endswith('.py') else ROOT)
