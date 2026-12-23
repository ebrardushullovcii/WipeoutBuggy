"""Kickboxer: the pouch, the feet and the head. Runs inside build.py after stunt.py."""
KM=Matrix.Translation(KID0+KSH)@Matrix.Scale(KS,4)@Matrix.Translation(-KID0)
# 1 a telescope longer than the kid
bigger(KID0,KS,KSH)
a=KH+V((-.20,-.46,.13));d=V((.03,-1,.10)).normalized()
lat(a,d,[(0,.20),(.05,.22),(.12,.22),(.14,.15),(.70,.15),(.72,.20),(.80,.20),(.82,.19),(1.45,.19),(1.47,.25),(1.56,.25),(1.58,.24),(2.3,.24),(2.34,.32),(2.52,.33),(2.52,.27),(2.42,.27),(2.42,.01)],gold,18,colors=lambda i,j:navy if j in(4,8,12) else blue if j>15 else gold)
pipe([a+d*.3+V((.12,0,.05)),KH+V((.40,-.2,.22)),KH+V((.56,.0,.15))],.04,navy,5);done('K1_Telescope',(0,-1.72,10.9),'KK_Kid_Head')
# 2 a slingshot like a tree fork, and coconuts to match
bigger(None,1);FB=V((0,-2.40,10.30));FC=V((0,-3.35,10.88));TOP=lambda s:V((s*1.68,-3.62,12.95))
pipe(catmull([FB-Z*.5+Y*.2,FB,FC-V((0,-.12,.12)),FC],3),smooth1([.20,.25,.29,.30],3),wood,12)
for s in(1,-1):
 pts=catmull([FC-Z*.05,FC+V((s*.80,-.06,.22)),FC+V((s*1.50,-.15,.85)),TOP(s)],4);pipe(pts,smooth1([.30,.27,.24,.20],4),wood,11);ring(pts[-3],pts[-1]-pts[-3],.21,.10,red,12,6)
for q,l in((V((1.95,-3.5,11.95)),.55),(V((1.90,-3.5,11.75)),.42)):ball(q+V((l*.5,0,.14)),(l*.5,.05,l*.26),lime,8,4)
pipe(catmull([FC+V((1.35,-.13,.72)),V((1.75,-3.5,11.75)),V((1.98,-3.5,11.98))],3),smooth1([.12,.08,.03],3),wood,6)
for k in range(4):ring(FB.lerp(FC,.35+k*.17),FC-FB,.27,.065,rope,12,5)
done('K2_Fork',FB,'KK_Torso');K2T=lambda s:TOP(s)-Z*.22
PL=KM@(PULL+V((0,-.13,0)))
for s,n in((1,'L'),(-1,'R')):a=K2T(s);b=PL+V((s*.20,-.02,0));rod(a,b,.075,red,7);o=done('K2_Band_'+n,a,'KK_Torso');o['aim']=tuple(b-a)
ball(PL+V((0,-.16,0)),.42,coconut,14,9);[ball(PL+V((x,-.16-.37,z)),.06,rub,6,4) for x,z in((-.12,.10),(.12,.10),(0,-.08))];done('K2_Coconut',PL,'KK_Kid')
NC_=V((-2.95,1.45,10.55));NP=V((-1.9,.9,12.0));q=random.Random(6)     # a net full of them over her shoulder
for i in range(8):a=q.uniform(0,tau);v=q.uniform(-.9,.7);ball(NC_+V((cos(a)*.52*sqrt(1-v*v),sin(a)*.50*sqrt(1-v*v),v*.62)),.45,coconut,8,5)
for i in range(9):
 a=tau*i/9
 for dr in(1,-1):pipe([NC_+V((r_*cos(a+dr*k*.32),r_*.95*sin(a+dr*k*.32),z)) for k,(r_,z) in enumerate(((.12,-1.16),(.72,-.92),(1.02,-.35),(1.0,.25),(.72,.75),(.22,1.12)))],.04,rope,3)
ring(NC_+Z*1.12,Z,.22,.08,rope,12,6);pipe(catmull([NC_+Z*1.1,(-2.2,1.0,12.0),(-1.3,-.1,12.35),(-.2,-1.15,11.75),(1.2,-1.2,10.8),(1.9,-.2,10.1)],4),.10,rope,7);done('K2_Net',NP,'KK_Torso')
# 3 and 4: spring legs with giant shoes. The left one is cocked in the air, ready to kick, the right one stands
KD=V((.66,-.73,-.10)).normalized()                            # where the cocked leg points
KNEE3=V((4.95,-1.75,7.45));AN3=KNEE3+KD*2.75;AN4=V((4.62,.65,2.95))
kt=(Z+X*.16);kt=(kt-KD*kt.dot(KD)).normalized()               # toes up
def cocked(p,drop):                                           # a shoe built on the ground at the origin, sole down, toe to -Y -> onto the end of the leg
 z=-KD;y=-kt;return Matrix.Translation(p+KD*drop)@Matrix((y.cross(z),y,z)).transposed().to_4x4()
def coil_leg(k,s,m,mt,up):
 n='L' if s>0 else 'R';pts=trouser(s,False,KNEE3 if up else None);a=pts[-1];an=AN3 if up else mx(AN4,s);d=KD if up else (an-a).normalized()
 lat(a+d*.02,d,[(0,1.0),(.10,1.06),(.30,1.06),(.40,.95)],navy,26);done('K%d_Thigh_%s'%(k,n),mx(HIP,s),'KK_Base')
 a=a+d*.34;an=a+d*(an-a).dot(d) if up else an;spring(a,an,.70,.175,4 if not up else 3,m,8,14);rod(a,an,.20,steel,12);o=done('K%d_Spring_%s'%(k,n),a,'K%d_Thigh_%s'%(k,n));o['aim']=tuple(an-a)
 j0=len(G.vs);q=V((0,1.17,2.25)) ;rod(q-Z*.62,q+Z*.14,.90,navy,24,.05,.86);ring(q-Z*.25,Z,.90,.07,cream,24,6);sneaker(O,5.0,1.95,2.15,m,rub,mt,s,m)
 for e in(1,-1):ball(V((e*.42,-1.9,1.02)),(.20,.26,.05),white,8,4,(X,(Y*.8+Z*.6),(Z*.8-Y*.6)))
 slab(V((0,-.9,-.03)),X,F,-Z,[(p[0]*.72,p[1]*.72) for p in starpoly(1,.45)],.10,mt,.02)                  # the last thing a surfer sees
 slab(V((0,1.35,-.03)),X,F,-Z,[(p[0]*.46,p[1]*.46) for p in starpoly(1,.45)],.10,mt,.02)
 M=cocked(an,2.25)@Matrix.Translation(V((0,-1.17,0))) if up else Matrix.Translation(an-q);G.vs[j0:]=[M@p for p in G.vs[j0:]]
 done('K%d_Shoe_%s'%(k,n),an,'K%d_Thigh_%s'%(k,n));return a,an,M
SPR={'L':coil_leg(3,1,red,yellow,True)};SPR['R']=coil_leg(4,-1,blue,orange,False)
def pin(a,b,r):
 "bowling pin standing from a to b"
 L=(V(b)-V(a)).length;lat(a,V(b)-V(a),[(L*t,r*q) for t,q in((0,.50),(.02,.58),(.12,.80),(.28,1),(.40,.93),(.55,.60),(.66,.43),(.74,.42),(.82,.52),(.90,.56),(.96,.42),(.995,.12))],white,20,colors=lambda i,j:red if j in(5,7) else white)
for s in(1,-1):pin((-s*.40,1.62+.20*s,10.75),(s*4.15,1.75+.20*s,16.4),.86)
pipe(catmull([(-1.7,-.9,11.75),(-.6,1.5,11.2),(1.2,2.55,10.9),(1.9,1.0,10.3)],4),.10,rub,6);pipe(catmull([(1.7,-.9,11.75),(.6,1.5,11.2),(-1.2,2.55,10.9),(-1.9,1.0,10.3)],4),.10,rub,6);done('K3_Pins',(0,1.6,11.2),'KK_Torso')
# 5 iron toecaps with studs, champion's belt
def toecap(n,parent):
 a,an,M=SPR[n];j0=len(G.vs);y0=-.385*5.0;ball(V((0,y0+.05,.70)),(1.12,.98,.86),steel,24,12);ring(V((0,y0+.66,.72)),Y,1.02,.11,gold,24,6)
 for z,R in((.42,1.),(1.02,.80)):
  for i in range(5):t=pi*(i+.5)/5;d=V((cos(t),-sin(t),.12+(z>.9)*.5)).normalized();p=V((cos(t)*1.08*R,y0-.90*sin(t)*R,z));lat(p-d*.10,d,[(0,.20),(.16,.18),(.60,.02)],gold,9)
 G.vs[j0:]=[M@p for p in G.vs[j0:]];done('K5_Toecap_'+n,an,parent)
toecap('L','K3_Shoe_L');toecap('R','K4_Shoe_R')
bp=[V(p) for p in((2.05,-.75,9.15),(1.72,-1.75,8.95),(1.15,-2.42,8.62),(.5,-2.72,8.42),(0,-2.78,8.38))];bp=catmull(bp+[mx(p,-1) for p in bp[-2::-1]],3)
rows=[]
for i,p in enumerate(bp):
 w=(bp[min(i+1,len(bp)-1)]-bp[max(i-1,0)]).normalized();o=V((p.x*.6,-1,-.25));o=(o-w*o.dot(w)).normalized();u=w.cross(o);rows.append([p+u*a+o*b for a,b in((-.36,-.06),(.36,-.06),(.36,.06),(-.36,.06))])
join(rows,rub,4,False)
bc=V((0,-3.02,8.30));rod(bc+V((0,.32,0)),bc,.98,gold,28,.06);ring(bc,F,.90,.09,navy,28,6);ball(bc+V((0,-.12,0)),(.72,.66,.72),plum,22,13)
for x,z in((-.17,.22),(.17,.22),(0,-.06)):ball(bc+V((x,-.735+abs(x)*.12+abs(z)*.12,z)),(.09,.05,.09),rub,8,5)
for s in(1,-1):
 p=V((s*1.42,-2.30,8.74));d=V((s*.72,-1,-.12)).normalized();slab(p-d*.02,Z.cross(d).normalized(),d.cross(Z.cross(d).normalized()),d,rect(.94,.94,.10),.12,navy,.02);sticker(p+d*.05,d,.86,.86,belt)
done('K5_Belt',(0,0,8.75),'KK_Hips')
# 6 the golden boot
def boot(M,name,pivot,parent,wings=False):
 c=O;k0=len(G.vs)
 pr=[(-.5,.34,.20),(-.47,.64,.36),(-.38,.90,.50),(-.24,1.0,.54),(-.08,.95,.66),(.06,.86,.98)]
 for lift,g,h,mm in((0,1.05,.12,rub),(.12,1.07,.07,red)):
  n=28;poly=[]
  for i in range(n):a=tau*i/n;y=-.5*cos(a);w=smooth_w(pr+[(.30,.84,1.),(.44,.74,1.),(.5,.40,1.)],y);poly.append(((1 if sin(a)>0 else -1)*w*1.1*g*abs(sin(a))**.35,y*5.9))
  slab(Z*(lift+h/2)*2.2,X,Y,Z,poly,h*2.2,mm,.03,True)
 rows=[];n=18
 for y,w,h in pr+[(.30,.84,1.0),(.44,.72,.98),(.50,.40,.85)]:
  rows.append([V((-(cos(a)/abs(cos(a) or 1))*abs(cos(a))**.62*w*1.1,y*5.7,(.18+max(0,sin(a))**.62*(h-.18))*2.45)) for a in[pi*i/(n-1) for i in range(n)]])
 join([r[::-1] for r in rows],gift,n,True,True,wrap=False)
 lat(V((0,1.25,1.5)),V((0,.04,1)),[(0,1.12),(.6,1.06),(1.4,1.04),(2.4,1.12),(2.95,1.24),(3.08,1.24),(3.08,1.02),(2.6,.92)],gift,28)                    # shaft
 for z,m in((2.75,red),(4.35,cream)):ring(V((0,1.25+.04*(z-1.5),z)),Z,1.10 if z<3 else 1.22,.12,m,28,7)
 for i in range(5):t=i/4;y=-1.05+t*.95;z=1.48+t*1.02;pipe([V((x*.72,y+abs(x)*.12,z-.24*x*x+.05)) for x in(-1,-.5,0,.5,1)],.085,cream,6)
 slab(V((0,-2.05,1.33)),X,(Y*.93+Z*.36),(Z*.93-Y*.36),[(q[0]*.52,q[1]*.52) for q in starpoly(1,.45)],.12,red,.02)
 for s in(1,-1):
  for i in range(4):bolt(V((s*1.08,-1.2+i*.9,.62)),X*s,.10,cream)
 slab(V((0,-1.35,-.02)),X,F,-Z,[(q[0]*.92,q[1]*.92) for q in starpoly(1,.45)],.14,gold,.03);slab(V((0,1.55,-.02)),X,F,-Z,[(q[0]*.60,q[1]*.60) for q in starpoly(1,.45)],.14,gold,.03)
 G.vs[k0:]=[M@p for p in G.vs[k0:]];return done(name,pivot,parent)
BK=1.22;AN=SPR['L'][1];BM=cocked(AN,3.35)@Matrix.Translation(V((0,-1.25*BK,0)))@Matrix.Scale(BK,4);boot(BM,'K6_Boot',AN,'K3_Thigh_L')
def feather(p,d,l,w,m,up):p=V(p);d=V(d).normalized();pipe([p,p+d*l*.35,p+d*l*.75,p+d*l],[w*.6,w,w*.8,w*.15],m,8,flat=.32,up=up)
B3=BM.to_3x3()
for s in(1,-1):                                              # wings at the heel, spread wide
 p=BM@V((s*1.12,1.7,2.6));up=(B3@X).normalized()
 for i in range(6):a=radians(-8+i*19);feather(p+up*s*.06*(5-i)*.4,B3@V((s*.55,cos(a),sin(a))),3.5-.38*i,.40,white if i%2 else cream,up)
 ball(p,(.22,.5,.5),gold,14,8);done('K6_Wing_'+('L' if s>0 else 'R'),p,'K6_Boot')
q=random.Random(9);hp=BM@V((0,2.75,.75));hd=(B3@V((0,1,.10))).normalized();e1=(B3@X).normalized();e2=(B3@Z).normalized()
for i in range(9):a=tau*i/9;e=e1*cos(a)*.75+e2*sin(a)*.5;lick(hp+e*.8,(hd+e*.35).normalized(),1.9*q.uniform(.7,1.15),.36,O)
lick(hp,hd,3.0,.56,O);done('K6_FX_Flame',hp,'K6_Boot')
kb=KM@(KH+V((0,.16,.44)));boot(Matrix.Translation(kb)@Matrix.Rotation(radians(-8),4,'X')@Matrix.Scale(.215,4),'K6_KidBoot',KM@V((0,-1.72,10.9)),'KK_Kid_Head')
