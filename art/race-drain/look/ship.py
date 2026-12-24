"""The back of UNSINKABLE 7: planks, rails, the tower with the captain's funnel, and the two ships before it. Drawn after the cruise ship map, which has the same deck, funnel and bunting.
What stops the cars, 'Ship • deck' and 'Ship • hull', stays as it is. The planks lie 2.5 cm above it."""
from drain_kit import *
import ship_lines as SL
from ship_lines import ship,frame,deck_z,beam,DECK
WOODS=['d8a266','c98f56','e0b27a','cf9a60','ba8049'];NAVY2='1d3f6b';HULL='f6ecd9';END=R.L-R.STERN              # metres from the stern to the finish
def deck_point(l,v,h=0.):q=ship(l,v,float(deck_z(l,v))+h);return q
@piece('Ship • planks')
def planks():
 b=Batch(601);r=Random(5)
 def top(l,v,middle):
  """The boards beside the running track lie as high as the track, which is a hand above the deck."""
  a=R.STERN+l
  if a<R.L+50 and abs(middle)<float(R.width(a)):q=ship(l,v,0);q.z=float(R.surface(a,v))-.02;return q
  return deck_point(l,v,.025)
 def lay(v0,v1,l0,l1,w,long_):
  n=int(round((v1-v0)/w))
  for j in range(n):
   a,c=v0+(v1-v0)*j/n+.025,v0+(v1-v0)*(j+1)/n-.025;l=l0-r.uniform(0,long_)
   while l<l1:
    e=l+long_*r.uniform(.8,1.2);s0,s1=max(l,l0)+.03,min(e,l1)-.03;l=e
    if s1-s0<.3 or max(abs(a),abs(c))<float(R.racing(min(R.STERN+(s0+s1)/2,R.L+50)))-.3 or max(abs(a),abs(c))>float(beam((s0+s1)/2))-1.2:continue
    m=max(1,int(ceil((s1-s0)/3.))) if w<2 else 1;q=np.linspace(s0,s1,m+1);b.add([top(k,v,(a+c)/2) for k in q for v in (a,c)],[[2*i,2*i+1,2*i+3,2*i+2] for i in range(m)][::1],mix(r.choice(WOODS),'f0d9b0',.25*r.random()),False,None,.03)
 lay(-46,46,1,232,1.0,9)
 for s in (-1,1):v=sorted((s*46,s*108));lay(v[0],v[1],1,330,2.4,17)
 lay(-46,46,232,330,2.4,17);return {'timber':b}
def outline(l):return float(beam(l))
@piece('Ship • side')
def side():
 """Portholes, a stripe, and what the painter was told to write."""
 b,br,gl,co=Batch(611),Batch(612),Batch(613),Batch(614)
 F=face(ship(-.12,0,8.),-(ship(0,-1,0)-ship(0,0,0)),Z);F=face(ship(-.12,0,8.),(ship(0,1,0)-ship(0,0,0)).normalized(),Z);T=panel(b,F@at(0,-.8,0),63.5,10.2,.25,NAVY2,GOLD,.22);words(b,flat(T),'UNSINKABLE 7',57,4.9,'fff6e2',0,1.7,.3,True,.01,edge=dark(CORAL,.1));words(b,flat(T),'PLEASE STAY BEHIND THE SHIP',47,1.6,YELLOW,0,-3.2,.12,True,.012)
 for x,t in ((-45,12),(45,-9)):                                          # it has been repaired
  M=F@at(x,.6,.1)@rot('Z',t);b.slab([(-4.6,-2.2),(4.6,-2.4),(4.4,2.3),(-4.7,2.1)],0,.18,'c98f56',M);[br.lathe([(.16,.18),(.12,.3)],6,STEEL,M@at(px,py,0),False,(False,True)) for px in (-4.1,-1.4,1.4,4.0) for py in (-1.7,1.6)];words(b,flat(M),'FIXED' if x<0 else 'ALSO FIXED',6.8,1.5,NAVY,0,0,.24,tol=.012)
 for s in (-1,1):
  LL=np.arange(0,331,3.)
  for l0,l1 in zip(LL,LL[1:]):
   A=[(l0,s*(outline(l0)+.06)),(l1,s*(outline(l1)+.06))]
   for z0,z1,c in ((2.6,3.6,GOLD),(3.6,4.6,NAVY2)):b.add([ship(l,v,z) for z in (z0,z1) for l,v in A],[[0,1,3,2][::s]],c,False,None,.01)
  for i,l in enumerate(np.arange(7,300,7.5)):
   for k,z in enumerate((6.9,9.6)):
    c=ship(l,s*(outline(l)+.05),z);t=(ship(l+.5,s*outline(l+.5),0)-ship(l-.5,s*outline(l-.5),0)).normalized();n=t.cross(Z)*s
    M=face(c,t*s,Z);br.lathe([(.95,0),(.95,.2),(.7,.22),(.66,.05)],14,BRASS,M,False,(False,False));gl.lathe([(.01,.06),(.68,.06)],14,'9fd6e2' if (i*7+k*3)%5 else 'ffd98a',M,False,(False,False))
    if (i*5+k)%17==3:LEVEL[0]=2;duck(b,M@at(0,-.75,-.1)@rot('X',-90)@Matrix.Scale(.62,4),0,CORAL);LEVEL[0]=0
 return {'enamel':b,'brass':br,'lamp':gl}
@piece('Ship • rail')
def rail():
 """White rails with red caps, and the bunting of a party that is still planned."""
 b,cl=Batch(621),Batch(622);cols=[CORAL,NAVY2,YELLOW,TEAL,'fff6e2','ee7aa0']
 def run(pts):
  for z in (.6,1.15):b.tube([p+Z*z for p in pts],.06,5,'fff6e2')
  b.tube([p+Z*1.65 for p in pts],.11,6,CORAL)
  for p in pts:b.box(tuple(p+Z*.8),(.14,.14,1.7),'fff6e2',None,.0)
 for s in (-1,1):
  run([deck_point(l,s*(outline(l)-.7)) for l in np.arange(.8,331,4.)]);run([deck_point(.8,s*v) for v in np.arange(34,64,4.)]);P=[]
  for l in np.arange(4,300,37.):
   p=deck_point(l,s*(outline(l)-1.4));b.tube([p,p+Z*8.5],.13,7,'fff6e2');b.egg(p+Z*8.7,(.3,)*3,8,5,GOLD);P.append(p+Z*8.3)
  for i,(p,q) in enumerate(zip(P,P[1:])):
   L_=[p.lerp(q,t)-Z*(2.2*4*t*(1-t)) for t in np.linspace(0,1,15)];b.tube(L_,.035,4,NAVY)
   for j,(u,v) in enumerate(zip(L_,L_[1:])):m=u.lerp(v,.5);d=(v-u)*.36;tri=[m-d,m+d,m-Z*1.5];cl.add(tri,[[0,1,2]],cols[(i+j)%6],False,None,0);cl.add([k+Z.cross(d).normalized()*.02 for k in tri],[[2,1,0]],cols[(i+j)%6],False,None,0)
 return {'enamel':b,'paint':cl}
@piece('Ship • name and funnels','07',takes='object')
def tower():
 """The deckhouse, and the biggest funnel, who is also the captain."""
 b,br,gl,cl=Batch(631),Batch(632),Batch(633),Batch(634);M=frame(273,0,DECK);W_=lambda c:worn(c,.03,.5,.07)       # +Y to the bow, the front is what the cars see
 fl=[(0,64,26,9.),(9.,56,22,8.),(17.,46,18,7.5)]
 for i,(z,w,d,h) in enumerate(fl):
  b.box((0,d/2+2*i,z+h/2),(w,d,h),W_(HULL),M,.12);b.box((0,d/2+2*i-.3,z+h+.2),(w+2.4,d+2.6,.5),CORAL,M,.08);F=M@face((0,2*i-.02,z+h/2),X,Z);n=int(w/4.4)
  for k in range(n):
   x=(k-(n-1)/2)*4.3
   if i==0 and abs(x)<7:continue
   b.box((x,-.1,.06),(2.6,2.9,.14),NAVY2,F,.04);quad(gl,F,x-1.1,x+1.1,-1.3,1.1,.15,'ffd98a' if (k*5+i)%4==0 else 'a9dbe6')
  R_=[M@V((x,2*i-1.3,z+h+.45)) for x in np.linspace(-w/2-1,w/2+1,int(w/3))];[b.tube([p+Z*q for p in R_],.06,5,'fff6e2') for q in (.7,1.3)];[b.tube([p,p+Z*1.3],.05,4,'fff6e2') for p in R_]
 D=M@face((0,-.05,3.6),X,Z);b.box((0,0,.1),(10.6,7.,.3),GOLD,D,.05);[boards(b,D@at(s*2.45,0,.26),4.6,6.5,4,[CORAL,dark(CORAL,.08)],True,.05,.05) for s in (-1,1)];[br.torus(.55,.09,14,6,BRASS,D@at(s*.7,-.3,.5)) for s in (-1,1)]
 S=M@face((0,1.6,13.2),X,Z);T=panel(b,S,34,4.6,.3,NAVY2,GOLD,.2);words(b,flat(T),'MADE IT. STAY DRY',30,2.6,'fff6e2',0,0,.14,True,.012)
 # the bridge, with its wings
 b.box((0,5,26.),(40,7,3.4),W_(HULL),M,.1);quad(gl,M@face((0,1.48,26.2),X,Z),-19,19,-.8,1.,.03,'a9dbe6');[b.box((x,1.42,26.2),(.3,.16,2.),HULL,M,.02) for x in np.arange(-19,20,3.8)];b.box((0,5,27.9),(42,8.6,.4),CORAL,M,.06)
 C=M@at(0,14,24.);R0=9.                                                  # the captain
 def ringed(z0,z1,c,r=R0):b.lathe([(r,z0),(r,z1)],44,c,C,True,(False,False))
 for z0,z1,c in ((0,5,HULL),(5,6,GOLD),(6,16.5,HULL),(16.5,17.3,GOLD),(17.3,19.,CORAL),(19.,20.,HULL)):ringed(z0,z1,c)
 b.lathe([(R0,20.),(R0+.55,20.2),(R0+.6,23.4),(R0+.2,23.6)],44,[NAVY2]*3,C,True,(False,False));b.lathe([(R0+.65,20.4),(R0+.72,20.9),(R0+.65,21.2)],44,GOLD,C,False,(False,False))
 b.lathe([(R0+.2,23.6),(R0+3.2,25.4),(R0+3.3,26.5),(R0+1.2,27.4),(5.2,27.8),(4.6,26.6)],44,['fffaf0']*3+['f1e8d8','42525c'],C,True,(False,False))
 us=np.linspace(-1.25,1.25,15);P=[C@V(((R0+.55+e*(1.-abs(u)/1.25*.45)*3.9)*sin(u),-(R0+.55+e*(1.-abs(u)/1.25*.45)*3.9)*cos(u),20.5-.9*e)) for e in (0,.5,1) for u in us];n=len(us);[b.add([p-Z*h for p in P],[[j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i][::d] for j in range(2) for i in range(n-1)],NAVY,True,None,.0) for h,d in ((0,-1),(.25,1))]
 bend=lambda w:lambda u,v,d=0.:C@V(((R0+d)*sin(u/R0),-(R0+d)*cos(u/R0),w+v))
 b.sheet(bend(11.2),np.linspace(-9.6,9.6,25),[-4.6,4.6],HULL);words(b,bend(14.9),'DAYS SINCE WE SANK',17.5,1.5,NAVY2,0,0,.1,True,.012);[b.add([bend(10.4)(u,v,.09) for v in (-3.,3.) for u in np.linspace(-2.7,2.7,7)],[[i,i+1,8+i,7+i] for i in range(6)],NAVY2,False,None,0)];words(b,bend(10.4),'0',3.4,4.7,'fff6e2',0,0,.22,True,.01);words(b,bend(10.4),'SO FAR',5.,1.2,CORAL,-6.6,0,.1,tol=.015);words(b,bend(10.4),'SO GOOD',5.6,1.2,CORAL,6.7,0,.1,tol=.015)
 E=C@face((0,-R0-.62,22.2),X,Z);b.lathe([(1.35,0),(1.35,.18),(1.1,.22)],20,GOLD,E,False,(False,True));b.tube([E@V((0,-.8,.3)),E@V((0,.75,.3))],.12,6,NAVY2);b.tube([E@V((-.6,-.35,.3)),E@V((0,-.85,.3)),E@V((.6,-.35,.3))],.12,6,NAVY2)
 for x in (-20,20):
  Q=M@at(x,15,17.2);b.lathe([(3.6,0),(3.6,9),(3.6,11),(3.6,12.6),(3.6,15.5),(3.9,15.6),(3.9,16.4),(3.1,16.5),(2.9,15.)],28,[HULL,NAVY2,GOLD,CORAL,HULL,NAVY,NAVY,'2a3a44'],Q,True,(False,False))
 for i,(x,y,z,s) in enumerate(((0,14,53,4.2),(2.5,17,58,5.),(6,21,64,6.1),(12,25,70,5.2),(18,30,75,4.),(-20,15,36.5,2.1),(-18.6,17,40,2.8),(-16,20,44,2.3),(20,15,36.5,2.1),(21.6,17,40,2.6))):cl.egg((x,y,z),(s,s*.95,s*.8),16,9,'fdfcf6',M);cl.egg((x+s*.6,y+s*.2,z-s*.2),(s*.6,s*.6,s*.5),11,6,'f4f5f0',M)
 cols=[CORAL,NAVY2,YELLOW,TEAL,'fff6e2','ee7aa0']
 for s in (-1,1):                                                       # bunting from the cap to the masts
  for l,v in ((236,30),(262,48)):
   q=frame(l,s*v);g=q@V((0,0,9));b.tube([q@V((0,0,0)),g],.16,7,'fff6e2');b.egg(g,(.35,)*3,8,5,GOLD);p=C@V((s*(R0+2.8),-3,25.));L_=[p.lerp(g,t)-Z*(4.5*4*t*(1-t)) for t in np.linspace(0,1,24)];b.tube(L_,.05,4,NAVY)
   for j,(u,w) in enumerate(zip(L_,L_[1:])):m=u.lerp(w,.5);d=(w-u)*.36;tri=[m-d,m+d,m-Z*2.];o=Z.cross(d).normalized()*.03;cl.add(tri,[[0,1,2]],cols[j%6],False,None,0);cl.add([k+o for k in tri],[[2,1,0]],cols[j%6],False,None,0)
 return {'enamel':b,'brass':br,'lamp':gl,'paint':cl}
@piece('Ship • lifeboat',frames=[frame(l,s*(float(beam(l))-3.4),None,0) for l in (58,112,166,220) for s in (-1,1)])
def lifeboat():
 """One boat for every four hundred passengers. The first ones have moved in."""
 b,r=Batch(641),Batch(642);BT=theirs('../map-dam/pieces/boat-house/build.py','boat_house');LEVEL[0]=1;K=at(0,0,2.7);BT.rowboat(b,K,9.2,3.3,1.7,ORANGE,light(WOOD,.1));LEVEL[0]=0
 for y in (-3.4,3.4):
  for s in (-1,1):r.box((s*1.0,y,1.45),(.35,.5,2.9),'fff6e2',None,.04)
  r.box((0,y,2.6),(2.6,.6,.3),'fff6e2',None,.04);r.tube([(1.9,y,0),(1.9,y,4.6),(1.5,y,5.6),(.5,y,6.1),(0,y,5.9)],.17,7,NAVY2);r.tube([(0,y,5.9),(0,y,4.2)],.05,4,NIGHT)
 us=np.linspace(0,1,9);b.sheet(lambda u,v:V((1.7*cos(pi*u),v,4.45+.75*sin(pi*u))),us,np.linspace(-3.6,3.6,8),'fff6e2');b.tube([(0,-3.7,5.25),(0,3.7,5.25)],.07,5,CORAL)
 LEVEL[0]=2;duck(b,at(0,-4.0,3.6)@Matrix.Scale(.7,4),0,NAVY,False,10,20);LEVEL[0]=0;return {'enamel':b,'rusty':r}
@piece('Ship • sunbathers',frames=[frame(l,s*v,None,t) for l,s,v,t in ((62,-1,45,80),(88,1,43,-95),(118,-1,44,100),(146,1,45,-80),(176,-1,43,75),(206,1,44,-100))])
def sunbathers():
 """Deck chairs, a parasol, and guests who paid for sun."""
 b,cl=Batch(651),Batch(652);ST=[(CORAL,'fff6e2'),(NAVY2,'fff6e2'),(TEAL,'fff6e2')]
 for i,x in enumerate((-4.2,0,4.2)):
  c0,c1=ST[i]
  for s in (-1,1):b.tube([(x+s*.95,-1.9,.55),(x+s*.95,.6,.55),(x+s*.95,2.2,1.6)],.08,6,light(WOOD,.2));[b.tube([(x+s*.95,y,.6),(x+s*.95,y,-.05)],.08,5,light(WOOD,.2)) for y in (-1.6,.5)]
  pr=[(-1.9,.6),(-.6,.6),(.6,.6),(1.4,1.13),(2.2,1.66)]
  for k in range(6):x0=x-.92+k*.307;cl.add([V((q,y,z+.04)) for y,z in pr for q in (x0,x0+.307)],[[2*j,2*j+1,2*j+3,2*j+2] for j in range(4)],(c0,c1)[k%2],False,None,.02)
  if i!=1:LEVEL[0]=2;duck(b,at(x,.1,.75)@rot('X',-32)@Matrix.Scale(.72,4),0,None if i else YELLOW,False,0,24);LEVEL[0]=0
 b.tube([(1.9,1.2,0),(2.1,1.2,5.)],.1,6,'fff6e2');Q=at(2.1,1.2,5.)@rot('Y',7)
 for k in range(12):a0,a1=tau*k/12,tau*(k+1)/12;P=[(0,0,0)]+[(r_*cos(a),r_*sin(a),z) for r_,z in ((1.7,-.35),(3.1,-1.1)) for a in (a0,a1)];F=[[0,1,2],[1,3,4,2]];b.add(P,F,(CORAL,'fff6e2')[k%2],False,Q,.02);b.add([(x_,y_,z_-.03) for x_,y_,z_ in P],[f[::-1] for f in F],dark((CORAL,'fff6e2')[k%2],.15),False,Q,.02)
 b.egg(Q@V((0,0,.12)),(.16,)*3,7,4,GOLD);b.egg((-2.1,-2.6,.75),(.75,)*3,14,9,lambda p:(CORAL,'fff6e2',TEAL,'fff6e2')[int((atan2(p[1]+2.6,p[0]+2.1)+pi)/tau*8)%4])
 return {'enamel':b,'paint':cl}
@piece('Ship • pool',frames=[frame(150,-31,None,0)])
def pool_():
 """Painted on, because the last real one leaked. Flat, so that nothing stops you."""
 b=Batch(661);E=lambda r,h,sx=9.,sy=17.:[(sx*r*cos(tau*k/40),sy*r*sin(tau*k/40),h) for k in range(40)]
 for r0,r1,c,h in ((.93,1.,CORAL,.06),(.86,.93,'fff6e2',.06),(0.,.86,'4fbfd0',.06)):
  if r0:b.add(E(r1,h)+E(r0,h),[[k,(k+1)%40,40+(k+1)%40,40+k] for k in range(40)],c,False,None,.01)
  else:b.add(E(r1,h),[list(range(40))],c,False,None,.01)
 for k in range(9):y=-11+2.75*k;b.tube([(x,y+.35*sin(x*1.4+k),.07) for x in np.linspace(-5.4+abs(k-4)*.4,5.4-abs(k-4)*.4,12)],[.0]+[.09]*10+[.0],4,'9fe2ea')
 T=lambda u,v,d:V((u,v,.09+d));words(b,T,'POOL CLOSED',12.,2.,NAVY2,0,2.,.0,tol=.015);words(b,T,'TOO WET',7.,1.6,CORAL,0,-1.4,.0,tol=.015);return {'enamel':b}

# ---- Numbers 5 and 6. They are not gone, they are upright
def sunk(n,hull,seed):
 def f():
  b,br=Batch(670+seed),Batch(680+seed);T=np.linspace(0,1,17);H=16.;L_=62.;w=lambda t:11.*(1-t**2.6)+.15;P=[]
  prof=((-1.,H),(-1.,H*.62),(-.96,H*.35),(-.62,0.),(.62,0.),(.96,H*.35),(1.,H*.62),(1.,H));C=[NAVY2,'fff6e2' if seed%2 else HULL,'a83a2c','8b3a30','a83a2c',hull,NAVY2]
  for t in T:P+=[V((x*w(t),L_*t+3.2*(z/H)*t**3,z+(H-z)*0+2.2*t**3*(z/H))) for x,z in prof]
  m=len(prof);b.add(P,[[i*m+j,i*m+j+1,i*m+m+j+1,i*m+m+j] for i in range(16) for j in range(m-1)],[C[j] for i in range(16) for j in range(m-1)],False,None,.03,V((0,L_*.4,H/2)))
  deck=[P[i*m+7] for i in range(17)]+[P[i*m] for i in range(17)];b.add([p-Z*.5 for p in deck],[[i,i+1,17+i+1,17+i] for i in range(16)],worn('c98f56',0,.6,.2),False,None,.04,V((0,L_*.4,H/2)));b.add([V((x*w(0),0,z)) for x,z in prof],[list(range(m))],NIGHT,False,None,0,V((0,30,8)))
  for s in (-1,1):
   for k in range(9):
    t=.04+.082*k;c=V((s*(w(t)+.03),L_*t+.6,H*.52));d=V((s*(w(t+.02)-w(t-.02)),L_*.04,0)).normalized();F=face(c,d*s,Z);br.lathe([(.85,0),(.85,.18),(.6,.2)],12,BRASS,F,False,(False,False));b.lathe([(.01,.1),(.62,.1)],12,'213846',F,False,(False,False))
   t=.52;c=V((s*(w(t)+.12),L_*t,H*.81));d=V((s*(w(t+.05)-w(t-.05)),L_*.1,0)).normalized();words(b,flat(face(c,d*s,Z)),'UNSINKABLE %d'%n,26,2.9,'fff6e2',0,0,.25,True,.02)
   A=V((s*(w(.86)+.2),L_*.86,H*.6));br.tube([A,A-Z*2.6+V((0,-.3,0))],.3,6,NIGHT);br.tube([A+V((0,-1.4,-2.)),A+V((0,-.3,-2.9)),A+V((0,1.2,-2.))],.3,6,NIGHT)
  for z,d,wd in ((H+2.,14,13),(H+5.5,10,10)):b.box((0,8+(z-H),z),(wd,d,3.8),worn(HULL,.1,.5,.1),None,.1);[b.box((x,8+(z-H)+d/2+.03,z+.3),(1.2,.1,1.3),'213846',None,.03) for x in np.arange(-wd/2+1.4,wd/2-1,2.2)]
  b.lathe([(2.6,0),(2.6,5),(2.6,6.4),(2.6,9)],20,[CORAL,'fff6e2',CORAL],at(0,9,H+7.),True,(False,True))
  b.tube([(0,L_*.9,H+1.),(0,L_*.9,H+7.)],.2,6,'fff6e2');cloth(b,lambda u,v:V((.1,L_*.9-u*4.6,H+6.9-v*2.6+.3*sin(u*6))),6,2,lambda u,v:CORAL if (u<.35)==(v<.5) else 'fff6e2');return {'enamel':b,'brass':br}
 return f
def out_at_sea(l,v,tilt,turn):return frame(l,v,-24,turn)@rot('X',tilt)
piece('Sunken • UNSINKABLE 6',frames=[out_at_sea(170,-250,58,60)])(sunk(6,CORAL,1));piece('Sunken • UNSINKABLE 5',frames=[out_at_sea(330,240,49,-120)])(sunk(5,'fff6e2',2))
