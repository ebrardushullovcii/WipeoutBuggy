"""The base tower: ramp, feet, Kicker and her kid. Runs inside build.py. L is her left, at +X."""
import ramp
from ramp import DECK,HALF,STAND
SH=V((1.95,.05,11.4));UP,LOW=1.95,2.35                     # shoulder and arm lengths, upper arm and elbow to palm
HIP=V((1.8,.05,8.75));KNEE=V((4.62,-.35,5.75));ANK=V((4.5,.35,2.75))
NECK=V((0,.1,12.0));HEAD=V((0,.1,13.2))
mx=lambda p,s:V((p[0]*s,p[1],p[2]))
def strip(rows,m,uv,smooth=True):
 "open surface; uv(j,i) per corner"
 b=len(G.vs);n=len(rows[0]);G.vs.extend([V(p) for r in rows for p in r])
 for j in range(len(rows)-1):
  for i in range(n-1):q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)];face([b+a*n+c for a,c in q],m(j,i) if callable(m) else m,[uv(a,c) for a,c in q],smooth)
def outer(y,kind):                                          # where the mat meets the ground
 return DECK+max(.02,ramp.profile(y,kind)/ramp.SIDE)
def mat_z(x,y,kind):return max(0,ramp.profile(y,kind)-ramp.SIDE*max(0,abs(x)-DECK))
def deck_mesh(kind,edge=orange):
 N=12;ys=[HALF*(1-j/(2*N)) for j in range(2*N+1)]           # from the end up to the crest
 for sy in(1,-1):
  rows=[[(x*sy*-1,y*sy,ramp.profile(y,kind)) for x in[DECK*(2*i/6-1) for i in range(7)]] for y in ys]
  strip(rows,deck,lambda j,i:(i/6,(j%N)/N if j%N or not j else 1.))if 0 else [strip(rows[k*N:(k+1)*N+1],deck,lambda j,i:(i/6,j/N)) for k in(0,1)]
 for sx in(1,-1):
  E=[(sx*(DECK+.01),y,ramp.profile(y,kind)) for y in[HALF*(1-j/16) for j in range(33)]]
  pipe([(x,y,z-.05) for x,y,z in E],.115,edge,6,colors=lambda i,j:cream if (j//2)%4==3 else edge)
  w=[y for y in[3.1-j*.31 for j in range(21)]]               # the side wall behind the sneaker
  strip([[(sx*DECK,y,z) for y in (w if sx<0 else w[::-1])] for z in(STAND-.05,)]+[[(sx*DECK,y,ramp.profile(y,kind)-.05) for y in (w if sx<0 else w[::-1])]],navy,lambda j,i:(i/20,j))
 for sy in(1,-1):strip([[(-x*sy,sy*HALF,z) for x in(-DECK,0,DECK)] for z in(.0,-.8)],navy,lambda j,i:(i/2,j))
def mats_mesh(kind,m=mat):
 for sx in(1,-1):
  for sy in(1,-1):
   ys=[3.02+(HALF-3.02)*j/10 for j in range(11)];R=[]
   for y in ys:
    xo=outer(y,kind);R.append([(sx*(DECK+(xo-DECK)*i/5),sy*y,ramp.profile(y,kind)-ramp.SIDE*(xo-DECK)*i/5) for i in range(6)]+[(sx*(xo+.02),sy*y,-.8)])
   if sx*sy>0:R=R[::-1]
   strip(R,m,lambda j,i:(j/10,i/6));q=[V(p) for p in(R[-1] if sx*sy>0 else R[0])]
   q=q+[V((q[0].x,q[0].y,-.8))];i=len(G.vs);G.vs.extend(q);face(list(range(i,i+len(q))) if sx*sy<0 else list(range(i,i+len(q)))[::-1],navy,smooth=False)
   pipe([(sx*outer(y,kind)*.995,sy*y,.03) for y in ys],.07,cream,6)
# ---- ground pieces that never change
start()
for s in(1,-1):
 box((s*4.45,0,STAND/2-.4),(2.0,6.0,STAND+.8),navy,.09,radius=.25);box((s*4.45,0,STAND-.09),(2.06,6.06,.12),cream,.03,radius=.27)
 g=[(x,y) for x,y in ramp.guide() if x<5.4]
 E=[(DECK+.14,1.5)]+[(x,y) for x,y in sorted({(round(a,3),round(b,3)) for a,b in g if b>1.5},key=lambda q:q[1])]
 for sy in(1,-1):                                            # soft bumpers: the funnel
  Q=catmull([(x+.40,y-.1,0) for x,y in E if y>2.2][::1],3);r=.34
  Q=[V((s*q.x,sy*q.y,max(.0,mat_z(q.x-.1,q.y,'base'))+.30)) for q in Q];k=len(Q)
  pipe(Q,[r*(.55 if i in(0,k-1) else .9 if i in(1,k-2) else 1) for i in range(k)],orange,14,colors=lambda i,j:cream if j%4==3 else orange)
  for i in range(3,k-2,6):q=Q[i];pipe([q+(Q[i+1]-Q[i-1]).normalized()*.0+V((0,0,0))+a for a in[V((s*.0,0,0))]]*2 if 0 else [q-Z*.1,q+Z*.43],.05,steel,6)
root=done('KK_Base',O)
deck_mesh('base');mats_mesh('base');done('KK_Ramp',O,'KK_Base')
# ---- legs: one leg is a jacket-green trouser, a sock and a sneaker
def sneaker(c,L,W,H,main,sole,trim,s,toe=cream,sock=True):
 "c: middle of the sole on the ground, toe to -Y. L long, W wide, H high at the ankle"
 c=V(c);out=[];pr=[(-.5,.30,.17),(-.47,.62,.30),(-.38,.88,.40),(-.24,.99,.43),(-.08,.96,.52),(.08,.88,.74),(.22,.84,.94),(.36,.82,.99),(.46,.66,.86),(.50,.36,.62)]
 for lift,g,h,mm in((0,1.05,.10,sole),(.10,1.09,.11,trim)):  # sole
  poly=[];n=26
  for i in range(n):
   a=tau*i/n;y=-.5*cos(a);w=smooth_w(pr,y);poly.append((sin(a)*0+ (1 if sin(a)>0 else -1)*w*W/2*g*(abs(sin(a))**.35),y*L*1.03))
  slab(c+Z*(lift+h/2)*H,X,Y,Z,[(x,y) for x,y in poly],h*H,mm,.02*H,True)
 rows=[];k=16                                                # upper
 for y,w,h in pr:
  r=[]
  for i in range(k):
   a=pi*i/(k-1);e=.62;r.append(c+V((-cos(a)/abs(cos(a) or 1)*abs(cos(a))**e*w*W/2,y*L,(.18+max(0,sin(a))**e*(h-.18))*H)))
  rows.append(r)
 join([r[::-1] for r in rows],main,k,True,True,colors=lambda i,j:toe if j<2 else main,wrap=False)
 ball(c+V((0,-.36*L,.27*H)),(W*.46,L*.145,H*.20),toe,14,7)
 for j in range(4):                                          # laces
  t=j/3;y=-.17*L+t*.20*L;z=(.50+t*.33)*H
  pipe([c+V((x*W*.31,y+abs(x)*.02*L,z-abs(x)**2*.10*H)) for x in(-1,-.5,0,.5,1)],.035*H,cream,6)
 for d in(1,-1):                                             # one fat arrow up on each side, our own mark
  p=c+V((d*W*.455,.13*L,.50*H));slab(p,Y*d,Z,X*d,[(q[0]*H*.5,q[1]*H*.5) for q in((-.32,-.25),(0,-.02),(.32,-.25),(.32,.05),(0,.30),(-.32,.05))],.07*H,trim,.012)
def smooth_w(pr,y):
 for a,b in zip(pr,pr[1:]):
  if a[0]<=y<=b[0]:t=(y-a[0])/(b[0]-a[0]);t=t*t*(3-2*t);return a[1]+(b[1]-a[1])*t
 return pr[0][1] if y<0 else pr[-1][1]
def trouser(s,to_ankle=True,knee=None):
 hip=mx(HIP,s);kn=mx(knee or KNEE,s);an=mx(ANK,s)
 pts=catmull([hip+V((-s*.15,0,.12)),hip.lerp(kn,.33)+V((s*.12,-.16,.30)),hip.lerp(kn,.72)+V((s*.12,-.12,.22)),kn+V((0,-.05,.0)),kn.lerp(an,.45)+V((s*.10,0,0)),an+V((0,0,.12))] if to_ankle else [hip+V((-s*.15,0,.12)),hip.lerp(kn,.33)+V((s*.12,-.16,.30)),hip.lerp(kn,.72)+V((s*.12,-.12,.22)),kn+V((0,-.03,.18)),kn+(V((0,.0,-.55)) if knee is None else KD*.55)],4)
 rr=smooth1([1.02,1.14,1.10,1.03,.98,1.0] if to_ankle else [1.02,1.14,1.10,1.05,1.0],4);k=len(pts)
 rr=[r*(1+.022*sin(i*2.6)) for i,r in enumerate(rr)]
 pipe(pts,rr,lime,26);c=pts[-1];d=(pts[-1]-pts[-2]).normalized()
 ring(c-d*.02,d,rr[-1]*.93,.17,navy,26,8);ring(c-d*.25,d,rr[-1]*.97,.09,cream,26,6)
 # one wide stripe down the outside
 S=[]
 for i,p in enumerate(pts):
  w=(pts[min(i+1,k-1)]-pts[max(i-1,0)]).normalized();o=(X*s*.92+Z*.38);o=(o-w*o.dot(w)).normalized();S.append((p,o,w.cross(o).normalized(),rr[i]))
 for hw,off,m in((.30,.018,cream),(.19,.034,orange)):
  R=[[p+(o*cos(a)+t*sin(a))*(r+off) for a in[(-1+2*q/4)*hw*s*-1 for q in range(5)]] for p,o,t,r in S[1:-1]];strip(R,m,lambda j,i:(i/4,j/(len(R)-1)))
 return pts
def leg(s):
 trouser(s);an=mx(ANK,s);c=V((s*4.44,-.50,STAND+.0));rod(c+V((0,.72,1.35)),an+Z*.2,.62,cream,20,.02,.66)
 for z in(1.62,1.78):ring(c+V((0,.72,z)),Z,.63,.055,orange,20,6)
 sneaker(c,4.35,1.75,1.75,navy,rub,orange,s)
for s,n in((1,'L'),(-1,'R')):leg(s);done('KK_Leg_'+n,mx(HIP,s),'KK_Base')
# ---- hips and tail
soft([((0,.1,8.85),(2.1,1.55,1.08)),((1.55,.05,8.8),(1.0,1.15,1.0)),((-1.55,.05,8.8),(1.0,1.15,1.0)),((0,1.0,9.15),(1.1,1.0,.8))],lime,.22,5)
done('KK_Hips',(0,0,8.9),'KK_Base')
TAIL=catmull([(0,1.35,9.35),(0,2.7,9.55),(.1,3.9,10.1),(.35,4.6,11.3),(.75,4.55,12.6),(1.15,4.0,13.5),(1.35,3.35,13.75)],5);TR=smooth1([.86,.80,.68,.55,.44,.33,.10],5)
pipe(TAIL,TR,fur,18,colors=lambda i,j:furdark if j>26 else fur);ring(TAIL[2],TAIL[3]-TAIL[1],.80,.12,navy,20,6)
done('KK_Tail',(0,1.35,9.35),'KK_Hips')
# ---- jacket
WAIST=V((0,.05,9.35))
soft([((0,.0,9.95),(1.95,1.58,1.05)),((0,.10,10.9),(1.72,1.32,1.05)),((1.35,.08,11.35),(.72,.72,.62)),((-1.35,.08,11.35),(.72,.72,.62)),((0,.1,11.7),(.95,.85,.5))],lime,.21,5)
for z,rr_,m in((9.20,.15,navy),(9.42,.09,cream)):pipe([(1.93*cos(a),1.50*sin(a),z) for a in[tau*i/36 for i in range(36)]],rr_,m,8,True)
for i,(z,r,m) in enumerate(((11.98,.98,navy),(12.12,.92,cream),(12.25,.86,navy))):ring((0,.08,z),Z,r*.9,.15,m,26,7)
for s in(1,-1):                                              # shoulder balls and yoke
 ring(mx(SH,s)-V((s*.28,0,0)),X*s,.70,.10,cream,22,6)
pipe([(0,-1.30,11.75),(0,-1.36,11.2),(0,-1.52,10.7),(0,-1.60,10.2)],.05,steel,6)
sticker((0,1.475,10.75),Y+Z*.12,2.05,2.05,coach)
# the pocket: a real kangaroo pouch with a zip
soft([((0,-1.08,9.72),(1.62,1.02,.90)),((0,-1.35,9.45),(1.35,.85,.62))],limedark,.17,5)
PK=V((0,-1.28,10.36));pipe([PK+V((1.42*cos(a),.88*sin(a)+.02,.10*cos(a)**2)) for a in[pi+pi*i/24 for i in range(25)]],.14,cream,8)
lat(PK-Z*.05,Z,[(0,.1),(.012,.1)],mouth,4);j0=len(G.vs);ball(PK-Z*.12,(1.36,.82,.14),rub,24,4)
sticker((0,-2.225,9.42),V((0,-1,-.13)),1.55,1.28,sign);
for x in(-.70,.70):
 for z in(-.56,.56):bolt((x,-2.23+z*.10*-1,9.42+z),F,.05,steel)
# whistle on a cord
CORD=[(.62,-.62,12.05),(.72,-1.28,11.55),(.55,-1.62,11.0),(.42,-1.72,10.75)]
for s in(1,-1):pipe(catmull([mx(p,1) if s>0 else V((-p[0]*.6+.17,p[1],p[2])) for p in CORD],3),.045,orange,6)
w=V((.40,-1.80,10.62));lat(w-X*.13,X,[(0,.2),(.04,.24),(.22,.24),(.26,.2)],red,16);box(w+V((0,-.22,.13)),(.2,.42,.17),red,.03);ball(w+V((-.135,0,0)),.09,navy,8,5)
done('KK_Torso',WAIST,'KK_Hips')
# ---- head
bigger(NECK,1.24,V((0,0,.22)))
def fur_c(p,n):return fur
soft([(HEAD+V((0,.10,.12)),(1.30,1.28,1.18)),(HEAD+V((0,-.30,.38)),(1.12,.98,.80)),(HEAD+V((.60,-.72,-.42)),(.68,.72,.58)),(HEAD+V((-.60,-.72,-.42)),(.68,.72,.58)),
 (HEAD+V((0,-1.35,-.38)),(.74,1.10,.50)),(HEAD+V((0,-2.02,-.32)),(.60,.55,.44)),((0,.1,12.0),(0,.1,12.7),.72,.8)],fur,.15,5)
NOSE=HEAD+V((0,-2.52,-.05));ball(NOSE,(.44,.27,.29),rub,18,10);ball(NOSE+V((-.13,-.215,.13)),(.10,.05,.055),white,8,5)
for s in(1,-1):
 for a,b in((0,0),(.20,.09),(.06,.22)):ball(HEAD+V((s*(.56+a*.8),-1.72+a,-.40-b*.7)),.045,furdark,6,4)     # whisker dots
# upper teeth, two honest kangaroo shovels
for s in(1,-1):box(HEAD+V((s*.165,-2.24,-.82)),(.30,.13,.34),white,.045)
ball(HEAD+V((0,-1.30,-.72)),(.66,1.0,.26),mouth,20,8)
for s in(1,-1):                                              # the grin runs up into the cheeks
 L=onto([HEAD+V((s*x,y,z)) for x,y,z in((.62,-1.55,-.80),(.80,-1.38,-.74),(.97,-1.24,-.62),(1.12,-1.12,-.44),(1.20,-1.02,-.24))],.0);pipe(catmull(L,3),smooth1([.05,.065,.065,.05,.015],3),mouth,6)
 c=onto([HEAD+V((s*1.22,-1.05,-.10))],-.05)[0];ball(c,(.16,.14,.12),fur,10,6)
# fringe that never holds
for x,h,l in((-.24,.55,-.25),(.02,.75,.05),(.26,.5,.32)):
 q=HEAD+V((x,-.35,1.12));pipe(catmull([q,q+V((l*.4,-.12,h*.6)),q+V((l*1.1,-.48,h*.85))],3),smooth1([.20,.16,.03],3),furdark,8)
done('KK_Head',NECK,'KK_Torso')
JAW=HEAD+V((0,-.45,-.80))
soft([(HEAD+V((0,-1.28,-1.06)),(.60,.98,.25)),(HEAD+V((0,-1.80,-1.04)),(.50,.46,.24)),(HEAD+V((0,-.55,-.98)),(.62,.5,.30))],fur,.13,4)
ball(HEAD+V((0,-1.25,-.90)),(.50,.88,.13),mouth,18,6);ball(HEAD+V((0,-1.42,-.83)),(.33,.62,.11),pink,14,6)
for s in(1,-1):box(HEAD+V((s*.115,-2.10,-.80)),(.20,.10,.20),white,.03)
o=done('KK_Jaw',JAW,'KK_Head')
EY=HEAD+V((.57,-.86,.42))
for s,n in((1,'L'),(-1,'R')):
 e=mx(EY,s);d=V((s*-.10,-1,.02)).normalized();ax=frame(d)
 ball(e,.60,white,24,14,ax,colors=lambda i,j:white);lat(e,d,[(.49,.355),(.545,.31),(.578,.22),(.602,.10),(.606,.01)],teal,22,False);lat(e,d,[(.553,.245),(.595,.19),(.622,.09),(.627,.01)],rub,20,False)
 ball(e+d*.585+V((-.09,0,.11)),(.075,.05,.085),white,8,5);done('KK_Eye_'+n,e,'KK_Head')
 shell(e,(.665,.665,.665),teal,30,89,24,6,(X,Y,Z),.05);pts=[e+V((.66*cos(radians(30))*cos(a),.66*cos(radians(30))*sin(a),.66*sin(radians(30)))) for a in[tau*i/24 for i in range(24)]];pipe(pts,.045,navy,6,True)
 done('KK_Lid_'+n,e,'KK_Head')
 b=e+V((s*.03,-.10,.76+(.13 if s<0 else 0)));pipe(catmull([b+V((s*-.44,-.12,-.16)),b+V((s*-.10,-.14,.06)),b+V((s*.32,-.04,.14)),b+V((s*.60,.16,-.03))],3),smooth1([.09,.15,.13,.05],3),furdark,10);done('KK_Brow_'+n,b,'KK_Head')
# ears: long cupped leaves
def ear(s):
 a=HEAD+V((s*.62,.28,.92));top=a+V((s*.66,.10,2.05));rows=[];inn=[];n=14
 for t,w in((0,.22),(.08,.30),(.22,.43),(.40,.52),(.58,.50),(.75,.38),(.90,.20),(1,.03)):
  c=a.lerp(top,t)+V((s*.20*sin(pi*t),.10*sin(pi*t),0));r=[];f=[]
  for i in range(n):q=tau*i/n;y=.17*sin(q)*(w/.5)**.5;r.append(c+V((w*cos(q),y+.45*w*cos(q)**2*-1*.6,0)))
  rows.append(r)
  for i in range(6):q=-1+2*i/5;f.append(c+V((w*.72*q,-.17*(w/.5)**.5*sqrt(max(0,1-(.72*q)**2))-.022-.27*w*(.72*q)**2,0)))
  inn.append(f)
 join(rows,fur,n,colors=lambda i,j:furdark if j>5 else fur);strip(inn[1:7],pink,lambda j,i:(i/5,j/5));done('KK_Ear_'+('L' if s>0 else 'R'),a,'KK_Head')
for s in(1,-1):ear(s)
def band(z,r,h,m,tk=.05):
 lat(HEAD+V((0,.06,z)),V((0,-.20,1)),[(-h/2,r-.10),(-h/2,r),(-h/2+.05,r+tk),(h/2-.05,r+tk-.05),(h/2,r-.05),(h/2,r-.16)],m,34,False)
band(.94,1.10,.40,orange,.06);band(.94,1.115,.13,cream,.075);q=HEAD+V((0,-1.17,1.16));rod(q,q+V((0,-.13,.03)),.36,navy,24,.03);sticker(q+V((0,-.137,.031)),V((0,-1,.22)),.66,.66,badge,True)
done('KK_Headband',NECK,'KK_Head');bigger(None,1)
# ---- arms. The same arm is built again for tier 3, in another pose
def hand(p,d,palm,s,grip,m=fur):
 "p palm centre, d fingers point along, palm: way the palm faces"
 d=V(d).normalized();palm=V(palm);palm=(palm-d*palm.dot(d)).normalized();t=d.cross(palm)*s;S=[(p,p+d*.16,.33,.33),(p+t*.24,p-t*.24+d*.1,.27,.27)]
 for i in(-1,0,1):
  a=p+t*i*.27+d*.30
  if grip:S.append((a,a+d*.24+palm*.12,.165,.16));S.append((a+d*.24+palm*.12,a+d*.10+palm*.44,.16,.14))
  else:S.append((a,a+d*(.52-.06*abs(i))+palm*.06,.165,.135))
 a=p+t*.34;S.append((a,a+t*.24+d*(.22 if not grip else .1)+palm*(.10 if not grip else .42),.16,.135));soft(S,m,.095,3)
def arm(prefix,s,target,pole,fingers,palm,grip,parent='KK_Torso',hold=None):
 n='L' if s>0 else 'R';S=mx(SH,s);H_=V(target);E=ik(S,H_,UP,LOW,pole);w=(H_-E).normalized()
 a=S.lerp(E,.02);pipe(catmull([S-(E-S)*.06,S.lerp(E,.4),S.lerp(E,.75),E],3),smooth1([.60,.62,.57,.52],3),lime,20);ball(S,.63,lime,18,9);ball(E,.52,lime,16,8)
 q=S.lerp(E,.60);u=(E-S).normalized();ring(q,u,.585,.085,cream,20,6);ring(q+u*.17,u,.565,.085,orange,20,6);done(prefix+'UpArm_'+n,S,parent)
 c=E.lerp(H_,.66);pipe(catmull([E-w*.05,E.lerp(H_,.35),c],4),smooth1([.51,.53,.43],4),lime,20);ring(c,w,.40,.10,navy,20,6)
 rod(c-w*.05,H_-w*.10,.31,fur,14,.02,.27);b=E.lerp(H_,.79);ring(b,w,.30,.13,orange,18,7);ring(b,w,.33,.12,cream,18,7,flat=.4)
 hand(H_,fingers if fingers else w,palm,s,grip)
 if hold:hold(E,H_,w)
 done(prefix+'Forearm_'+n,E,prefix+'UpArm_'+n);POSE[prefix+n]=(S,E,H_);return E,H_
POSE={}
def watch_(E,H_,w):
 b=E.lerp(H_,.80);d=V((.45,-1,.35));d=(d-w*d.dot(w)).normalized();rod(b+d*.36,b+d*.50,.30,navy,20,.03);sticker(b+d*.505,d,.55,.55,watch,True)
arm('KK_',1,(2.62,-.95,9.25),(5.5,1.6,10.2),(-.75,-.35,-.55),(-.6,.75,.2),False,hold=watch_)
MEG=V((-4.15,-2.05,12.0));arm('KK_',-1,MEG,(-4.6,.9,8.6),(.15,-.45,.85),(.75,.35,0),True)
md=V((-.45,-1,.10)).normalized();mc=MEG+V((.24,-.02,.86))
lat(mc,md,[(-1.0,.16),(-.98,.24),(-.80,.24),(-.76,.17),(-.35,.20)],navy,18);lat(mc,md,[(-.38,.21),(.25,.36),(.85,.62),(1.25,.98),(1.33,1.0),(1.33,.94),(1.18,.86),(.7,.45),(.3,.1)],orange,26,colors=lambda i,j:cream if j in(2,3,4) else rub if j>5 else orange)
pipe([mc+md*-.25-Z*.15,mc+md*-.2-Z*.55,mc+md*.15-Z*.6,mc+md*.2-Z*.28],.07,navy,7);done('KK_Megaphone',MEG,'KK_Forearm_R')
# ---- the kid
bigger((0,-1.45,10.25),1.22,V((0,-.12,-.16)))
KID=V((0,-1.45,10.25));KH=V((0,-1.98,11.28))
soft([((0,-1.55,10.45),(.50,.42,.55)),((.30,-1.62,10.75),.22),((-.30,-1.62,10.75),.22)],teal,.11,4);ring((0,-1.64,10.88),V((0,-.3,1)),.28,.09,cream,16,6)
done('KK_Kid',KID,'KK_Torso')
soft([(KH,(.52,.50,.47)),(KH+V((0,-.36,-.14)),(.30,.36,.21)),(KH+V((.22,-.24,-.16)),.22),(KH+V((-.22,-.24,-.16)),.22)],fur,.085,4)
ball(KH+V((0,-.72,-.03)),(.15,.10,.10),rub,12,7);ball(KH+V((0,-.50,-.30)),(.17,.19,.07),mouth,12,6);ball(KH+V((.06,-.64,-.355)),(.085,.13,.04),pink,10,5)     # tongue out, concentrating
box(KH+V((0,-.655,-.255)),(.15,.05,.09),white,.015)
e=KH+V((-.20,-.36,.13));ball(e,(.18,.13,.21),white,14,8);ball(e+V((.03,-.105,-.01)),(.095,.05,.12),rub,10,6);ball(e+V((0,-.15,.05)),.03,white,6,4)
e=KH+V((.21,-.42,.12));pipe([e+V((x,-.02+abs(x)*.25,abs(x)*-.35+.03)) for x in(-.15,-.07,0,.07,.15)],.032,furdark,6)     # the other eye is shut, aiming
shell(KH+V((0,.02,.10)),(.60,.58,.52),red,4,89,20,6);ring(KH+V((0,.02,.13)),Z,.575,.055,cream,20,6);sticker(KH+V((0,-.535,.37)),V((0,-1,.55)),.30,.30,badge,True)
for s in(1,-1):
 a=KH+V((s*.33,.10,.44));t=a+V((s*.38,.12,.52));rows=[]
 for k,w in((0,.11),(.3,.17),(.65,.15),(1,.02)):c=a.lerp(t,k);rows.append([c+V((w*cos(q),.07*sin(q),0)) for q in[tau*i/8 for i in range(8)]])
 join(rows,fur,8)
done('KK_Kid_Head',(0,-1.72,10.9),'KK_Kid')
SL=V((.10,-2.95,10.95))                                      # slingshot hand, straight out in front
def slingarm(size=1):
 a=V((.36,-1.62,10.72));pipe(catmull([a,a.lerp(SL,.5)+V((.12,0,-.05)),SL],3),smooth1([.17,.15,.12],3),teal,10);ball(SL,.15,fur,10,6)
def fork(c,h,w,r,m=wood):
 pipe([c-Z*h*.45,c],r*1.1,m,8)
 for s in(1,-1):pipe(catmull([c-Z*.02,c+V((s*w*.55,0,h*.18)),c+V((s*w*.95,0,h*.5)),c+V((s*w,0,h))],3),[r*q for q in smooth1([1.05,1,.9,.85],3)],m,8)
FT=lambda s:SL+V((s*.24,0,.46))
slingarm();fork(SL+Z*.05,.42,.24,.055)
for s in(1,-1):ring(FT(s)-Z*.05,Z,.045,.03,red,8,5)
done('KK_Kid_Sling',(.36,-1.62,10.72),'KK_Kid')
PULL=V((-.16,-2.25,10.98))
def pullarm():
 a=V((-.36,-1.55,10.72));b=V((-.78,-1.75,10.80));pipe(catmull([a,b,PULL+V((-.10,.06,-.02))],4),smooth1([.17,.16,.12],4),teal,10);ball(PULL+V((-.06,.08,-.02)),.14,fur,10,6);box(PULL+V((0,-.03,0)),(.20,.06,.16),coconut,.02)
pullarm();done('KK_Kid_Pull',PULL,'KK_Kid')
def bandpart(name,a,b,r,parent):
 a,b=V(a),V(b);rod(a,b,r,red,7);o=done(name,a,parent);o['aim']=tuple(b-a);return o
for s,n in((1,'L'),(-1,'R')):bandpart('KK_Kid_Band_'+n,FT(s)-Z*.05,PULL+V((s*.09,-.04,0)),.03,'KK_Kid')
ball(PULL+V((0,-.13,0)),.13,coconut,10,7);done('KK_Coconut',PULL+V((0,-.13,0)),'KK_Kid');bigger(None,1)
# ---- score cards: held up in the left hand, hidden until she needs one
H_=POSE['KK_L'][2];CARD=H_+V((.05,-.25,-.25))
rod(CARD-Z*.55,CARD+Z*.25,.075,wood,8);box(CARD+Z*1.05,(1.62,.12,1.62),navy,.03,(X,Y,Z),.0);done('KK_Card',H_,'KK_Forearm_L')
for k in range(11):
 for d in(F,Y):sticker(CARD+Z*1.05+d*.075,d,1.5,1.5,digits,sub=CELL(k))
 done('KK_Card_%02d'%k,H_,'KK_Card')
