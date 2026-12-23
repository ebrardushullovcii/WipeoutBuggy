"""Stunt show: the ramp, the arms and the air above. Runs inside build.py after kicker.py."""
def loop(c,d,R,r,n=48,segs=12,m=red,m2=cream):ring(c,d,R,r,m,n,8,lambda i,j:m2 if (i*segs//n)%2 else m,rep=segs//2)
def blaze(c,d,R,count,h,r,seed,skip=lambda a:1.,low=None):
 "flames all around a hoop, licking outward and up"
 q=random.Random(seed);u,v,w=frame(d)
 for i in range(count):
  a=tau*(i+q.uniform(-.25,.25))/count;e=u*cos(a)+v*sin(a);k=skip(a)*q.uniform(.75,1.2)
  p=V(c)+e*(R-.05);z=p.z
  if k<.05 or (low is not None and z<low):continue
  lick(p,(e+Z*.55).normalized(),h*k,r*(.7+.3*k),Z*.5+w*q.uniform(-.2,.2))
# 1 springy ramp
deck_mesh('springy',red);mats_mesh('springy')
for sx in(1,-1):
 for sy in(1,-1):
  for y,rr_ in((5.5,.28),(4.55,.38),(3.5,.48)):
   h=ramp.profile(y,'springy')-.03;spring((sx*(DECK+.42+.30*h),sy*y,-.05),(sx*(DECK+.02),sy*y,h),rr_,.105,max(2,round(h/.33)),red,6,10)
done('S1_Ramp',O,'KK_Base')
def arrow(p,sz,th,m0,m1):
 A=[(-.5,0),(0,.62),(.5,0),(.21,0),(.21,-.62),(-.21,-.62),(-.21,0)][::-1]
 g=lambda k:[(a*sz+k*(1 if a>0 else -1 if a<0 else 0)*.6,b*sz+k*(.9 if b>.5 else -.55 if b<=0 else 0)) for a,b in A]
 slab(p,X,Z,F,g(.045*sz),th,m1,.02);slab(p,X,Z,F,[(a*sz,b*sz) for a,b in A],th+.10,m0,.02)
for k,(sx,sy) in enumerate(((1,-1),(-1,-1),(1,1),(-1,1)),1):
 b=V((sx*5.75,sy*6.25,0));rod(b-Z*.3,b+Z*.14,.55,navy,18,.04);spring(b+Z*.12,b+Z*2.5,.36,.12,4,red,6,10);rod(b+Z*2.42,b+Z*2.62,.42,navy,16,.03);arrow(b+Z*3.85,2.1,.20,lime,navy);done('S1_Arrow_%d'%k,b,'KK_Base')
# 2 two judges on her shoulders
def eyes(c,s_,r,gap,look=F,m=white):
 for s in(1,-1):e=c+V((s*gap,0,0));ball(e,r,m,12,7);ball(e+V(look).normalized()*r*.72,r*.52,rub,10,6);ball(e+V(look).normalized()*r*1.12+Z*r*.25-X*r*.15,r*.16,white,6,4)
def paddle(p,k,sz=1.25):
 rod(p-Z*.75*sz,p,.06,wood,7);box(p+Z*.5*sz,(sz,.10,sz),navy,.025)
 for d in(F,Y):sticker(p+Z*.5*sz+d*.062,d,sz*.93,sz*.93,digits,sub=CELL(k))
def cushion(J):rod(J-Z*.42,J-Z*.02,.52,navy,18,.10);ring(J-Z*.20,Z,.53,.06,gold,18,6);rod(J-Z*.95,J-Z*.4,.16,navy,8)
J=V((2.50,.10,12.25));cushion(J);c=J+V((0,.05,.62))                      # the pelican on her left, impressed by nothing
soft([(c,(.52,.58,.62)),(c+V((0,-.12,.75)),(.22,.24,.45)),(c+V((0,-.18,1.22)),(.33,.35,.32))],cream,.16,3);h=c+V((0,-.18,1.24))
for s in(1,-1):shell(c+V((s*.42,.10,.05)),(.20,.52,.50),blue,-89,89,12,6,thick=.02);rod(c+V((s*.2,-.1,-.7)),c+V((s*.2,-.1,-.45)),.07,orange,7);ball(c+V((s*.2,-.28,-.66)),(.16,.26,.07),orange,8,4)
soft([(h+V((0,-.62,-.10)),(.17,.60,.10)),(h+V((0,-.62,-.30)),(.23,.52,.24)),(h+V((0,-.25,-.18)),(.2,.2,.2))],orange,.10,2);eyes(h+V((0,-.27,.17)),1,.135,.15);pipe([h+V((x,-.40,.33+abs(x)*.12)) for x in(-.3,-.1,.1,.3)],.035,furdark,5)
for s in(1,-1):ring(h+V((s*.15,-.41,.17)),F,.16,.022,navy,12,5)
paddle(c+V((.62,-.45,.65)),6);soft([(c+V((.42,-.1,.25)),c+V((.62,-.42,.2)),.13,.10)],blue,.09,2);done('S2_Judge_L',J,'KK_Torso')
J=V((-2.50,.10,12.25));cushion(J);c=J+V((0,-.05,.62))                    # the crab on her right, in love with everybody
soft([(c,(.72,.50,.46)),(c+V((0,-.05,-.15)),(.6,.5,.35))],red,.17,3)
for s in(1,-1):
 rod(c+V((s*.24,-.18,.35)),c+V((s*.27,-.24,.82)),.06,red,7)
 for a in(-.35,0,.35):pipe(catmull([c+V((s*.6,a*.7,-.1)),c+V((s*.95,a,.05)),c+V((s*.98,a*1.2,-.55))],3),.065,red,6)
eyes(c+V((0,-.26,.92)),1,.21,.27);ball(c+V((0,-.475,-.02)),(.26,.06,.15),mouth,12,6);ball(c+V((0,-.50,-.09)),(.15,.05,.06),pink,8,4)
q=c+V((.62,-.55,.55));pipe(catmull([c+V((.55,-.25,.1)),c+V((.72,-.5,.2)),q],3),.09,red,7);soft([(q+V((.10,0,.15)),(.12,.12,.25)),(q+V((-.13,0,.12)),(.09,.1,.2)),(q,(.19,.15,.16))],red,.085,2)
q=c+V((-.66,-.50,.42));pipe(catmull([c+V((-.55,-.25,.1)),c+V((-.78,-.45,.15)),q],3),.09,red,7);soft([(q,(.2,.17,.2)),(q+V((-.1,-.05,.2)),(.1,.1,.2)),(q+V((.12,-.05,.16)),(.08,.1,.17))],red,.085,2);paddle(q+V((0,-.12,.35)),10)
ring(c+V((0,-.0,.40)),Z,.30,.05,yellow,14,5);done('S2_Judge_R',J,'KK_Torso')
# 3 ring of fire: the hoop stands around the gate, because that is where cars fly in both directions
HC=V((0,-3.55,4.65));HR=5.1
loop(HC,F,HR,.21);ring(HC,F,HR-.24,.05,gold,48,5)
for a in range(12):e=polar(0)*0+X*cos(tau*a/12)+Z*sin(tau*a/12);p=HC+e*(HR+.18);rod(p,p+e*.16,.13,navy,8)
done('S3_Hoop',HC,'KK_Base')
blaze(HC,F,HR+.10,38,2.0,.36,5,lambda a:.32 if abs((frame(F)[0]*cos(a)+frame(F)[1]*sin(a)).x)<.42 else 1.,HC.z-3.6);done('S3_FX_Flames',HC,'S3_Hoop')
gx=2.45;gz=HC.z+sqrt(HR*HR-gx*gx)
for s in(1,-1):arm('S3_',s,(s*(gx+.10),HC.y+.12,gz+.18),(s*5.6,.9,9.0),(-s*.25,-.9,-.35),(-s*.5,-.05,-.85),True)
bigger(NECK,HS,HSH)                                # stunt helmet
hc=HEAD+V((0,.12,.24));A_,B_h,C_=1.30,1.32,1.20;hel=lambda t,k,x=0:hc+V((x,-B_h*k*cos(t)*sqrt(max(0,1-(x/A_)**2)),C_*k*sin(t)*sqrt(max(0,1-(x/A_)**2))))
shell(hc,(A_,B_h,C_),red,24,89,34,8,(X,Y,Z),.08);pipe([hc+V((A_*cos(radians(24))*cos(a),B_h*cos(radians(24))*sin(a),C_*sin(radians(24)))) for a in[tau*i/34 for i in range(34)]],.075,navy,7,True)
ts=[radians(28+5.9*i) for i in range(22)];strip([[hel(t,1.025,x) for x in(-.24,0,.24)] for t in ts],cream,lambda j,i:(i/2,j/21))
for s in(1,-1):
 strip([[hel(t,1.022,x*s) for x in((.36,.48) if s>0 else (.48,.36))] for t in ts],navy,lambda j,i:(i,j/21))
 pipe(catmull([hc+V((s*1.18,-.10,.30)),hc+V((s*1.12,-.30,-.55)),hc+V((s*.72,-.62,-1.18)),hc+V((0,-.95,-1.42))],3),.07,navy,6)
 q=hc+V((s*A_*1.0,.05,.62));d=V((s,0,.45)).normalized();slab(q-d*.02,Y*s,d.cross(Y*s),d,[(p[0]*.40,p[1]*.40) for p in starpoly(1,.45)],.12,yellow,.02)
p=hel(radians(43),1.03);sticker(p+V((0,-.03,.03)),V((0,-1,.85)),.78,.78,badge,True)
for i in range(7):t=radians(66+i*17);p=hel(t,1.0);lick(p,(V((0,-cos(t),sin(t)))+Y*.5).normalized(),1.0+.35*sin(i*.55),.24,Y*.9)
done('S3_Helmet',NECK,'KK_Head');bigger(None,1)
rows=[];NC=15                                                 # cape, blown out sideways and up so nothing hangs over the ramp
for j in range(13):
 t=j/12;r=[]
 for i in range(NC):
  a=-1+2*i/(NC-1);w=1.35+2.3*t**.8;r.append(V((a*w*.9-2.1*t*t,1.05+1.9*t+.35*sin(a*5+t*3)*t+.35*(1-a*a)*t**.6-.25*a*a,12.15-1.6*t+.75*t*t+.18*sin(a*7+1)*t-.35*(a+1)*t*0)))
 rows.append(r)
strip([r[::-1] for r in rows],red,lambda j,i:(i/14,j/12));strip([[p-V((0,.05,0)) for p in r] for r in rows],plum,lambda j,i:(i/14,j/12))
pipe([p-V((0,.025,0)) for p in rows[-1]],.07,yellow,6);pipe([p-V((0,.025,0)) for p in rows[0]],.12,yellow,6);done('S3_Cape',(0,.95,11.95),'KK_Torso')
# 4 a grandstand on her back
GS=V((0,1.35,11.6));GZ=.6;CROWD=random.Random(11)
for j in range(3):
 y=1.75+j*.85;z=11.75+GZ+j*1.05;w=6.6+j*.9;box((0,y,z),(w,.86,.18),wood,.03);box((0,y-.41,z-.02),(w+.04,.10,.26),lime if j%2 else cream,.02)
 for s in(1,-1):beam_=[V((s*w*.46,y,z)),V((s*1.1,1.1,10.4))];rod(*beam_,.10,navy,8)
 n=5+(j>0)
 for i in range(n):
  x=(i-(n-1)/2)*(w-.7)/(n-1);h=CROWD.uniform(.80,1.05);m=[orange,teal,yellow,pink,blue,plum,cream,red][CROWD.randrange(8)];p=V((x,y-.02,z+.1));q=p+Z*h
  lat(p,Z,[(0,.32),(h*.5,.37),(h*.9,.33),(h*1.12,.05)],m,7);mo=V((x,y-.36,z+.1+h*.52));ball(mo,(.13,.05,.17),mouth,8,4)
  for s in(1,-1):ball(mo+V((s*.12,.04,.30)),(.09,.06,.11),white,5,4);ball(mo+V((s*.11,-.015,.30)),(.045,.035,.055),rub,5,3)
  if i%3==0:
   for s in(1,-1):pipe([q+V((s*.3,0,-.4)),q+V((s*.42,-.05,.0)),q+V((s*.36,-.08,.35))],.06,m,5)
 for s in(1,-1):rod((s*w/2,y,z),(s*w/2,y,z+1.1),.07,gold,7)
SG=V((0,4.05,17.0))
for s in(1,-1):rod((s*2.5,3.9,14.4),(s*2.5,4.05,17.5),.10,navy,8)
box(SG,(6.2,.22,1.9),navy,.05)
for d in(F,Y):sticker(SG+d*.125,d,6.05,1.78,oooh)
for i in range(9):
 for z in(-1,1):ball(SG+V(((i-4)*.72,-.02,z*1.02)),.12,glow,6,3)
done('S4_Stand',GS,'KK_Torso')
# 5 three stunt buggies
def buggy(name,p,d,up,m,parent,sc=1.):
 d=V(d).normalized();up=V(up);up=(up-d*up.dot(d)).normalized();x=d.cross(up)*-1;p=V(p);g=lambda a,b,c:p+(x*a-d*b*1+up*c)*sc   # b points backwards
 rows=[]
 for y,w,z0,z1 in((-1.0,.28,.34,.44),(-.92,.40,.28,.56),(-.45,.46,.24,.68),(-.1,.48,.22,.66),(.35,.48,.22,.68),(.8,.42,.28,.78),(.95,.30,.36,.70)):
  rows.append([g(a*w,y,z0 if b<0 else z1) if abs(b)>.5 else g(a*w*1.06,y,(z0+z1)/2) for a,b in((-1,0),(-.8,-1),(.8,-1),(1,0),(.7,1),(-.7,1))])
 join(rows,m,6,True)
 for sx in(1,-1):
  for y,r in((-.62,.30),(.58,.36)):c=g(sx*.58,y,r-.02);a=x*sx;rod(c-a*.14*sc,c+a*.14*sc,r*sc,rub,12,.05*sc);rod(c+a*.10*sc,c+a*.17*sc,r*.5*sc,yellow,8)
  pipe([g(sx*.40,-.30,.62),g(sx*.36,-.12,1.12),g(sx*.36,.36,1.14),g(sx*.40,.62,.70)],.045*sc,navy,6);ball(g(sx*.24,-.95,.55),.10*sc,white,8,5);ball(g(sx*.24,-1.04,.55),.05*sc,rub,6,4)
  rod(g(sx*.2,.85,.62),g(sx*.22,1.22,.78),.07*sc,steel,7);lick(g(sx*.22,1.2,.77),(g(0,1,.35)-g(0,0,0)),.55*sc,.10*sc)
 ball(g(0,.12,.92),.24*sc,star,12,7);ball(g(0,-.03,.92),(.15*sc,.11*sc,.08*sc),navy,8,5);rod(g(0,.75,.7),g(0,.75,1.05),.03*sc,navy,5);done(name,p,parent)
for s,n in((1,'L'),(-1,'R')):
 S,E,H_=POSE['S3_'+n];d=(E-S).normalized();buggy('S5_Buggy_'+n,S.lerp(E,.86)+Z*.48+d*.15,d+Z*.25,Z,orange if s>0 else blue,'S3_UpArm_'+n,1.1)
d=(TAIL[13]-TAIL[9]).normalized();u=(Z+X*.4);u=(u-d*u.dot(d)).normalized();buggy('S5_Buggy_Tail',TAIL[11]+u*1.03,d,u,teal,'KK_Tail',1.15)
# 6 Perfect Ten: two more hoops, a glowing 10, fireworks from her ears
MB=V((0,1.25,11.2))
for s in(1,-1):pipe(catmull([(s*.9,1.05,11.0),(s*1.4,1.35,12.8),(s*2.4,1.25,14.8),(s*3.1,1.1,16.5)],4),.13,navy,8)
H2=V((0,1.05,14.95));H3=V((0,1.05,21.75))
loop(H2,F,3.95,.19,36,9,yellow,red);loop(H3,F,2.95,.17,32,8,lime,cream);rod(H2+Z*3.9,H3-Z*2.9,.20,navy,10);ring(H2+Z*3.95,Z,.26,.09,gold,14,6);ring(H3-Z*2.95,Z,.26,.09,gold,14,6)
done('S6_Hoops',MB,'KK_Torso')
blaze(H2,F,4.02,20,1.5,.30,7,lambda a:.7,13.6);blaze(H3,F,3.0,20,1.35,.27,8);done('S6_FX_Flames',MB,'KK_Torso')
def digit(poly,p,th,m0,m1,k):slab(p,X,Z,F,[(a*k,b*k) for a,b in poly],th,m0,.03)
def ten(p,k,m,th,g):
 "fat 1 and 0; g grows the outline"
 one=[(-.78,-1),(-.28,-1),(-.28,1),(-.62,1),(-1.0,.72),(-1.0,.30),(-.78,.42)];c=V((-.62,0));one=[(a+(g if a>c.x else -g),b+(g if b>0.5 else -g if b<-.5 else 0)) for a,b in one]
 slab(p,X,Z,F,[(a*k,b*k) for a,b in one],th,m,.03)
 n=24;ro=[(.48+(.52+g)*sg(cos(t),.8),(1+g)*sg(sin(t),.8)) for t in[tau*i/n for i in range(n)]];ri=[(.48+(.17-g)*sg(cos(t),.8),(.55-g)*sg(sin(t),.8)) for t in[tau*i/n for i in range(n)]]
 pts=lambda q,y:[p+X*a*k+Z*b*k+F*y for a,b in q];join([pts(ro,-th/2),pts(ro,th/2),pts(ri,th/2),pts(ri,-th/2)],m,n,False,False,True)
sg=lambda v,e:copysign(abs(v)**e,v)
rod(H3-Y*.10,H3+Y*.10,2.32,navy,40);ring(H3,Y,2.32,.10,yellow,40,6)
n0=len(G.vs);ten(H3-Y*.14,1.52,glow,.30,0);n1=len(G.vs);f0=len(G.fs);ten(H3-Y*.14,1.52,glow,.30,0)     # the same from behind
for i in range(n1,len(G.vs)):q=G.vs[i]-H3;G.vs[i]=H3+V((-q.x,-q.y,q.z))
for i in range(10):a=tau*i/10+.31;p=H3+(X*cos(a)+Z*sin(a))*2.66;slab(p,X,Z,F,[(q[0]*.20,q[1]*.20) for q in starpoly(1,.45)],.14,yellow,.02)
for s in(1,-1):rod(H3+V((s*2.3,0,0)),H3+V((s*2.95,0,0)),.09,navy,6)
done('S6_Ten',H3,'S6_Hoops')
bigger(NECK,HS,HSH)
for s,n in((1,'L'),(-1,'R')):
 a,t=eartip(s);d=(t-a).normalized();q=t-d*.35;rod(q-d*.35,q+d*.42,.25,red,14,.03);ring(q+d*.40,d,.24,.05,gold,14,6);ring(q-d*.30,d,.25,.05,gold,14,6);rod(q+d*.36,q+d*.43,.2,mouth,12)
 done('S6_EarRocket_'+n,a,'KK_Ear_'+n)
 g=random.Random(3 if s>0 else 4);o=q+d*.45
 for i in range(11):
  e=(d*1.5+V((g.uniform(-1,1),g.uniform(-.8,.8),g.uniform(-.1,.8)))*.75).normalized();l=g.uniform(.9,2.3);p1=o+e*l*.55;p2=o+e*l-Z*.12*l*l;pipe([o,p1,p2],[.05,.045,.015],[spark,yellow,glow,flame][i%4] if i%4!=1 else spark,5)
  slab(p2,X,Z,F,[(z[0]*.17,z[1]*.17) for z in starpoly(1,.42)],.07,[glow,spark,flame][i%3])
 done('S6_FX_Fireworks_'+n,a,'KK_Ear_'+n)
bigger(None,1)
