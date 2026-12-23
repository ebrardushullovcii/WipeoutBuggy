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
 return [(4.15,5.9),(3.62,5.0),(3.16,4.2),(2.93,3.5),(2.88,2.6)]+[(2.88,y) for y in(1.3,0,-1.3)]+[(2.88,-2.6),(2.93,-3.9),(3.16,-5.0),(3.62,-5.9),(4.15,-6.7)]
for s in(1,-1):
 L_=catmull([V((s*(x+.12),y,.30)) for x,y in guide_line()],5);pipe(L_[::2],.07,rope,5);acc=0
 for i in range(1,len(L_)):
  acc+=(L_[i]-L_[i-1]).length
  if acc>.50:
   acc=0;k=round((L_[i].y+8)/.5);d=(L_[min(i+1,len(L_)-1)]-L_[i-1]).normalized();m=red if int((L_[i].y+8)//1.5)%2 else cream;lat(L_[i]-d*.20,d,[(0,.12),(.04,.27),(.36,.27),(.40,.12)],m,10)
 for y in(5.9,-6.7):p=V((s*4.27,y,0));lat(p-Z*.05,Z,[(0,.40),(.10,.44),(.34,.36),(.46,.16)],navy,14)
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
# ---- Whistler
SEAT=V((0,.25,DECK_Z+.78));SH=V((2.02,-.10,11.35));UP,LOW=1.75,1.95
# neck folds. This part always shows and carries everything else, so he can lean
HP=V((0,.05,12.05));HEAD=V((0,-.15,13.75))
def folds(z,r,ry,t,m=skin,sag=.18):pipe([(r*cos(a),.02+ry*sin(a)-.10*max(0,-sin(a)),z-sag*max(0,-sin(a))**2+.05*sin(3*a)) for a in[tau*i/26 for i in range(26)]],t,m,9,True)
soft([((0,.10,11.6),(1.72,1.52,.80)),((0,.06,12.5),(1.50,1.42,.85))],skin,.24,4)
for z,r,ry,t in((12.02,1.62,1.46,.27),(12.46,1.46,1.36,.25),(12.86,1.32,1.26,.21)):folds(z,r,ry,t)
done('LP_Torso',SEAT,'LP_Base')
soft([((0,.30,8.45),(2.55,2.20,1.55)),((0,-.30,9.35),(2.42,2.22,1.55)),((0,.10,10.75),(2.12,1.85,1.35)),((1.30,.05,11.25),(.95,.95,.75)),((-1.30,.05,11.25),(.95,.95,.75))],suit,.30,5)
pipe([(1.92*cos(a),.05+1.62*sin(a)-.22*max(0,-sin(a)),11.88-.42*max(0,-sin(a))**2) for a in[tau*i/30 for i in range(30)]],.14,navy,7,True)
p=V((1.05,-1.86,10.75));sticker(p,V((.42,-1,.12)),.92,.92,emblem,True)                                        # badge on his chest
for z in(9.95,10.45):bolt((0,-2.17+(z-9.95)*.34,z),F,.11,gold)
done('LP_Body',SEAT,'LP_Torso')
# stubby thighs over the edge, hind flippers hanging down
for pre,m0,m1,s,n in(('LP_',suit,navy,1,'L'),('LP_',suit,navy,-1,'R'),('P3_',shorts,cream,1,'L'),('P3_',shorts,cream,-1,'R')):
 a=V((s*1.35,-1.35,8.05));k=V((s*1.62,-3.05,7.72));f=V((s*1.70,-3.55,6.75))
 cloth_pipe(catmull([a,a.lerp(k,.5)+Z*.10,a.lerp(k,.82)],4),smooth1([1.02,1.0,.86],4),m0,18);ring(a.lerp(k,.84),k-a,.84,.09,m1,20,6)
 soft([(a.lerp(k,.7),k,.72,.60),(k,f,.58,.40)],skin,.17,3)
 for j in range(5):
  b=f+V((s*(j-2)*.13,-.02,.06));tip=f+V((s*(.10+(j-2)*.42),-.62-.16*(2-abs(j-2)),-.72+.10*abs(j-2)));pipe([b,b.lerp(tip,.45)+F*.12,b.lerp(tip,.85),tip],[.22,.25,.20,.05],skindark,8,flat=.5,up=F);ball(b.lerp(tip,.90)+F*.08,(.06,.05,.07),rub,6,4)
 done(pre+'Foot_'+n,a,'LP_Base')
# head

soft([(HEAD+V((0,.10,.22)),(1.28,1.30,1.12)),(HEAD+V((0,-.55,-.10)),(1.05,.95,.82)),(HEAD+V((0,.15,-.75)),(1.30,1.22,.62)),(HEAD+V((0,-1.02,-.02)),(.62,.62,.50))],skin,.19,4)
NOSE=HEAD+V((0,-1.62,.12));ball(NOSE,(.50,.26,.27),skindark,16,9)
for s in(1,-1):ball(NOSE+V((s*.19,-.19,.02)),(.10,.09,.13),mouth,8,5)
soft([(HEAD+V((0,-.70,-1.02)),(.72,.72,.34)),(HEAD+V((0,-1.10,-1.05)),(.48,.42,.26))],skin,.17,3);ball(HEAD+V((0,-1.18,-.74)),(.62,.52,.17),mouth,14,6)
for s in(1,-1):pipe(onto([HEAD+V((s*x,y,z)) for x,y,z in((.55,-1.1,.95),(.85,-.75,.60),(1.12,-.35,.28))],.0),[.03,.06,.03],skindark,5)
for i in range(3):pipe(catmull(onto([HEAD+V((x,-1.0,.86+.13*i-.05*abs(x))) for x in(-.55,-.2,.2,.55)],.0),3),smooth1([.015,.05,.05,.015],3),skindark,5)    # a frown for every rule
done('LP_Head',HP,'LP_Torso')
# tusks: one chipped and repaired with a plaster
for s in(1,-1):
 a=HEAD+V((s*.46,-1.22,-.52));L=1. if s>0 else .80;pts=catmull([a,a+V((s*.12,-.30,-.75))*1.05,a+V((s*.20,-.36,-1.55))*1.08,a+V((s*.20,-.14,-2.35))*1.0*L+V((0,0,.0))],4);rr=smooth1([.27,.25,.20,.05 if s>0 else .12],4);pipe(pts,rr,tusk,12)
 if s<0:
  q=pts[8];d=(pts[9]-pts[7]).normalized();ring(q,d,.19,.05,plaster,12,5,flat=4.2)
done('LP_Tusks',HEAD+V((0,-1.1,-.5)),'LP_Head')
# whisker pads: they are his moustache, and they puff up when he whistles
for s,n in((1,'L'),(-1,'R')):
 c=HEAD+V((s*.52,-1.38,-.34));soft([(c,(.66,.50,.52)),(c+V((s*.30,.22,-.02)),(.46,.44,.42))],skin,.15,3);q=random.Random(4 if s>0 else 5)
 for j in range(17):
  u=-.45+1.05*((j*.382)%1);v=.30-.62*(j/16);p=c+V((s*u,-.42+.38*u*u,v));p=onto([p],-.02)[0];L=.85+.55*((j*.618)%1)*(.6+.4*(j/16));out=V((s*(.34+.62*max(0,u+.2)),-.46,-.62-.25*q.random())).normalized();pipe([p,p+out*L*.5+Z*.05,p+out*L-Z*.16*L],[.052,.046,.018],tusk,5)
 done('LP_Pad_'+n,c+V((0,.35,0)),'LP_Head')
EY=HEAD+V((.50,-.98,.60))
for s,n in((1,'L'),(-1,'R')):
 e=mx(EY,s);d=V((s*.10,-1,-.02)).normalized();ax=frame(d);ball(e,.40,white,20,11,ax);lat(e,d,[(.335,.225),(.372,.20),(.395,.13),(.405,.01)],navy,16,False);ball(e+d*.385+V((-.07,0,.09)),(.06,.04,.065),white,7,4);done('LP_Eye_'+n,e,'LP_Head')
 g=radians(20);shell(e,(.455,.455,.455),skin,20,89,18,5,(X,Y,Z),.05);pipe([e+V((.45*cos(g)*cos(a),.45*cos(g)*sin(a),.45*sin(g))) for a in[tau*i/18 for i in range(18)]],.04,skindark,5,True)
 b=e;soft([(e+V((0,-.10,-.36)),(.40,.22,.13))],skin,.10,2);done('LP_Lid_'+n,e,'LP_Head')
 b=e+V((s*.02,-.22,.52));pipe(catmull([b+V((s*-.42,-.10,-.16)),b+V((s*-.10,-.10,.03)),b+V((s*.30,.02,.10)),b+V((s*.62,.30,.00))],3),smooth1([.13,.19,.17,.06],3),navy,8);done('LP_Brow_'+n,b,'LP_Head')
# red cap with our emblem
hc=HEAD+V((0,.12,.62));tilt=Matrix.Rotation(radians(-9),4,'X');j0=len(G.vs)
lat(hc,Z,[(-.02,1.26),(.16,1.31),(.34,1.31),(.36,1.33),(.62,1.47),(.92,1.50),(1.10,1.30),(1.20,.80),(1.22,.02)],red,30);lat(hc,Z,[(.10,1.32),(.12,1.36),(.34,1.36),(.36,1.32)],cream,30,False)
rows=[]
for k,(r,z) in enumerate(((1.24,.12),(1.75,.02),(2.12,-.16),(2.14,-.24),(1.75,-.07),(1.24,.04))):rows.append([hc+V((r*sin(a)*(.92 if r>1.3 else 1),-r*cos(a),z-.10*abs(sin(a))**2*(r>1.3))) for a in[radians(-58+116*i/16) for i in range(17)]])
strip([r[::-1] for r in rows],lambda j,i:navy,lambda j,i:(i/16,j/5));q=hc+V((0,-1.48,.70));rod(q+Y*.12,q+F*.02,.52,navy,22,.03);sticker(q+F*.03,V((0,-1,.10)),.98,.98,emblem,True);ball(hc+Z*1.22,.11,cream,8,5)
T_=Matrix.Translation(hc)@tilt@Matrix.Translation(-hc);G.vs[j0:]=[T_@p for p in G.vs[j0:]];done('LP_Cap',HP,'LP_Head')
# whistle: in his mouth, on a cord
def whistle(name,m,k,parent='LP_Head'):
 c=HEAD+V((0,-2.02,-1.02));j0=len(G.vs);r=.34*k;rod(c-X*.24*k,c+X*.24*k,r,m,18,.03);box(c+V((0,.30,.22))*k,(.30*k,.72*k,.22*k),m,.03);box(c+V((0,.62,.22))*k,(.36*k,.16*k,.26*k),cream if m!=gold else red,.03);box(c+V((0,.02,.35))*k,(.22*k,.20*k,.05*k),mouth);ring(c+V((0,-.36,-.10))*k,X,.12*k,.03*k,steel,10,5)
 for s in(1,-1):sticker(c+X*s*.245*k,X*s,.46*k,.46*k,emblem,True)
 q=HEAD+V((0,-1.35,-.80));M=Matrix.Translation(q)@Matrix.Rotation(radians(-38),4,'Z')@Matrix.Translation(-q);G.vs[j0:]=[M@p for p in G.vs[j0:]];done(name,HEAD+V((0,-1.55,-.85)),parent);return M@(c+V((0,-.36,-.10))*k)
WK=whistle('LP_Whistle',yellow,1.35)
# arms: short thick upper arm, long flipper with fingers and nails
POSE={}
def flipper(E,H_,palm,fingers,m=skin,k=1.):
 "from the elbow to the tips. fingers: five angles, or 'point'"
 d=(H_-E).normalized();palm=V(palm);palm=(palm-d*palm.dot(d)).normalized();t=d.cross(palm);soft([(E,E.lerp(H_,.55),.60*k,.50*k),(E.lerp(H_,.5)+t*.10,H_+t*.16*k,.46*k,.40*k),(E.lerp(H_,.5)-t*.10,H_-t*.16*k,.46*k,.40*k)],m,.18*k**.5,3)
 L=(1.35,.42,.38,.34,.55) if fingers=='point' else (.95,1.10,1.05,.90,.62)
 for j in range(5):
  e=(j-2)*.21*k;cu=fingers=='point' and 0<j<4;b=H_-t*e;tip=b+d*L[j]*k-t*(j-2)*(.05 if fingers=='point' else .13)*k+(palm*.42*k if cu else palm*.10*k);r=.20*k;pipe([b-d*.15*k,b.lerp(tip,.4)+(palm*.02 if not cu else -palm*.10*k),b.lerp(tip,.82),tip],[r*.95,r*1.02,r*.85,r*.25],m,8,flat=.8,up=palm);ball(b.lerp(tip,.84)-palm*r*.62,(.07*k,.07*k,.07*k),rub,5,3)
def arm(prefix,s,target,pole,palm,fingers,k=1.,sleeve=True,m=skin,parent='LP_Body',sh=None):
 n='L' if s>0 else 'R';S=mx(sh or SH,s);H_=V(target);E=ik(S,H_,UP*k**.25,LOW*k**.25,pole);w=(H_-E).normalized()
 if k==1:soft([(S,S.lerp(E,.6),.86,.74),(S.lerp(E,.5),E,.74,.60)],m,.21,3)
 else:soft([(S,.98*k**.7),(S,S.lerp(E,.5),.80*k**.8,.74*k),(S.lerp(E,.50)+Z*.12,(.92*k,.92*k,.82*k)),(S.lerp(E,.55),E,.70*k,.56*k**.8)],m,.24,3)
 if sleeve:
  q=(E-S).normalized();cloth_pipe(catmull([S-q*.55,S+q*.05,S+q*.55],3),smooth1([.80,.98,.92],3),suit,18);ring(S+q*.56,q,.88,.09,navy,18,6)
 done(prefix+'UpArm_'+n,S,parent);flipper(E,H_,palm,fingers,m,k**.75);done(prefix+'Flipper_'+n,E,prefix+'UpArm_'+n);POSE[prefix+n]=(S,E,H_)
arm('LP_',-1,(-4.75,-2.25,12.05),(-4.2,.6,9.0),(.1,-.35,-1),'point')                                              # you there!
arm('LP_',1,(3.72,-1.55,9.75),(5.2,1.0,11.4),(-.75,-.2,-.6),None)
RG=POSE['LP_L'][2]+V((.38,-.42,-.95));lifering(RG,V((.55,-1,.15)),.92,.26);done('LP_Ring',RG,'LP_Flipper_L')
