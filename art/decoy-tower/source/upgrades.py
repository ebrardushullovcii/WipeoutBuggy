# All twelve tiers. Runs inside build.py.
def bulb(p,r=.13,n=7,k=4):ball(p,r,glow,n,k)
# ═════════ SUPERSTAR ═════════
# 1 · spotlights on his shoulders, beams crossing in the sky
LC={s:V((s*4.55,1.35,12.75)) for s in(-1,1)}
start()
for s in(-1,1):
 a=radians(118)*s;b=bn(a)*3.35+Z*10.5;c=LC[s];pipe([b,b+bn(a)*.8+Z*.1,c-Z*1.75,c-Z*1.28],.19,blue,8);rod(b-bn(a)*.3,b+bn(a)*.1,.42,blue,12,.04)
 lat(c-Z*1.28,Z,[(0,.3),(.08,.36),(.2,.3)],gold,12)
 for e in(-1,1):pipe([c-Z*1.14,c-Z*1.05+Y*e*.75,c-Z*.6+Y*e*1.08,c+Y*e*1.10],.09,blue,6);rod(c+Y*e*.92,c+Y*e*1.28,.2,gold,10,.02)
done('A1_Brackets','BP_Body')
start();lat(-Z*.85,Z,[(0,.35),(.10,.62),(.45,.86),(1.65,.96),(1.70,1.02),(1.84,1.02),(1.84,.88),(1.5,.80)],rub,22,False);rod(-Z*.9,-Z*.78,.36,blue,12,.03)
for z in(-.28,-.12,.04):level(z,1.0,.07,blue,.01,22)
level(.42,1.0,.22,pink,.02,22);lat(Z*.62,Z,[(0,.84),(.06,.5),(.10,.02)],glow,20,False)
for i in range(4):
 d=polar(tau*i/4+pi/4);u=Z.cross(d);a=d*.96+Z*.98;e=a+d*.42+Z*.72;b=len(G.vs)
 for w in(.02,-.02):G.vs.extend([a-u*.62+d*w,a+u*.62+d*w,e+u*.80+d*w,e-u*.80+d*w])
 face([b,b+1,b+2,b+3],rub,smooth=False);face([b+7,b+6,b+5,b+4],rub,smooth=False)
LM=finish('A1_Lamp',MATS)
start();lat(Z*.8,Z,[(0,.80),(17,2.6)],shine+glow,24,False);BM=finish('A1_FX_Beam',MATS)
for s in(-1,1):
 M=Matrix.Translation(LC[s])@turn(-23,'X')@turn(-s*27,'Y');link('A1_Lamp_'+LRN[s],LM,'BP_Body',M);link('A1_FX_Beam_'+LRN[s],BM,'A1_Lamp_'+LRN[s],M)
# 2 · the pink carpet, the ropes, the pen and the photo
start();CW=1.45
def carpet(u,v):
 y=-2.95-4.0*v;return V((-CW+2*CW*u,y,.105+.012*sin(v*21)+.012*sin(u*7+v*5)))
sheet_grid(carpet,2,12,pink,lambda u,v:(u,v*2%1 if v<1 else 1))
sheet_grid(lambda u,v:carpet(u,v)-Z*.05,1,1,pink,flip=True)
for s in(0,1):
 sheet_grid(lambda u,v:carpet(s,u)+Z*.012+X*(.17*v if s==0 else -.17*v),12,1,gold,flip=(s==1),uv=lambda u,v:(u,.4+.2*v))
 b=len(G.vs)
rod(V((-CW,-7.02,.24)),V((CW,-7.02,.24)),.22,pink,12,.02);rod(V((-CW-.12,-7.02,.24)),V((CW+.12,-7.02,.24)),.07,gold,8)
post={}
for s in(-1,1):
 for j,y in enumerate((-4.0,-6.35)):
  p=V((s*1.78,y,0));post[s,j]=p;lat(p,Z,[(0,.30),(.08,.31),(.16,.2),(.24,.075),(1.55,.075),(1.62,.15),(1.72,.15),(1.76,.06)],gold,12);ball(p+Z*1.88,.17,gold,10,6)
 a,b=post[s,0]+Z*1.6,post[s,1]+Z*1.6;pipe([a.lerp(b,t/8)-Z*.55*sin(pi*t/8) for t in range(9)],.085,curtain,7)
done('A2_Carpet','BP_Ground')
PN=V((-3.12,-3.28,.12));start();L_=9.0
slab(Z*.45+F*0,X,Z,F,[(0,-.45),(.26,.25),(.24,.75),(-.24,.75),(-.26,.25)],.14,gold,.03);rod(V((0,-.09,.62)),V((0,.09,.62)),.06,rub,8);rod(V((0,-.085,.05)),V((0,-.085,.6)),.02,rub,4)
lat(O,Z,[(1.1,.24),(1.3,.36),(2.1,.42),(2.5,.44),(2.55,.52),(2.75,.52),(2.8,.48),(5.4,.52)],rub,18,True,lambda i,j:gold if j in(4,5) else rub)
lat(O,Z,[(5.4,.60),(5.46,.62),(5.7,.62),(5.76,.57),(8.3,.54),(8.7,.44),(8.72,.40),(8.95,.32),(9.0,.05)],pink,18,True,lambda i,j:gold if j<3 or j>5 else pink)
for i in range(3):slab(Z*(6.35+i*.72)+F*.565,X,Z,F,star(.24,.11),.05,gold,0)
pipe([V((.0,.55,8.35)),V((.0,.80,8.3)),V((0,.78,7.6)),V((0,.66,6.4))],[.09,.1,.09,.12],gold,7);ball(V((0,.66,6.35)),.15,gold,8,5)
put('A2_Pen','BP_Ground',Matrix.Translation(PN)@turn(-11,'Y')@turn(8,'X'))
start();i_ph=len(G.vs);c=V((-3.0,-3.62,1.32));n=V((0,-1,.16)).normalized();U=X;W=n.cross(U)*1
W=W if W.z>0 else -W;box(c,(2.0,2.28,.09),gold,.02,(U,W,n));b=len(G.vs);G.vs.extend([c+n*.05+U*x*1.84+W*y*2.1 for x,y in rect(1,1,0)]);face([b,b+1,b+2,b+3],photo,[(0,0),(1,0),(1,1),(0,1)],False)
rod(c+W*.8,V((-3.0,-2.95,.07)),.05,wood,6)
for x in(-.62,.62):rod(V((-3+x,-3.78,.07)),c+U*x-W*1.0,.06,wood,6)
moved(i_ph,Matrix.Translation(V((-2.72,-4.02,0)))@Matrix.Scale(.74,4)@Matrix.Translation(V((3.0,3.72,0))));done('A2_Photo','BP_Ground')
# 3 · movie star
start();GC={}
for s in(-1,1):
 th=s*TE;d=bn(th);u=bt(th);c=EC[s]+d*1.36-Z*.05;GC[s]=c;t=s*.10;U=u*cos(t)+Z*sin(t);W=Z*cos(t)-u*sin(t);pl=star(1.66,.90)
 slab(c,U,W,d,[(a*.93,b*.93) for a,b in pl],.05,glass+pink,0)
 for k,(rr_,cc,dd) in enumerate(((.15,gold,0),)):
  pt=[]
  for i in range(10):
   a,b=V(pl[i]),V(pl[(i+1)%10]);pt+=[a.lerp(b,.12),a.lerp(b,.88)]
  pipe([c+U*q.x+W*q.y for q in pt],rr_,cc,6,True)
 for i in(0,1,4):q=V(pl[i*2]);ball(c+U*q.x+W*q.y+d*.1,.1,ivory,6,4)
 e=c+u*s*1.42+Z*.42;pipe([e,bp(s*radians(62),EZ+.45,.30),bp(s*radians(80),EZ+.42,.12),bp(s*radians(92),EZ+.1,.08)],.12,gold,6)
a,b=GC[-1]+bt(-TE)*.78-Z*.25,GC[1]-bt(TE)*.78-Z*.25;pipe([a,(a+b)/2+F*.12+Z*.12,b],.11,gold,6)
done('A3_Glasses','BP_Body',bp(0,EZ))
start();r_=rng(8);n=24
for i in range(n):
 a=tau*i/n;p=bn(a)*(3.32+.05*sin(i*2))+Z*(2.98+.07*sin(i*1.7));ball(p,(.62+.06*sin(i*3),.60,.52),fur,9,6,(bt(a),bn(a),Z))
for i in range(n*3):
 a=tau*(i+.5)/(n*3)+r_.uniform(-.03,.03);e=r_.uniform(-.7,1.0);d=(bn(a)*cos(e)+Z*sin(e)).normalized();p=bn(a)*3.32+Z*2.98+d*.44;lat(p,(d+bt(a)*r_.uniform(-.6,.6)).normalized(),[(0,.21),(.2,.15),(.42,.01)],fur,5,False)
for a,l in((-.72,1.3),(.80,1.05)):                                    # the loose ends
 for j in range(4):q=bn(a)*(3.52-.03*j)+Z*(2.7-l*j/3.4);ball(q,(.42-.03*j,.36,.36),fur,8,5)
done('A3_Boa','BP_Body')
start();SC=V((0,4.45,10.25));R1,R2=8.7,4.1
def bigstar(c,R1,R2,h,m,yb,m2=None):
 b=len(G.vs);G.vs.extend([c+V((x,0,z)) for x,z in star(R1,R2)]);G.vs.append(c+F*h);G.vs.append(c+Y*yb)
 for i in range(10):j=(i+1)%10;face([b+i,b+j,b+10],m,[(0,0),(1,0),(.5,1)],False);face([b+j,b+i,b+11],m2 or ply,[(0,0),(1,0),(.5,1)],False)
bigstar(SC,R1,R2,.95,gold,.25);bigstar(SC+F*.42,R1*.74,R2*.74,.80,pink,.1,pink)
pt=star(R1-.30,R2-.10)
for i in range(10):
 a,b=V(pt[i]),V(pt[(i+1)%10])
 for t in(0,.25,.5,.75):q=a.lerp(b,t);bulb(SC+V((q.x,-.16,q.y)),.17)
for z in(6.75,9.6):beam(bp(pi,z,-.1),SC+Z*(z-SC.z)+Y*.1,(.5,.3),wood)
done('A3_Star','BP_Body',SC)
CAM=[(V((-7.1,-3.3,4.0)),-125,4.6,V((-6.6,2.6,3.9)),V((-8.2,-.6,3.4))),(V((-7.7,-1.5,12.3)),-140,9.4,V((-6.4,3.0,9.6)),V((-8.6,1.2,11.4))),(V((6.9,-3.2,3.9)),125,4.4,V((6.6,2.4,3.8)),V((8.1,-.8,3.4))),(V((8.0,-1.2,7.3)),140,7.0,V((6.2,3.2,6.0)),V((8.6,1.4,6.6)))]
start()
for c,a,z,b1,b2 in CAM:
 p=bp(radians(a),z,.0);pts=curve(p,b1,b2,c-Z*.55+Y*.25,12);pipe(pts,.13,blue,7);rod(p-bn(radians(a))*.2,p+bn(radians(a))*.3,.36,blue,10,.03)
 for j in(4,8):t=(pts[j+1]-pts[j-1]).normalized();rod(pts[j]-t*.16,pts[j]+t*.16,.22,gold,10,.02)
 rod(c-Z*.62+Y*.25,c-Z*.42+Y*.1,.17,gold,8)
done('A3_Booms','BP_Body')
start();box(O,(1.35,.75,.95),rub,.08,(X,Y,Z));box(Z*.55,(.6,.5,.2),blue,.04);box(V((-.62,-.3,0)),(.16,.2,.8),pink,.02);lat(F*.36,F,[(0,.42),(.2,.42),(.22,.36),(.5,.36),(.52,.40),(.62,.40),(.62,.32)],steel,16,False,lambda i,j:gold if j in(3,4) else rub);rod(F*.8,F*.84,.33,water,14)
rod(V((.42,0,.5)),V((.42,0,.95)),.08,steel,6);lat(V((.42,.05,1.2)),F,[(0,.1),(.12,.38),(.2,.42)],steel,14,False);ball(V((.42,-.06,1.2)),.14,glow,8,5);ball(V((-.45,-.05,.55)),.1,red,6,4)
CM=finish('A3_Cam',MATS)
start();c=V((.42,-.2,1.2))
for k in range(2):a=Matrix.Rotation(k*pi/2*.5,3,'Y');slab(c+F*.05*k,a@X,a@Z,F,star(1.25-.35*k,.22,4+0),.04,glow,0)
FM=finish('A3_FX_Flash',MATS)
for i,(c,*_) in enumerate(CAM,1):
 M=aim(c,O-Z if 0 else V((0,0,-1)),V((0,-.6,8.0))-c);z=(V((0,-1.6,7.8))-c).normalized();y=-z;x=y.cross(Z).normalized();w=x.cross(y);M=Matrix((x,y,w)).transposed().to_4x4();M.translation=c
 link(f'A3_Cam_{i}',CM,'BP_Body',M);link(f'A3_FX_Flash_{i}',FM,f'A3_Cam_{i}',M)
# 4 · a balloon of his own head, bigger than he is
start();BC=V((0,-.9,20.85));BR,BH=4.35,4.25;kn=BC-Z*(BH+.45)
def bal(th,ph,off=0):
 e=.78;s=lambda v,p:copysign(abs(v)**p,v);r=(BR+off)*s(cos(ph),e);return BC+V((r*sin(th),-r*cos(th),(BH+off)*s(sin(ph),e)))
def balz(th,z,off=0):
 v=max(-1,min(1,(z-BC.z)/(BH)));ph=asin(copysign(abs(v)**(1/.78),v));return bal(th,ph,off)
sheet_grid(lambda u,v:bal(tau*(u-.5),(v-.5)*pi*.995),40,20,mural,lambda u,v:(min(.9995,max(.0005,u)),min(.9995,max(.0005,.5+.5*copysign(abs(sin((v-.5)*pi))**.78,v-.5)))),True,True)
zb=lambda z:BC.z+BH*((z-Z0)/(Z1-Z0)*2-1)
def bpatch(t0,z0,rx,rz,m,off,n=22,uv=None):
 b=len(G.vs);ks=(1,.6,.02)
 for q in ks:
  for i in range(n):G.vs.append(balz(t0+rx*q*cos(tau*i/n),z0+rz*q*sin(tau*i/n),off))
 for j in range(2):
  for i in range(n):
   f=lambda jj,ii:(.5+.5*ks[jj]*cos(tau*ii/n),.5+.5*ks[jj]*sin(tau*ii/n));q=(i+1)%n;face([b+j*n+i,b+j*n+q,b+(j+1)*n+q,b+(j+1)*n+i],m,[f(j,i),f(j,i+1),f(j+1,i+1),f(j+1,i)])
kz=2*BH/(Z1-Z0)
for s in(-1,1):
 t=s*1.5/RM;z=zb(EZ);bpatch(t,z,1.16/RM,1.16*kz,ivory,.05);bpatch(t-.05,z-.05,.62/RM,.62*kz,iris,.08);bpatch(t-.05,z-.05,.36/RM,.36*kz,rub,.10);bpatch(t+.02,z+.17,.13/RM,.13*kz,ivory,.12,10)
 pipe([balz(t+.36*x,zb(10.25)+.38*(1-x*x)+.12*s*x,.12) for x in[-1+j/5 for j in range(11)]],[.12+.24*(1-abs(j/5-1)**2.5) for j in range(11)],red,8)
bpatch(0,zb(6.56),.86/RM,.86*kz,badge,.10)
sheet_grid(lambda u,v:balz(TM*(2*u-1),zb(lo(2*u-1)+(up(2*u-1)-lo(2*u-1))*v),.05),16,3,mouth);sheet_grid(lambda u,v:balz(TM*.9*(2*u-1),zb(up(.9*(2*u-1))-.5*v*(1-abs(2*u-1)**4)),.09),16,1,ivory,flip=True)
pipe([balz(TM*(2*i/18-1),zb(up(2*i/18-1)),.08) for i in range(19)],.13,red,6);pipe([balz(TM*(2*i/18-1),zb(lo(2*i/18-1)),.08) for i in range(19)],.15,red,6)
rows=[];n=32;k=8;tz=BC.z+BH*.80
for i in range(n):a=tau*i/n;q=balz(a,tz,0);R_=hypot(q.x,q.y-BC.y);rows.append([V((0,BC.y,tz))+bn(a)*(R_+.05+.62*cos(tau*j/k))+Z*.62*sin(tau*j/k) for j in range(k)])
join(rows,red,k,True,False,True,lambda i,j:ivory if (j+2)%8<4 else red)
lat(kn,Z,[(-.25,.5),(-.1,.3),(.05,.16),(.55,.5)],aqua,12,False);G.vs=[p for p in G.vs]
done('A4_Balloon','BP_Body',kn)
start();q=bn(radians(118))*RR;a=q+Z*12.0;pipe(curve(a,a+Z*2.6+X*.6,kn+V((1.9,.2,-1.2)),kn,12),.075,rope,6);ring(q+Z*RZ,bt(radians(118)),.80,.09,rope,16,5);done('A4_Rope','BP_Body',a)
# 5 · his belly is a shop now
def mini(p,k=1.,yaw=0,g=None):
 'a little Big Phony. g paints him in one colour'
 i0=len(G.vs);c=lambda m:g if g is not None else m;n=12
 pr=[(.42,.44),(.9,.52),(1.35,.46)];b=len(G.vs)
 for z,r in pr:G.vs.extend([bn(tau*(i/n-.5))*r+Z*z for i in range(n+1)])
 for j in range(2):
  for i in range(n):
   uv=[(i/n,j/2),((i+1)/n,j/2),((i+1)/n,(j+1)/2),(i/n,(j+1)/2)];ids=[b+j*(n+1)+i,b+j*(n+1)+i+1,b+(j+1)*(n+1)+i+1,b+(j+1)*(n+1)+i]
   face(ids,mural if g is None else g,uv,True,g is None)
 rows=[[bn(tau*i/10)*(.44+.12*cos(tau*j/5))+Z*(1.40+.12*sin(tau*j/5)) for j in range(5)] for i in range(10)];join(rows,c(red),5,True,False,True,lambda i,j:c(ivory) if j%5<2 else c(red))
 for s in(-1,1):
  e=V((s*.21,-.44,1.02));ball(e,.16,c(ivory),8,5);ball(e+V((0,-.13,0)),(.07,.05,.07),c(rub),6,4)
  rod(V((s*.24,-.18,0)),V((s*.24,-.18,.44)),.07,c(wood),5);rod(V((s*.24,.2,0)),V((s*.24,.2,.44)),.07,c(wood),5)
  pipe([V((s*.48,0,.95)),V((s*.74,0,.82)),V((s*.56,-.12,.6))],.065,c(orange),5)
 ball(V((0,-.52,.72)),(.13,.07,.13),c(yellow),7,4);pipe([V((-.2,-.49,.6)),V((0,-.53,.54)),V((.2,-.49,.62))],.035,c(red),4)
 slab(V((0,0,1.62)),X,Z,F,[(-.16,-.1),(.12,-.1),(.16,.05),(.08,.1),(.1,.24),(-.02,.28),(-.06,.1),(-.18,.08)],.05,c(yellow))
 moved(i0,Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z')@Matrix.Scale(k,4))
start();SW=1.95
box(V((0,-2.72,.62)),(2*SW,.85,1.1),ply,.03);box(V((0,-2.72,1.22)),(2*SW+.3,1.05,.12),gold,.03)
b=len(G.vs);c=V((0,-3.155,.64));G.vs.extend([c+X*x*2.15+Z*z*1.02 for x,z in rect(1,1,0)]);face([b,b+1,b+2,b+3],souvenirs,[(0,0),(1,0),(1,1),(0,1)],False)
box(V((0,-.9,1.55)),(2*SW,.12,3.0),curtain,0);box(V((0,-1.15,2.05)),(2*SW,.6,.1),ply,.01)
for s in(-1,1):
 a=V((s*SW,-3.1,0));rod(a,a+Z*3.0,.08,gold,8);pt=[(0,0),(1.0,0),(1.0,2.75),(0,2.75)]
 slab(V((s*(SW+.12),-2.2,1.62)),(Y*-.55+X*s*.83),Z,(X*s*.55+Y*.83)*1.,[(0,-1.35),(1.05,-1.35),(1.05,1.35),(0,1.35)],.08,aqua,0)
AW=3.05
def awn(u,v):x=-AW+2*AW*u;return V((x,-2.70-1.28*v,3.14-.70*v+.14*sin(pi*v)))
sheet_grid(awn,14,3,awning,lambda u,v:(u*1.75%1,v),flip=True);sheet_grid(lambda u,v:awn(u,v)-Z*.05,14,1,ivory)
for i in range(14):
 x0,x1=awn(i/14,1),awn((i+1)/14,1);b=len(G.vs);q=[x0.lerp(x1,t/5)-Z*(.16+.26*sin(pi*t/5)) for t in range(6)];G.vs.extend([x0,x1]+q[::-1]);face(list(range(b,b+8))[::-1],pink if i%2 else ivory,smooth=False);face(list(range(b,b+8)),pink if i%2 else ivory,smooth=False)
r_=rng(4)
for i in range(5):mini(V((-1.5+i*.75,-2.85+.12*(i%2),1.28)),.62,r_.uniform(-.35,.35))
for i in range(5):mini(V((-1.5+i*.75,-1.15,2.10)),.50,r_.uniform(-.3,.3))
for x in(-1.2,0,1.2):ball(V((x,-2.6,2.72)),.13,glow,7,4)
done('A5_Shop','BP_Ground')
# 6 · World Premiere
start();M0,M1,MR=10.72,12.42,4.02
lat(O,Z,[(M0,3.0),(M0,MR-.05),(M0+.04,MR),(M1-.04,MR),(M1,MR-.05),(M1,2.95)],curtain,48,False,rep=6)
for z in(M0+.02,M1-.02):
 lat(O,Z,[(z-.17,MR-.12),(z-.17,MR+.10),(z-.12,MR+.16),(z+.12,MR+.16),(z+.17,MR+.10),(z+.17,MR-.12)],gold,48,False,rep=6)
for a0 in(0,-1.2,1.2,-2.4,2.4):
 hw=.50;sheet_grid(lambda u,v:bn(a0-hw+2*hw*u)*(MR+.075)+Z*(M0+.24+(M1-M0-.48)*v),10,1,premiere)
 for s in(-1,1):a=a0+s*(hw+.05);box(bn(a)*(MR+.07)+Z*(M0+M1)/2,(.16,.12,M1-M0-.3),gold,.02,(bt(a),bn(a),Z))
rod(Z*(M1-.12),Z*(M1+.02),3.1,deep_:=curtain,40)
q=bn(0)*(MR+.12)+Z*(M1+.62);slab(q,X,Z,F,star(.95,.45),.22,gold,.05);slab(q+F*.12,X,Z,F,star(.58,.27),.06,glow,0)
done('A6_Marquee','BP_Body',Z*M0)
NB=40
for k,nm in((0,'A'),(1,'B')):
 start()
 for i in range(NB):
  if i%2==k:
   for z in(M0+.02,M1-.02):bulb(bn(tau*i/NB)*(MR+.21)+Z*z,.135,6,4)
 for i in range(-4,5):                                                # and on the tips of the fan
  if i%2==k:q=(9.0,8.8,8.5,8.0,7.3)[abs(i)];bulb(V((sin(i*.30)*(q+.15),4.72,9.0+cos(i*.30)*(q+.15))),.30,8,5)
 done('A6_Bulbs_'+nm,'BP_Body',Z*M0)
start()                                                              # art deco sunburst
for i in range(-4,5):
 a=i*.30;h=(9.0,8.8,8.5,8.0,7.3)[abs(i)];c=V((0,4.75+.07*abs(i),9.0));d=X*sin(a)+Z*cos(a);u=X*cos(a)-Z*sin(a);w=1.0
 slab(c+d*h/2,u,d,F,[(-w*.55,-h/2),(w*.55,-h/2),(w,h/2-.7),(w*.6,h/2-.12),(0,h/2),(-w*.6,h/2-.12),(-w,h/2-.7)],.26,gold if i%2==0 else pink,.05)
 slab(c+d*(h/2+.6)+F*.15,u,d,F,[(-.16,-h*.3),(.16,-h*.3),(.26,h*.3),(0,h*.36),(-.26,h*.3)],.08,ivory if i%2 else curtain,.02)
for z in(7.0,10.0):beam(bp(pi,z,-.1),V((0,4.8,z+.3)),(.7,.3),wood)
done('A6_Fan','BP_Body',V((0,4.75,9.0)))
start()
def drape(s):
 A0,A1=radians(84),radians(146)
 def f(u,v):
  z=10.8-10.62*v;tie=.60;k=exp(-((v-tie)/.10)**2);sp=1-.62*k;a=s*(A0+(A1-A0)*(.5+(u-.5)*sp));r=3.95+1.9*sin(min(1,v/tie)*pi*.93)**1.1*(1-.3*k)+.16*sin(u*tau*4.5)*(1-.4*k)
  if v>tie:r=3.96+.08*sin((v-tie)/(1-tie)*pi*.5)+.11*sin(u*tau*4.5)
  p=bn(a)*r+Z*(z+.12*cos(u*tau*4.5)*(v>.99));return p
 sheet_grid(f,27,18,curtain,lambda u,v:(u,1-v),flip=(s<0));sheet_grid(lambda u,v:f(u,v)-bn(s*2.1)*.06,14,9,curtain,lambda u,v:(u,1-v),flip=(s>0))
 a=[f(u/8,.60)+bn(s*(A0+(A1-A0)*(.5+(u/8-.5)*.38)))*.10 for u in range(9)];pipe(a,.14,gold,7)
 q=f(.12 if s>0 else .12,.60);pipe([q,q-Z*.6+bn(s*1.7)*.2,q-Z*1.0+bn(s*1.7)*.2],[.08,.07,.2],gold,8)
for s in(-1,1):drape(s)
done('A6_Curtains','BP_Body',Z*10.8)
ST=V((0,-.45,13.75));start()
lat(ST,Z,[(0,1.9),(.08,3.0),(.30,3.12),(.42,3.05),(.46,2.6),(1.0,2.45),(1.06,2.62),(1.22,2.62),(1.28,2.1)],gold,36,True,lambda i,j:rub if j==4 else gold)
for i in range(14):a=tau*i/14;slab(ST+bn(a)*2.55+Z*.73,bt(a),Z,bn(a),star(.24,.1),.06,glow if i%2 else ivory,0)
def goldman(o,k):
 i0=len(G.vs);c=gold;n=28
 lat(O,Z,[(2.0,2.95),(2.12,3.05),(3.9,3.28),(5.95,3.35),(7.9,3.28),(9.8,3.05)],c,n,True)
 for z in(3.0,5.35):level(z,3.5 if z>4 else 3.24,.24,c,.05,n)
 rows=[[bn(tau*i/30)*(3.36+.73*cos(tau*j/9))+Z*(10.25+.73*sin(tau*j/9)) for j in range(9)] for i in range(30)];join(rows,c,9,True,False,True)
 for i in range(8):a=tau*i/8+.2;ring(bn(a)*3.36+Z*10.25,bt(a),.76,.08,c,12,4)
 for a in(-.27,-.73,.27,.73):d=polar(a*pi);rod(d*3.0,d*2.4+Z*2.2,.34,c,10,.03);rod(d*3.0,d*3.0+Z*.35,.5,c,10,.05)
 dz=-1.05
 for s in(-1,1):
  e=bp(s*TE,EZ,-.34)+Z*dz;d=bn(s*TE);ball(e,1.08,c,18,10);ring(e+d*.42,d,1.30,.20,c,24,7);ball(e+d*1.0,(.42,.42,.14),rub,12,5,(bt(s*TE),Z,d))
  pipe([bp(s*TE+x*.34,10.05+dz+.28*(1-x*x)+.1*s*x,.42) for x in[-1+j/5 for j in range(11)]],[.1+.22*(1-abs(j/5-1)**2.5) for j in range(11)],c,8)
  pipe([V((s*3.2,0,7.6)),V((s*4.6,0,7.5)),V((s*5.1,-.2,6.3)),V((s*4.6,-.5,5.0)),V((s*3.6,-1.1,4.5))],.44,c,10);ball(V((s*3.65,-1.15,4.45)),.56,c,10,7)
  for q in(V((s*5.1,-.2,6.3)),):ball(q,.5,c,10,7)
 ball(bp(0,5.5,.18),(.8,.45,.8),c,16,8);pipe([bp(TM*(2*i/16-1),up(2*i/16-1)+dz,.1) for i in range(17)],.13,c,7);pipe([bp(TM*(2*i/16-1),lo(2*i/16-1)+dz,.1) for i in range(17)],.16,c,7)
 for i in range(6):t=(i-2.5)/2.5*.7;box(bp(TM*t,up(t)+dz-.3,.08),(.42,.14,.5),c,.03,(bt(TM*t),bn(TM*t),Z))
 slab(V((.1,0,11.0)),X,Z,F,[(-1.0,.35),(-.72,.05),(-.2,-.05),(.42,-.03),(.78,.18),(.84,.5),(.62,.78),(.72,1.0),(1.1,1.1),(1.05,1.3),(.76,1.4),(.6,1.62),(.3,1.78),(-.02,1.7),(-.22,1.45),(-.2,1.12),(-.32,.92),(-.62,.86),(-.86,.92),(-1.08,1.12),(-1.12,.7)],.4,c,.05)
 moved(i0,Matrix.Translation(o)@Matrix.Scale(k,4))
SK=.77;goldman(ST+Z*1.22,SK)
done('A6_Statue','BP_Body',ST)
# ═════════ STUNTMAN ═════════
# 2 · crash helmet and mattress (1, the boxing gloves, is with the arms)
def helmet(duckhat=True):
 'around the origin: the ring he wears it in has its centre there'
 n=32;pr=[(.0,3.02),(.55,3.12),(1.25,2.86),(1.95,2.28),(2.45,1.45),(2.68,.7),(2.74,.05)]
 lat(O,Z,pr,red,n,False,lambda i,j:ivory if (i%n) in(6,7,8,9,22,23,24,25) else red)
 rows=[]
 for j in range(13):
  a=pi*j/12;y=-cos(a)*3.2;z=2.86*sin(a)**.8+.05;q=V((0,y*.98,max(.3,z)));nn=V((0,-cos(a),sin(a)));rows.append([q-X*.34-nn*.1,q-X*.26+nn*.16,q+X*.26+nn*.16,q+X*.34-nn*.1][::-1])
 join(rows,yellow,4,False,True)
 q=V((0,-2.98,1.25));d=V((0,-.93,.36)).normalized();w=X.cross(d);w=w if w.z>0 else -w;rod(q-d*.2,q+d*.08,.78,blue,22,.04);slab(q+d*.12,X,w,d,star(.66,.30),.1,yellow,.02)
 for s in(-1,1):
  for i in range(3):a=s*(.75+.32*i);q=bn(a)*2.7+Z*1.55;d=(bn(a)+Z*.55).normalized();box(q,(.16,.75,.16),rub,.03,(bt(a),(Z-d*Z.dot(d)).normalized(),d),.06)
 if duckhat:
  duck(V((.05,-.1,2.72)),.95);lat(V((.36,-.1,4.05)),Z,[(0,.40),(.18,.40),(.36,.26),(.42,.03)],red,12,True,lambda i,j:ivory if i in(8,9) else red)
start();helmet();G.vs=[p+Z*11.35 for p in G.vs];done('S2_Helmet','BP_Body',Z*11.35)
start();helmet(False);put('A6_Helmet','A6_Statue',Matrix.Translation(ST+Z*(1.22+10.45*SK))@Matrix.Scale(1,4));P['A6_Helmet'].data.transform(Matrix.Scale(SK,4))
start()
for s in(-1,1):
 pts=[(s*1.30,10.7),(s*1.12,9.3),(s*1.0,7.6),(s*.98,6.7),(s*.92,5.4),(s*.74,3.9),(s*.42,3.32),(0,3.22)]
 sheet_grid(lambda u,v:(lambda k,f:(lambda t,z:bp(t+(v-.5)*.13*s*-1,z,.16 if abs(z-6.4)>.9 else .52)+Z*(.0 if abs(t)>.8 else (v-.5)*.3))(pts[k][0]*(1-f)+pts[k+1][0]*f,pts[k][1]*(1-f)+pts[k+1][1]*f))(min(6,int(u*7)),u*7-min(6,int(u*7))),14,1,yellow,flip=(s>0))
box(bp(0,3.24,.24),(.95,.5,.14),blue,.04,(X,Z,F));box(bp(0,3.24,.32),(.5,.22,.06),steel,.02,(X,Z,F))
done('S2_Strap','BP_Body',Z*10.7)
start();A0=radians(50);n=30;m=7
def mat_(u,v):
 a=A0+(tau-2*A0)*u;q=abs(sin(u*pi*10))**.5;b=sin(pi*v)**.4;e=min(1,min(u,1-u)*30)**.5;return bp(a,3.62+2.35*v,.10+(.42*q+.16)*b*e)
sheet_grid(mat_,60,m,mattress,lambda u,v:(u*6%1 if u<1 else .999,v))
for v in(0,1):pipe([mat_(u/40,v)+bn(A0+(tau-2*A0)*u/40)*.03 for u in range(41)],.10,red,6)
for s in(0,1):pipe([mat_(s,v/6)+bn(A0 if s==0 else -A0)*.05 for v in range(7)],.10,red,6)
for z,w in((4.25,.34),(5.35,.34)):
 sheet_grid(lambda u,v:bp(A0-.10+(tau-2*A0+.20)*u,z+(v-.5)*w+.05*sin(u*20),.71 if .02<u<.98 else .08),44,1,tape,lambda u,v:(u*8%1 if u<1 else .999,v))
done('S2_Mattress','BP_Body',Z*4.8)
# 3 · a tumbler toy
BRD=3.8;BZ=Z*BRD
def bs(a,z,off=0):r=sqrt(max(0,BRD**2-(z-BRD)**2));p=bn(a)*r+Z*z;return BZ+(p-BZ)*((BRD+off)/BRD)
def bowl(m,top=3.28,cols=None,n=40,k=9):
 e0,e1=-pi/2*.992,asin((top-BRD)/BRD);rows=[[BZ+(bn(tau*i/n-pi)*cos(e)+Z*sin(e))*BRD for i in range(n)] for e in[e0+(e1-e0)*(j/k)**.9 for j in range(k+1)]];join(rows,m,n,True,True,False,cols,True,8)
start();bowl(red,cols=lambda i,j:(ivory if (i//4)%2 else red) if j<8 else blue)
lat(O,Z,[(3.16,3.72),(3.16,3.84),(3.24,3.90),(3.42,3.90),(3.50,3.82),(3.50,3.0)],gold,40,False,rep=5)
for i in range(5):a=tau*i/5;q=bs(a,1.95,.03);d=(q-BZ).normalized();w=(Z-d*Z.dot(d)).normalized();slab(q,bt(a),w,d,star(.92,.42),.08,yellow,.02)
done('S3_Ball','BP_Body')
# 4 · ten tons
start();bowl(iron,cols=None)
lat(O,Z,[(3.10,3.72),(3.10,3.88),(3.18,3.96),(3.44,3.96),(3.52,3.88),(3.52,3.0)],iron,40,False,rep=5)
for i in range(20):a=tau*i/20;bolt(bn(a)*3.95+Z*3.31,bn(a),.10,steel)
for i in range(16):a=tau*(i+.5)/16;q=bs(a,.75,0);bolt(q,q-BZ,.1,steel)
done('S4_Weight','BP_Body')
start()
def chain(p0,p1,sag,k,push=lambda p:p,r=.25):
 pts=[push(p0.lerp(p1,j/k)-Z*sag*4*(j/k)*(1-j/k)) for j in range(k+1)]
 for j in range(k):
  a,b=pts[j],pts[j+1];t=(b-a).normalized();c=(a+b)/2;o_=bn(atan2(c.x,-c.y));s=t.cross(o_).normalized();e=s if j%2 else (o_*.8+s*.6).normalized();L=(b-a).length*.72
  pipe([c+t*L*cos(tau*q/8)+e*r*.62*sin(tau*q/8) for q in range(8)],r*.24,steel,5,True)
def hug(p):
 a=atan2(p.x,-p.y);r=max(sqrt(max(0,BRD**2-(p.z-BRD)**2))+.14,0);return bn(a)*r+Z*p.z
sheet_grid(lambda u,v:bs(radians(-37+74*u),1.05+1.85*v,.03),14,5,tons)
AN=[radians(x) for x in(45,100,155,205,260,315)]
for i in range(6):
 a,b=AN[i],AN[(i+1)%6]+(tau if i==5 else 0)
 if i==5:continue
 k=11;pts=[hug(bn(a+(b-a)*j/k)*3.9+Z*(3.05-1.25*4*(j/k)*(1-j/k)*.8)) for j in range(k+1)]
 for j in range(k):
  p0,p1=pts[j],pts[j+1];t=(p1-p0).normalized();c=(p0+p1)/2;o_=bn(atan2(c.x,-c.y));s=t.cross(o_).normalized();e=s if j%2 else (o_*.8+s*.6).normalized();L=(p1-p0).length*.70
  pipe([c+t*L*cos(tau*q/8)+e*.19*sin(tau*q/8) for q in range(8)],.066,steel,5,True)
for a in AN:rod(bn(a)*3.85+Z*3.2,bn(a)*4.08+Z*3.2,.2,steel,8,.02);ring(bn(a)*4.02+Z*3.05,bt(a),.17,.05,steel,10,5)
done('S4_Chains','BP_Body',Z*3.2)
# 5 · firework shorts
start();WZ=3.22
def shorts(u,v):
 a=tau*u-pi;f=min(abs(a),abs(abs(a)-pi));notch=.95*exp(-(f/.20)**2);h=1.05+notch;z=WZ-(WZ-h)*v;r=3.86+.17*v**.8+.07*v*sin(a*13)-.16*exp(-(f/.16)**2)*v;return bn(a)*r+Z*z
sheet_grid(shorts,72,6,hearts,lambda u,v:(u*6%1 if u<1 else .999,1-v),flip=True);sheet_grid(lambda u,v:shorts(u,v)-bn(tau*u-pi)*.07,36,3,curtain)
pipe([shorts(i/72,1) for i in range(72)],.085,yellow,6,True)
lat(O,Z,[(WZ-.22,3.8),(WZ-.22,3.98),(WZ+.22,3.98),(WZ+.22,3.2)],ivory,48,False,rep=8)
for i in range(24):a=tau*(i+.5)/24;box(bn(a)*3.985+Z*WZ,(.05,.03,.36),red,0,(bt(a),bn(a),Z))
c=bn(0)*4.05+Z*(WZ-.22);slab(c,X,Z,F,[(-1.35,-.35),(-.9,-.72),(.9,-.72),(1.35,-.35),(1.35,.35),(.9,.72),(-.9,.72),(-1.35,.35)],.16,gold,.05);b=len(G.vs);G.vs.extend([c+F*.09+X*x*2.0+Z*z*1.0 for x,z in rect(1,1,0)]);face([b,b+1,b+2,b+3],tons,[(0,0),(1,0),(1,1),(0,1)],False)
for s in(-1,1):
 for a in(.52,.82):a*=s;q=bn(a)*4.02+Z*WZ;rod(q-bn(a)*.05,q+bn(a)*.07,.30,gold,14,.02)
done('S5_Shorts','BP_Body',Z*WZ)
start();TIPS=[]
RA=[48,64,80,124,142,160,180,200,218,236,254,-72]
for i,g_ in enumerate(RA):
 a=radians(g_);d=(bn(a)*(.62 if abs(((g_+180)%360)-180)>50 else .85)+Z*1.0+bt(a)*.12*(-1)**i).normalized();p=bn(a)*3.95+Z*(WZ-.1);L_=(4.0,3.2,4.7)[i%3];r=(.50,.60,.44)[i%3];c=(red,aqua,yellow,pink,orange)[i%5];c2=(ivory,yellow,red,ivory,blue)[i%5]
 q=p+d*.75;rod(p-d*.3,q+d*.4,.05,wood,5);lat(q,d,[(0,r),(L_*.3,r),(L_*.3,r+.02),(L_*.5,r+.02),(L_*.5,r),(L_*.72,r),(L_*.72,r*1.35),(L_*1.08,.02)],c,12,True,lambda i_,j:c2 if j in(2,6) else c)
 e=q-d*.02;u=bt(a);f=e+u*.35-d*.35+bn(a)*.2;pipe([e,e-d*.18+u*.1,f],.035,rope,4);TIPS.append(f)
done('S5_Rockets','BP_Body',Z*WZ)
start()
for f in TIPS:
 for k in range(2):a=Matrix.Rotation(k*.6,3,'Y')@Matrix.Rotation(atan2(f.x,-f.y),3,'Z');slab(f+Z*.02*k,a@X,a@Z,a@F,star(.42-.1*k,.10,4),.03,glow,0)
 ball(f,.10,glow,6,4)
done('S5_FX_Fuses','BP_Body',Z*WZ)
# 6 · Blockbuster
RC=V((0,5.95,0));RQ=2.15;start()
lat(RC,Z,[(4.5,1.35),(4.6,1.7),(5.0,1.95),(5.6,RQ),(9.0,RQ+.06),(9.0,RQ+.12),(9.5,RQ+.12),(9.5,RQ+.06),(14.4,RQ),(14.4,RQ+.06),(14.8,RQ+.06),(14.8,RQ),(17.2,1.86),(19.6,1.25),(21.3,.62),(21.9,.08)],ivory,28,True,lambda i,j:iron if j<2 else pink if j in(4,5) else blue if j in(8,9,10) else red if j>10 else (red if (i//4)%7 in(0,) and j==7 else ivory),rep=4)
lat(RC,Z,[(3.5,1.7),(3.6,1.72),(4.5,1.05),(4.6,1.0)],iron,24,False);lat(RC,Z,[(3.5,1.7),(4.4,.9),(4.5,.02)],mouth,20,False)
sheet_grid(lambda u,v:RC+bn(tau*u)*(RQ+.03)+Z*(5.65+3.0*v),28,2,flame,lambda u,v:(u*4%1 if u<1 else .999,v))
for i in range(4):
 a=pi/4+i*pi/2;d=polar(a);u=Z.cross(d);slab(RC+d*(RQ-.1)+Z*6.2,d,Z,u,[(0,-1.4),(1.1,-2.3),(1.45,-2.0),(1.3,-.4),(0,1.9)],.24,red,.05)
for s in(-1,1):                                                      # even the rocket has an opinion
 e=RC+V((s*.74,-1.45,17.6));ball(e,.66,ivory,16,9);ball(e+V((-s*.04,-.60,-.02)),(.3,.13,.3),rub,12,5);sheet_grid(lambda u,v:e+V((.70*cos(pi*(1+u))*cos(v*1.5),.70*sin(pi*(1+u))*cos(v*1.5),.70*sin(v*1.5+.12*s*0))),12,3,blue)
for z in(5.9,9.45):                                                 # strapped on
 pts=[bp(t,z,.09) for t in[pi*.5+(pi*.36)*j/6 for j in range(7)]]+[RC+bn(pi+pi*.5-pi*j/9)*(RQ+.18)*V((1,1,0)).length/1.41421+Z*z if 0 else RC+V(((RQ+.17)*cos(pi*j/9),(RQ+.17)*sin(pi*j/9),z)) for j in range(10)]+[bp(t,z,.09) for t in[-pi*.86+(pi*.36)*j/6 for j in range(7)]]
 for dz in(-.12,.12):pipe([p+Z*dz for p in pts],.11,wood,6)
for z in(6.8,8.9):beam(bp(pi,z,-.1),RC+Z*z-Y*RQ,(1.1,.6),wood,.05)
fz=RC+V((1.0,.2,19.0));pipe([RC+V((0,0,21.8)),RC+V((.1,0,22.5)),RC+V((.55,0,22.9)),RC+V((.95,0,22.7))],.07,rope,6)
done('S6_Rocket','BP_Body',RC+Z*8)
start();f=RC+V((.97,0,22.7))
for k in range(3):a=Matrix.Rotation(k*pi/6,3,'Y');slab(f+F*.02*k,a@X,a@Z,F,star(1.2-.25*k,.26,4),.04,glow,0)
ball(f,.24,glow,8,5);done('S6_FX_Fuse','BP_Body',f)
start()
def cape(s):
 def f(u,v):
  a=s*(radians(101)+(radians(150)-radians(101))*u);r=3.46+3.6*v**1.2*(.55+.45*sin(pi*min(1,.25+u*.75)))+.16*sin(u*17+v*3)*v;z=10.35-6.6*v+.5*v*v+.25*sin(u*9)*v;return bn(a)*r+Z*z
 sheet_grid(f,16,10,red,flip=(s>0));sheet_grid(lambda u,v:f(u,v)-bn(s*(radians(101)+radians(49)*u))*.05,16,10,yellow,flip=(s<0));pipe([f(u/16,1) for u in range(17)],.07,yellow,5)
 pipe([bp(s*radians(62+x),10.35,.12) for x in range(0,89,11)],.22,red,8)
for s in(-1,1):cape(s);q=bp(s*radians(58),10.25,.22);rod(q-bn(s*radians(58))*.1,q+bn(s*radians(58))*.12,.40,gold,16,.03)
done('S6_Cape','BP_Body',Z*10.35)
start()
for s in(-1,1):
 th=s*TE;d=bn(th);c=EC[s]+d*.52;lat(c,d,[(-.2,1.50),(.0,1.62),(.55,1.55),(.72,1.42),(.72,1.24),(.4,1.24)],gold,28,False,lambda i,j:rub if j==0 else gold);pins(c+d*.70,d,1.34,10,.06,blue)
 b=len(G.vs);lat(c+d*.56,d,[(0,1.26),(.10,.8),(.14,.02)],glass+water,24,False)
 pts=[bp(s*x,EZ,.14) for x in(.93,1.25,1.6,2.0,2.4,2.8,pi)]
 b=len(G.vs)
 for p in pts:G.vs.extend([p-Z*.32,p+Z*.32])
 for i in range(6):ids=[b+2*i,b+2*i+2,b+2*i+3,b+2*i+1];face(ids if s>0 else ids[::-1],wood,[(i/6,.2),((i+1)/6,.2),((i+1)/6,.8),(i/6,.8)])
pipe([EC[-1]+bn(-TE)*.8+bt(-TE)*1.45,V((0,-4.0,EZ+.05)),EC[1]+bn(TE)*.8-bt(TE)*1.45],.16,wood,7)
done('S6_Goggles','BP_Body',bp(0,EZ))
start();nn=40;GA=radians(27)                                         # launch pad, open at the front for the carpet
def pad(pr,m,cols=None):sheet_grid(lambda u,v:(lambda k,f:(lambda r,z:bn(GA+(tau-2*GA)*u)*r+Z*z)(pr[k][0]*(1-f)+pr[k+1][0]*f,pr[k][1]*(1-f)+pr[k+1][1]*f))(min(len(pr)-2,int(v*(len(pr)-1)+1e-6)),v*(len(pr)-1)-min(len(pr)-2,int(v*(len(pr)-1)+1e-6))),nn,len(pr)-1,m,smooth=False)
pad([(2.25,.09),(2.30,.36),(3.20,.40)],scorch);pad([(3.20,.40),(3.86,.40)],iron);pad([(3.86,.40),(3.97,.30),(3.97,.0)],iron)
for i in range(26):
 a=GA+(tau-2*GA)*(i+.5)/26
 if i%2:sheet_grid(lambda u,v:bn(a-.105+.21*u)*(3.30+.50*v)+Z*.412,1,1,yellow,flip=False)
for s in(-1,1):b=len(G.vs);G.vs.extend([bn(s*GA)*r+Z*z for r,z in((2.25,.0),(2.3,.36),(3.2,.4),(3.86,.4),(3.97,.3),(3.97,0))]);face(list(range(b,b+6))[::s],iron,smooth=False)
b=len(G.vs);lat(Z*.092,Z,[(0,2.24),(.004,.02)],scorch,32,False)
for a in(65,130,230,295):
 a=radians(a);d=bn(a);w=[d*3.55+Z*.4,d*3.82+Z*1.5,d*3.72+Z*2.25];pipe(w,.17,red,8);rod(w[2]-d*.25,w[2]+d*.12,.30,blue,10,.03);ball(w[1],.26,gold,8,5);box(w[0]+Z*.05,(.8,.6,.2),blue,.03,(bt(a),d,Z))
done('S6_Pad','BP_Ground')
def flame_(p,k,cs=((glow,.55),(glow,.9))):
 for r,l,c in((1.5,7.2,orange),(.95,5.0,glow)):lat(p,-Z,[(0,r*.9),(l*.18,r*1.15),(l*.5,r*.8),(l*.8,r*.35),(l,.02)],c,14,False)
start();flame_(RC+Z*3.9,1.5)
for i in range(6):a=tau*i/6;q=RC+polar(a)*1.3+Z*3.7;lat(q,(-Z+polar(a)*.25).normalized(),[(0,.5),(1.1,.6),(3.2,.02)],yellow if i%2 else red,8,False)
done('S6_FX_Flame','BP_Body',RC+Z*3.8)
start();r_=rng(6)
for i in range(30):a=tau*i/30+r_.uniform(-.1,.1);q=polar(a)*r_.uniform(2.8,6.2);s=r_.uniform(.8,1.7);ball(q+Z*s*.55,(s,s,s*.8),ivory if i%3 else card,10,7)
done('S6_FX_Smoke','BP_Ground')
# extras
start();n=36
for r0,r1,m in((4.35,5.0,red),(4.0,4.35,ivory)):sheet_grid(lambda u,v:polar(tau*u)*(r1+(r0-r1)*v)+Z*.03,n,1,m)
for s in(-1,1):
 d=V((1,s,0)).normalized();box(Z*(.03+.01*(s>0)),(7.4,1.35,.02),red,0,(d,Z.cross(d),Z))
done('X_Mark')
start();lat(Z*.02,Z,[(0,4.5),(.002,3.4),(.004,.02)],rub,32,False);done('X_Shadow')
start();PZ_=20.5;PR_=6.6;n=40;k=8
def chute(u,v):e=pi/2*v*.99;a=tau*u;sc=1-.10*abs(sin(a*5))*(1-v)**.5;r=PR_*cos(e)**.8*sc;return V((r*cos(a),r*sin(a),PZ_+3.6*sin(e)-.35*abs(sin(a*5))*(1-v)))
b=len(G.vs);sheet_grid(chute,n,k,red);nf=n*k
i0=len(G.fs)-nf
for j in range(k):
 for i in range(n):
  m=(red,ivory,pink,ivory,red,ivory,pink,ivory,pink,ivory)[i//4];x,y,w,h=RECT[m];f=i0+j*n+i;b4=f*4
  for q,(uu,vv) in enumerate(((i/n,j/k),((i+1)/n,j/k),((i+1)/n,(j+1)/k),(i/n,(j+1)/k))):G.uvs[b4+q]=(x+w*(.02+.96*uu),y+h*(.02+.96*vv))
sheet_grid(lambda u,v:chute(u,v)-Z*.08,20,4,deep_,flip=True)
for i in range(10):a=tau*i/10;p=chute(i/10,0);pipe([p,p.lerp(bn(a+pi/2)*3.1+Z*11.9,1)],.05,rope,4)
done('X_Parachute','BP_Body',Z*11.9)
def tom():
 ball(O,(.42,.42,.36),red,14,9)
 for i in range(5):a=tau*i/5;d=polar(a);pipe([Z*.33,d*.17+Z*.38,d*.36+Z*.27],[.05,.07,.012],leaf,5)
 rod(Z*.3,Z*.5,.045,leaf,5)
start();tom();done('X_Tomato')
start();slab(Z*.04,X,Y,Z,[((.75+.3*sin(i*2.4)+.25*(i%2))*cos(tau*i/18),(.75+.3*sin(i*3.1)+.25*(i%2))*sin(tau*i/18)) for i in range(18)],.07,red,.02,True);ball(Z*.05,(.4,.36,.14),red,10,5)
for i in range(6):a=tau*i/6+.3;ball(polar(a)*(1.25+.2*(i%2))+Z*.03,(.13,.13,.05),red,6,4)
done('X_Splat')
