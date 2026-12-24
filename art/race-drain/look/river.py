"""Everything along the flood: the walls under the jumps, the aqueduct, the roofs, what the lake took along, and the drain itself."""
from drain_kit import *
from mathutils import Euler


def borrowed(path,*names):
 """Finished pieces from the dam and from Pipe Dream, as they are."""
 had=set(bpy.data.materials)
 with bpy.data.libraries.load(os.path.join(RACE,path)) as (a,b):b.meshes=list(names)
 return b.meshes
def lent(name,path,mesh_,frames):PIECES[name]=dict(make=lambda:borrowed(path,mesh_)[0],coll='08',frames=frames,takes='',solid=0)

# ---- The walls under the jumps. Nobody touches them: whoever falls short is put back before that
BRICK=['c96f4d','b85f42','d98562','a9553d'];BLOCK=['b9bfb4','a7b0a8','cbd0c4','98a39c']
def wall(name,i,front,stones,half=31.,words_=None,wet_=.55):
 """front: the edge you fly from (1) or the one you land on (-1). It follows the ground behind it, half a metre in front."""
 p,*_,gap=R.jumps[i]
 def f():
  b,co=Batch(300+10*i+front),Batch(340+10*i+front);U=np.linspace(-half,half,int(half*2/1.55)+1);edge=p+(.15 if front>0 else gap-.15)
  top=np.array([(float(R.ramp_z(i,p,u)) if front>0 else float(on(p+gap,u).z))-.32 for u in U]);foot=np.array([min(float(ht(*R.cross(edge+front*d,u)[:2])) for d in (5,8)) for u in U])-1.2;n=max(5,int((np.median(top)-np.median(foot))/1.05));T=np.linspace(0,1,n+1)
  D=np.arange(0,9,.25);G=np.array([ht(*np.array(R.cross(edge+front*D,np.full(len(D),u)))[:2]) for u in U]);Q=np.zeros((n+1,len(U)))
  for k,t in enumerate(T):
   z=top+(foot-top)*t
   for j in range(len(U)):w=np.where(G[j]>=z[j]-.25)[0];Q[k,j]=(D[w[-1]] if len(w) else 0)+.55
  Q=np.maximum.accumulate(Q,0);Q[0]=.1;Q=np.maximum(Q,np.maximum(np.roll(Q,1,1),np.roll(Q,-1,1))*.94);P=[]
  for k,t in enumerate(T):
   for j,u in enumerate(U):x,y,_=R.cross(edge+front*Q[k,j],u);P.append(V((float(x),float(y),float(top[j]+(foot[j]-top[j])*t))))
  m=len(U);r=Random(i+7)
  for k in range(n):
   for j in range(m-1):
    c=mix(r.choice(stones),ALGAE,wet_*step(.35,1.,(k+r.uniform(-.6,.6))/n));c=mix(c,'eef3e2',.35 if k==int(n*.35) else 0);q=[P[k*m+j],P[k*m+j+1],P[k*m+m+j+1],P[k*m+m+j]];mid_=sum(q,V())/4;co.add(q,[[0,3,2,1][::front]],dark(c,.35),False,None,.02)
    inner=[mid_+(v-mid_)*.94 for v in q];nrm=(q[1]-q[0]).cross(q[3]-q[0]).normalized()*(-front);nrm=-nrm if nrm.dot(on(edge+front*5,0)-on(edge,0))<0 else nrm;co.add([v+nrm*.07 for v in inner],[[0,3,2,1][::front]],c,False,None,.05)
  for j in range(0,m-1,2):                                              # a cap in two colours, so that the edge is easy to see in the air
   e=min(j+2,m-1);A=[on(edge,U[q]) for q in (j,e)]
   for v,q in zip(A,(j,e)):v.z=float(top[q])+.1
   d=(on(edge+front*1.,0)-on(edge,0));d.z=0;d=d.normalized();P4=[A[0]-d*.1,A[1]-d*.1,A[1]+d*.45,A[0]+d*.45];co_=(CORAL,'fff6e2')[(j//2)%2];b.add([v+Z*h for h in (.0,-.55) for v in P4],[[0,1,2,3][::-front],[3,2,6,7][::-front]],worn(co_,.05,.7,.1),False,None,0)
  if words_:
   for text,h,down,col in words_:
    k=min(n,int(n*down));j=m//2;c=P[k*m+j]+(on(edge+front,0)-on(edge,0)).normalized()*.3;X_=(on(edge,1)-on(edge,-1)).normalized()*(-front);X_.z=0;X_.normalize();N_=(on(edge+front*1.,0)-on(edge,0)).normalized();words(b,flat(face(c+N_*(.35 if front<0 else .5),X_,Z)),text,30,h,col,0,0,.35,True,.012)
  return {'concrete':co,'enamel':b}
 piece(name)(f)
wall('Weir • wall',0,1,BLOCK,31,[('WEIR, SORRY',2.,.17,'fff6e2')]);wall('Weir • far wall',0,-1,BLOCK,31,[('ALMOST',2.6,.5,CORAL)])
wall('Waterfall • wall',1,1,BLOCK,31);wall('Waterfall • far wall',1,-1,BLOCK,31,[('MIND THE GAP',3.4,.38,'fff6e2'),('TOO LATE',1.8,.74,YELLOW)])
wall('River end • wall',2,1,BLOCK,31);wall('River end • far wall',2,-1,['d9c9a4','c7b58e','e6d8b8','b8a783'],31,[('SEA LEVEL IS DOWN THERE',2.,.3,NAVY)])
wall('Pier • wall',3,1,['d9c9a4','c7b58e','e6d8b8','b8a783'],30)

# ---- Pipes in the first wall, that let go of everything at once
@piece('Weir • spouts')
def spouts():
 b,w=Batch(371),Batch(372);p=R.J[0]
 for u in (-21,-7,7,21):
  c=on(p,u);d=(on(p+1,u)-on(p,u)).normalized();d.z=0;d.normalize();c+=d*3.6;c.z=float(R.ramp_z(0,p,u))-6.1;q=d.to_track_quat('Z','Y').to_matrix().to_4x4();M=Matrix.Translation(c)@q
  b.lathe([(1.15,-1.5),(1.15,.35),(1.5,.4),(1.5,.8),(1.0,.82),(.95,-.6)],20,[ORANGE,ORANGE,'c4532a',CREAM,NIGHT],M,False,(False,False));path=[c+d*(.4+3.6*t)-Z*(4.6*t*t) for t in np.linspace(0,1,7)];w.tube(path,[.9,.95,1.,1.1,1.2,1.35,1.5],11,[mix('4fc6d6','f4fdff',.2+.75*t) for t in np.linspace(0,1,6)],None,True,False)
  for k in range(9):w.egg(path[-1]+V((sin(k*2.2)*1.3,cos(k*2.2)*1.3,.1+.2*(k%3))),(.7,.7,.5),7,4,'f4fdff')
 return {'rusty':b,'jet':w}

# ---- The aqueduct: the flood crosses its own road. Bricks a finger thick over the plain bridge
A0,A1=R.over-R.ARCH,R.over+R.ARCH
RIBS=np.linspace(A0,A1,24)                                                # the plain bridge is built from 23 straight parts. The bricks follow them
_low=[float(R.grade(a))-2.3-5.*min(1,abs(a-R.over)/26.)**4 for a in RIBS];_top={s:[float(R.surface(a,s*10.6))-.45 for a in RIBS] for s in (-1,1)}
def low(a):return float(np.interp(a,RIBS,_low))
def side_at(a,s,t,out=.0):
 """A point on the side of the bridge: t 0 at the top, 1 at the bottom."""
 z0=float(np.interp(a,RIBS,_top[s]));u=12.8+(11.6-12.8)*t+out;q=on(a,s*u);return V((q.x,q.y,z0+(low(a)-z0)*t))
@piece('Aqueduct • bricks')
def bricks():
 b,en,w=Batch(401),Batch(402),Batch(403);r=Random(4);xs=np.linspace(A0,A1,93)
 for s in (-1,1):
  for j,(a0,a1) in enumerate(zip(xs,xs[1:])):
   h=side_at(a0,s,0).z-side_at(a0,s,1).z;n=max(3,int(round(h/.72)))
   F=[side_at(a,s,t,.03) for a,t in ((a0,0),(a1,0),(a1,1),(a0,1))];b.add(F,[[0,1,2,3][::-s]],'7f5a49',False,None,.03)
   for k in range(n):
    t0,t1=(k+.06)/n,(k+.94)/n;o=(a1-a0)*.5*(k%2);last=k==n-1
    for e0,e1 in ((a0+.04+o,a1-.04) if o else (a0+.04,a1-.04),)+(((a0+.0,a0+o-.04),) if o else ()):
     c=mix(r.choice(BLOCK),'fff6e2',.2) if last or k==0 else mix(r.choice(BRICK),ALGAE,.35*r.random()**3);b.add([side_at(a,s,t,.09 if not last else .16) for a,t in ((e0,t0),(e1,t0),(e1,t1),(e0,t1))],[[0,1,2,3][::-s]],c,False,None,.04)
 for a0,a1 in zip(xs[::2],xs[2::2]):                                       # underneath
  U=np.linspace(-11.7,11.7,9)
  for k,(u0,u1) in enumerate(zip(U,U[1:])):b.add([V((*on(a,u).xy,low(a)-.05)) for a,u in ((a0,u0),(a0,u1),(a1,u1),(a1,u0))],[[3,2,1,0]],dark(BRICK[(k+int(a0/2.6))%4],.18),False,None,.05)
 av=np.linspace(A0,A1,60)                                                  # the rims: stones in two colours, and the channel's inner edge
 for i,(a0,a1) in enumerate(zip(av,av[1:])):
  for s in (-1,1):
   for u0,u1,z0,z1,c in ((9.7,10.35,-.03,-.03,'8fa09f'),(10.35,10.95,-.03,.1,'cbd0c4'),(10.95,12.62,.1,-.84,(CORAL,'fff6e2')[(i//2)%2]),(12.62,12.95,-.84,-.9,'a7b0a8')):
    z=lambda a,u,d:float(R.surface(a,s*min(u,10.6)))+d;b.add([V((*on(a,s*u).xy,z(a,u,d))) for a,u,d in ((a0,u0,z0),(a1,u0,z0),(a1,u1,z1),(a0,u1,z1))],[[0,1,2,3][::s]],c,False,None,.04)
 # what the driver below reads: the road passes under the middle
 for s,(t,sub) in ((-1,('THIS IS A BRIDGE','THE WATER HAS RIGHT OF WAY')),(1,('IT LEAKS','WE KNOW'))):
  c=(side_at(R.over,s,.5,.5));X_=(on(R.over+1,s*12)-on(R.over-1,s*12)).normalized()*s;X_.z=0;X_.normalize();n=X_.cross(Z)
  F=face(c,X_,Z);h=side_at(R.over,s,0).z-side_at(R.over,s,1).z;T=panel(en,F@at(0,0,-.35),17,min(h+1.0,3.3),.3,NAVY,GOLD,.14);words(en,flat(T),t,15.4,1.35,'fff6e2',0,.45,.08,True,.01);words(en,flat(T),sub,12.,.62,YELLOW,0,-.95,.05,tol=.015)
 for k in range(16):
  s=(-1,1)[k%2];a=R.over+r.uniform(-34,34)
  if abs(a-R.over)<10:continue
  c=side_at(a,s,r.uniform(.3,.7),.1);n=(on(a,s*13)-on(a,s*12)).normalized();n.z=0;q=[c+n*(1.6*t)-Z*(5.5*t*t) for t in np.linspace(0,1,6)];w.tube(q,[.10,.13,.17,.2,.24,.3],6,['7fd6e2','a5e4ec','c4eef3','dff7f9','f4fdff'],None,True,True)
 return {'concrete':b,'enamel':en,'jet':w}

# ---- The roofs of a village that is a lake now
ROOFS=[]
for p,u in R.roofs:
 q=on(p,u);c=lambda a,v:np.array([float(k) for k in R.cross(a,v)]);d=c(p+2,u)-c(p-2,u);n=float(R.surface(p+2,u)-R.surface(p-2,u));e=Euler((atan2(n,hypot(d[0],d[1])),-atan(float(R.surface(p,u+1)-R.surface(p,u-1))/2),yaw(p)),'ZXY');ROOFS.append(Matrix.Translation(q)@e.to_matrix().to_4x4())
@piece('Floating roof • tiles',frames=ROOFS)
def tiles():
 b,en=Batch(411),Batch(412);lo,wi,hi=R.ROOF;r=Random(2);T=['d8643c','c9532f','e27a4c','b9482b']
 for s in (-1,1):
  lift=.03;A,B=V((0,s*lo/2,-.35)),V((0,0,hi));N_=V((0,s*(hi+.35),lo/2)).normalized();n=9
  half=lambda t:(wi/2)*(1-t)+(wi/2-2.7)*t
  for k in range(n):
   t0,t1=k/n,(k+1)/n;m=max(5,int(2*half(t0)/.85))
   for j in range(m):
    x=[(-1+2*q/m) for q in (j,j+1)];g=.012;P=[V((x[0]*half(t0)+g*8,0,0))+A.lerp(B,t0)+N_*(lift+.05),V((x[1]*half(t0)-g*8,0,0))+A.lerp(B,t0)+N_*(lift+.05),V((x[1]*half(t1)-g*8,0,0))+A.lerp(B,t1)+N_*lift,V((x[0]*half(t1)+g*8,0,0))+A.lerp(B,t1)+N_*lift]
    b.add(P,[[0,1,2,3][::-s]],mix(r.choice(T),'8fa09f',.25*r.random()),False,None,.05)
  for v0 in (.18,.46):                                                     # arrows on the way up
   if s<0:
    for q in (-1,1):us=[0,.9,1.8];P=[V((q*x,0,0))+A.lerp(B,v0+.17*(1.8-x)/1.8+w_)+N_*(lift+.075) for w_ in (0,.13) for x in us];en.add(P,[[i,i+1,4+i,3+i][::q] for i in range(2)],'fff6e2',False,None,0)
 for q in (-1,1):b.add([V((q*(wi/2+.03),y,-.35)) for y in (-lo/2,lo/2)]+[V((q*(wi/2-2.67),0,hi+.02))],[[0,1,2][::q]],'e9d9b4',False,None,.03)
 b.tube([V((-wi/2+2.6,0,hi)),V((wi/2-2.6,0,hi+.0))],.09,8,'a8432a');return {'enamel':b,'paint':en}

# ---- Houses that moved out
@piece('Drifting house','08',takes='mesh')
def house():
 """Somebody is still at home. The washing is not getting any drier."""
 LEVEL[0]=1;ti,b,lamp,cl=Batch(421),Batch(422),Batch(423),Batch(424);T=rot('Y',7)@rot('X',-4);wall_=lambda c:lambda q:worn(c,.05,.7,.16)
 L_,W=8.6,6.8;cream_,trim='f0c66a',CORAL
 for s in (-1,1):
  boards(ti,T@face((s*W/2,0,1.0),(0,s,0),Z),L_,4.4,12,['f0c66a','e6b658','f6d485'],True,.05,.03,.02,'b98a3c')
  boards(ti,T@face((0,s*L_/2,1.0),(-s,0,0),Z),W,4.4,10,['f0c66a','e6b658','f6d485'],True,.05,.03,.02,'b98a3c');G=[(-W/2,0),(W/2,0),(0,2.7)];b.slab(G,-.2,.06,'e6b658',T@face((0,s*L_/2,3.2),(-s,0,0),Z))
 ti.box((0,0,-1.0),(W+.5,L_+.5,.6),WET[2],T,.05)
 for s in (-1,1):                                                       # the roof, in rows of shingles
  a=atan2(2.9,W/2+.7);n=7
  for k in range(n):
   w=hypot(W/2+.7,2.9)/n
   for j in range(9):b.add([T@V((s*(W/2+.7-(k+e)*w*cos(a)),y,3.0+(k+e)*w*sin(a)+(.16 if e<.5 else .04))) for e,y in ((0,-L_/2-.5+j*(L_+1)/9+.03),(0,-L_/2-.5+(j+1)*(L_+1)/9-.03),(1,-L_/2-.5+(j+1)*(L_+1)/9-.03),(1,-L_/2-.5+j*(L_+1)/9+.03))],[[0,1,2,3][::s]],['3f7f86','4f9299','35707a','5aa3a8'][(j*3+k*5)%4],False,None,.04)
  b.add([T@V((s*(W/2+.7),y,2.94)) for y in (-L_/2-.5,L_/2+.5)]+[T@V((0,y,5.75)) for y in (L_/2+.5,-L_/2-.5)],[[0,1,2,3][::-s]],'5e4634',False,None,.02)
 b.tube([T@V((0,-L_/2-.6,5.92)),T@V((0,L_/2+.6,5.92))],.16,8,trim);b.box((1.5,2.2,5.6),(1.2,1.2,3.),worn('b85f42',.0,1.4,.2),T,.05);b.box((1.5,2.2,7.1),(1.5,1.5,.3),CREAM,T,.05)
 # the door stands open, a duck looks out of the window
 F=T@face((0,-L_/2-.06,1.0),X,Z);b.box((-1.5,-.6,.02),(1.7,2.9,.12),dark(NAVY,.4),F,.03);b.box((-2.75,-.6,.55),(1.1,2.9,.12),TEAL,F@at(-2.4,0,.5)@rot('Y',-50)@at(2.4,0,-.5),.03)
 for e in (-1,1):b.box((1.4+e*.95,.3,.12),(.16,1.7,.16),CREAM,F,.02);b.box((1.4,.3+e*.85,.12),(2.0,.16,.18),CREAM,F,.02)
 quad(lamp,F,.5,2.3,-.5,1.1,.05,'ffd98a');duck(b,F@at(1.4,-.9,-.3)@rot('X',-90)@Matrix.Scale(.72,4),0,None,False,0,0)
 S_=panel(b,F@at(-1.5,1.55,0),3.0,.8,.14,CORAL,CREAM,.08);words(b,flat(S_),'NO FLOOD INSURANCE',2.7,.42,CREAM,0,0,.03,tol=.02)
 for s in (-1,1):K=T@face((s*(W/2+.07),.4,1.5),(0,s,0),Z);quad(lamp,K,-.9,.9,-.7,.7,.05,'ffd98a');[b.box((e*1.0,0,.08),(.2,1.7,.16),CREAM,K,.02) for e in (-1,1)];[b.box((0,e*.8,.08),(2.2,.2,.18),CREAM,K,.02) for e in (-1,1)];b.box((0,0,.1),(.1,1.5,.1),CREAM,K,.01)
 P=[T@V((W/2+.6,-L_/2,3.2)),T@V((W/2+2.8,0,2.5)),T@V((W/2+.6,L_/2,3.2))]
 for i,c in enumerate((CORAL,'fff6e2',TEAL,YELLOW,NAVY)):y=-3.+1.45*i;cloth(cl,lambda u,v,y=y:T@V((W/2+.75+.12*sin(v*4+u*3)+.15*v,y+u*1.05,3.05-v*1.35)),3,3,c)
 b.tube([T@V((W/2+.75,-L_/2,3.15)),T@V((W/2+.75,L_/2,3.15))],.035,4,NIGHT);LEVEL[0]=0;return {'timber':ti,'enamel':b,'lamp':lamp,'paint':cl}
lent('Gift Shop','../map-dam/pieces/gift-shop/gift-shop.blend','Gift Shop',[spot(585,-1,9,64)@rot('Y',5)@at(0,0,-.5)])
lent('Boat House','../map-dam/pieces/boat-house/boat-house.blend','Boat House',[spot(1180,1,13,-70)@rot('X',4)@at(0,0,-.3)])
lent('Lake Gauge','../map-dam/pieces/lake-gauge/lake-gauge.blend','Lake Gauge',[spot(838,1,7,-14)@rot('Y',7),spot(1290,-1,8,18)@rot('Y',-9)])
lent('Fish Ladder','../map-dam/pieces/fish-ladder/fish-ladder.blend','Fish Ladder',[spot(1075,-1,9,20)])
JT=theirs('../race-canyon/pieces/spillway/build.py','spillway')
jury=[spot(R.J[1]+46,1,8,-38,3.6)@Matrix.Scale(1.5,4)@JT.JUDGE.inverted()]
lent('Beaver jury','../race-canyon/pieces/spillway/spillway.blend','Spillway • jury',jury);lent('Beaver jury • stand','../race-canyon/pieces/spillway/spillway.blend','Spillway jury • trestle',jury)
BT=theirs('../map-dam/pieces/boat-house/build.py','boat_house')
@piece('Bank • boat',frames=[spot(a,s,c,t) for a,s,c,t in ((452,1,3.5,70),(700,-1,4,-50),(905,1,4,100),(1120,-1,4,-75),(1240,1,4,60),(1385,-1,4,-110))])
def boat():
 """A rowing boat that ran aground, with a crew that hasn't noticed."""
 LEVEL[0]=1;b,ti=Batch(431),Batch(432);M=at(0,0,.0)@rot('Y',11);BT.rowboat(b,M,5.4,2.3,1.15,CORAL,light(WOOD,.1))
 for y,k,c in ((-.9,.62,None),(1.1,.56,TEAL)):duck(b,M@at(0,y,.42)@rot('Z',12*y)@Matrix.Scale(k,4),0,c,False,12*(y>0),18)
 for s in (-1,1):BT.oar(ti,M@at(s*1.0,.1,.95)@rot('Y',s*64)@rot('X',-14),2.9,YELLOW)
 LEVEL[0]=0;return {'enamel':b,'timber':ti}
@piece('Bank • fans',frames=[spot(a,s,c,-s*90+t) for a,s,c,t in ((52,1,5,0),(150,-1,14,0),(262,1,6,10),(345,-1,6,-12),(500,-1,6,0),(662,-1,7,8),(960,1,6,0),(1020,-1,6,0),(1335,1,6,8),(1440,-1,6,0))])
def fans():
 """Three ducks who came for the water and stayed for the race."""
 LEVEL[0]=1;b,cl=Batch(441),Batch(442)
 for i,(x,k,c,t) in enumerate(((-2.1,.95,CORAL,14),(.1,1.2,None,-4),(2.2,.8,TEAL,-16))):
  M=at(x,.3*sin(i*2),0)@rot('Z',t)@Matrix.Scale(k,4);duck(b,M,8,c,i==1,(0,26,0)[i],34)
  if i!=1:
   p=M@V((.95,-.1,1.1));b.tube([p,p+Z*1.7],.045,5,'fff6e2');cloth(cl,lambda u,v,p=p:p+V((u*1.25,.12*sin(u*6),1.65-v*.75)),5,1,(lambda u,v:NAVY if int(u*5)%2 else CREAM) if i else (lambda u,v:YELLOW))
 B=face((.1,-1.5,.72),X,Z);T=panel(b,B,3.4,.95,.12,CREAM,CORAL,.07);words(b,flat(T),'SWIM! SWIM!',2.9,.5,NAVY,0,0,.03,tol=.02);LEVEL[0]=0;return {'enamel':b,'paint':cl}

# ---- The drain, and the plug that somebody did pull
ZC=float(ht(*R.DRAIN[:2]))
@piece('Drain • hole','08',takes='object')
def hole():
 b,br=Batch(451),Batch(452);br.lathe([(7.4,-.5),(7.2,.35),(6.6,.75),(5.6,.7),(4.9,.35),(4.7,-.6)],40,['dfe8ea','f6fafa','dfe8ea','b9c6ca','8d9ca2'],None,True,(False,False));b.lathe([(.01,-.55),(4.9,-.55)],32,'0c161c',None,False,(False,False))
 for k in range(3):br.box((0,0,.1),(9.8,.7,.45),['dfe8ea','c9d4d8','eef4f5'][k],rot('Z',60*k),.1)
 br.lathe([(1.3,.1),(1.3,.5),(.9,.62)],20,'eef4f5',None,False,(False,True))
 for k in range(8):a=tau*k/8;br.lathe([(.4,.6),(.36,.9),(.2,.98)],8,'aab8bd',at(6.15*cos(a),6.15*sin(a),0),False,(False,True))
 return {'enamel':b,'brass':br}
@piece('Drain • plug','08',takes='object')
def plug():
 """Held by a balloon in the shape of a duck. It's as surprised as you are."""
 b,br,bl=Batch(461),Batch(462),Batch(463)
 b.lathe([(4.3,0),(4.4,.4),(5.15,2.6),(5.5,3.2),(5.5,3.7),(5.1,3.95),(1.6,4.0)],36,['22323b','2b3f4a','2b3f4a',CORAL,'2b3f4a','22323b'],None,True,(True,True));br.lathe([(1.5,4.0),(1.5,4.4),(1.1,4.6),(.5,4.65)],20,'dfe8ea',None,True,(False,True));br.torus(.9,.2,18,8,'dfe8ea',at(0,0,5.3)@rot('X',90))
 p=lambda t:V((1.1*sin(t*2.2),.7*sin(t*3.1+1),6.2+15.5*t))
 for k in range(23):br.egg(p(k/22),(.42,)*3,9,6,('dfe8ea','c3ced2')[k%2])
 for k in range(3):F=rot('Z',120*k)@face((0,-5.0,1.9),X,Z)@rot('X',-14);words(b,flat(F),('DO','NOT','PULL')[k],3.6,1.5,'fff6e2',0,0,.05,tol=.015)
 LEVEL[0]=0;D=at(*p(1.))@at(0,0,1.0)@rot('Z',200)@Matrix.Scale(6.2,4);duck(bl,D,6,None,False,24,16);bl.torus(1.0,.24,30,10,[CORAL,'fff6e2']*5,D@at(0,.05,.52));bl.lathe([(.05,-.2),(.2,-.15),(.07,.02)],10,CORAL,D,True)
 return {'enamel':b,'brass':br,'paint':bl}
def toy(name,box,r,turn):
 """What the drain is about to swallow: the dam's little ferry, a piano and two boots. They hang in the collection of moving things, so that the game can turn them round with the water. Origin: where it touches the water, in the middle."""
 a=radians(turn);x,y=R.DRAIN[0]+r*cos(a),R.DRAIN[1]+r*sin(a);h=lambda q:float(ht(R.DRAIN[0]+q*cos(a),R.DRAIN[1]+q*sin(a)))+.35;tilt=atan((h(r+3)-h(r-3))/6)
 def f():
  me=borrowed('../map-dam/pieces/plughole-whirlpool/plughole-whirlpool.blend','PlugholeToys_Mesh')[0];P=np.array([v.co[:] for v in me.vertices]);away=np.where(~box(P))[0]
  import bmesh;b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for i in away],context='VERTS');Q=P[box(P)];c=(Q.min(0)+Q.max(0))/2;b.transform(rot('Z',-degrees(atan2(c[1],c[0])))@Matrix.Translation((-c[0],-c[1],-Q[:,2].min()-.55)));b.to_mesh(me);b.free();me.materials.clear();me.materials.append(material('enamel'));return me
 PIECES[name]=dict(make=f,coll='09',frames=[Matrix.Translation((x,y,h(r)))@rot('Z',turn)@rot('Y',-degrees(tilt)*.8)],takes='',solid=0)
toy('WHIRL 1 • ferry',lambda P:abs(P[:,0])<20,38.5,70);toy('WHIRL 2 • piano',lambda P:P[:,0]>20,27.,200);toy('WHIRL 3 • boots',lambda P:P[:,0]<-20,33.,318)
