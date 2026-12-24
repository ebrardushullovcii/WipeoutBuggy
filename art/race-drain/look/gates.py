"""The start, both finishes, the dam's gate, and the three loads that hang over the road. Everybody at the dam has got wet feet by now."""
from drain_kit import *
ARCH=theirs('../race-canyon/pieces/start-arch/build.py','start_arch')
MID=17.5;teal=worn(SEA,.2,.6,.13);navy=worn(NAVY,0,.5,.16);steel=worn(STEEL,.3,.6,.14);orange=worn(ORANGE,.3,.6,.12);cream=worn(CREAM,.1,.7,.1);red=worn(CORAL,.05,.6,.1);RIVER='4fc6d6'
def wetstone(line=3.2):
 """Concrete with rain streaks, and algae up to where the water stood."""
 def c(p):
  z=p[2];q=mix(CONCRETE,'dfe3da',.55*noise3(p,.6));q=mix(q,'6d7f86',.5*step(.52,.85,noise3((p[0]*1.4+3,p[1]*1.4,z*.12),1.7)));w=line+.5*(noise3(p,.8)-.5);return mix(mix(q,ALGAE,.75*step(w,w-1.6,z)),'eef3e2',.8*exp(-((z-w)/.14)**2))
 return c
def post(co,x,y,top,w=1.3,paint_=None,foot=-4.):
 """A square concrete tower with a plinth and a capital."""
 L=[(foot,w),(.9,w),(1.15,w-.12),(top-1.2,w-.2),(top-.9,w+.3),(top-.75,w+.34),(top-.12,w+.34),(top,w+.24)];e=.17;P=[(x+i*(q if k else q-e),y+j*(q-e if k else q),z) for z,q in L for i,j,k in ((-1,-1,1),(-1,-1,0),(1,-1,0),(1,-1,1),(1,1,1),(1,1,0),(-1,1,0),(-1,1,1))];n=len(L)
 zs=[z for z,_ in L];co.add(P,[[8*r+i,8*r+(i+1)%8,8*r+8+(i+1)%8,8*r+8+i] for r in range(n-1) for i in range(8)]+[[8*n-8+i for i in range(8)]],paint_ or wetstone(),False,None,.012)
def bands(en,x,y,zs,w=2.36,cols=(orange,cream)):
 for z in zs:
  for j,q in enumerate((-.45,.45)):en.box((x,y,z+q),(w,w,.88),cols[j%2],None,.05)
def jet(w,p,d,l,r=.16,drop=1.):
 """Water that shoots out of a crack and falls."""
 p,d=V(p),V(d).normalized();n=9;path=[p+d*l*t-Z*(drop*l*.55*t*t) for t in np.linspace(0,1,n)];w.tube(path,[r*(.6+1.5*t) for t in np.linspace(0,1,n)],7,[mix(RIVER,'f2fdff',.25+.7*t) for t in np.linspace(0,1,n-1)],None,True,True)
 for k in range(7):q=path[-1]+V((sin(k*2.4)*r*2.4,cos(k*2.4)*r*2.4,.1*(k%3)));w.egg(q,(r*1.5,)*3,7,4,'f4fdff')
def sign_wave(b,F,x0,x1,y,h,c1=SEA,c2=CREAM):
 """A painted wave along the lower edge of a sign."""
 us=np.linspace(x0,x1,int((x1-x0)*2.4));f=lambda u:.17*sin(u*1.3)+.1*sin(u*.57);b.sheet(lambda u,v:F@V((u,v+(f(u) if v>y else 0),.02)),us,[y,y+h],c1);b.sheet(lambda u,v:F@V((u,v+f(u),.026)),us,[y+h,y+h+.12],c2)
def count_board(b,M,title,digits,w=6.4,h=2.5):
 b.box((0,0,.1),(w-.02,h-.02,.26),dark(NAVY,.2),M,.04);T=panel(b,M,w,h,.34,NAVY,GOLD,.13);words(b,flat(T),title,w-.8,.6,CREAM,0,h/2-.58,.05,True,.012);c=1.12;n=len(digits)
 for i,q in enumerate(digits):x=(i-(n-1)/2)*(c+.14);b.box((x,-h/2+.95,.05),(c,1.3,.16),'fff6e2',T,.04);words(b,flat(T),q,.78,.98,CORAL,x,-h/2+.95,.15,tol=.01)
def ring(b,M,R_=1.,r=.28,cols=(CORAL,CREAM)):b.torus(R_,r,24,9,[cols[0],cols[1]]*4,M)
def lampbox(b,br,lamp,labels,x0=-8.45,top=14.8):
 b.box((x0,-.95,top+1.75),(7.6,.7,2.6),navy,None,.12);F=face((x0,-1.31,top+1.75),X,Z)
 for x in (x0-2.75,x0+2.75):br.tube([(x,-.95,top-.1),(x,-.95,top+.6)],.14,8,BRASS)
 for k,t in enumerate(labels):
  M=at(x0-2.45+2.45*k,-1.3,top+1.95)@rot('X',90);br.lathe([(.8,0),(1.0,.02),(1.02,.2),(.92,.26),(.8,.12)],20,[BRASS,light(BRASS,.2)],M,False,(False,False));lamp.lathe([(.78,.14),(.74,.3),(.5,.42),(.1,.47)],20,('d8351f','f0a020','25b455')[k],M,True,(False,True));words(b,flat(F),t,2.05,.36,CREAM,-2.45+2.45*k,-1.02,.03,tol=.02)

# ---- The start. The same duck as in Redwater has been waiting for water. Now it has some
@piece('Race derby • START','07',takes='object')
def start():
 co,b,br,w,lamp=Batch(1),Batch(2),Batch(3),Batch(4),Batch(5)
 for s in (-1,1):
  post(co,s*MID,0,11.);bands(b,s*MID,0,(6.4,));wheel(b,at(s*MID,-1.6,4.4)@rot('X',90),1.0,CORAL,GOLD,.12);br.tube([(s*MID,-1,4.4),(s*MID,-1.6,4.4)],.2,8,BRASS);b.box((s*MID,0,12.7),(1.7,1.7,3.6),steel,None,.1)
 b.box((0,0,12.7),(33.2,1.5,4.2),steel,None,.12);b.box((0,-.1,10.66),(33.4,1.9,.34),orange,None,.06);b.box((0,-.1,14.74),(33.4,1.9,.34),orange,None,.06)
 F=face((0,-.76,12.7),X,Z);b.sheet(lambda u,v:F@V((u,v,.012)),np.linspace(-16.3,16.3,29),[-1.86,0,1.86],navy);sign_wave(b,F,-16.3,16.3,-1.86,.42)
 words(b,flat(F),'DOWN THE',17.2,2.55,CREAM,-6.9,.22,.34,True,.006,edge=dark(CORAL,.15));words(b,flat(F),'DRAIN',12.6,2.55,GOLD,9.0,.22,.34,True,.006,edge=dark(CORAL,.15))
 for j in (-1,1):
  for i in range(18):lamp.egg((-16.0+32*i/17,-1.08,12.7+j*2.04),(.13,.1,.13),8,4,'ffe9b0')
 K=face((0,.76,12.7),-X,Z);quad(b,K,-13.6,13.6,-1.3,1.3,.012,CORAL);words(b,flat(K),'WRONG WAY. ALSO WET.',21.6,1.7,CREAM,0,0,.07,True,.008)
 # it leaks everywhere
 for p,d,l,r in (((-MID+1.2,-.9,8.7),(1,-.7,.3),3.4,.15),((MID-1.2,-.8,9.4),(-1,-.5,.2),2.8,.12),((MID+1.2,-.3,3.),(1,-.4,.5),3.,.17),((-MID-1.2,-.2,5.6),(-1,-.3,.4),3.2,.16),((-5.2,-.9,10.6),(-.1,-1,-.2),1.8,.1),((11.8,-.9,10.6),(.2,-1,-.2),1.9,.1)):jet(w,p,d,l,r)
 for x in (-MID,MID):                                                     # sticking plasters on the towers
  for k in (-1,1):b.box((x+.35,-1.13,8.6),(1.5,.06,.42),'f0b58a',at(x+.35,-1.13,8.6)@rot('Y',45*k)@at(-x-.35,1.13,-8.6),.02)
 # a wave rolls over the top, with a surfer on it
 n=seg(30,10);us=np.linspace(-5.4,5.4,n);H=lambda u:2.7*exp(-(u/2.7)**2);prof=[(-.7,0),(-.75,.35),(-.45,.75),(-.35,1.),(-.75,1.08),(-.55,1.18),(.1,1.1),(.65,.6),(.8,0)]
 P=[(u,y*(.45+.55*min(1,H(u)/1.6)),14.9+.05+z*H(u)) for y,z in prof for u in us];m=len(prof);w.add(P,[[j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i] for j in range(m-1) for i in range(n-1)],[c for c in (dark(RIVER,.35),dark(RIVER,.15),RIVER,'f4fdff','f4fdff','e2f7f9',RIVER,dark(RIVER,.15)) for _ in range(n-1)],True,None,.02,(0,0,14.7))
 q=Random(3)
 for i in range(34):u=q.uniform(-4.3,4.3);k=q.uniform(.12,.34);w.egg((u,-.6+q.uniform(-.2,.3),14.95+1.12*H(u)+q.uniform(-.1,.12)),(k,k,k*.8),7,4,'f7feff')
 D=at(.2,-.2,17.75)@rot('Y',-9);b.lathe([(.01,-.09),(.55,-.05),(.62,.04),(.4,.09),(.01,.1)],18,[CORAL,CREAM,CORAL,CREAM],D@Matrix.Diagonal((2.9,.95,1.,1.)),True);duck(b,D@at(0,.1,.12)@Matrix.Scale(.98,4),2,'8b5bd0',False,18,40);ring(b,D@at(0,.12,.62),1.0,.2)
 lampbox(b,br,lamp,('READY','SOGGY','GO!'));count_board(b,face((8.9,-.95,16.35),X,Z),'DRY SOCKS LEFT','002')
 for x in (6.4,11.4):br.tube([(x,-1.,14.7),(x,-1.,15.3)],.14,8,BRASS)
 ARCH.washing(b,br)
 for s,A,B_,c in ((-1,'WATER','FREE TODAY',CORAL),(1,'TOWELS','SOLD OUT',SEA)):
  P=at(s*MID,-1.31,1.55)@rot('X',90)@rot('Z',-3*s);b.box((0,0,.05),(2.2,1.5,.1),'fff1d8',P,.02);f=flat(P@at(0,0,.1));words(b,f,A,1.8,.5,c,0,.32,.012,tol=.012);words(b,f,B_,1.8,.32,NAVY,0,-.36,.012,tol=.015)
 return {'concrete':co,'enamel':b,'brass':br,'jet':w,'lamp':lamp}

# ---- The finish on the ship
@piece('Race derby • FINISH','07',takes='object')
def finish():
 b,br,lamp,cd=Batch(11),Batch(12),Batch(13),Batch(14)
 for s in (-1,1):
  x=s*MID;b.lathe([(2.2,-1.),(2.2,.3),(2.0,.5),(1.5,.6)],20,[NAVY,NAVY,GOLD],at(x,0),False)
  zs=np.linspace(.6,10.4,8);b.lathe([(1.12,z) for z in zs],22,[CORAL if k%2 else 'fff6e2' for k in range(7)],at(x,0),True,(False,False));br.lathe([(1.1,10.3),(1.5,10.4),(1.5,10.75),(1.1,10.85)],22,BRASS,at(x,0),False)
  b.box((x,0,12.7),(1.9,1.9,3.7),navy,None,.12);ring(b,at(x,-1.25,5.6)@rot('X',90),1.05,.3);br.lathe([(1.0,14.5),(1.3,14.6),(1.3,14.85),(.5,15.1),(.3,15.6)],18,BRASS,at(x,0),False)
  p0=V((x,0,15.4));e=V((x+s*.4,0,21.5));br.tube([p0,e],[.16,.09],8,CREAM);br.egg(tuple(e),(.22,)*3,8,5,GOLD)
  put=lambda u,v,s=s,e=e:e-Z*(.25+v*2.4)+V((s*u*3.8,-.4*sin(u*5+v)*u,-.3*u*u+.12*sin(u*6)));g=put if s>0 else (lambda u,v,h=put:h(1-u,v));cloth(b,g,8,6,lambda u,v:(NAVY,'fff6e2')[(int(u*8)+int(v*6))%2])
 b.box((0,0,12.7),(33.4,1.4,4.2),navy,None,.12);br.box((0,-.05,10.64),(33.6,1.7,.3),BRASS,None,.06);br.box((0,-.05,14.76),(33.6,1.7,.3),BRASS,None,.06);F=face((0,-.71,12.7),X,Z)
 words(b,flat(F),'FINISH.',15.4,2.7,GOLD,-7.4,.02,.36,True,.006,edge=dark(CORAL,.1));words(b,flat(F),'REALLY.',13.4,2.35,CREAM,8.3,-.08,.3,True,.006,edge=dark(CORAL,.1))
 for i in range(16):lamp.egg((-15.9+31.8*i/15,-1.0,14.62),(.13,.1,.13),8,4,'ffe9b0')
 K=face((0,.71,12.7),-X,Z);quad(b,K,-13.,13.,-1.3,1.3,.012,'fff1d8');words(b,flat(K),'NOW YOU TELL ME',19.6,1.75,CORAL,0,0,.08,True,.008)
 # what the banners along the way claimed. All of them crossed out
 for x,t,a in ((-9.6,'FINISH',5),(-4.9,'FINISH 2',-4),(10.6,'ALMOST',-6)):
  M=at(x,-.5,16.1)@rot('Y',a)@rot('X',90);cd.box((0,0,-.08),(4.2,1.7,.18),WOOD,M,.04);b.box((0,0,.04),(3.9,1.42,.08),'fff1d8',M,.02);words(b,flat(M@at(0,0,.08)),t,3.3,.8,NAVY,0,0,.03,tol=.012)
  for k in (-1,1):b.box((0,0,.13),(4.0,.17,.05),CORAL,M@rot('Z',19*k),.01)
  for u in (-1.5,1.5):cd.tube([M@V((u,-.8,-.05)),M@V((u,-1.5,-.05))],.1,6,WOOD)
 D=at(3.1,-.1,14.95);b.lathe([(1.5,0),(1.5,.28),(1.3,.34)],22,[CORAL,'fff6e2'],D,False);duck(b,D@at(0,.1,.34)@Matrix.Scale(1.15,4),4,None,False,30,30)
 H=D@at(0,-.4,2.55)@rot('X',-4);b.lathe([(.66,-.05),(.7,.2),(.95,.42),(.93,.55),(.1,.66)],20,['fff6e2','fff6e2','fff6e2',CREAM],H,False);b.lathe([(.69,-.06),(.72,.12)],20,NAVY,H,False,(False,False));b.lathe([(.01,0),(.62,0),(.62,.06),(.01,.09)],14,NAVY,H@at(0,-.42,.0)@rot('X',12)@Matrix.Diagonal((1,.8,1,1)),False);br.egg((0,-.74,.2),(.13,.06,.13),8,5,GOLD,H)
 return {'enamel':b,'brass':br,'lamp':lamp,'cedar':cd}

# ---- The first finish. It floats, so it can leave
@piece('Floating finish','09',takes='mesh')
def floating():
 b,br,w=Batch(21),Batch(22),Batch(23)
 for s in (-1,1):
  M=at(s*13.8,.4,-.5)@rot('Z',s*7)@Matrix.Scale(2.55,4);duck(b,M,-6 if s>0 else 8,None,False,26 if s<0 else 8,20);ring(b,at(s*13.8,.6,.75),2.55,.55);br.tube([(s*11.7,1.4,1.),(s*11.7,1.4,12.2)],.22,8,CREAM);br.egg((s*11.7,1.4,12.4),(.36,)*3,9,6,GOLD)
  for y in (-2.6,4.2):br.tube([(s*11.7,1.4,11.4),(s*13.,y,1.1)],.05,5,CREAM)
  put=lambda u,v,s=s:V((s*(11.7+u*2.9),1.4+.35*sin(u*5+v)*u,14.6-v*1.9-.3*u));br.tube([(s*11.7,1.4,12.2),(s*11.7,1.4,14.8)],.1,6,CREAM);g=put if s>0 else (lambda u,v,h=put:h(1-u,v));cloth(b,g,6,4,lambda u,v:(NAVY,'fff6e2')[(int(u*6)+int(v*4))%2])
 # a cloth banner that hangs through a little
 sag=lambda x:-.35*(1-(x/11.7)**2);L=lambda x,z,d=0.:V((x,1.4-d+.12*sin(x*.9),10.3+z+sag(x)));n=31;xs=np.linspace(-11.5,11.5,n)
 for d,c,fl in ((0.,CORAL,1),(-.06,dark(CORAL,.15),0)):b.add([L(x,z,d) for z in (-1.75,1.75) for x in xs],[[i,i+1,n+i+1,n+i][::1 if fl else -1] for i in range(n-1)],c,False,None,0)
 for z0,z1 in ((-1.62,-1.36),(1.36,1.62)):b.add([L(x,z,.02) for z in (z0,z1) for x in xs],[[i,i+1,n+i+1,n+i] for i in range(n-1)],[('fff6e2',NAVY)[i%2] for i in range(n-1)],False,None,0)
 words(b,lambda u,v,d:L(u,v,.02+d),'FINISH',16.4,2.1,'fff6e2',0,0,.1,True,.008,edge=dark(CORAL,.35))
 for z in (-1.75,1.75):br.tube([L(x,z) for x in xs],.07,5,CREAM)
 for s in (-1,1):                                                         # white water round the ducks
  for i in range(20):a=tau*i/20;w.egg((s*13.1+3.2*cos(a),.5+3.2*sin(a),.12+.1*sin(i*2.)),(.5,.5,.24),7,4,'f4fdff')
 return {'enamel':b,'brass':br,'jet':w}

# ---- The dam's gate behind the start. +X is the way out
@piece('Dam gate • as suggested','07',takes='object')
def dam_gate():
 co,b,r,w=Batch(31),Batch(32),Batch(33),Batch(34)
 for s in (-1,1):post(co,0,s*13,20.,1.6,wetstone(4.),-6.);bands(b,0,s*13,(9.,13.),2.9);wheel(b,at(1.7,s*13,6.)@rot('Y',90),1.2,CORAL,GOLD,.14)
 b.box((0,0,21.5),(2.6,28.,3.8),steel,None,.12)
 for z in (19.6,23.4):b.box((0,0,z),(2.9,28.2,.34),orange,None,.06)
 F=face((1.31,0,21.5),Y,Z);b.sheet(lambda u,v:F@V((u,v,.012)),np.linspace(-13.6,13.6,21),[-1.7,0,1.7],navy);words(b,flat(F),'THIS WAY OUT',22.5,2.3,GOLD,0,.05,.3,True,.008,edge=dark(CORAL,.1));K=face((-1.31,0,21.5),-Y,Z);quad(b,K,-13,13,-1.5,1.5,.012,CORAL);words(b,flat(K),'LAKE, PLEASE WAIT HERE',22.,1.6,CREAM,0,0,.07,True,.01)
 for y,l in ((-9.6,3.6),(4.,3.),(10.4,4.2)):jet(w,(1.2,y,19.5),(1,.1,-.1),l,.24)
 r.lathe([(.5,-1.6),(.9,-1.6),(.9,-1.3),(.6,-1.3),(.6,1.3),(.9,1.3),(.9,1.6),(.5,1.6)],16,[RUST,ORANGE,RUST],at(0,-6,24.5)@rot('X',90),False);r.lathe([(.5,-1.6),(.9,-1.6),(.9,-1.3),(.6,-1.3),(.6,1.3),(.9,1.3),(.9,1.6),(.5,1.6)],16,[RUST,ORANGE,RUST],at(0,6,24.5)@rot('X',90),False)
 return {'concrete':co,'enamel':b,'rusty':r,'jet':w}

# ---- What hangs over the road: steel arms on the plain trestles, and three loads with a sign each
@piece('Drop tower • trim','08',frames=[Matrix.Translation(on(p))@rot('Z',degrees(yaw(p))) for p in R.bridges])
def tower():
 b,r,lamp=Batch(41),Batch(42),Batch(43)
 for k in (-1,1):
  for x in (16.5,25.5):
   for e in (-1,1):r.box((k*x,e*2.25,-.7),(1.5,1.3,1.9),worn(CONCRETE,.1,.8,.12),None,.12);r.lathe([(.5,1.6),(.52,1.65),(.52,2.1),(.5,2.15)],10,ORANGE,at(k*x,e*1.93)@rot('X',e*7.3),False,(False,False))
   r.tube([(k*x,-1.95,2.),(k*x,1.4,6.)],.16,6,steel);r.tube([(k*x,1.95,2.),(k*x,-1.4,6.)],.16,6,steel)
  for i in range(12):                                                     # hazard stripes on the arm
   x0=7.2+i*1.93;F=face((0,-1.115,8.3),X,Z);c=(YELLOW,NIGHT)[i%2];P=[(x0+a,v) for a,v in ((0,-.44),(1.93,-.44),(1.93+.5,.44),(.5,.44))];P=[(min(max(x,7.05),29.9),v) for x,v in P];b.add([(k*x,v,.012) for x,v in P],[[0,1,2,3][::k]],worn(c,.1,.8,.1),False,F,0)
  r.box((k*24.5,0,9.6),(4.6,2.5,1.9),steel,None,.12);b.box((k*24.5,-1.3,9.6),(3.6,.12,1.2),CREAM,None,.03);words(b,flat(face((k*24.5,-1.37,9.6),X,Z)),'OOPS' if k<0 else 'LTD.',3.,.8,CORAL,0,0,.05,tol=.012)
  for x in (7.4,15.5):lamp.egg((k*x,-.4,9.05),(.3,.3,.36),10,6,'ff5a2e');r.lathe([(.36,0),(.36,.2)],10,NIGHT,at(k*x,-.4,8.72),False,(False,True))
  r.lathe([(.35,-.7),(.75,-.7),(.75,-.55),(.45,-.55),(.45,.55),(.75,.55),(.75,.7),(.35,.7)],14,[RUST,ORANGE,RUST],at(k*9.5,0,9.45)@rot('X',90),False);r.tube([(k*9.5,.4,9.8),(k*7.2,.3,8.7),(k*6.6,.2,8.)],.07,5,'8fa3ab')
 return {'enamel':b,'rusty':r,'lamp':lamp}
def look_up(b,y,z,w=5.6,t='LOOK UP',c=CORAL):
 M=face((0,y,z),X,Z);b.box((0,0,.03),(w+.3,1.75,.16),dark(c,.2),M,.04);quad(b,M,-w/2,w/2,-.72,.72,.12,'fff6e2');words(b,flat(M),t,w-.6,1.05,c,0,0,.2,True,.01)
@piece('DROP 1 • cargo span','09',takes='object')
def barrels():
 """Barrels from the dam: one litre of lake each."""
 b,cd,r=Batch(51),Batch(52),Batch(53);cols=[ORANGE,TEAL,CORAL,YELLOW]
 for x in (-5,-1.7,1.7,5):cd.box((x,0,.2),(.7,3.7,.4),PLANK[int(x)%4],None,.05)
 n=0
 for ys,z in (((-1.2,0.,1.2),.98),((-.6,.6),2.0)):
  for y in ys:
   for i in range(5):
    x=-5.6+2.8*i;c=cols[n%4];n+=1;b.lathe([(.5,-1.32),(.58,-1.25),(.59,-.5),(.62,-.46),(.62,-.38),(.59,-.34),(.59,.34),(.62,.38),(.62,.46),(.59,.5),(.58,1.25),(.5,1.32)],14,[c,c,c,light(c,.3),c,c,c,light(c,.3),c,c,c],at(x,y,z)@rot('Y',90),True)
 for x in (-3.4,3.4):r.tube([(x,1.85,.4),(x,1.7,1.5),(x,.7,2.62),(x,-.7,2.62),(x,-1.7,1.5),(x,-1.85,.4)],.09,6,NIGHT)
 look_up(b,-1.9,1.35);return {'enamel':b,'cedar':cd,'rusty':r}
@piece('DROP 2 • cargo span','09',takes='object')
def bathtub():
 """Somebody at the dam wants their bath back."""
 b,br,w=Batch(61),Batch(62),Batch(63);n=seg(30,10);O=[(4.6,.9,.45),(5.8,1.4,.7),(6.5,1.7,1.4),(6.75,1.82,2.1),(7.05,1.98,2.25),(7.05,1.98,2.42),(6.6,1.75,2.45)]
 sup=lambda c:np.sign(c)*abs(c)**.6;P=[(a*sup(cos(tau*i/n)),c*sup(sin(tau*i/n)),h) for a,c,h in O for i in range(n)];b.add(P,[[r*n+i,r*n+(i+1)%n,r*n+n+(i+1)%n,r*n+n+i] for r in range(6) for i in range(n)],[q for q in ('fff6e2','fff6e2','fff6e2','fff6e2',CREAM,CREAM) for _ in range(n)],True,None,.01);b.add(P[:n],[list(range(n))[::-1]],CREAM,False)
 w.add([(0,0,2.38)]+[(6.6*sup(cos(tau*i/n)),1.75*sup(sin(tau*i/n)),2.36) for i in range(n)],[[0,1+i,1+(i+1)%n] for i in range(n)],RIVER,False,None,0,(0,0,0));q=Random(4)
 for i in range(46):x=q.uniform(-6.2,6.2);k=q.uniform(.22,.5);w.egg((x,q.uniform(-1.4,1.4),2.42+.1*q.random()),(k,k,k*.8),8,5,'f7feff')
 for x in (-4.6,4.6):
  for y in (-1,1):br.tube([(x,y*1.,.75),(x+.3*np.sign(x),y*1.5,.45),(x+.3*np.sign(x),y*1.5,.1)],[.3,.26,.2],8,light(BRASS,.2));br.egg((x+.3*np.sign(x),y*1.58,.16),(.32,.38,.18),9,5,light(BRASS,.2))
 duck(b,at(-4.2,0,2.15)@rot('Z',10)@Matrix.Scale(.8,4),4,'38c4c0',False,20,10);duck(b,at(4.4,.2,2.15)@rot('Z',-22)@Matrix.Scale(.62,4),-6,CORAL,False,34,30);look_up(b,-1.98,1.4,5.8,'BATH TIME',SEA);return {'enamel':b,'brass':br,'jet':w}
@piece('DROP 3 • cargo span','09',takes='object')
def box():
 """The harbour's own way of unloading."""
 b,r=Batch(71),Batch(72);corrugated(b,Matrix.Translation((0,0,1.42)),13.8,3.6,2.6,CORAL);M=face((0,-1.86,1.42),X,Z);quad(b,M,-4.7,4.7,-.98,.98,.05,'fff6e2');words(b,flat(M),'UNLOADING',8.2,1.1,NAVY,0,.18,.14,True,.01);words(b,flat(M),'STAND BACK. OR UNDER.',6.6,.36,CORAL,0,-.66,.1,tol=.015)
 for x in (-5.5,5.5):r.tube([(x,-1.7,2.6),(x*.55,0,3.2)],.07,5,NIGHT);r.tube([(x,1.7,2.6),(x*.55,0,3.2)],.07,5,NIGHT)
 return {'enamel':b,'rusty':r}
