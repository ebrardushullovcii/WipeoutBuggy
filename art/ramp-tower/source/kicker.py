"""The base tower: ramp, feet, Kicker and her kid. Runs inside build.py. L is her left, at +X."""
import ramp
from ramp import DECK,HALF,STAND
SH=V((1.45,.05,11.35));UP,LOW=2.05,2.55                     # shoulder and arm lengths, upper arm and elbow to palm
HIP=V((1.55,.15,8.95));KNEE=V((5.05,-1.95,7.55));ANK=V((4.62,1.25,2.75))      # a deep, wide squat: knees up, out and forward
NECK=V((0,.05,12.65));HEAD=V((0,.10,13.75));HS=1.28;HSH=V((0,0,.10))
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
 box((s*4.5,0,STAND/2-.4),(2.0,6.4,STAND+.8),navy,.09,radius=.25);box((s*4.5,0,STAND-.09),(2.06,6.46,.12),cream,.03,radius=.27)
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
def sneaker(c,L,W,H,main,sole,trim,s,toe=cream,bow=0):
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
  pipe([c+V((x*W*.31,y+abs(x)*.02*L,z-abs(x)**2*.10*H)) for x in(-1,-.4,.4,1)],.035*H,cream,5)
 for d in(1,-1):                                             # one star on each side
  p=c+V((d*W*.445,.17*L,.52*H));slab(p,Y*d,Z,X*d,[(q[0]*H*.25,q[1]*H*.25) for q in starpoly(1,.45)],.09*H,trim,.012)
 if bow:                                                     # one giant bow, and on the other foot nobody tied it
  q=c+V((0,-.17*L,.60*H))
  if bow>0:
   for d in(1,-1):pipe(catmull([q,q+V((d*.45,-.15,.42))*H*.6,q+V((d*.95,-.25,.25))*H*.6,q+V((d*.75,-.25,-.12))*H*.6,q],4),  .05*H,cream,5);pipe(catmull([q,q+V((d*.35,-.35,.05))*H*.6,q+V((d*.55,-.8,-.25))*H*.6],3),.045*H,cream,5)
   ball(q,.085*H,cream,8,5)
  else:
   for d in(1,-1):pipe(catmull([q+V((d*.25*W,.05,0)),q+V((d*.42*W,-.25,.12)),q+V((d*.60*W,-.45,-.55)),q+V((d*.62*W,-1.0+.5*d,-.98)),q+V((d*.45*W+.1,-1.55+.4*d,-1.0))],3),.045*H,cream,5)
def smooth_w(pr,y):
 for a,b in zip(pr,pr[1:]):
  if a[0]<=y<=b[0]:t=(y-a[0])/(b[0]-a[0]);t=t*t*(3-2*t);return a[1]+(b[1]-a[1])*t
 return pr[0][1] if y<0 else pr[-1][1]
def trouser(s,to_ankle=True,knee=None):
 hip=mx(HIP,s);kn=mx(knee or KNEE,s);an=mx(ANK,s);q=lambda a,b,t,*o:a.lerp(b,t)+V((s*o[0],o[1],o[2]))
 P1=[q(hip,kn,-.10,0,.05,.05),q(hip,kn,.16,.05,.05,.02),q(hip,kn,.40,.10,.05,.16),q(hip,kn,.66,.08,0,.20),q(hip,kn,.88,.03,-.02,.10)];R1=[1.05,1.42,1.60,1.42,1.12]
 if to_ankle:P1+=[kn+V((s*.10,-.10,-.38)),q(kn,an,.24,.02,-.02,0),q(kn,an,.46,0,.02,0),q(kn,an,.70,0,0,0),q(kn,an,.90,0,0,.02),q(kn,an,.985,0,0,0)];R1+=[1.10,1.08,.94,.80,.86,.80]
 else:P1+=[kn+(V((0,0,-.55)) if knee is None else KD*.35),kn+(V((0,.0,-1.0)) if knee is None else KD*.80)];R1+=[1.10,1.0]
 N=5;pts=catmull(P1,N);rr=smooth1(R1,N);k=len(pts);L=0
 ridge=lambda q:1-2*abs(sin(q))**.6                         # sharp valleys, round ridges
 def fold(t,a):                                              # a: 0 outside, .5 inside. Real folds behind the knee, on the shoe and at the hip
  g=lambda c,w:exp(-((t-c)/w)**2);ins=.5-.5*cos(tau*a);b=(.105*g(5.1,.85)*(.25+ins)+.125*g(9.05,.62)*(.55+.45*sin(tau*a*2+s)) if to_ankle else .10*g(4.6,.8)*(.3+ins))+.055*g(1.0,.7)*ins
  return 1+b*ridge(t*4.3+.9*sin(tau*a+s)+.5*sin(2*tau*a+1))+.016*sin(t*3+tau*a*2)
 M=20;rows=[];OUT=[]
 for i,p in enumerate(pts):
  w=(pts[min(i+1,k-1)]-pts[max(i-1,0)]).normalized();b_=min(1,max(0,(i/N-2.6)/3.2));b_=b_*b_*(3-2*b_);o=V((s*.80,-.35,.75)).lerp(V((s,-.05,.10)),b_);o=(o-w*o.dot(w)).normalized();e=w.cross(o).normalized();OUT.append((p,o,e,rr[i]))
  rows.append([p+rr[i]*fold(i/N,m/M)*(o*cos(tau*m/M)+e*sin(tau*m/M)) for m in range(M)])
 b0=len(G.vs);G.vs.extend(sum(rows,[]))
 for i in range(k-1):
  for m in range(M):q=(m+1)%M;A=[(i,m),(i,q),(i+1,q),(i+1,m)];us=[tw(m/M*2+1e-6),tw((m+1)/M*2-1e-6)];face([b0+a*M+c for a,c in A],leg_,[(us[0],i/N/10),(us[1],i/N/10),(us[1],(i+1)/N/10),(us[0],(i+1)/N/10)])
 for i,rev in((0,True),(k-1,False)):q=[b0+i*M+m for m in range(M)];face(q[::-1] if rev else q,leg_,[(.5,.5)]*M,False)
 c=pts[-1];d=(pts[-1]-pts[-2]).normalized()
 if to_ankle:ring(c+d*.05,d,.70,.17,navy,24,8);ring(c+d*.24,d,.62,.10,cream,22,6)
 R=[[p+(o*cos(a)+t*sin(a))*(r*max(fold(q/N,0),fold(q/N,.04),fold(q/N,.96))+.035) for a in[(-1+2*j/4)*.27*s*-1 for j in range(5)]] for q,(p,o,t,r) in list(enumerate(OUT))[3:-1]];strip(R,orange,lambda j,i:(i/4,j/(len(R)-1)))     # one wide stripe down the outside
 if to_ankle and s<0:                                        # a patch on her right knee, sewn on by hand
  i=int(4.75*N);p,o,e,r=OUT[i];f_=V((.12,-1,.10));f_=(f_-(pts[i+1]-pts[i-1]).normalized()*f_.dot((pts[i+1]-pts[i-1]).normalized())).normalized();c_=p+f_*r;L0=len(G.vs);decal(c_,f_,1.15,1.15,teal,6,6,.05,up=(pts[i-1]-pts[i+1]).normalized())
  Q=G.vs[L0:];edge_=[(a,0) for a in range(7)]+[(6,a) for a in range(1,7)]+[(a,6) for a in range(5,-1,-1)]+[(0,a) for a in range(5,0,-1)];mid=Q[3*7+3]
  for a,b in edge_[::2]:v=Q[b*7+a];h=(v-mid).normalized();pipe([v-h*.13+f_*.03,v+f_*.075,v+h*.10+f_*.01],.028,cream,4)
 return pts
def leg(s):
 trouser(s);an=mx(ANK,s);c=V((s*4.58,-.55,STAND));rod(c+V((0,1.62,1.35)),an+Z*.35,.56,cream,18,.02,.60)
 ring(c+V((0,1.68,1.72)),Z,.58,.075,orange,20,6);sneaker(c,5.2,1.74,1.72,navy,rub,yellow,s,bow=s)
for s,n in((1,'L'),(-1,'R')):leg(s);done('KK_Leg_'+n,mx(HIP,s),'KK_Base')
# ---- hips and tail
soft([((0,.15,8.95),(1.95,1.55,1.05)),((1.35,.1,8.95),(1.15,1.25,1.05)),((-1.35,.1,8.95),(1.15,1.25,1.05)),((.25,1.05,9.35),(1.35,1.1,.95))],cloth,.31,4)
done('KK_Hips',(0,0,8.9),'KK_Base')
TB=V((.25,1.35,9.45));TAIL=catmull([TB,(1.6,2.75,9.65),(3.7,3.85,8.65),(5.5,4.25,6.2),(6.45,3.85,3.3),(6.75,2.80,1.45),(7.0,1.35,.80),(7.4,.05,.68),(7.7,-.85,.90)],4);TR=smooth1([1.12,1.22,1.20,1.10,.98,.86,.72,.50,.12],4)
pipe(TAIL,TR,fur,20,colors=lambda i,j:furdark if j>26 else fur);w=(TAIL[2]-TAIL[0]).normalized();ring(TAIL[1],w,1.15,.15,navy,24,7);ring(TAIL[1]+w*.2,w,1.16,.08,cream,24,6)
ring(TAIL[22],TAIL[23]-TAIL[21],.84,.13,orange,20,6,flat=1.6)
done('KK_Tail',TB,'KK_Hips')
# ---- jacket
WAIST=V((0,.05,9.35))
soft([((0,-.05,9.95),(1.95,1.62,1.10)),((0,.08,11.0),(1.45,1.25,1.05)),((0,.08,12.0),(1.38,.08,11.25),.72,.60),((0,.08,12.0),(-1.38,.08,11.25),.72,.60)],cloth,.27,4)
for z,rr_,m in((9.20,.16,navy),(9.43,.09,cream)):pipe([(1.93*cos(a),1.56*sin(a),z) for a in[tau*i/32 for i in range(32)]],rr_,m,8,True)
decal((0,1.4,10.95),Y,2.0,1.85,coach)
for z,r_,m in((12.42,.80,navy),(12.56,.76,cream),(12.70,.72,navy)):ring((0,.06,z),Z,r_,.14,m,24,7)
# the pouch: a huge kangaroo pocket
soft([((0,-1.20,9.80),(2.08,1.42,1.02)),((0,-1.65,9.45),(1.70,1.15,.72))],limedark,.27,4)
PK=V((0,-1.30,10.50));pipe([PK+V((1.92*cos(a),1.34*sin(a),.16*cos(a)**2)) for a in[pi*.96+pi*1.08*i/26 for i in range(27)]],.19,cream,9);ball(PK-Z*.10,(1.86,1.28,.14),rub,24,4)
sg_=V((0,-2.86,9.74));sd=V((0,-1,-.12));sticker(sg_,sd,1.75,1.30,sign)
for x in(-.80,.80):
 for z in(-.57,.57):bolt(sg_+V((x,-z*-.12*-1,z)),F,.06,steel)
# whistle on a cord, thrown over her shoulder by all that shouting
CORD=[(.55,-.55,12.45),(.95,-1.05,11.75),(1.30,-1.25,11.25)];pipe(catmull(CORD,4),.05,orange,6);w=V((1.36,-1.42,11.05))
lat(w-X*.16,X,[(0,.24),(.05,.29),(.27,.29),(.32,.24)],red,16);box(w+V((0,-.26,.16)),(.24,.5,.2),red,.03);ball(w+V((.165,0,0)),.10,navy,8,5)
done('KK_Torso',WAIST,'KK_Hips')
# ---- head
bigger(NECK,HS,HSH)
soft([(HEAD+V((0,.18,.16)),(1.12,1.18,1.08)),(HEAD+V((0,-.35,.30)),(.98,.85,.80)),(HEAD+V((.52,-.70,-.32)),(.50,.62,.46)),(HEAD+V((-.52,-.70,-.32)),(.50,.62,.46)),
 (HEAD+V((0,-1.0,-.18)),HEAD+V((0,-2.15,-.38)),.60,.45),(HEAD+V((0,-2.15,-.38)),HEAD+V((0,-2.95,-.42)),.45,.41),((0,.0,12.3),(0,.12,13.2),.66,.78)],fur,.155,4)
NOSE=HEAD+V((0,-3.28,-.20));ball(NOSE,(.50,.30,.35),rub,18,10);ball(NOSE+V((-.15,-.235,.15)),(.12,.06,.065),white,8,5)
for s in(1,-1):
 ball(NOSE+V((s*.20,-.21,-.12)),(.10,.09,.075),mouth,8,5)
 for a,b in((0,0),(.10,.12),(-.12,.16)):ball(onto([HEAD+V((s*.5,-2.45+a,-.40-b))])[0],.04,furdark,6,4)     # whisker dots
ball(HEAD+V((0,-1.75,-.72)),(.50,1.32,.24),mouth,20,8)
for s in(1,-1):                                              # the grin runs up into the cheeks
 L=onto([HEAD+V((s*x,y,z)) for x,y,z in((.50,-1.85,-.72),(.66,-1.45,-.70),(.85,-1.18,-.58),(1.00,-1.02,-.38),(1.06,-.92,-.16))]);pipe(catmull(L,3),smooth1([.05,.07,.065,.05,.015],3),mouth,6)
 c=onto([HEAD+V((s*1.10,-.92,-.04))],-.05)[0];ball(c,(.15,.14,.12),fur,10,6)
done('KK_Head',NECK,'KK_Torso')
JAW=HEAD+V((0,-.55,-.72));jm=Matrix.Translation(JAW)@Matrix.Rotation(radians(9),4,'X')@Matrix.Translation(-JAW);j0=len(G.vs)
soft([(HEAD+V((0,-.75,-.98)),HEAD+V((0,-2.45,-1.02)),.40,.30),(HEAD+V((0,-2.35,-1.02)),(.38,.42,.24)),(HEAD+V((0,-.45,-.90)),(.55,.42,.32))],fur,.16,3)
ball(HEAD+V((0,-1.62,-.80)),(.40,1.02,.12),mouth,18,6);ball(HEAD+V((0,-1.90,-.72)),(.29,.80,.12),pink,14,6)
G.vs[j0:]=[jm@p for p in G.vs[j0:]];done('KK_Jaw',JAW,'KK_Head')
EY=HEAD+V((.53,-.80,.40))
for s,n in((1,'L'),(-1,'R')):
 e=mx(EY,s);d=V((s*.02,-1,.02)).normalized();ax=frame(d)
 ball(e,.56,white,24,12,ax);lat(e,d,[(.455,.335),(.510,.29),(.540,.205),(.562,.095),(.566,.01)],teal,20,False);lat(e,d,[(.516,.23),(.556,.18),(.581,.085),(.586,.01)],rub,18,False)
 ball(e+d*.545+V((-.09,0,.11)),(.075,.05,.085),white,8,5);done('KK_Eye_'+n,e,'KK_Head')
 g=radians(32);shell(e,(.625,.625,.625),teal,32,89,22,6,(X,Y,Z),.05);pipe([e+V((.62*cos(g)*cos(a),.62*cos(g)*sin(a),.62*sin(g))) for a in[tau*i/22 for i in range(22)]],.045,navy,6,True);done('KK_Lid_'+n,e,'KK_Head')
 b=e+V((s*.03,-.10,.72+(.14 if s<0 else 0)));pipe(catmull([b+V((s*-.42,-.12,-.16)),b+V((s*-.10,-.14,.06)),b+V((s*.32,-.04,.14)),b+V((s*.60,.16,-.03))],3),smooth1([.09,.15,.13,.05],3),furdark,10);done('KK_Brow_'+n,b,'KK_Head')
# ears: long cupped leaves, wide apart and turned outward
def eartip(s):a=HEAD+V((s*.80,.30,.72));return a,a+V((s*1.42,.15,1.78))
def ear(s):
 a,top=eartip(s);ax=(top-a).normalized();side=Y.cross(ax)*s;side=(side*cos(radians(28))+Y*sin(radians(28))).normalized();back=ax.cross(side);back=back if back.y>0 else -back;rows=[];inn=[];n=14
 for t,w in((0,.24),(.08,.36),(.22,.55),(.40,.66),(.58,.63),(.75,.48),(.90,.25),(1,.03)):
  c=a.lerp(top,t)+Z*.16*sin(pi*t)-back*.0;D=.19*(w/.6)**.5;r=[c+side*w*cos(q)+back*(D*sin(q)-.30*w*cos(q)**2) for q in[tau*i/n for i in range(n)]];f=[]
  for i in range(6):q=(-1+2*i/5)*.74;f.append(c+side*w*q-back*(D*sqrt(1-q*q)+.024+.30*w*q*q))
  rows.append(r);inn.append(f)
 vol=(rows[3][0]-rows[3][3]).cross(rows[3][3]-rows[3][7]).dot(ax)
 join(rows if vol>0 else [q[::-1] for q in rows],fur,n,colors=lambda i,j:furdark if j>5 else fur)
 b0=len(G.fs);I=inn[1:7];nn=(I[2][1]-I[2][0]).cross(I[3][0]-I[2][0]);I=I if nn.dot(back)<0 else [q[::-1] for q in I];strip(I,pink,lambda j,i:(i/5,j/5));done('KK_Ear_'+('L' if s>0 else 'R'),a,'KK_Head')
for s in(1,-1):ear(s)
def band(z,r,h,m,tk=.05):
 lat(HEAD+V((0,.06,z)),V((0,-.20,1)),[(-h/2,r-.10),(-h/2,r),(-h/2+.05,r+tk),(h/2-.05,r+tk-.05),(h/2,r-.05),(h/2,r-.16)],m,34,False)
band(.90,.96,.38,orange,.06);band(.90,.975,.12,cream,.075);q=HEAD+V((0,-1.02,1.10));rod(q,q+V((0,-.13,.03)),.36,navy,24,.03);sticker(q+V((0,-.137,.031)),V((0,-1,.22)),.66,.66,badge,True)
for x,h,l in((-.24,.55,-.25),(.02,.75,.05),(.26,.5,.32)):   # fringe that never holds
 q=HEAD+V((x,-.30,1.04));pipe(catmull([q,q+V((l*.4,-.12,h*.6)),q+V((l*1.1,-.48,h*.85))],3),smooth1([.20,.16,.03],3),furdark,8)
done('KK_Headband',NECK,'KK_Head');bigger(None,1)
# ---- arms. The same arm is built again for tier 3, in another pose
def hand(p,d,palm,s,grip,m=fur):
 "p palm centre, d fingers point along, palm: way the palm faces"
 d=V(d).normalized();palm=V(palm);palm=(palm-d*palm.dot(d)).normalized();t=d.cross(palm)*s;S=[(p,p+d*.16,.33,.33),(p+t*.24,p-t*.24+d*.1,.27,.27)]
 for i in(-1,0,1):
  a=p+t*i*.27+d*.30
  if grip:S.append((a,a+d*.24+palm*.12,.165,.16));S.append((a+d*.24+palm*.12,a+d*.10+palm*.44,.16,.14))
  else:S.append((a,a+d*(.52-.06*abs(i))+palm*.06,.165,.135))
 a=p+t*.34;S.append((a,a+t*.24+d*(.22 if not grip else .1)+palm*(.10 if not grip else .42),.16,.135));soft(S,m,.118,2)
def arm(prefix,s,target,pole,fingers,palm,grip,parent='KK_Torso',hold=None):
 n='L' if s>0 else 'R';S=mx(SH,s);H_=V(target);E=ik(S,H_,UP,LOW,pole);w=(H_-E).normalized()
 a=S.lerp(E,.02);pipe(catmull([S-(E-S)*.06,S.lerp(E,.4),S.lerp(E,.75),E],3),smooth1([.56,.60,.57,.52],3),cloth,18,mod=lambda i,a:1+.05*sin(i*2.6+2*sin(tau*a)));ball(S,.60,cloth,18,9);ball(E,.52,cloth,16,8)
 q=S.lerp(E,.60);u=(E-S).normalized();ring(q,u,.585,.085,cream,20,6);ring(q+u*.17,u,.565,.085,orange,20,6);done(prefix+'UpArm_'+n,S,parent)
 c=E.lerp(H_,.66);pipe(catmull([E-w*.05,E.lerp(H_,.35),c],4),smooth1([.51,.55,.43],4),cloth,18,mod=lambda i,a:1+.07*sin(i*2.4+2*sin(tau*a+1)));ring(c,w,.40,.10,navy,20,6)
 rod(c-w*.05,H_-w*.10,.31,fur,14,.02,.27);b=E.lerp(H_,.79);ring(b,w,.30,.13,orange,18,7);ring(b,w,.33,.12,cream,18,7,flat=.4)
 hand(H_,fingers if fingers else w,palm,s,grip)
 if hold:hold(E,H_,w)
 done(prefix+'Forearm_'+n,E,prefix+'UpArm_'+n);POSE[prefix+n]=(S,E,H_);return E,H_
POSE={}
def watch_(E,H_,w):
 b=E.lerp(H_,.80);d=V((.45,-1,.35));d=(d-w*d.dot(w)).normalized();rod(b+d*.36,b+d*.50,.30,navy,20,.03);sticker(b+d*.505,d,.55,.55,watch,True)
arm('KK_',1,(3.72,-1.95,9.72),(6.0,2.2,11.6),(.45,-.75,-.35),(-.1,-.1,-1),False,hold=watch_)
MEG=V((-3.95,-2.05,12.35));arm('KK_',-1,MEG,(-4.6,.9,8.6),(.15,-.45,.85),(.75,.35,0),True)
md=V((-.45,-1,.10)).normalized();mc=MEG+V((.24,-.02,.86))
lat(mc,md,[(-1.0,.10),(-1.0,.16),(-.98,.24),(-.80,.24),(-.76,.17),(-.35,.20)],navy,18);lat(mc,md,[(-.38,.21),(.25,.36),(.85,.62),(1.25,.98),(1.33,1.0),(1.33,.94),(1.18,.86),(.7,.45),(.3,.1)],orange,26,colors=lambda i,j:cream if j in(2,3,4) else rub if j>5 else orange)
pipe([mc+md*-.25-Z*.15,mc+md*-.2-Z*.55,mc+md*.15-Z*.6,mc+md*.2-Z*.28],.07,navy,7);done('KK_Megaphone',MEG,'KK_Forearm_R')
# ---- the kid
KID0=V((0,-1.45,10.25));KS=1.72;KSH=V((0,-.45,-.58));bigger(KID0,KS,KSH)
KID=V((0,-1.45,10.25));KH=V((0,-1.98,11.28))
soft([((0,-1.55,10.45),(.50,.42,.55)),((.30,-1.62,10.75),.22),((-.30,-1.62,10.75),.22)],teal,.11,4);ring((0,-1.64,10.88),V((0,-.3,1)),.28,.09,cream,16,6)
done('KK_Kid',KID,'KK_Torso')
soft([(KH,(.52,.50,.47)),(KH+V((0,-.36,-.14)),(.30,.36,.21)),(KH+V((.22,-.24,-.16)),.22),(KH+V((-.22,-.24,-.16)),.22)],fur,.10,3)
ball(KH+V((0,-.72,-.03)),(.15,.10,.10),rub,12,7);ball(KH+V((0,-.46,-.27)),(.25,.22,.12),mouth,14,7);pipe(catmull([KH+V((.12,-.60,-.30)),KH+V((.17,-.75,-.33)),KH+V((.19,-.78,-.45))],3),smooth1([.07,.085,.05],3),pink,8,flat=.6)     # a big grin with the tongue out
for s in(1,-1):pipe(catmull(onto([KH+V((s*x,-y,z)) for x,y,z in((.22,.48,-.24),(.33,.40,-.18),(.41,.30,-.06))]),3),smooth1([.03,.035,.01],3),mouth,5)
e=KH+V((-.20,-.38,.12));ball(e,(.21,.15,.25),white,14,8);ball(e+V((.03,-.115,-.01)),(.12,.06,.15),rub,10,6);ball(e+V((0,-.17,.06)),.038,white,6,4)
e=KH+V((.21,-.42,.12));pipe([e+V((x,-.02+abs(x)*.25,abs(x)*-.35+.03)) for x in(-.15,-.07,0,.07,.15)],.032,furdark,6)     # the other eye is shut, aiming
shell(KH+V((0,.06,.13)),(.59,.57,.50),red,16,89,18,5);ring(KH+V((0,.06,.27)),Z,.555,.055,cream,20,6);sticker(KH+V((0,-.44,.50)),V((0,-1,.75)),.30,.30,badge,True)
for s in(1,-1):
 a=KH+V((s*.40,.10,.34));t=a+V((s*.62,.10,.42));rows=[]
 for k,w in((0,.11),(.3,.17),(.65,.15),(1,.02)):c=a.lerp(t,k);rows.append([c+V((w*cos(q)*.75,.07*sin(q),-s*w*cos(q)*.75)) for q in[tau*i/8 for i in range(8)]])
 join(rows,fur,8)
done('KK_Kid_Head',(0,-1.72,10.9),'KK_Kid')
SL=V((.78,-2.55,10.98))                                      # slingshot hand: out in front and beside the face, so you see both
def slingarm():
 a=V((.34,-1.62,10.74));pipe(catmull([a,a.lerp(SL,.5)+V((.14,0,-.05)),SL],3),smooth1([.17,.15,.12],3),teal,10);ball(SL,.15,fur,10,6)
def fork(c,h,w,r,m):
 pipe([c-Z*h*.45,c],r*1.1,m,9);ball(c,r*1.15,m,8,5)
 for s in(1,-1):pipe(catmull([c-Z*.02,c+V((s*w*.62,0,h*.12)),c+V((s*w*.98,0,h*.48)),c+V((s*w,0,h))],3),[r*q for q in smooth1([1.05,1,.95,.9],3)],m,9);ball(c+V((s*w,0,h)),r*1.0,red,8,5);ring(c+V((s*w,0,h*.80)),Z,r*1.05,r*.5,red,9,5)
FT=lambda s:SL+V((s*.50,0,.86))
slingarm();fork(SL+Z*.05,.92,.50,.115,yellow);done('KK_Kid_Sling',(.34,-1.62,10.74),'KK_Kid')
PULL=V((.22,-1.98,11.38))
def pullarm():
 a=V((-.36,-1.58,10.74));b=V((-.72,-1.95,10.86));pipe(catmull([a,b,V((-.35,-2.42,10.98)),PULL+V((-.05,-.10,-.14))],4),smooth1([.17,.16,.14,.11],4),teal,10);ball(PULL+V((-.03,-.05,-.10)),.13,fur,10,6);box(PULL+V((0,-.03,0)),(.20,.06,.16),coconut,.02)
PULL=V((.52,-2.02,11.44));pullarm();PSH=V((-.36,-1.58,10.74));done('KK_Kid_Pull',PSH,'KK_Kid')
def bandpart(name,a,b,r,parent):
 a,b=V(a),V(b);rod(a,b,r,red,7);k=G.XF.to_scale().x if G.XF else 1;o=done(name,a,parent);aimed(o,(b-a)*k);return o
for s,n in((1,'L'),(-1,'R')):bandpart('KK_Kid_Band_'+n,FT(s)-Z*.06,PULL+V((s*.09,-.04,0)),.05,'KK_Kid')
ball(PULL+V((0,-.13,0)),.13,coconut,10,7);done('KK_Coconut',PULL+V((0,-.13,0)),'KK_Kid');bigger(None,1)
# ---- score cards: held up in the left hand, hidden until she needs one
CARD=V((3.75,-1.75,13.85))                                   # where the raised hand holds it
rod(CARD-Z*.75,CARD+Z*.25,.085,wood,8);box(CARD+Z*1.15,(1.92,.13,1.92),navy,.03);done('KK_Card',CARD,'KK_Torso')
for k in range(11):
 for d in(F,Y):sticker(CARD+Z*1.15+d*.08,d,1.8,1.8,digits,sub=CELL(k))
 done('KK_Card_%02d'%k,CARD,'KK_Card')
