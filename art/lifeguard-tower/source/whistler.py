"""The base tower: chair, slide, Whistler. Runs inside build.py. L is his left, at +X."""
OPEN=2.75                                                    # half width of the way through, front to back
mx=lambda p,s:V((p[0]*s,p[1],p[2]))
DECK_Z=6.35
def strip(rows,m,uv,smooth=True):
 b=len(G.vs);n=len(rows[0]);G.vs.extend([V(p) for r in rows for p in r])
 for j in range(len(rows)-1):
  for i in range(n-1):q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)];face([b+a*n+c for a,c in q],m(j,i) if callable(m) else m,[uv(a,c) for a,c in q],smooth)
def timber_(a,b,w,m=timber,be=.035):                         # a painted beam
 a,b=V(a),V(b);d=(b-a);box((a+b)*.5,(w if not isinstance(w,tuple) else w[0],w if not isinstance(w,tuple) else w[1],d.length),m,be,frame(d))
def lifering(c,d,R,r,n=28,k=8,m0=red,m1=cream):ring(c,d,R,r,m0,n,k,lambda i,j:m1 if (i*8//n)%2 else m0,rep=4)
def cloth_pipe(pts,r,m,n=16,amp=.045,freq=2.3,**k):pipe(pts,r,m,n,mod=lambda i,a:1+amp*sin(i*freq+1.7*sin(tau*a)+.6*sin(2*tau*a)),**k)
bigger(None,1);start()
# ---- two swimming lane ropes mark the way through. They always stay
def guide_line():
 "inner edge of the right-hand side, back to front: straight between the legs, opening like a funnel at both ends"
 return [(5.0,7.15),(4.45,6.0),(3.86,4.75),(3.28,3.55),(2.92,2.6)]+[(2.88,y) for y in(1.3,0,-1.3)]+[(2.92,-2.6),(3.28,-3.55),(3.86,-4.75),(4.45,-6.0),(5.0,-7.15)]
for s in(1,-1):
 L_=catmull([V((s*(x+.12),y,.30)) for x,y in guide_line()],5);pipe(L_[::2],.07,rope,5);acc=0
 for i in range(1,len(L_)):
  acc+=(L_[i]-L_[i-1]).length
  if acc>.50:
   acc=0;k=round((L_[i].y+8)/.5);d=(L_[min(i+1,len(L_)-1)]-L_[i-1]).normalized();m=red if int((L_[i].y+8)//1.5)%2 else cream;lat(L_[i]-d*.20,d,[(0,.12),(.04,.27),(.36,.27),(.40,.12)],m,10)
 for y in(7.15,-7.15):p=V((s*5.12,y,0));lat(p-Z*.05,Z,[(0,.40),(.10,.44),(.34,.36),(.46,.16)],navy,14)
done('LP_Base',O)
# ---- the chair. Everything that stands on the ground is beside the way through
FOOT=lambda sx,sy:V((sx*3.78,sy*3.45,0));TOP=lambda sx,sy:V((sx*3.12,sy*2.05+.2,DECK_Z-.1))
def chair_legs():
 for sx in(1,-1):
  for sy in(1,-1):
   a,b=FOOT(sx,sy),TOP(sx,sy);timber_(a+Z*.05,b,.46);d=(b-a).normalized()
   for t,h in((.30,.55),(.62,.32)):p=a.lerp(b,t);box(p,(.52,.52,h),red,.03,frame(d))
   lat(a-Z*.12,Z,[(0,.62),(.05,.68),(.70,.82),(.78,.88),(.92,.88),(.92,.76),(.80,.70)],teal if sx*sy>0 else yellow,18);ball(a+Z*.74,(.74,.74,.10),rope,14,4)     # sand buckets
   timber_(a.lerp(b,.74),V((sx*2.2,b.y,DECK_Z-.15)),(.26,.26));bolt(a.lerp(b,.74)+X*sx*.26,X*sx,.10,navy)
  a,b=FOOT(sx,1),FOOT(sx,-1);A,B_=TOP(sx,1),TOP(sx,-1)
  timber_(a.lerp(A,.16)+X*sx*.05,b.lerp(B_,.72)+X*sx*.05,(.12,.34));timber_(b.lerp(B_,.16)+X*sx*.10,a.lerp(A,.72)+X*sx*.10,(.12,.34));timber_(a.lerp(A,.74),b.lerp(B_,.74),(.16,.36),red)
 a,b=FOOT(-1,1),TOP(-1,1)                                     # ladder on the outside of a back leg
 for i in range(8):p=a.lerp(b,.16+i*.10);timber_(p+V((-.30,-.55,0)),p+V((-.30,.55,0)),(.14,.12),wood if i%3 else red)
 for s in(-.5,.5):timber_(a.lerp(b,.08)+V((-.30,s,0)),b+V((-.30,s,.9)),(.12,.16))

chair_legs();done('LP_Legs',O,'LP_Base')
for i in range(7):box((0,-2.25+i*.80,DECK_Z),(6.7,.74,.20),timber,.03)
box((0,-2.72,DECK_Z-.16),(6.9,.18,.62),red,.04);box((0,3.05,DECK_Z-.16),(6.9,.18,.62),red,.04)
for s in(1,-1):box((s*3.42,.15,DECK_Z-.16),(.18,5.7,.62),red,.04);timber_((s*2.1,-2.5,DECK_Z-.32),(s*2.1,3.,DECK_Z-.32),(.3,.3),wood)
p=V((0,-2.84,DECK_Z-.18));box(p,(2.35,.10,1.60),navy,.03);sticker(p+F*.07,F,2.25,1.52,sign)
p=V((-2.25,-2.86,DECK_Z-1.02));
for z in(-.2,.45):pipe([p+V((x,0,.62)) for x in(-.4,.4)],.02,navy,4)
box((0,.35,DECK_Z+.42),(4.3,3.6,.62),navy,.12,radius=.5);box((0,.35,DECK_Z+.70),(4.1,3.4,.16),red,.05,radius=.5)     # cushion
done('LP_Platform',(0,0,DECK_Z),'LP_Legs')
# back rest and sun roof
for s in(1,-1):timber_((s*2.45,2.75,DECK_Z),(s*2.35,3.25,16.05),(.34,.34));timber_((s*2.35,3.25,15.2),(s*2.35,.9,16.25),(.22,.22),red)
for i in range(5):box((0,2.86+i*.10,8.0+i*1.35),(5.1,.16,.86),timber if i%2 else red,.04)
RF=lambda u,v:V((u*3.15,3.75-3.95*v,16.20+.62*v*(1.3-v)-.35*u*u+.05*sin(v*9)*(abs(u))))
rows=[[RF(-1+2*i/12,j/6) for i in range(13)] for j in range(7)];strip(rows,lambda j,i:cream if (i//2)%2 else red,lambda j,i:(i/12,j/6));strip([[p-Z*.07 for p in r][::-1] for r in rows],lambda j,i:cream if ((11-i)//2)%2 else red,lambda j,i:(i/12,j/6))
for i in range(12):                                          # scalloped edge
 a,b=RF(-1+2*i/12,1),RF(-1+2*(i+1)/12,1);c=(a+b)*.5-Z*.5;j=len(G.vs);G.vs.extend([a+F*.02,c+F*.04-X*.10,c+F*.04+X*.10,b+F*.02,a-F*.02,b-F*.02,c-F*.02+X*.10,c-F*.02-X*.10]);m=cream if (i//2)%2 else red;face([j,j+1,j+2,j+3],m,[(0,1),(.3,0),(.7,0),(1,1)],False);face([j+4,j+5,j+6,j+7],m,[(0,1),(1,1),(.7,0),(.3,0)],False)
done('LP_Roof',(0,3.2,16),'LP_Base')
# the slide, down his left side
def slide(s,parent,name):
 C=catmull([(3.35,1.1,6.62),(4.25,.75,6.52),(4.80,-.25,5.75),(4.90,-1.55,3.95),(4.90,-2.85,1.95),(4.90,-3.95,.82),(4.90,-4.85,.52),(4.90,-5.45,.50)],4);rows=[];low=[];n=9;W_=.78
 for i,c in enumerate(C):
  w=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();sd=Z.cross(w).normalized();up=w.cross(sd).normalized();r=[];l=[]
  for j in range(n):a=pi*(j/(n-1))-pi;q=c+sd*cos(a)*W_+up*(.62+.62*sin(a)*1.0);r.append(mx(q,s));l.append(mx(q+(-up*.07 if 0<j<n-1 else sd*(-.07 if j==0 else .07)),s))
  rows.append(r);low.append(l)
 A=rows if s<0 else [r[::-1] for r in rows];B_=[r[::-1] for r in low] if s<0 else low;strip(A,red,lambda j,i:(i/8,(j/7)%1 if j%7 else 0));strip(B_,reddark,lambda j,i:(i/8,j/28))
 for j in(0,n-1):pipe([r[j] for r in rows],.10,cream,7)
 for t,h in((17,None),(24,None)):
  c=mx(C[t],s)
  for e in(-.6,.6):timber_((c.x+e*1.1,c.y+.1,0),(c.x+e*.85,c.y+.1,c.z+.35),(.18,.18))
 done(name,mx((3.35,1.1,6.62),s),parent);return C
SLIDE=slide(1,'LP_Platform','LP_Slide')
# ---- Whistler: one huge fat teardrop. No neck, no arms, no legs, only rolls and flippers
SEAT=V((0,.25,DECK_Z+.78));SH=V((2.20,-.55,11.55));UP,LOW=1.15,2.65;HP=V((0,.10,12.6));HEAD=V((0,-.35,14.05))
def blubber(R,colour,fold,n=40,sag=.0,m_rows=1):
 """a body out of rings (height, half width, half depth, middle y). fold(z, a) deepens the wrinkles. a: 0 is his front"""
 K=len(R);b=len(G.vs)
 for z,rx,ry,cy in R:
  for i in range(n):
   a=tau*i/n;f=fold(z,a);sx,sy=sin(a),-cos(a);G.vs.append(V((rx*f*copysign(abs(sx)**.92,sx),cy+ry*f*copysign(abs(sy)**.92,sy),z-sag*max(0,-sy)*0)))
 for k in range(K-1):
  for i in range(n):
   q=(i+1)%n;c,v0,v1=colour(R[k][0],R[k+1][0]);u=lambda q_:abs(((q_/n+.5)%1)*2-1);us=(u(i),u(i+1) if i+1<n else 0.);us=(1-us[0],1-us[1]) if False else us;face([b+k*n+i,b+k*n+q,b+k*n+n+q,b+k*n+n+i],c,[(us[0],v0),(us[1],v0),(us[1],v1),(us[0],v1)])
def rings(keys,step=.14):
 "smooth rows through a few key rings"
 z0,z1=keys[0][0],keys[-1][0];n=int((z1-z0)/step);pts=[V((k[1],k[2],k[3])) for k in keys];out=[]
 for i in range(n+1):
  z=z0+(z1-z0)*i/n;j=max(0,min(len(keys)-2,sum(k[0]<=z for k in keys)-1));t=(z-keys[j][0])/(keys[j+1][0]-keys[j][0]);g=lambda q:pts[max(0,min(len(pts)-1,q))];a,b_,c,d=g(j-1),g(j),g(j+1),g(j+2);p=.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3);out.append((z,p.x,p.y,p.z))
 return out
DROP=[(6.98,1.75,1.75,-.05),(7.35,2.85,2.62,-.12),(8.15,3.35,3.02,-.22),(9.1,3.28,3.0,-.28),(10.1,2.98,2.76,-.24),(11.1,2.62,2.44,-.16),(12.0,2.22,2.12,-.10),(12.9,1.82,1.82,-.05),(13.6,1.50,1.56,.0)]
ROLLS=[(7.75,.05),(8.62,.050),(9.70,.060),(11.02,.085),(11.55,.075),(12.08,.085),(12.62,.075),(13.10,.055)]        # where the fat folds over
def rollfold(z,a,extra=()):
 f=1.
 for c,d in list(ROLLS)+list(extra):
  c+=.10*cos(a)*-1+.05*sin(a*2+c*3);x=(z-c)/.20;f*=1-d*exp(-x*x)*(.75+.25*cos(a*3+c))+.030*exp(-((x-1.5)/.9)**2)
 return f*(1+.006*sin(a*5+z*3))
def suitcol(lo,hi):
 return lambda z0,z1:(suit,(z0-lo)/(hi-lo),(z1-lo)/(hi-lo)) if z0>=lo-.02 and z1<=hi+.09 else (skin,(z0-6.9)/6.8,(z1-6.9)/6.8)
def girth(z,a,off=0.,extra=(),big=1.,smooth=False):
 "a point on his blubber at a height and an angle, 0 is his front"
 R=rings(DROP,.05);r=min(R,key=lambda q:abs(q[0]-z));f=1.03 if smooth else rollfold(z,a,extra)*big;p=V((r[1]*f*sin(a),r[3]-r[2]*f*cos(a),z));c=V((0,r[3],z));return p+(p-c).normalized()*off
SUIT=(7.45,10.92)
blubber([r for r in rings(DROP) if r[0]>=10.80],suitcol(*SUIT),rollfold);done('LP_Torso',SEAT,'LP_Base')          # the wrinkly top always shows and carries everything else
def body_in(name,lo,hi,extra=(),trim=navy):
 R=[r for r in rings(DROP) if r[0]<=11.05];blubber(R,suitcol(lo,hi),lambda z,a:rollfold(z,a,extra)*(1.012 if lo<=z<=hi else 1.))
 for z in(lo,hi):
  r=min(rings(DROP,.05),key=lambda q:abs(q[0]-z));pipe([(r[1]*1.02*rollfold(z,a,extra)*sin(a),r[3]-r[2]*1.02*rollfold(z,a,extra)*cos(a),z) for a in[tau*i/34 for i in range(34)]],.12,trim,6,True)
def strap(s,pts,m,r=.17):pipe(onto(catmull([V((s*x,y,z)) for x,y,z in pts],4),.05),r,m,6,flat=.4,up=F)
body_in('LP_Body',*SUIT)
for s in(1,-1):pipe(catmull([girth(z,s*a,.08) for z,a in((10.85,.70),(11.5,.80),(12.2,1.02),(12.62,1.45),(12.55,1.95),(12.0,2.3),(11.3,2.45),(10.9,2.5))],3),.20,navy,6,flat=.4,up=F)
p=V((1.45,-2.62,10.05));p=onto([p],.06)[0];sticker(p,V((.50,-1,.16)),1.0,1.0,emblem,True);done('LP_Body',SEAT,'LP_Torso')
# tail: a double flipper poking out from under the belly
def fan(a,d,side,L,W,T,m,toes=5,nails=True,curl=0.):
 a,d,side=V(a),V(d).normalized(),V(side).normalized();paddle(a,d,side,L,W,T,m,toes,curl,26);up=d.cross(side);up=up if up.z>0 or up.y<0 else -up
 if nails:
  for j in range(toes):x=(j-(toes-1)/2)/(toes/2);p=a+d*L*(.86-.14*x*x)+side*W*.92*x;p=onto([p+up*T*2],.0)[0];ball(p,(.09,.09,.09),rub,6,4)
for s,n in((1,'L'),(-1,'R')):
 a=V((s*.80,-2.35,7.42));soft([(V((s*.7,-1.4,7.7)),a+V((s*.12,-.55,-.02)),.85,.50)],skin,.2,3);fan(a+V((s*.10,-.35,0)),(s*.42,-1,.10),(1,s*.42,0),1.75,.78,.24,skindark,5);done('LP_Tail_'+n,a,'LP_Base')
# ---- the head decides everything: two bristly cushions, two long white tusks, small stern eyes
soft([(HEAD+V((0,.18,.05)),(1.30,1.30,1.02)),(HEAD+V((0,.10,-.75)),(1.58,1.52,.80)),(HEAD+V((0,-.70,-.15)),(1.0,.90,.75)),(HEAD+V((0,-1.15,-.05)),(.62,.62,.42))],skin,.19,4)
for z,w_,d_ in((.62,.62,.05),(.80,.50,.045)):pipe(catmull(onto([HEAD+V((x,-1.2,z-.06*abs(x))) for x in(-w_,-.25,.25,w_)],.0),3),smooth1([.015,d_,d_,.015],3),skindark,5)
for s in(1,-1):
 for k in range(2):pipe(catmull(onto([HEAD+V((s*(1.02+.12*k),-.80+.28*k,.42-.10*k)),HEAD+V((s*(1.18+.12*k),-.55+.28*k,.22-.10*k)),HEAD+V((s*(1.26+.10*k),-.35+.28*k,-.05-.10*k))],.0),3),smooth1([.015,.045,.015],3),skindark,5)
NOSE=HEAD+V((0,-1.86,.12));ball(NOSE,(.50,.30,.30),skindark,18,10)
for s in(1,-1):ball(NOSE+V((s*.20,-.23,-.02)),(.11,.09,.13),mouth,9,6)
soft([(HEAD+V((0,-1.02,-1.05)),(.70,.68,.34)),(HEAD+V((0,-1.38,-1.02)),(.44,.36,.22))],skin,.16,3);ball(HEAD+V((0,-1.30,-.82)),(.62,.52,.15),mouth,14,6);done('LP_Head',HP,'LP_Torso')
for s in(1,-1):                                              # tusks: long and white. One is chipped and lives on with a plaster
 a=HEAD+V((s*.62,-1.72,-.72));L=1. if s>0 else .80;pts=catmull([a,a+V((s*.10,-.24,-.95)),a+V((s*.16,-.26,-1.95)),a+V((s*.12,-.02,-3.05*L if s>0 else -2.55))],5);pipe(pts,smooth1([.34,.31,.25,.05 if s>0 else .15],5),tusk,14)
 if s<0:q=pts[9];d=(pts[10]-pts[8]).normalized();ring(q,d,.265,.05,plaster,14,5,flat=5)
done('LP_Tusks',HEAD+V((0,-1.6,-.6)),'LP_Head')
def front(x,z):
 from mathutils.bvhtree import BVHTree
 q=BVHTree.FromPolygons(G.vs,G.fs).ray_cast(V((x,-9,z)),Y)[0];return q if q else V((x,-1.5,z))
for s,n in((1,'L'),(-1,'R')):                                # whisker cushions, they puff up when he whistles
 c=HEAD+V((s*.74,-1.66,-.42));soft([(c,(.86,.66,.62)),(c+V((s*.34,.28,.02)),(.62,.60,.52))],skin,.17,4);q=random.Random(4 if s>0 else 5)
 for j in range(30):
  a_=2.399*j;r_=sqrt((j+.5)/30);x=.78*r_*cos(a_);z=.50*r_*sin(a_);p=front(c.x+x+s*.10,c.z+z);o_=V((x*.75+s*.10,-.80,z*.55-.42)).normalized();L=.34+.16*q.random();ball(p,(.055,.04,.055),skindark,5,3);pipe([p,p+o_*L*.6,p+o_*L-Z*.07],[.036,.032,.010],tusk,4)
 done('LP_Pad_'+n,c+V((0,.45,0)),'LP_Head')
EY=HEAD+V((.80,-.93,.36))
for s,n in((1,'L'),(-1,'R')):
 e=mx(EY,s);d=V((s*.30,-1,.02)).normalized();ax=frame(d);r=.315;ball(e,r,white,18,10,ax);lat(e,d,[(.255,.185),(.288,.160),(.306,.10),(.314,.01)],rub,14,False);ball(e+d*.295+V((-.06,0,.08)),(.055,.035,.06),white,7,4);done('LP_Eye_'+n,e,'LP_Head')
 g=radians(24);shell(e,(.365,.365,.365),skin,24,89,16,5,(X,Y,Z),.05);pipe([e+V((.36*cos(g)*cos(a),.36*cos(g)*sin(a),.36*sin(g))) for a in[tau*i/16 for i in range(16)]],.035,skindark,5,True);done('LP_Lid_'+n,e,'LP_Head')
 b=e+V((s*-.02,-.16,.42));pipe(catmull([b+V((s*-.40,-.10,-.14)),b+V((s*-.08,-.10,.03)),b+V((s*.28,.04,.08)),b+V((s*.52,.28,-.02))],3),smooth1([.11,.17,.15,.05],3),navy,8);done('LP_Brow_'+n,b,'LP_Head')
# red cap with our emblem
hc=HEAD+V((0,.16,.80));tilt=Matrix.Rotation(radians(-9),4,'X');j0=len(G.vs)
lat(hc,Z,[(-.02,1.26),(.16,1.31),(.34,1.31),(.36,1.33),(.62,1.47),(.92,1.50),(1.10,1.30),(1.20,.80),(1.22,.02)],red,30);lat(hc,Z,[(.10,1.32),(.12,1.36),(.34,1.36),(.36,1.32)],cream,30,False)
rows=[]
for k,(r,z) in enumerate(((1.24,.12),(1.75,.02),(2.12,-.16),(2.14,-.24),(1.75,-.07),(1.24,.04))):rows.append([hc+V((r*sin(a)*(.92 if r>1.3 else 1),-r*cos(a),z-.10*abs(sin(a))**2*(r>1.3))) for a in[radians(-58+116*i/16) for i in range(17)]])
strip([r[::-1] for r in rows],lambda j,i:navy,lambda j,i:(i/16,j/5));q=hc+V((0,-1.48,.70));rod(q+Y*.12,q+F*.02,.52,navy,22,.03);sticker(q+F*.03,V((0,-1,.10)),.98,.98,emblem,True);ball(hc+Z*1.22,.11,cream,8,5)
T_=Matrix.Translation(hc)@tilt@Matrix.Translation(-hc);G.vs[j0:]=[hc+(T_@p-hc)*.90 for p in G.vs[j0:]];done('LP_Cap',HP,'LP_Head')
# the whistle hangs on his belly. He only takes it into his mouth to blow
WP=V((0,-3.30,10.35))
def whistle(name,m,k):
 c=WP+V((0,-.10,-.38))*k;r=.40*k;rod(c-X*.26*k,c+X*.26*k,r,m,18,.03);box(c+V((.0,.0,.36))*k,(.32*k,.26*k,.62*k),m,.03);box(c+V((0,-.0,.70))*k,(.38*k,.30*k,.16*k),cream if m!=gold else red,.03);box(c+V((0,-.34,.12))*k,(.24*k,.10*k,.20*k),mouth)
 for s in(1,-1):sticker(c+X*s*.265*k,X*s,.54*k,.54*k,emblem,True)
 done(name,WP,'LP_Torso')
whistle('LP_Whistle',yellow,1.25)
for s,n in((1,'L'),(-1,'R')):a=girth(11.95,s*.52,.05);b=WP+V((0,-.06,.60));rod(a,b,.055,cream,6);o=done('LP_Cord_'+n,a,'LP_Torso');aimed(o,b-a)
pipe([girth(12.0+.75*sin(q*pi)**.8,.52+(tau-1.04)*q,.05) for q in[i/22 for i in range(23)]],.055,cream,5);done('LP_Cord',HP,'LP_Torso')
# arms: short thick upper arm, long flipper with fingers and nails
POSE={}
def arm(prefix,s,target,pole,flat,k=1.,m=skin,parent='LP_Torso',sh=None,curl=0.,W=1.):
 "a fat stub and one broad flipper. flat: the way its flat side faces"
 n='L' if s>0 else 'R';S=mx(sh or SH,s);H_=V(target);E=ik(S,H_,UP*k,LOW*k,pole);w=(H_-E).normalized();u=(E-S).normalized()
 soft([(S-u*.35,S.lerp(E,.75),1.02*k**.5,.88*k**.5),(S.lerp(E,.6),E+w*.2,.90*k**.5,.72*k**.5)],m,.22,3);done(prefix+'UpArm_'+n,S,parent)
 fl=V(flat);fl=(fl-w*fl.dot(w)).normalized();sd=w.cross(fl).normalized();soft([(E-w*.10,E+w*.70*k,.68*k**.5,.40*k**.5)],m,.2,3);fan(E+w*.15*k,w,sd,(H_-E).length*1.05,.98*W*k**.4,.185*k**.4,m,5,True,curl);done(prefix+'Flipper_'+n,E,prefix+'UpArm_'+n);POSE[prefix+n]=(S,E,H_)
arm('LP_',-1,(-5.35,-1.85,12.95),(-4.2,-.6,8.0),(-.25,-1,.25),curl=.0)                                        # you there!
arm('LP_',1,(4.45,-2.25,9.45),(6.2,-.2,11.6),(.55,-1,.25),curl=.06)
RG=POSE['LP_L'][2]+V((.0,-.30,-.70));lifering(RG,V((.45,-1,.15)),.92,.26);done('LP_Ring',RG,'LP_Flipper_L')
