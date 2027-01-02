"""What you drive on, and what shows the way: the dry roads, the ramps, both shortcuts, posts, buoys, flags and signs.
The game drives on a surface of its own that nobody sees, so all of this is only to look at. It keeps the plain road's shape to the centimetre."""
from drain_kit import *
import ship_lines as SL
KINDS['road']=('Compressed sand • track',.55,.9,0,.02)
def dry(a0,a1,name,look,slabs=False,lines=()):
 a=np.linspace(a0,a1,ceil((a1-a0)/.65)+1);P=[];F=[];C=[];r=np.asarray(R.racing(a));wide=np.maximum(np.asarray(R.width(a)),r+.5)
 def strip(u0,u1,n,col,lift=0.):
  k=len(P) and sum(len(p) for p in P);t=np.linspace(0,1,n)[None];u=u0[:,None]*(1-t)+u1[:,None]*t;A=a[:,None]+0*u;x,y,z=R.cross(A,u);P.append(np.stack([x,y,z+lift],-1).reshape(-1,3));F.append(grid(*z.shape)+k);C.append(col(A,u,x,y).reshape(-1,3))
 strip(-r+.95,r-.95,34 if not slabs else 14,lambda A,u,x,y:look(A,u,x,y) if not slabs else np.broadcast_to(rgb('858a86'),(*A.shape,3)),-.03 if slabs else 0)
 if slabs:                                                               # stones with a joint around each
  n=6;q0=ceil(a0/4.6)
  for j in range(int(a0/4.6),int(a1/4.6)+1):
   b0,b1=max(a0,j*4.6+.05),min(a1,j*4.6+4.55)
   if b1-b0<.3:continue
   A=np.linspace(b0,b1,6)[:,None]
   for i in range(n):
    rr=np.asarray(R.racing(A))-.95;U=rr*(-1+2*(i+np.linspace(.012,.988,5)[None])/n);x,y,z=R.cross(A+0*U,U);k=sum(len(p) for p in P);P.append(np.stack([x,y,z],-1).reshape(-1,3));F.append(grid(*z.shape)+k);C.append(look(A+0*U,U,x,y,sin(j*12.9+i*78.2)*.5+.5).reshape(-1,3))
 for u,w,on_,every,c in lines:                                           # painted lines
  for b0 in (np.arange(a0,a1,every) if every else [a0]):
   b1=min(a1,b0+on_) if every else a1
   if b1-b0<.5:continue
   A=np.linspace(b0,b1,max(2,int((b1-b0)/.65)+1))[:,None];x,y,z=R.cross(A+0*A,A*0+np.array([[u-w,u+w]]));k=sum(len(p) for p in P);P.append(np.stack([x,y,z+.014],-1).reshape(-1,3));F.append(grid(*z.shape)+k);C.append(np.broadcast_to(rgb(c),(*z.shape,3)).reshape(-1,3))
 def kerb(A,u,x,y):k=(np.floor(A/2.6)%2==0)[...,None];return np.where(k,rgb(CORAL),rgb('fff3dc'))
 for s in (-1,1):
  e=[s*(r-.95),s*(r+.05)] if s>0 else [s*(r+.05),s*(r-.95)];strip(e[0],e[1],2,kerb,.012)
  if lines and not slabs:continue                                        # on the ship the planks begin right beside the kerb
  e=[s*(r+.05),s*wide] if s>0 else [s*wide,s*(r+.05)];strip(e[0],e[1],12,lambda A,u,x,y:side(A,u,x,y))
 return lambda:sheet(name,np.vstack(P),np.vstack(F),np.vstack(C),'road')
def side(A,u,x,y):
 q=cloud(x,y,6,13);h=ease(1480,1500,A);c=paints('cba56c',('dcbb80',.6*ease(0,1.1,q)),('a98458',.5*ease(.3,1.2,-q)),('e6cb96',h*.9));return np.where((A>R.STERN)[...,None],rgb('d8a86a'),c)
def earth(A,u,x,y):
 """A dry dam road: warm earth, two tracks, dark where the first water has crept over it."""
 q,f=cloud(x,y,11,12),cloud(x,y,3.4,14);c=paints('d9a977',('eec793',.7*ease(-.2,1.1,q+.3*f)),('b98659',.5*ease(.4,1.3,-q+.3*f)),('a87850',.45*np.maximum(ease(1.3,.3,abs(u-3.1+.3*q)),ease(1.3,.3,abs(u+3.1+.3*q)))));return paints('ffffff',('6d7d78',0*A))*0+c+(.7*ease(.9,1.5,cloud(x,y,14,21)+.3*f))[...,None]*(rgb('7f8f86')-c)
def quay(A,u,x,y,tone):
 """Harbour stones, warm and worn."""
 q,f=cloud(x,y,13,12),cloud(x,y,3.4,14);return paints('b9b6a6',('d2ccb8',tone+0*A),('8f9790',.45*ease(.2,1.3,q+.3*f)),('6f7d80',.5*ease(1.1,1.7,cloud(x,y,9,21)+.3*f)))
def track(A,u,x,y):
 """The red running track that leads over the ship's deck."""
 return paints('d8503f',('e2664f',.6*ease(-.3,1.,cloud(x,y,9,12))))
for k,(a0,a1) in enumerate(R.sand):
 if not(R.FLOOD[0]-.1<=a0 and a1<=R.FLOOD[1]):n='Packed sand • %04d'%max(a0,0);piece(n,'02')(dry(a0,a1,n,earth) if a0<300 else dry(a0,a1,n,quay,True,[(0,.24,5.2,9.2,YELLOW)]) if a1<R.J[3] else dry(a0,a1,n,track,False,[(u,.09,4 if u%3.4>.1 or not u else 0,7 if u%3.4>.1 or not u else 0,'fff3dc') for u in (-6.8,-3.4,0,3.4,6.8)]))

# ---- The four ramps: planks, with a gold arrow for each jump that lies behind you
def ramp_at(i,a,u,h=0.):x,y,_=R.cross(a,u);return V((float(x),float(y),float(R.ramp_z(i,a,u))+h))
def ramp(i):
 def f():
  p=R.J[i];b=Batch(41+i);rows=np.linspace(p-20,p,41);U=np.linspace(-15,15,31);r=Random(8+i)
  for j,(a0,a1) in enumerate(zip(rows,rows[1:])):
   if j%2==0:seams=sorted(r.sample(range(5,26),2));tone=[mix(r.choice(PLANK),'8f7a62' if i not in (1,2) else '6f7f78',r.uniform(0,.2)) for _ in range(3)]
   for u0,u1 in zip(U,U[1:]):u=(u0+u1)/2;b.add([ramp_at(i,a0,u0),ramp_at(i,a0,u1),ramp_at(i,a1,u1),ramp_at(i,a1,u0)],[[0,1,2,3]],tone[sum(u+15>=s for s in seams)] if abs(u)<13.9 else (ORANGE,CREAM)[int((a0-p+20.01)//2)%2],False,None,.03)
  return {'timber':b}
 return f
def ramp_trim(i):
 def f():
  p=R.J[i];b,r=Batch(51+i),Batch(61+i)
  for k,a in enumerate((p-18.2,p-12.2,p-6.2)):
   w=6.+1.5*k
   for s in (-1,1):
    us=np.linspace(0,w,11)
    for v0,v1,c,h in ((0,2.5,CREAM,.028),(.3,2.2,CORAL if k==2 else GOLD,.036)):P=[ramp_at(i,min(a+3.4-u*.5+v,p-.02),s*u,h) for v in (v0,v1) for u in us];n=len(us);b.add(P,[[q,q+1,n+q+1,n+q][::s] for q in range(n-1)],worn(c,0,1.,.12),False,None,0)
  for j in range(20):a=p-20+j;us=np.linspace(-13.9,13.9,15);P=[ramp_at(i,a+d,u,.014) for d in (-.04,.04) for u in us];b.add(P,[[q,q+1,16+q,15+q] for q in range(14)],'5e4634',False,None,0)
  r.tube([ramp_at(i,p-.02,u,-.1) for u in np.linspace(-15,15,16)],.13,6,STEEL,None,False)
  for u,a,t in ((-9.4,p-9.5,12),(7.8,p-15.5,-9)):n=(ramp_at(i,a,u+1)-ramp_at(i,a,u)).cross(ramp_at(i,a+1,u)-ramp_at(i,a,u)).normalized();M=Matrix.Translation(ramp_at(i,a,u,.02))@n.to_track_quat('Z','Y').to_matrix().to_4x4()@rot('Z',t);r.box((0,0,.02),(2.3,1.5,.05),worn(STEEL,.4,.6,.14),M,.015)
  return {'enamel':b,'rusty':r}
 return f
def shoulder_of(i):
 """Earth, or the harbour's stones, beside the first and the last ramp."""
 def f():
  p=R.J[i];b=Batch(71+i);rows=np.linspace(p-20,p,21);c0,c1=(('cba56c','a98458') if i==0 else ('d9cba4','b9b6a6'))
  for s in (-1,1):
   U=s*np.linspace(15,27,9);n=len(U);P=[ramp_at(i,a,u) for a in rows for u in U];b.add(P,[[j*n+k,j*n+k+1,j*n+n+k+1,j*n+n+k][::s] for j in range(20) for k in range(n-1)],lambda q:mix(c0,c1,noise3(q,.5)),True,None,.0)
  return {'road':b}
 return f
for i in range(4):
 piece('Kick %d • deck'%(i+1),'02')(ramp(i));piece('Kick %d • trim'%(i+1))(ramp_trim(i))
 if i in (0,3):piece('Runout %d • sand'%(i+1),'02')(shoulder_of(i))

# ---- Shortcut 1: a piece of the old highway that stands above the flood
def sh(i,l,u,h=0.):x,y,z=R.short(i,float(l),float(u));return V((float(x),float(y),float(z)+h))
D0,D1=R.cutlen(0),R.cutlen(1)
@piece('Carpool Lane • boardwalk','02')
def asphalt():
 b,co=Batch(81),Batch(82);L_=np.linspace(0,D0,int(D0/.75)+1);r=Random(3)
 for a,c in zip(L_,L_[1:]):
  w0,w1=(float(R.shortcut_width(0,k)) for k in (a,c));slab=int(a//9);T=[-1,-1+.7/w0,-1+1.1/w0,-.5,-.026,.026,.5,1-1.1/w0,1-.7/w0,1]
  for j,(t0,t1) in enumerate(zip(T,T[1:])):
   m=(a+c)/2;col=((ORANGE,CREAM)[int(m/2)%2] if j in (0,8) else mix('59646c','6d787e',.5+.5*sin(slab*2.4)+0) if j in (1,7) else 'fff3dc' if j==4 and m%6<3.4 else mix(mix('4d5961','69757b',.5+.5*sin(slab*4.1)),'3c464d',.8 if a%9<.7 else 0))
   b.add([sh(0,l,t*w) for l,t,w in ((a,t0,w0),(a,t1,w0),(c,t1,w1),(c,t0,w1))],[[0,1,2,3]],col,False,None,.03)
 for a,c in zip(L_[::2],L_[2::2]):                                        # the thickness of the bridge
  if a<26 or c>D0-26:continue
  for s in (-1,1):
   w0,w1=(float(R.shortcut_width(0,k))+.05 for k in (a,c));P=[sh(0,a,s*w0,.0),sh(0,c,s*w1,.0),sh(0,c,s*w1,-1.1),sh(0,a,s*w0,-1.1),sh(0,c,s*(w1-2.2),-1.75),sh(0,a,s*(w0-2.2),-1.75)];co.add(P,[[0,1,2,3][::s],[3,2,4,5][::s]],worn('a9b2b0',.12,.6,.12),False,None,0)
  w0,w1=(float(R.shortcut_width(0,k))-2.15 for k in (a,c));co.add([sh(0,a,-w0,-1.75),sh(0,a,w0,-1.75),sh(0,c,w1,-1.75),sh(0,c,-w1,-1.75)],[[3,2,1,0]],'7f8b8e',False,None,.02)
 return {'timber':b,'concrete':co}
_near=np.arange(R.cuts[0][0]-10,R.cuts[0][1]+10,1.);_nx,_ny,_=R.line(_near);_nr=np.asarray(R.racing(_near))
def off_road(p):return float((np.hypot(_nx-p.x,_ny-p.y)-_nr).min())>.5
@piece('Carpool Lane • rails')
def rails():
 """Crash barriers that have crashed before, reflectors, and seaweed that the flood hung up to dry."""
 b,r,lv=Batch(83),Batch(84),Batch(85)
 for k in (-1,1):
  q=Random(k+5);ls=np.arange(22,D0-19,3.);bend=lambda l:.28*sin(l*.21+k)*max(0,sin(l*.05+k*2))
  line_=[sh(0,l,k*(float(R.shortcut_width(0,l))+.42+bend(l))) for l in ls];line_=[p for p in line_ if off_road(p)]      # not where the road below comes close
  for z,c in ((.52,'dfe6e4'),(.78,'c3cdcc')):b.tube([p+Z*z for p in line_],.15,6,worn(c,.35,.8,.12))
  for i,p in enumerate(line_):
   r.box(tuple(p+Z*.3),(.16,.16,1.15),worn(STEEL,.4,1.,.1),None,.02)
   if i%3==0:b.box(tuple(p+Z*1.0),(.3,.3,.14),CORAL if k<0 else YELLOW,None,.03)
   if q.random()<.32:weed(lv,p+Z*.72+V((0,0,.05)),(k*sin(R.line(R.cuts[0][0])[2]),-k*cos(R.line(R.cuts[0][0])[2]),0),3,.8,i)
 return {'enamel':b,'rusty':r,'leaves':lv}
t0=degrees(float(R.line(R.cuts[0][0])[2]))-90;t1=degrees(float(R.line(R.cuts[1][0])[2]))-90
def road_sign(b,M,w,h,title,sub,c,arrow=None,c2=YELLOW):
 b.box((0,0,-.1),(w,h,.24),dark(c,.15),M,.06);T=panel(b,M,w,h,.16,c,'fff6e2',.1);words(b,flat(T),title,w-1.1,h*(.42 if sub else .6),'fff6e2',0,h*(.16 if sub else 0),.07,True,.012)
 if sub:words(b,flat(T),sub,w-1.3,h*.2,c2,0,-h*.27,.05,tol=.018)
@piece('Carpool Lane • gantry',frames=[Matrix.Translation(sh(0,D0/2-22,0))@rot('Z',t0)])
def gantry():
 """Signs over the old highway. Everything on them was true yesterday."""
 b,r,lamp=Batch(86),Batch(87),Batch(88)
 for s in (-1,1):r.box((s*13.4,0,3.),(.7,.7,16.),worn('c3cdcc',.25,.6,.1),None,.06)
 for z in (9.4,10.6):r.box((0,0,z),(27.6,.4,.4),worn('c3cdcc',.25,.6,.1),None,.04)
 for i in range(9):r.tube([(-13.2+3.3*i,0,9.4),(-11.55+3.3*i,0,10.6),(-9.9+3.3*i,0,9.4)][:3 if i<8 else 2],.09,5,'aebabb')
 G='1f7f5a'
 for x,w,t,u in ((-6.9,11.6,'SEA  1 KM','DOWNHILL ALL THE WAY'),(6.6,11.2,'POOLS ONLY','2 OR MORE DUCKS')):
  M=face((x,-.34,9.7),X,Z);road_sign(b,M,w,3.6,t,u,G)
  for e in (-.4,.4):lamp.egg((x+e*w,-.75,11.9),(.18,.18,.14),7,4,'ffe9b0');r.tube([(x+e*w,-.2,11.6),(x+e*w,-.75,12.05)],.06,5,NIGHT)
 duck(b,at(3.6,-.1,11.0)@rot('Z',12)@Matrix.Scale(.8,4),0,None,False,0,20);duck(b,at(9.6,-.1,11.0)@rot('Z',-14)@Matrix.Scale(.62,4),0,CORAL,False,24,10)
 K=face((0,.24,9.9),-X,Z);b.box((0,.1,9.9),(13,.2,2.4),dark(G,.2),None,.05);words(b,flat(K),'THE LAKE  0 KM',11.4,1.4,'fff6e2',0,0,.06,tol=.012);return {'enamel':b,'rusty':r,'lamp':lamp}
# ---- Shortcut 2: the tops of containers
@piece('Express Shipping • boardwalk','02')
def lids():
 b=Batch(91);cols=[CORAL,TEAL,YELLOW,'d9d3c0',STEEL,ORANGE];L_=np.unique(np.r_[np.arange(0,D1,.61),D1])
 for a,c in zip(L_,L_[1:]):
  w0,w1=(float(R.shortcut_width(1,k)) for k in (a,c));m=(a+c)/2;box=int(m//12.2);T=np.r_[-1,-1+.8/w0,np.linspace(-1+.8/w0,1-.8/w0,5)[1:-1],1-.8/w0,1]
  for j,(t0_,t1_) in enumerate(zip(T,T[1:])):
   if j in (0,len(T)-2):col=(YELLOW,NIGHT)[int(m/1.22)%2]
   else:k=(box*5+(j-1)*2)%6;col=rgb(cols[k])*(1.0 if int(a/.61+.5)%2 else .88);col=mix(col,NIGHT,.75) if m%12.2<.45 else col
   b.add([sh(1,l,t*w) for l,t,w in ((a,t0_,w0),(a,t1_,w0),(c,t1_,w1),(c,t0_,w1))],[[0,1,2,3]],col,False,None,.03)
 for a in np.arange(51,D1-51,18.3):                                       # arrows, so nobody stops to think. None at the two ends, where the roofs fan out and would bend them
  for v0,v1,c,h in ((-.25,1.75,NIGHT,.045),(0,1.5,'fff6e2',.065)):       # short pieces, so that they follow every hop of the longer track and no roof comes through
   for s in (-1,1):us=np.linspace(0,3.6,7);vs=np.linspace(v0,v1,5);P=[sh(1,a+3-.8*u+v,s*u,h) for v in vs for u in us];b.add(P,[[r*7+k,r*7+k+1,r*7+8+k,r*7+7+k][::s] for r in range(4) for k in range(6)],c,False,None,0)
 return {'enamel':b}

# ---- Posts, buoys, flags
@piece('PASS_Post','08',takes='mesh')
def post():b=Batch(101);b.lathe([(.16,-.5),(.16,.2),(.145,.24),(.145,.62),(.145,.95),(.145,1.2),(.17,1.22),(.1,1.38)],10,[NAVY,NAVY,'fff3dc',CORAL,'fff3dc','fff3dc',GOLD],None,False,(False,True));return {'paint':b}
@piece('PASS_Buoy','08',takes='mesh')
def buoy():
 """A fat little buoy with a lamp, leaning into the current."""
 b,lamp=Batch(102),Batch(103);M=rot('X',-9);b.lathe([(.34,-.42),(.62,-.2),(.7,.05),(.66,.22),(.4,.42),(.3,.8),(.21,1.15),(.17,1.2),(.17,1.3)],12,[NAVY,CORAL,CORAL,CORAL,'fff3dc',CORAL,NAVY,NAVY],M,True,(False,True));lamp.egg((0,0,1.42),(.15,.15,.17),8,5,'ffd35a',M);return {'enamel':b,'lamp':lamp}
@piece('Sail 0','08',takes='mesh')
def flag():
 b,br=Batch(104),Batch(105);br.tube([(0,0,-.4),(0,0,6.3)],[.11,.07],7,'fff3dc');br.egg((0,0,6.4),(.17,)*3,8,5,GOLD);cloth(b,lambda u,v:V((.06+u*2.6,.20*sin(u*5.5+v)*u,6.15-v*(2.3-.9*u)-.35*u)),6,4,lambda u,v:CORAL if u<.72 and not .36<v<.64 else 'fff3dc' if u<.72 else GOLD);return {'enamel':b,'brass':br}
def line(name,p,near):
 def f():
  b=Batch(106);w=.85
  for i in range(24):     # the road is a little round, so the dark squares follow it as well
   for j in range(2):u=-10.2+i*w;b.add([on(p+j+x,u+y,.045) for x,y in ((0,0),(0,w),(1,w),(1,0))],[[0,1,2,3]],NAVY if (i+j)%2 else 'fff6e2',False,None,0)
  return {'enamel':b}
 piece(name)(f)
line('Line • START',0.,1);line('Line • FINISH',R.L,1)

# ---- Signs beside the road. Each has something on top
def board(n,p,u,turn,w,h,title,sub,c,top=None,arrow=0,low=True):
 """A wooden sign on two legs. arrow: which way it points, -1 left, 1 right."""
 q=on(p,u);z=max(q.z,float(ht(q.x,q.y)));M=Matrix.Translation((q.x,q.y,z))@rot('Z',degrees(yaw(p))+turn)
 def f():
  b,cd,br,st=Batch(n+200),Batch(n+300),Batch(n+400),Batch(n+500);up=3.1+h/2
  for s in (-1,1):cd.box((s*w*.36,.32,up/2-1.2),(.44,.38,up+2.4),worn(WOOD,0,1.,.2),None,.05);st.box((s*w*.36,.32,.05),(1.,.95,.7),GRANITE_,None,.12)
  F=face((0,-.02,up),X,Z);cd.box((0,.1,up),(w,.26,h),worn(WOOD,0,1.,.15),None,.05);T=panel(b,F,w,h,.16,c,'fff6e2',.13);k=1.9 if arrow else 0
  words(b,flat(T),title,w-1.1-k,h*(.40 if sub else .56),'fff6e2',-arrow*k/2,h*(.15 if sub else 0),.1,True,.012)
  if sub:words(b,flat(T),sub,w-1.3-k,h*.19,YELLOW,-arrow*k/2,-h*.26,.05,tol=.018)
  if arrow:x=arrow*(w/2-1.35);A=[(-.8,.3),(.1,.3),(.1,.85),(1.,0),(.1,-.85),(.1,-.3),(-.8,-.3)];b.slab([(x+arrow*a,v) for a,v in A][::-arrow],-.02,.1,GOLD,T)
  if top:top(b,br,cd,at(0,.05,up+h/2))
  return {'enamel':b,'cedar':cd,'brass':br,'stone':st}
 name='Course sign'+('.%03d'%n if n else '');PIECES[name]=dict(make=f,coll='08',frames=[M],takes='',solid=0)
GRANITE_='9aa7ab'
def pool_top(b,br,cd,M):
 b.lathe([(1.5,.25),(1.75,.35),(1.8,.9),(1.65,.95),(1.6,.8)],24,[CORAL,'fff6e2',CORAL,'fff6e2'],M@at(-1.6,0,0),False);b.lathe([(.01,.78),(1.62,.78)],24,'4fc6d6',M@at(-1.6,0,0),False,(False,False));duck(b,M@at(-1.7,0,.6)@rot('Z',14)@Matrix.Scale(.72,4),0,None,False,12,30);b.lathe([(.01,0),(.7,.05),(1.5,-.35)][::-1],16,[CORAL,'fff6e2'],M@at(2.2,.1,2.6)@rot('Y',14),False,(False,False));br.tube([M@V((2.0,.1,0)),M@V((2.25,.1,2.6))],.08,6,CREAM)
def box_top(b,br,cd,M):
 corrugated(b,M@at(-2.1,.1,.72)@rot('Z',6),3.2,1.5,1.35,TEAL);corrugated(b,M@at(2.0,.1,.72)@rot('Z',-7),3.2,1.5,1.35,CORAL);corrugated(b,M@at(0.,.1,2.05)@rot('Y',-11),3.2,1.5,1.35,YELLOW)
def boat_top(b,br,cd,M):
 T=M@at(0,.05,.75)@rot('Y',-27);cd.lathe([(.05,-1.9),(.55,-1.),(.72,0),(.6,1.1),(.34,1.6)],12,[CORAL,CORAL,'fff6e2','fff6e2'],T@rot('Y',90)@Matrix.Diagonal((.62,1.,1.,1.)),True)
 for s in (-1,1):b.egg((s*.35,-.3,.75),(.2,.17,.22),9,6,WHITE,T);b.egg((s*.35,-.45,.74),(.09,.07,.11),7,4,NIGHT,T)
def bell_top(b,br,cd,M):
 br.lathe([(.9,0),(.72,.3),(.5,.9),(.2,1.2),(.1,1.3)],18,light(BRASS,.2),M@at(0,.05,.7)@rot('X',12),True);br.egg((0,-.1,.66),(.2,.2,.2),8,5,BRASS,M);cd.box((0,.05,2.2),(2.6,.3,.3),WOOD,M,.04)
 for s in (-1,1):cd.box((s*1.2,.05,1.1),(.26,.26,2.2),WOOD,M,.04)
def plug_top(b,br,cd,M):
 b.lathe([(.95,0),(.95,.16),(.72,.2),(.62,.75),(.3,.85)],20,[NIGHT,'2c4350','2c4350',NIGHT],M@at(-2.6,.05,.05),False)
 P=[V((-2.6,.05,1.0)),V((-2.1,.05,1.9)),V((-1.,.05,2.2)),V((.2,.05,1.9)),V((1.2,.05,2.3))]
 for k in range(9):t=k/8*4;i=min(int(t),3);p=P[i].lerp(P[i+1],t-i);br.torus(.22,.07,10,5,light(BRASS,.2),M@Matrix.Translation(p)@rot('X',90*(k%2)))
 hand(b,M@at(1.5,.05,2.2)@rot('Y',-70)@Matrix.Scale(.8,4))
def hand(b,M,col='fff6e2'):
 """A white glove that holds on."""
 b.egg((0,0,0),(.42,.3,.5),12,7,col,M);b.lathe([(.32,-.62),(.42,-.5),(.4,-.36)],12,CORAL,M,False)
 for i in range(4):b.tube([M@V((-.3+.2*i,-.12,.3)),M@V((-.33+.22*i,-.3,.62)),M@V((-.3+.2*i,-.46,.42))],[.12,.12,.1],7,col)
 b.tube([M@V((.36,-.05,0)),M@V((.6,-.2,.25)),M@V((.45,-.42,.35))],[.13,.13,.1],7,col)
C0,C1=R.cuts[0][0],R.cuts[1][0]
board(0,C0-13,17.,-7,9.6,3.0,'CARPOOL LANE','BRING YOUR OWN POOL',TEAL,pool_top,0)
board(1,C1-13,-17.,7,9.6,3.0,'EXPRESS SHIPPING','THIS SIDE UP. MOSTLY',NAVY,box_top,0)
board(2,R.J[0]-34,17,0,8.4,2.8,'WEIR, SORRY','IT WAS LIKE THIS WHEN WE GOT HERE',CORAL,bell_top)
board(3,R.J[1]-34,17,0,9.4,3.0,'WATERFALL','NO SWIMMING. FALLING IS FINE',CORAL,boat_top)
board(4,R.J[2]-34,17,0,8.4,2.8,'END OF RIVER','PLEASE TAKE ALL YOUR WATER WITH YOU',CORAL,None)
board(5,R.J[3]-34,-17,0,8.6,3.0,'ALL ABOARD','THE SHIP LEAVES. NOW',CORAL,bell_top)
board(6,R.at(11)+30,-19,11,10.4,3.0,'PULL PLUG TO EMPTY','PLEASE DO NOT PULL PLUG',NAVY,plug_top)
