# Lookout: help everyone. Uses the top, the gallery and the tower itself. Runs inside build.py.
# 1 · binoculars as long as a bus
start();bx,bz_=-4.35,10.2
for k,s in enumerate((-1,1)):
 p=V((bx+s*.76,-3.5,bz_));prof=[(0,.74),(.05,.80),(.32,.80),(.36,.74),(2.5,.70),(2.8,.56),(3.0,.50),(5.0,.50),(5.05,.56),(5.5,.56),(5.55,.44),(7.2,.42),(7.25,.52),(7.75,.56),(7.85,.40)]
 lat(p,Y,prof,rub,26,False,colors=lambda i,j,k=k:orange if j in(1,2) else brass if j in(7,8) else teal if j in(3,4) else rub,rep=3)
 lat(p,Y,[(.0,.74),(.03,.64),(.5,.62)],navy,26,False)
 if k:cap(p+Y*(.35+.9),1.1,33,glow,0,F,3,26);lat(p+Y*.2,Y,[(0,.63),(.02,.63)],glass+cream,26)      # the half she uses
 else:rod(p+Y*.5,p+Y*.52,.62,dark,24)
 rod(p+Y*7.84,p+Y*7.86,.4,dark,20)
for y in(-1.2,.9,2.4):box(V((bx,y,bz_)),(.6,.34,.3),brass,.05)
rod(V((bx,-.1,bz_+.1)),V((bx,-.1,bz_+.62)),.24,orange,18,.04);rod(V((bx,-.1,bz_+.6)),V((bx,-.1,bz_+.7)),.3,navy,18,.02)
# the tenant: a gull in a nest of rope, thinking about chips
g=V((bx-.76,-3.56,bz_-.12))
for i in range(9):a=pi*1.02+i*pi*.98/8;t=X*cos(a)+Z*sin(a);pipe([g+t*.62-Z*.02,g+t*.52+F*.22,g+t*.70+F*.34+Z*.08],[.05,.06,.012],rope,6)
ball(g+F*.0-Z*.12,(.42,.42,.36),lotion,16,9);ball(g+F*.22+Z*.30,(.27,.29,.28),lotion,16,10);pipe([g+F*.44+Z*.28,g+F*.70+Z*.25,g+F*.84+Z*.14],[.10,.085,.015],orange,8)
for s in(-1,1):ball(g+F*.36+V((s*.15,0,.38)),.085,white,10,6);ball(g+F*.435+V((s*.155,0,.375)),.042,pupil,8,5);bar([g+F*.41+V((s*.05,0,.455)),g+F*.36+V((s*.25,0,.50))],.05,.05,navy,Y,.01)
# bracket, and the coin box she never pays
bar([V((-1.2,.0,9.98)),V((-2.2,0,9.72)),V((-3.2,0,9.4)),V((bx,0,9.3))],.34,.5,navy,Y,.05);rod(V((bx,0,9.2)),V((bx,0,9.62)),.34,orange,20,.04)
box(V((bx,-.42,9.28)),(.98,.36,.62),teal,.05);pic(V((bx,-.606,9.28)),X,Z,.86,.43,coin,(0,.5,1,1))
done('L1_Binoculars',Z*10.3,'GL_Yaw')
# 2 · signal flags
start()
ring(Z*8.72,Z,1.22,.09,brass,32,8)
for q,a in enumerate((-122,-58,58,122)):
 d=polar(radians(a));p=d*1.95+Z*9.0;e=d*4.36+Z*.42;u=Z.cross(d);rod(d*1.2+Z*8.72,p,.07,navy,8);n=16;sag=[p.lerp(e,i/n)-d*.06*sin(pi*i/n)-Z*.16*sin(pi*i/n) for i in range(n+1)];pipe(sag,.045,rope,6)
 lat(d*4.36*.985+Z*.02,Z,[(0,.25),(.05,.29),(.26,.28),(.32,.2),(.36,.06)],(orange,teal,orange,teal)[q],16);ring(d*4.36*.985+Z*.44,u,.1,.035,brass,12,6)
 for i in range(7):
  t=(i+.75)/7.5;f=t*n;j=int(f);a_=sag[j].lerp(sag[j+1],f-j);w=(sag[j+1]-sag[j]).normalized();o=X*(1 if d.x>0 else -1)*.9+d*.3;o=(o-w*o.dot(w)).normalized();c=(i*4+q*2)%9
  cloth_(a_+o*.47-w*.39,o,-w,.86,.78,(c%3/3+.004,(2-c//3)/3+.004,c%3/3+1/3-.004,(2-c//3)/3+1/3-.004),.10,5)
done('L2_Flags',Z*2.95,'GL_Sway')
# 3 · prison searchlight tower
start();top=8.75;B0_,T0_=3.2,1.2;fw=lambda z:B0_+(T0_-B0_)*z/top
cor=lambda i,z:V(((1,1),(-1,1),(-1,-1),(1,-1))[i%4]+(0,)) *fw(z)+Z*z
zs=[.35,3.15,5.45,7.3,top]
for i in range(4):
 beam(cor(i,.2),cor(i,top+.1),(.42,.42),navy,.05);q=cor(i,0);box(q+Z*.2,(1.0,1.0,.4),orange,.08);pins(q+Z*.4,Z,.36,4,.08,steel)
 for j in range(4):
  a,b,c,d=cor(i,zs[j]),cor(i+1,zs[j]),cor(i,zs[j+1]),cor(i+1,zs[j+1]);beam(c,d,(.24,.24),navy,.03)
  front=i==2 and j in(0,)
  if not front:beam(a,d,(.13,.13),steel);beam(b,c,(.13,.13),steel);m=a.lerp(d,(b-a).length/((b-a).length+(d-c).length));n=(d-a).cross(b-a).normalized();rod(m-n*.12,m+n*.12,.27,orange,8,.02)
level(top+.18,2.05,.3,orange,.06,40);level(top+.02,1.7,.14,navy,.03,32)
lat(O,Z,[(2.95,.62),(8.8,.62)],teal,24,False,rep=2)
for z in(3.1,4.5,5.9,7.3,8.6):level(z,.70,.14,orange,.03,24)
for i in range(13):z=3.5+i*.4;box(F*-.72+Z*z,(.6,.1,.07),steel)
for x in(-.3,.3):rod(Y*.74+X*x+Z*3.0,Y*.74+X*x+Z*8.8,.04,steel,6)
k=150;pipe([polar(tau*i/k)*(2.12+.24*cos(tau*15*i/k))+Z*(top+.42+.24*sin(tau*15*i/k)) for i in range(k)],.028,steel,4,True)          # barbed wire
for i in range(20):a=tau*i/20;q=polar(a)*2.36+Z*(top+.5);u=Z.cross(polar(a));rod(q-u*.1-Z*.08,q+u*.1+Z*.08,.018,steel,4)
fy=lambda z:-(fw(z)+.32);q=V((0,fy(4.5),4.5));d=(F+Z*.25).normalized();plate(q,d,1.7,1.7,T['plate08'])
q=V((-1.2,fy(3.15)-.1,2.95))
done('L3_Frame',O,'GL_Root')
start();RR=3.8;RY=1.7;A0,A1=radians(-46),radians(226);k=52                # an arch of lamps, open at the bottom so the head can nod over the fork
prof=[(-.24,RR-.30),(-.28,RR-.2),(-.28,RR+.22),(-.20,RR+.32),(.18,RR+.32),(.26,RR+.22),(.26,RR+.12),(.16,RR+.08),(.16,RR-.2),(.26,RR-.22),(.22,RR-.30)]
rows=[[E+F*(RY+h_)+cx(A0+(A1-A0)*i/k)*r for h_,r in prof] for i in range(k+1)];join(rows,navy,len(prof),False,True,rep=1)
pipe([E+F*(RY-.04)+cx(A0+(A1-A0)*i/k)*(RR+.33) for i in range(k+1)],.06,orange,6)
for t in(A0,A1):e=E+F*RY+cx(t)*RR;n_=(X*-sin(t)+Z*cos(t))*(-1 if t==A0 else 1);rod(e-n_*.02,e+n_*.14,.40,orange,18,.05)
for i in range(16):
 t=A0+(A1-A0)*(i+.5)/16;c=E+cx(t)*(RR-.06)+F*(RY+.18);lat(c,F,[(-.04,.26),(.06,.27),(.1,.22)],brass,14,False);cap(c-F*.14,.32,48,glow,0,F,2,14)
for a in(40,140,220,320):
 d=cx(radians(a));rod(E+d*(HR-.04)+F*.55,E+d*(RR-.2)+F*(RY-.06),.11,steel,8);pipe([E+d*(RR-.28)+F*(RY+.1),E+d*(RR-.55)+F*2.5,E+d*(2.5)+F*2.92,E+d*2.12+F*2.95],.05,navy,6)
c=E+F*2.98;ring(c,F,2.1,.075,laser,52,8)
for a in range(4):
 d=cx(a*pi/2);beam(c+d*.80,c+d*2.42,(.10,.10),laser);n=X*-sin(a*pi/2)+Z*cos(a*pi/2)
 for r in(1.15,1.5):beam(c+d*r-n*.16,c+d*r+n*.16,(.06,.06),laser)
done('L3_Ring',E,'GL_Pitch')
start();h=E+Z*3.66+F*1.25;tl=lambda q,k:V((q.x,q.y+k*6.4,q.z+(-q.y)*k))              # the cap sits on the arch: band, crown, peak, badge
n=52;el=lambda r,z,ty=1.0,k=0:[h+tl(V((r*cos(tau*i/n),r*sin(tau*i/n)*ty,z)),k) for i in range(n)]
join([el(1.55,0),el(1.62,.05),el(1.66,.72),el(1.7,.76)],navy,n,True,False,rep=4)
join([el(1.69,.74),el(2.05,.86,1,.05),el(2.55,1.0,1,.11),el(2.66,1.12,1,.125),el(2.58,1.21,1,.13),el(2.2,1.28,1,.12),el(1.3,1.32,1,.09),el(.05,1.30)],cloth,n,True,True,rep=4)
join([el(1.70,.10),el(1.73,.13),el(1.735,.30),el(1.71,.33)],sun,n,True,False,rep=4);ring(h+Z*1.12+Y*.8,(Z+Y*.125).normalized(),2.67,.05,sun,n,6)
k=18;rows=[]
for r,z in((1.6,.62),(2.1,.64),(2.6,.60),(2.98,.48),(3.0,.40),(2.6,.50),(2.1,.54),(1.6,.52)):rows.append([h+V((r*(.62+.38*1.55/r)*sin(a)*1.02,-r*cos(a),z)) for a in[radians(-68+136*i/k) for i in range(k+1)]])
join(rows[::-1],rub,k+1,True,False,True,None,False)
q=h+V((0,-1.78,1.16));nn=(F+Z*-.35).normalized();w=nn;u,v,_=frame(w);fs=star(.52,.26);slab(q+w*.0,u,v,w,rect(1.2,1.0,.4,4),.16,brass,.04);slab(q+w*.1,u,v,w,rect(.98,.78,.32,4),.06,navy,.01);eyeball(q+w*.05,.3,w,iris,.5,40,16)
done('L3_Cap',E,'GL_Pitch')
# 4 · headlights as earrings
LX=5.5;start()
for s in(-1,1):
 rod(E+X*s*3.3,E+X*s*(LX+.12),.13,brass,12,.02);ring(E+X*s*3.75,X,.2,.07,orange,14,6);ball(E+X*s*(LX+.16),.2,brass,12,8)
done('L4_Hooks',Z*10.3,'GL_Yaw')
for s,nme in((-1,'L'),(1,'R')):
 start();o=E+X*s*LX;ring(o-Z*.16,Y,.26,.06,brass,18,6);ring(o-Z*.50,X,.2,.055,brass,16,6);c=o-Z*1.95
 lat(c+Y*.95,F,[(0,.12),(.12,.55),(.5,.95),(1.0,1.15),(1.45,1.2)],orange,30,rep=4);lat(c+Y*.95,F,[(1.4,1.21),(1.46,1.32),(1.68,1.32),(1.76,1.2),(1.7,1.06)],steel,30,False,rep=4);cap(c+F*-1.35,2.32,27.5,window,0,F,4,30,sin(radians(27.5))*1.9)
 cap(c+F*-1.33,2.32,13,hot,0,F,2,24)
 for a in(30,150):d=cx(radians(a));beam(c+F*.86+d*1.12,c+F*.98+d*.02,(.05,.05),steel)
 rod(c+Z*1.15,c+Z*1.35,.16,brass,12,.02)
 at=[c+V((x*s,-1.0-.05,1.02+.24*(1-abs(x)*1.1)+.12*x)) for x in(-.7,-.35,0,.35,.7)];pipe(at,[.06,.15,.17,.15,.06],navy,8)                # even her jewellery frowns
 done('L4_Lamp_'+nme,o,'GL_Yaw')
# 5 · foghorn, 8 m of brass on a crane
hx,hz=4.55,17.75;ho=V((hx,1.6,hz));start()
m0=V((2.3,3.1,10.7));bar([Z*10.62+Y*.5+X*.3,Z*10.66+Y*1.4+X*1.1,m0-Z*.0],.5,.3,navy,Z);level(m0.z+.1,.42,.4,orange,.05,20,V((m0.x,m0.y,0)))
mt=V((2.3,3.1,20.1))
for i in range(4):q=V((((1,1),(-1,1),(-1,-1),(1,-1))[i][0]*.24,((1,1),(-1,1),(-1,-1),(1,-1))[i][1]*.24,0));beam(m0+q,mt+q,(.09,.09),sun)
for j in range(12):
 z0=m0.z+.25+j*.77
 for i in range(4):a=[(1,1),(-1,1),(-1,-1),(1,-1)][i];b=[(1,1),(-1,1),(-1,-1),(1,-1)][(i+1+0)%4];beam(V((m0.x+a[0]*.24,m0.y+a[1]*.24,z0)),V((m0.x+b[0]*.24,m0.y+b[1]*.24,z0+.77)),(.05,.05),sun)
jd=(V((hx,-.6,0))-V((2.3,3.1,0))).normalized();je=mt+jd*4.7+Z*.5;jb=mt-jd*1.5
beam(jb,je,(.26,.26),sun,.03);rod(mt-Z*.2,mt+Z*1.0,.14,sun,8);rod(mt+Z*.95,je-jd*.3+Z*.1,.035,steel,6);rod(mt+Z*.95,jb+Z*.1,.035,steel,6);box(jb-Z*.4,(.62,.62,.66),navy,.06);box(mt+jd*.1-Z*.45,(.66,.66,.7),orange,.06)
hk=V((hx,-.75,hz+.62));jt=mt+jd*((hk-mt).dot(jd));jt=V((hk.x,hk.y,jt.z+.25));rod(jt,hk+Z*.3,.035,rub,6);rod(jt-Z*.12,jt+Z*.08,.16,navy,12);ring(hk+Z*.16,Y,.15,.045,steel,14,6)
done('L5_Crane',Z*10.3,'GL_Yaw')
start();rx=V((0,-1,.06)).normalized();hb=ho+Y*1.9-rx*0
prof=[(0,.26),(.06,.34),(.5,.34),(.56,.24),(1.6,.27),(3.2,.34),(4.6,.44),(5.6,.60),(6.4,.86),(7.0,1.18),(7.45,1.55),(7.7,1.82),(7.78,1.86),(7.74,1.76),(7.4,1.46),(6.9,1.08),(6.2,.72),(5.4,.46)]
lat(hb,rx,prof,brass,36,False,rep=4)
for t,r in((.28,.38),(1.3,.31),(3.0,.38),(4.5,.49),(5.55,.65)):lat(hb+rx*t,rx,[(-.09,r-.02),(-.05,r+.05),(.05,r+.05),(.09,r-.02)],orange if t<5 else red,26,False,rep=2)
u,v,w=frame(rx);lat(hb+rx*5.3,rx,[(0,.5),(.02,.02)],dark,24)
ring(hb+rx*7.76,rx,1.84,.09,orange,44,8)
c=hb+rx*.9;ball(c-Z*.75-rx*.1,(.42,.62,.42),red,16,10);rod(c-Z*.42-rx*.1,c-Z*.15,.12,navy,10);lat(c-Z*.75-rx*.75,-rx,[(0,.1),(.12,.16),(.25,.1)],brass,10)        # rubber bulb
ring(hb+rx*4.25,rx,.52,.05,steel,20,6);rod(hb+rx*4.25+Z*.5,hk+Z*.05,.06,steel,8)
done('L5_Horn',hb,'GL_Yaw')
# 6 · the eye above the pyramid
start();N_=13;PT=10.9
for j in range(N_):
 z0=j*PT/N_;a=3.48-(3.48-.92)*(j/(N_-1))**.94;h=PT/N_;box(Z*(z0+h/2),(2*a,2*a,h*.99),(navy,cream)[j%2],.10)
 if j<N_-2:
  for q in range(4):
   d=polar(q*pi/2);u=Z.cross(d)
   for x in range(-1,2) if j<6 else (0,):
    if q==3 and j in(0,1,2,3,4,5) and x==0:continue
    xx=x*a*.62+(.2 if j%4==1 else -.15)*a*.5;box(d*(a+.005)+u*xx+Z*(z0+h*.5),(.05,.05,h*.82),(cream,navy)[j%2],0,(u,d,Z))
lat(O,Z,[(PT,1.25),(PT+.08,1.36),(PT+.34,1.36),(PT+.42,1.2),(PT+.44,.75)],brass,4,False,phase=pi/4) if 0 else box(Z*(PT+.2),(2.3,2.3,.4),brass,.1)
for i in range(4):
 d=polar(pi/4+i*pi/2);pipe([d*1.35+Z*(PT+.3),d*1.75+Z*(PT+.75),d*1.7+Z*(PT+1.25),d*1.25+Z*(PT+1.62)],[.17,.15,.11,.02],brass,10)
level(PT+.46,.85,.14,hot,.03,28)
q=F*3.2+Z*1.05;slab(q,X,Z,F,[(-.85,-1.05),(.85,-1.05),(.62,.95),(-.62,.95)],.95,brass,.08);slab(q+F*.45,X,Z,F,[(-.6,-1.0),(.6,-1.0),(.42,.7),(-.42,.7)],.12,dark,.01)
for x in(-.95,.95):lat(F*3.56+X*x*1.45+Z*.0,Z,[(0,.26),(.1,.28),(.9,.17),(1.0,.3),(1.12,.3)],navy,14);tongue=[(0,.2),(.22,.24),(.5,.13),(.78,.01)];lat(F*3.56+X*x*1.45+Z*1.1,Z,tongue,flame,10)
d=(F+Z*.27).normalized();plate(V((0,-2.74,3.55)),d,1.7,1.7,T['plate08'])
for s in(-1,1):                                    # the headlights and the horn move in here
 c=V((s*3.15,-.75,7.1));beam(V((s*1.2,-.3,6.8)),c+Y*.5,(.34,.34),brass,.04);lat(c+Y*.7,F,[(0,.12),(.1,.45),(.4,.74),(.9,.86)],orange,24,rep=3);lat(c+Y*.7,F,[(.86,.88),(.9,.98),(1.06,.98),(1.12,.88),(1.06,.76)],steel,24,False,rep=3);cap(c+Y*1.1,1.72,27,hot,0,F,3,24)
hp_=[V((1.9,1.9,5.2)),V((2.6,1.6,6.2)),V((2.75,.6,7.9)),V((2.7,-.6,9.0)),V((2.9,-1.8,9.5)),V((3.05,-2.8,9.6)),V((3.15,-3.3,9.62))];pipe(hp_,[.2,.22,.27,.34,.50,.82,1.15],brass,20);ring(hp_[-1],(hp_[-1]-hp_[-2]),1.14,.09,orange,32,8)
w=(hp_[-1]-hp_[-2]).normalized();rod(hp_[-1]+w*.005,hp_[-1]+w*.012,1.05,dark,24);beam(V((1.0,.0,8.6)),V((2.68,-.1,8.45)),(.24,.24),navy)
done('L6_Pyramid',O,'GL_Root')
start();b=Z*(PT+.5);L=EZ+5.2-(PT+.5)-R-.55                      # the light that carries the eye
for r0,r1,m in((.5,.24,hot),(.8,1.7,light),(1.15,2.5,light)):lat(b,Z,[(L*j/8,r0+(r1-r0)*(j/8)**1.5) for j in range(9)],m,28,False)
for i in range(4):ring(b+Z*L*(.2+.2*i),Z,.95+.42*i,.045,glow,36,6)
done('L6_Glow',b,'GL_Root')
start()
c0,c1=cos(radians(OPEN)),sin(radians(OPEN));ring(E+F*HR*c0,F,HR*c1-.02,.13,brass,52,10);join([[E+F*HR*c0+q*cx(tau*i/52) for i in range(52)] for q in(HR*c1-.02,LR*sin(radians(OPEN-4)))],brass,52,True,False)
rows=[[E+HR*(F*cos(a)+cx(tau*i/52)*sin(a)) for i in range(52)] for a in[radians(OPEN+(180-OPEN)*j/14*.998) for j in range(15)]];join(rows[::-1],teal,52,True,False,rep=3)
for a in(0,1,2,3):                                 # gold bands, like a globe
 t=a*pi/4;pipe([E+(HR+.03)*(F*cos(q)+cx(t+pi/8)*sin(q)) for q in[radians(OPEN+4+(300-2*0-OPEN-4-0)*0+(360-2*(OPEN+4))*i/30) for i in range(31)]],.06,brass,6)
for i in range(16):t=tau*(i+.5)/16;d=cx(t);w=F*cos(radians(74))+d*sin(radians(74));ball(E+w*HR,.09,sun,8,6)
done('L6_Band',E,'GL_Pitch')
def gyro(name,GR_,m,m2,k,rot):
 'modelled flat, then tilted as a whole, so it spins on its own axis'
 start();n=76;rows=[]
 for r,z in((GR_-.12,-.26),(GR_+.14,-.26),(GR_+.14,.26),(GR_-.12,.26)):rows.append([E+polar(tau*i/n)*r+Z*z for i in range(n)])
 join(rows,m,n,False,False,True,rep=10)
 for i in range(k):d=polar(tau*i/k);rod(E+d*(GR_+.12),E+d*(GR_+.22),.17,m2,14,.02);t=polar(tau*(i+.5)/k);slab(E+t*(GR_+.15),Z.cross(t),Z,t,rect(.75,.16,.07,2),.05,m2,0)
 for i in(0,1):d=polar(pi*i);ball(E+d*(GR_+.05),.36,m2,16,10);lat(E+d*(GR_+.3),d,[(0,.24),(.1,.2),(.13,.05)],m,12)
 done(name,E,'GL_Yaw',rot=rot)
gyro('L6_Ring_A',4.95,brass,navy,16,(46,12,0));gyro('L6_Ring_B',5.55,brass,teal,20,(-50,-10,0))
start()
for i,(ir,m) in enumerate(((iris2,teal),(hotiris,orange),(iris,navy),(iris2,red),(hotiris,cream))):
 a=tau*i/5+.35;d=polar(a);z=.9*sin(a*2+.6);c=E+d*6.95+Z*z;r=(.72,.58,.66,.52,.62)[i];eyeball(c,r,d,ir,.5,36,20);u=Z.cross(d)
 f=[]                                              # a lid on each, all at a different height
 for t in[radians((24,40,12,34,20)[i]+q*14) for q in range(8)]:f.append([c+(r+.045)*(u*sin(p_)+cos(p_)*(d*cos(t)+Z*sin(t))) for p_ in[radians(-84+168*k/14) for k in range(15)]])
 join(f,m,15,True,False,False,None,False);pipe(f[0],.045,navy,6)
done('L6_Moons',E,'GL_Yaw',rot=(27,0,0))                 # a tilted orbit: they pass below her eye in front and above it behind
