"""The last plain spots of Pipe Dream: the ramp of the last jump, the signs of the shortcuts, rock on the slopes, the road's edge, the small posts and the dam's gate.

  python build.py        writes track.blend and track-lods.blend next to this file. Needs scipy and scikit-image

Metres, Z up. What stands somewhere has its origin where the plain one had it. What follows the road or the ground is in the race's own coordinates, with the origin at 0:
run this again when the route or the ground has changed."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from race_kit import *
from skimage import measure
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
RACE=os.path.normpath(os.path.join(FOLDER,'..','..'));sys.path.insert(0,os.path.join(RACE,'source'))
import route as R
KINDS['earth']=('Pigment • canyon',0,.85,0,0)                              # the same paint as the ground
orange=worn(ORANGE,.3,.6,.12);cream=worn(CREAM,.1,.7,.1);steel=worn(STEEL,.4,.6,.14)
TOP3=R.jumps[3][0]
PLANK=['d9a26a','c98048','e2b27c','b8743f']

# ---- The ramp of the last jump. Exactly the plain one's shape, because you drive on it
def ramp_at(a,u,h=0.):x,y,_=R.cross(a,u);return V((float(x),float(y),float(R.ramp_z(3,a,u))+h))
def ramp():
 b=Batch(41);rows=np.linspace(TOP3-20,TOP3,(41,21,11,6)[level()]);U=np.linspace(-15,15,(31,16,7,3)[level()]);r=Random(8)
 for j,(a0,a1) in enumerate(zip(rows,rows[1:])):
  seams=sorted(r.sample(range(5,26),2));tone=[mix(r.choice(PLANK),'8f7a62',r.uniform(0,.15)) for _ in range(3)]
  for n,(u0,u1) in enumerate(zip(U,U[1:])):
   u=(u0+u1)/2;b.add([ramp_at(a0,u0),ramp_at(a0,u1),ramp_at(a1,u1),ramp_at(a1,u0)],[[0,1,2,3]],tone[sum(u+15>=s for s in seams)] if abs(u)<13.9 else (ORANGE,CREAM)[int((a0-TOP3+20.01)//2)%2],False,None,.03)
 return {'timber':b}
def ramp_trim():
 """Three arrows that get bigger, dark joints, and a steel edge. Two of the planks have been repaired."""
 b,r=Batch(42),Batch(43)
 for k,a in enumerate((TOP3-18.2,TOP3-12.2,TOP3-6.2)):
  w=6.+1.5*k
  for s in (-1,1):
   us=np.linspace(0,w,seg(11,3))
   for v0,v1,c,h in ((0,2.5,CREAM,.028),(.3,2.2,CORAL if k==2 else GOLD,.036)):
    P=[ramp_at(min(a+3.4-u*.5+v,TOP3-.02),s*u,h) for v in (v0,v1) for u in us];n=len(us);b.add(P,[[i,i+1,n+i+1,n+i][::s] for i in range(n-1)],worn(c,.0,1.,.12),False,None,0)
 if level()<2:
  for j in range(20):
   a=TOP3-20+j;us=np.linspace(-13.9,13.9,15);P=[ramp_at(a+d,u,.014) for d in (-.04,.04) for u in us];b.add(P,[[i,i+1,16+i,15+i] for i in range(14)],'5e4634',False,None,0)
  for u,a,t in ((-9.4,TOP3-9.5,12),(7.8,TOP3-15.5,-9)):                  # a patch with four bolts
   M=Matrix.Translation(ramp_at(a,u,.03))@rot('Z',degrees(float(R.line(a)[2]))+t);n=(ramp_at(a,u+1)-ramp_at(a,u)).cross(ramp_at(a+1,u)-ramp_at(a,u)).normalized()
   q=n.to_track_quat('Z','Y').to_matrix().to_4x4();M=Matrix.Translation(ramp_at(a,u,.02))@q@rot('Z',t);r.box((0,0,.02),(2.3,1.5,.05),steel,M,.015)
   for x in (-.95,.95):
    for y in (-.55,.55):r.lathe([(.09,0),(.09,.04),(.05,.07)],6,RUST,M@at(x,y,.04),False,(False,True))
 r.tube([ramp_at(TOP3-.02,u,-.1) for u in np.linspace(-15,15,seg(16,3))],.13,6,STEEL,None,False)
 return {'enamel':b,'rusty':r}

# ---- The two signs. The shortcuts go straight on, so their arrows point up
def up_arrow(b,F,x,y,k,c):
 P=[(0,1),(.85,.05),(.36,.05),(.36,-1),(-.36,-1),(-.36,.05),(-.85,.05)];b.slab([(x+p*k,y+q*k) for p,q in P][::-1],-.02,.1,c,F)
def legs(b,st,xs,h):
 for x in xs:
  b.box((x,.3,h/2-1),(.42,.36,h+2),worn(WOOD,.0,1.,.2),None,.05);st.box((x,.3,.05),(.95,.9,.6),SAND[2],None,.1)
def pool_sign():
 """No running. The duck isn't running."""
 b,w,st,br=Batch(51),Batch(52),Batch(53),Batch(54);legs(w,st,(-3.2,3.2),5.2);teal=worn(SEA,.0,.7,.1)
 n=seg(28,6);xs=np.linspace(-4.5,4.5,n);top=lambda x:5.5+.13*sin(x*2.8);O=[(-4.5,2.75),(4.5,2.75)]+[(x,top(x)) for x in xs[::-1]];b.slab([(x,z) for x,z in O],0,.24,CREAM,at(0,.12,0)@rot('X',90),CORAL)
 F=face((0,-.13,0),X,Z);I=[(-4.28,2.97),(4.28,2.97)]+[(x*.951,top(x)-.24) for x in xs[::-1]];b.slab(I,0,.03,SEA,F)
 if level()<3:
  words(b,flat(F),'POOL ROOFS',6.5,.95,CREAM,.75,4.6,.1,True,.012);words(b,flat(F),'NO RUNNING. DRIVING IS FINE.',6.5,.56,GOLD,.75,3.45,.05,tol=.03)
 up_arrow(b,F,-3.35,4.05,.82,GOLD)
 # a diving board on top, and a customer
 w.box((1.9,.1,5.95),(.22,.22,1.),WOOD,None,.03);w.box((3.1,.1,5.95),(.22,.22,1.),WOOD,None,.03);b.box((1.1,.1,6.5),(4.6,.9,.13),CREAM,None,.03);b.box((-.95,.1,6.5),(.5,.92,.15),CORAL,None,.03)
 for y in (-.38,.58):br.tube([(3.25,y,6.5),(3.25,y,7.4),(2.2,y,7.4),(2.05,y,6.5)],.05,6,light(BRASS,.2))
 duck(b,at(-.45,.1,6.56)@rot('Z',-62)@Matrix.Scale(.72,4),4,CORAL,False,0,42)
 b.torus(.62,.18,24,8,[CORAL,CREAM]*4,at(3.2,-.13,2.0)@rot('X',90));br.tube([(3.2,.12,2.5),(3.2,-.3,2.55)],.05,6,BRASS);return {'paint':b,'cedar':w,'stone':st,'brass':br}
def pipe_sign():
 """The pipe is open. The water isn't."""
 b,w,st,br=Batch(55),Batch(56),Batch(57),Batch(58);legs(w,st,(-3.2,3.2),4.);F=face((0,-.13,4.2),X,Z)
 b.box((0,0,4.2),(8.6,.24,2.56),CREAM,None,.05);quad(b,F,-4.1,4.1,-1.08,1.08,.02,worn(SEA,.0,.7,.1))
 if level()<3:
  words(b,flat(F),'OPEN PIPE',5.9,.95,CREAM,.65,.38,.1,True,.012);words(b,flat(F),'WATER: ANY DAY NOW',6.1,.58,GOLD,.65,-.62,.05,tol=.03)
 up_arrow(b,F,-3.25,-.02,.82,GOLD)
 n=seg(6,3);bow=lambda cx,cz,a0,a1:[V((cx+.55*cos(a),.02,cz+.55*sin(a))) for a in np.linspace(a0,a1,n)]
 P=[V((-4.62,.02,2.95))]+bow(-4.07,5.55,pi,pi/2)+[V((1.7,.02,6.1))]+[V((1.7+.62*sin(a),.02,6.72-.62*cos(a))) for a in np.linspace(.2,pi*.5,n)]+[V((2.32+.62-.62*cos(a),.02,6.72+.62*sin(a))) for a in np.linspace(.2,pi,n+2)]+[V((3.56,.02,6.5))]
 b.tube(P,.27,12,worn('1b8d97',.2,.8,.12),None,True,True)
 for p,ax in ((V((-4.62,.02,3.0)),'Z'),(V((-4.62,.02,5.3)),'Z'),(V((-1.2,.02,6.1)),'Y')):M=Matrix.Translation(p)@(rot('Y',90) if ax=='Y' else rot('Y',0));br.lathe([(.26,-.1),(.4,-.08),(.4,.08),(.26,.1)],14,light(BRASS,.2),M,False,(True,True))
 br.lathe([(.2,-.05),(.26,-.3),(.38,-.27),(.4,-.08),(.36,.06),(.26,.08)],14,[NIGHT,light(BRASS,.3),BRASS,BRASS,light(BRASS,.2)],at(3.56,.02,6.55),False,(True,False));wheel(b,at(-2.6,.02,6.62)@rot('X',90)@rot('X',0),.42,CORAL,GOLD,.07);br.tube([(-2.6,.02,6.1),(-2.6,.02,6.62)],.09,6,BRASS)
 if level()<3:                                                          # it has been watching the road for a while
  for s in (-1,1):M=at(.45+s*.34,-.2,6.3);b.egg((0,0,0),(.3,.26,.32),12,7,WHITE,M);b.egg((-s*.05,-.2,-.05),(.13,.1,.15),8,5,NIGHT,M);b.egg((0,.04,.12),(.33,.29,.25),12,6,'1b8d97',M)
 return {'paint':b,'cedar':w,'stone':st,'brass':br}

# ---- The small posts beside the road, 458 of them
def post():
 b=Batch(61);c=['17314a','17314a','fff3dc',CORAL,'fff3dc','fff3dc',GOLD];b.lathe([(.14,-.5),(.14,.2),(.125,.24),(.125,.62),(.125,.95),(.125,1.2),(.14,1.22),(.09,1.35)],10,c[:7],None,False,(False,True));return {'paint':b}

# ---- The dam's gate, 40 m behind the finish. Same size and place as the plain one. +X is the way the cars go
def damstone(p):
 z=p[2];c=mix(CONCRETE,'dcdfd4',.5*noise3(p,.6));c=mix(c,'5d7078',.55*step(.52,.8,noise3((p[0]*.9+3,p[1]*.9,z*.12),1.6)));return mix(c,'6b8a52',.6*step(27,25,z+1.4*(noise3(p,1.3)-.5)))
def dam_gate():
 co,en=Batch(71),Batch(72)
 for s in (-1,1):
  y=s*12.;L=[(0,1.5),(26.2,1.5),(26.5,1.4),(29,1.38),(31.6,1.36),(33.2,1.36),(33.4,1.5),(34.,1.5)];e=.18;P=[(i*(q if k else q-e),y+j*(q-e if k else q),z) for z,q in L for i,j,k in ((-1,-1,1),(-1,-1,0),(1,-1,0),(1,-1,1),(1,1,1),(1,1,0),(-1,1,0),(-1,1,1))];n=len(L)
  co.add(P,[[8*r+i,8*r+(i+1)%8,8*r+8+(i+1)%8,8*r+8+i] for r in range(n-1) for i in range(8)]+[[8*n-8+i for i in range(8)],[7-i for i in range(8)]],damstone,False,None,.015)
  for k,z in enumerate((27.2,28.1,30.4,31.3)):en.box((0,y,z),(2.98,2.98,.86),cream if k%2 else orange,None,.05)
 en.box((0,0,34.7),(3.,27.,1.36),steel,None,.1);en.box((0,0,34.14),(3.,27.,.26),orange,None,.04);en.box((0,0,35.27),(3.,27.,.26),orange,None,.04);return {'concrete':co,'enamel':en}
def dam_trim():
 """Winches, chains, lamps, and leaves that nobody sweeps up."""
 r,en,lamp,lv=Batch(73),Batch(74),Batch(75),Batch(76)
 for s in (-1,1):
  y=s*7.4
  for x in (-.75,.75):en.box((x,y,36.0),(.3,1.1,1.3),steel,None,.04)
  r.lathe([(.35,-.6),(.62,-.6),(.62,-.5),(.4,-.5),(.4,.5),(.62,.5),(.62,.6),(.35,.6)],14,[RUST,ORANGE,RUST],at(0,y,36.3)@rot('Y',90),False,(True,True));wheel(en,at(-1.15,y,36.3)@rot('Y',-90),.6,CORAL,GOLD,.09)
  for x in (-.16,.16):r.tube([(x,y+s*.4,36.3),(x,y+s*.4,34.0)],.07,5,'8fa3ab')
  lamp.egg((-1.0,s*12.9,35.75),(.3,.3,.34),10,6,'ffb04a');en.lathe([(.36,0),(.36,.16)],10,NIGHT,at(-1.0,s*12.9,35.4),False,(False,True))
  drift(lv,lambda q,s=s:V((q.uniform(-1.3,1.3),s*q.uniform(2,13),35.43)),20,90+s)
 return {'rusty':r,'enamel':en,'lamp':lamp,'leaves':lv}
def barrier():
 """The gate itself. It hangs open for good."""
 b,r=Batch(77),Batch(78);b.box((0,0,0),(.6,21,8.7),worn(YELLOW,.35,.5,.12),None,.05);W=1.15
 for sx in (-1,1):
  F=face((sx*.3,0,0),(0,sx,0),Z);n=9 if level()<3 else 5;st=20./n
  for i in range(n):                                                    # stripes that lean, cut off at both ends
   u=-10.+st*i;P=[(max(-10.1,min(10.1,u+a)),z,.02) for a,z in ((-1.2,-4.),(-1.2+st*.5,-4.),(1.2+st*.5,4.),(1.2,4.))];b.add(P,[[0,1,2,3]],worn(NAVY,.2,.5,.12),False,F,0)
  if level()<3:
   for z in (-4.18,0,4.18):r.box((sx*.38,0,z),(.24,21,.34),worn(ORANGE,.5,.6,.12),None,.04)
   for y in (-10.3,10.3):r.box((sx*.38,y,0),(.24,.4,8.7),worn(ORANGE,.5,.6,.12),None,.04)
 return {'enamel':b,'rusty':r}
def dam_sign():
 b=Batch(79);b.box((.03,0,0),(.2,17,2.6),CORAL,None,.05);F=face((-.075,0,0),(0,-1,0),Z);quad(b,F,-8.3,8.3,-1.12,1.12,.012,'fff3dc')
 words(b,flat(F),'THE DAM',11.4,1.3,NAVY,0,.34,.1 if level()<2 else .04,level()<2,.01)
 if level()<3:words(b,flat(F),"SORRY, IT'S STUCK",8.6,.52,CORAL,0,-.76,.04,tol=.02)
 return {'enamel':b}

def read(names):
 """Meshes of the plain race, without the paints that come with them."""
 had=set(bpy.data.materials)
 with bpy.data.libraries.load(os.path.join(RACE,'race-canyon.blend')) as (a,b):b.meshes=[n for n in a.meshes if n.startswith(names)]
 for me in b.meshes:me.materials.clear()
 for m in set(bpy.data.materials)-had:bpy.data.materials.remove(m)
 return list(b.meshes)
# ---- The ground of the race, read from race-canyon.blend
_g=[]
def land():
 if not _g:
  me=read('Headlands • ground')[0];c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);c=c.reshape(-1,3);gx,gy=np.unique(c[:,0].round(3)),np.unique(c[:,1].round(3));k=me.color_attributes['Dye'];q=np.empty(len(k.data)*4,'f');k.data.foreach_get('color',q);q=q.reshape(-1,4)[:,:3]
  if k.domain=='CORNER':
   l=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',l);w=np.zeros((len(c),3),'f');w[l]=q;q=w
  _g[:]=[gx,gy,c[:,2].reshape(len(gy),len(gx)),(q**(1/2.2)).reshape(len(gy),len(gx),3)];bpy.data.meshes.remove(me)
 return _g
def on(A,x,y,order=1):gx,gy=land()[:2];d=gx[1]-gx[0];return map_coordinates(A,[(np.atleast_1d(y)-gy[0])/d,(np.atleast_1d(x)-gx[0])/d],order=order,mode='nearest')
_way=[]
def way():
 """Every place a car should drive: the road and both shortcuts, with their half widths and heights."""
 if not _way:
  S=np.arange(-40,R.L+60,1.);x,y,_=R.line(S);P=list(np.c_[x,y]);W=list(R.shoulder(S)+0*S);H=list(R.grade(S));T=list(S)
  for k in (0,1):
   l=np.arange(0,R.cutlen(k),1.);a,c,z=R.short(k,l);P+=list(np.c_[a,c]);W+=list(R.shortcut_width(k,l)+0*l);H+=list(z);T+=list(R.cuts[k][0]+l)
   for l in l[::2]:                                                      # and the wedge between a fork's slip road and the main road, which is level with the road's edge
    s,v,c=(float(q) for q in R.beside(k,l,0.));e=c-float(R.shortcut_width(k,l))
    if not 0<e<R.ROOM+R.RISE[k] or (k==0 and l>R.cutlen(0)/2):continue    # Pool Roofs ends in a jump, without a slip road
    x,y,t=(float(q) for q in R.line(s));r=float(R.racing(s))
    for m in np.arange(1.,e,2.):u=np.sign(v)*(r+m);P.append((x+sin(t)*u,y-cos(t)*u));W.append(1.5);H.append(float(R.surface(s,np.sign(v)*(r+min(m,R.ROOM)))));T.append(s)
  _way[:]=[np.array(P,float),np.array(W,float),np.array(H,float),np.array(T,float)]
 return _way
_road=[]
def free(P,gap=1.):
 """Nothing of it stands on a road, a shortcut or a landing strip, or hangs less than 9 m over one."""
 if not _road:_road.append(cKDTree(way()[0]))
 Q,W,H,_=way()
 for p,near in zip(P,_road[0].query_ball_point([p[:2] for p in P],W.max()+gap)):
  if any(-.8<p[2]-H[i]<9 and hypot(Q[i][0]-p[0],Q[i][1]-p[1])<W[i]+gap for i in near):return False
 return True
LAYERS=['cf5636','f0a05c','e06a3e','a13f36','ef8d4f','f7c080','c64c31'];GRANITE=['b3aca0','9d9a96','c8bfae','8d8f90'];PARTS=8;SPLIT=2020./PARTS
REACH=25.;SOLID=[[] for _ in range(PARTS)]                               # so far beside a road the big rocks stop cars; their simple shapes, stretch by stretch
def beside(P):
 """Metres from the nearest road's edge, whatever its height."""
 if not _road:free([(0,0,0)])
 d,i=_road[0].query([p[:2] for p in P]);return float((d-way()[1][i]).min())
def simple_ledge(k,V_):
 """Top and front of a ledge, a corner every second metre or so."""
 n=len(V_)//4;J=sorted({0,n-1,*range(0,n-1,2)}) if n>3 else list(range(n));m=len(J);P=[q for j in J for q in (V_[4*j],(V_[4*j+1]+V_[4*j+2]*2)/3,V_[4*j+3])]
 SOLID[k].append((P,[[3*a+q,3*a+3+q,3*a+3+(q+1)%3,3*a+(q+1)%3] for a in range(m-1) for q in range(3)]+[[0,1,2],[3*m-1,3*m-2,3*m-3]],sum(P,V())/len(P)))
def simple_stone(k,x,y,s,h):
 n=6;P=[V((x+s*w*1.25*cos(tau*i/n),y+s*w*sin(tau*i/n),h+s*z*.95)) for z,w in ((-.5,.95),(.5,.92),(.78,.5)) for i in range(n)]
 SOLID[k].append((P,[[q*n+i,q*n+(i+1)%n,q*n+n+(i+1)%n,q*n+n+i] for q in (0,1) for i in range(n)]+[[2*n+i for i in range(n)],[n-1-i for i in range(n)]],V((x,y,h))))
def stop(k):
 """What the car hits of the big rocks: nothing you see, and about a quarter of the triangles."""
 def f():
  b=Batch(500+k)
  for P,F,mid in SOLID[k]:b.add(P,F,SAND[2],False,None,0,mid)
  return {'stone':b}
 return f
_rocks=[]
def rocks():
 """Ledges of rock on the slopes above and between the cliffs, along the lines of equal height, and stones below them. Red sandstone in the canyon, grey rock in the mountains."""
 if _rocks:return _rocks
 gx,gy,H,C=land();d=float(gx[1]-gx[0]);S=gaussian_filter(H,1.2);gv,gu=np.gradient(S,d);steep=np.hypot(gu,gv);P,W,Z_,T=way();r=Random(31);q=0;z=float(H.min())
 while z<H.max():
  gap=r.uniform(1.7,3.4);z+=gap;th=r.uniform(.55,1.15);q+=1;lvl=(Z_-z>-9)&(Z_-z<5);tr=cKDTree(P[lvl]) if lvl.any() else None;every=cKDTree(P)
  if tr is None:continue
  for path in measure.find_contours(S,z):
   A=np.c_[gx[0]+path[:,1]*d,gy[0]+path[:,0]*d];s=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))]
   if s[-1]<5:continue
   t=np.arange(0,s[-1],1.25);Q=np.c_[np.interp(t,s,A[:,0]),np.interp(t,s,A[:,1])];g0,g1=on(gu,*Q.T),on(gv,*Q.T);k=np.hypot(g0,g1)+1e-9;out=-np.c_[g0,g1]/k[:,None];dr,ir=tr.query(Q);da,ia=every.query(Q);st=T[ia];side=on(steep,*Q.T)
   ok=(side>.34)&(side<1.25)&(dr>W[lvl][ir]+2.6)&(da>W[ia]+1.6)&(da<62)&(st>40)&(st<2015)
   for p_,_,_,_,gap_ in R.jumps:ok&=~((st>p_-6)&(st<p_+gap_+6)&(da<45))
   i=0
   while i<len(Q)-3:
    if not ok[i]:i+=1;continue
    red=on(C[...,0],*Q[i])[0]>on(C[...,1],*Q[i])[0]*1.13 and st[i]<1640;n=r.randint(3,8) if red else r.randint(2,4)
    if r.random()>(.62 if red else .2):i+=n+r.randint(0,3);continue
    e=i
    while e<len(Q)-1 and e-i<n and ok[e+1]:e+=1
    if e-i<2:i=e+1;continue
    _rocks.append((float(st[i]),red,z,th*(1 if red else r.uniform(.8,1.5)),Q[i:e+1].copy(),out[i:e+1].copy(),side[i:e+1].copy(),r.random()));i=e+1+r.randint(0,2)
 print(len(_rocks),'ledges');return _rocks
def slope(k):
 def f():
  b=Batch(200+k);H=land()[2]
  mine=[q for q in rocks() if int(min(max(q[0],0)//SPLIT,PARTS-1))==k]
  if level()==3:mine=sorted(mine,key=lambda q:-q[3]*len(q[4]))[:max(1,min(56,len(mine)//2))]
  for st,red,z,th,Q,O,G,rnd in mine:
   r=Random(int(rnd*1e6));c=r.choice(LAYERS if red else GRANITE);tone=mix(c,'d8683f' if red else '9d9a96',r.uniform(0,.3));hi,lo=mix(tone,'ffe2ae' if red else 'e6e4d6',.38),mix(tone,'4f1f33' if red else '3f4a50',.42)
   if not red and rnd<.55:hi=mix(hi,'7f9a4a',.6)
   if level()==2:Q,O,G=[A[::2] if len(A)>4 else A for A in (Q,O,G)]
   if level()==3:
    Q,O,G=[A[[0,len(A)//2,-1]] for A in (Q,O,G)]
   back=[(q-o*(th/max(g,.34)+.9)) for q,o,g in zip(Q,O,G)]
   if min(float(on(H,*p)[0]) for p in back)<z+.35*th:continue            # the top of a hill: a ledge would stand on air there
   V_=[];push=r.uniform(.35,.95);n=len(Q)
   for j,(q,o,g) in enumerate(zip(Q,O,G)):
    end=j in (0,n-1);w=push*(.3 if end else 1.)+r.uniform(-.16,.16);run=th/max(g,.34);z1=z+th*(.62 if end else 1.)+r.uniform(-.09,.09);low=min(float(on(H,*(q+o*(w+.2)))[0]),z)-.45
    for a,h in ((-run-.9,z1-.06),(w-.34,z1),(w,z1-.26),(w-.12,low)):p=q+o*a;V_.append(V((p[0],p[1],h)))
   if not free(V_):continue
   F=[[a*4+s,a*4+4+s,a*4+5+s,a*4+1+s] for a in range(n-1) for s in range(3)]+[[0,1,2,3],[4*n-4,4*n-3,4*n-2,4*n-1]];mid=sum(V_,V())/len(V_)-Z*.4
   if level()==0 and beside(V_)<REACH:simple_ledge(k,V_)
   b.add(V_,F,[(hi,light(hi,.12),tone)[s] for a in range(n-1) for s in range(3)]+[mix(tone,lo,.35)]*2,False,None,.07,mid)
   if level()<2 and rnd<.75:                                             # stones that broke off
    for _ in range(r.randint(1,4) if level()==0 else 1):
     j=r.randrange(n);p=Q[j]+O[j]*(push+r.uniform(.5,2.6));k_=r.uniform(.18,.55);h=float(on(H,*p)[0]);m=5
     if not free([(p[0],p[1],h)],1.8):continue
     R_=[V((p[0]+k_*r.uniform(.75,1.2)*cos(tau*i/m),p[1]+k_*r.uniform(.75,1.2)*sin(tau*i/m),h+k_*f_)) for f_ in (-.4,.35) for i in range(m)]+[V((p[0],p[1],h+k_*.75))]
     b.add(R_,[[i,(i+1)%m,m+(i+1)%m,m+i] for i in range(m)]+[[m+i,m+(i+1)%m,2*m] for i in range(m)],[tone]*m+[hi]*m,False,None,.08,(p[0],p[1],h))
  for x,y,s,h in BOULDERS:
   if part_of((x,y))==k:
    boulder(b,x,y,s,h=h)
    if level()==0:simple_stone(k,x,y,s,float(on(H,x,y)[0]) if h is None else h)
  return {'stone':b}
 return f
def boulder(b,x,y,s,cols=('a13f36','cf5636','f0a05c'),top='f7c080',h=None):
 """A chunky stone, also for the two spots at the top of the rock arch where the layers of the cliff end in the air."""
 r=Random(int(x*7+y));h=float(on(land()[2],x,y)[0]) if h is None else h;n=seg(9,5);a0=r.uniform(0,6);P=[]
 for z,w in ((-.5,1.),(.1,1.08),(.55,.92),(.8,.55)):
  for i in range(n):a=a0+tau*i/n;q=s*w*(1+.16*sin(3*a+x)+r.uniform(-.06,.06));P.append(V((x+q*1.25*cos(a),y+q*sin(a),h+s*z*.95)))
 b.add(P,[[k*n+i,k*n+(i+1)%n,k*n+n+(i+1)%n,k*n+n+i] for k in range(3) for i in range(n)]+[[3*n+i for i in range(n)]],[c for c in cols for _ in range(n)]+[top],False,None,.08,(x,y,h))
BOULDERS=[(781.9,-131.8,1.1,25.8),(779.9,-131.0,1.2,25.7),(778.4,-130.8,.8,25.5),(785.3,-133.4,.8,26.7),(751.9,-108.,1.1,None),(750.4,-106.6,1.,None),(752.6,-107.2,.6,None),(751.4,-105.1,1.35,26.4),(750.8,-103.6,.9,26.6)]

# ---- Grass, fallen leaves and grey stones on the hills of the mountain half
_plants=[]
def plants():
 if _plants:return _plants
 gx,gy,H,C=land();P,W,Z_,T=way();r=np.random.default_rng(77);tr=cKDTree(P);Q=np.c_[r.uniform(gx[0]+3,gx[-1]-3,260000),r.uniform(gy[0]+3,gy[-1]-3,260000)];d,i=tr.query(Q);st=T[i];e=d-W[i];c=[on(C[...,k],*Q.T) for k in range(3)]
 thick=np.sin(Q[:,0]*.11+1.3)*np.sin(Q[:,1]*.13)+.5*np.sin(Q[:,0]*.31+Q[:,1]*.27)                       # it grows in patches
 ok=(st>1500)&(st<R.L-45)&(e>2.2)&(e<48)&(c[1]>c[2]*1.25)&(c[1]>c[0]*.72)&(r.random(len(Q))<np.exp(-e/20))&(thick>-.1)
 for p_,_,_,_,gap in R.jumps:ok&=~((st>p_-4)&(st<p_+gap+8)&(d<60))
 for (x,y),s_ in zip(Q[ok],st[ok]):
  if free([(x,y,float(on(H,x,y)[0]))],3.4):_plants.append((x,y,float(on(H,x,y)[0]),int((s_-1500)//176),float(r.random())))
 print(len(_plants),'plants');return _plants
def meadow(k):
 b,st=Batch(400+k),Batch(420+k);step_=(1,1,2,5)[level()]
 for x,y,z,part,q in [p for p in plants() if p[3]==k][::step_]:
  r=Random(int(q*1e6))
  if q<.07:                                                              # a stone
   s=r.uniform(.3,.85)
   if level()<3:boulder(st,x,y,s,('7d7f80','9d9a96','b3aca0'),'c8c6ba')
   if level()==0 and s>.55 and beside([(x,y)])<REACH:simple_stone(part_of((x,y)),x,y,s,z)
  elif q<.27:                                                            # leaves that fell from the maples
   for _ in range((5,4,2,1)[level()]):a,b_=x+r.gauss(0,1.1),y+r.gauss(0,1.1);leaf(b,at(a,b_,float(on(land()[2],a,b_)[0])+.09)@rot('Z',r.uniform(0,360))@rot('X',r.uniform(-14,14)),r.uniform(.4,.65),r.choice(AUTUMN))
  else:
   col=r.choice(['6f9a3c','8aa83f','a9ad48','c7a94a','5c8a3e']);n=(7,5,4,3)[level()];S=r.uniform(.75,1.35)
   for i in range(n):
    a=tau*i/n+r.uniform(-.4,.4);o=V((cos(a),sin(a),0));t=V((-sin(a),cos(a),0));l=S*r.uniform(.55,.95);f=V((x,y,z-.12))+o*.1*S;w=.1*S;tip=f+o*l*.55+Z*(l+.12);b.add([f+t*w,f-t*w,f+o*w*1.2,tip],[[0,1,3],[1,2,3],[2,0,3]],light(col,r.uniform(0,.25)),False,None,.06,f+(tip-f)*.4)
 return {'leaves':b,'stone':st}

# ---- The edge of the road. The plain road is a sheet that ends in the air, a hand above the ground
_edge=[]
def edge():
 """The open edges of the road's sheets, as long lines: [points, the side the road is on]."""
 if _edge:return _edge
 for me in read(('Packed sand','Runout')):
  n={};go={};spot={};one=[spot.setdefault(tuple(round(q,2) for q in v.co),v.index) for v in me.vertices]     # points in the same place count as one
  for p in me.polygons:
   for a,c in p.edge_keys:
    if one[a]!=one[c]:n.setdefault(tuple(sorted((one[a],one[c]))),[]).append(p.center.copy())
  for (a,c),m in n.items():
   if len(m)==1:go.setdefault(a,{})[c]=m[0];go.setdefault(c,{})[a]=m[0]
  while go:
   a=min(go,key=lambda k:(len(go[k]),k));line=[a];mids=[]                  # ends of open lines first, then the closed ones
   while go.get(a):
    c=next(iter(go[a]));mids.append(go[a].pop(c));go[c].pop(a);line.append(c)
    if not go[a]:del go[a]
    a=c
   go={k:v for k,v in go.items() if v};P=[me.vertices[k].co.copy() for k in line]
   for k in range(0,len(mids),40):_edge.append((P[k:k+41],mids[k:k+40]))
  bpy.data.meshes.remove(me)
 return _edge
def fewer(P,t):
 """The points a line needs to stay within t of itself."""
 if len(P)<3:return list(range(len(P)))
 a,e=P[0],P[-1];d=e-a;D=[(p-a-d*max(0,min(1,(p-a).dot(d)/max(d.dot(d),1e-9)))).length for p in P];k=max(range(len(P)),key=lambda q:D[q])
 return [0,len(P)-1] if D[k]<t else fewer(P[:k+1],t)[:-1]+[k+q for q in fewer(P[k:],t)]
_near=[]
def part_of(p):
 if not _near:_near.append(cKDTree(way()[0]))
 return int(min(max(float(way()[3][_near[0].query((p[0],p[1]))[1]]),0)//SPLIT,PARTS-1))
def skirt(k):
 """A bank of earth from the road's edge into the ground, in the ground's own colour."""
 b=Batch(301+k);C,H=land()[3],land()[2]
 for L_,M in edge():
  if part_of(L_[len(L_)//2])!=k:continue
  I=fewer(L_,(.02,.05,.15,.5)[level()]);P=[L_[i] for i in I];n=len(P);out=[]
  for i in range(n):
   o=V((0,0))
   for a,c in ((i-1,i),(i,i+1)):
    if a>=0 and c<n:d=(P[c]-P[a]).to_2d();q=V((d.y,-d.x)).normalized();o+=q if q.dot((P[a]-M[min(I[a],len(M)-1)]).to_2d())>0 else -q
   out.append(o.normalized())
  R_=[[p-Z*.012,p+V((*(o*.7),-.16)),p+V((*(o*1.2),-.8))] for p,o in zip(P,out)]
  if level()>1:R_=[[q[0],q[2]] for q in R_]
  for i in range(n-1):
   A,B=R_[i],R_[i+1]
   if all(float(on(H,w.x,w.y)[0])>w.z+.03 for w in (A[0],A[1],B[0],B[1])):continue                      # the ground covers it already
   g=(A[1]+B[1])/2;c_=tuple(float(on(C[...,q],g.x,g.y)[0]) for q in range(3));m=M[min(I[i],len(M)-1)]
   for j in range(len(A)-1):b.add([A[j],B[j],B[j+1],A[j+1]],[[0,1,2,3]],light(c_,.05),False,None,0,tuple(m-Z*2))
 return {'earth':b}

# ---- New planks and arrows on both wooden ends of Open Pipe, 2 cm above the plain ones: those arrows are made of squares
def pipe_planks():
 b=Batch(311);D=R.cutlen(1);on_=lambda l,u,h:V([float(k) for k in R.short(1,l,u)])+Z*h;r=Random(5)
 for a,e in ((0,44),(D-44,D)):
  n=int(round(e-a));ls=np.linspace(a,e,n+1)
  for i in range(n):                                                    # new planks, one a metre, each in three parts
   w=[float(R.shortcut_width(1,l)) for l in ls[i:i+2]];cut=sorted(r.sample(range(3,14),2));tone=[mix(r.choice(PLANK),'8f7a62',r.uniform(0,.2)) for _ in range(3)];T=np.linspace(-1,1,17)
   if level()>1:T=T[::(1,1,2,4)[level()]]
   for t0,t1 in zip(T,T[1:]):
    m=(t0+t1)/2;c=(CORAL,CREAM)[i//2%2] if abs(m)>.93 else tone[sum((m+1)*8>k for k in cut)];b.add([on_(l,t*q,.02) for l,t,q in ((ls[i],t0,w[0]),(ls[i],t1,w[0]),(ls[i+1],t1,w[1]),(ls[i+1],t0,w[1]))],[[0,1,2,3]],c,False,None,.03)
   if level()<2 and i:U=np.linspace(-.92,.92,9)*w[0];P=[on_(ls[i]+d,u,.024) for d in (-.03,.03) for u in U];b.add(P,[[k,k+1,10+k,9+k] for k in range(8)],'5e4634',False,None,0)
  for tip in range(14*int(a//14),int(e)+14,14):
   if tip-4.2<a or tip+1.8>e:continue
   for v0,v1,c,h in ((-.12,1.72,CREAM,.045),(.12,1.48,GOLD,.055)):
    for s_ in (-1,1):us=np.linspace(0,5,seg(6,3));P=[on_(tip-.8*u+v,s_*u,h) for v in (v0,v1) for u in us];n_=len(us);b.add(P,[[k,k+1,n_+k+1,n_+k][::s_] for k in range(n_-1)],worn(c,.0,1.,.1),False,None,0)
 return {'cedar':b}
MODELS={'Kick 4 • deck':ramp,'Kick 4 • trim':ramp_trim,'Course sign':pool_sign,'Course sign.001':pipe_sign,'PASS_Post':post,'Dam derby • gate':dam_gate,'Dam gate • winches':dam_trim,'LOCK • rising barrier':barrier,'Dam sign':dam_sign,'Open Pipe • planks':pipe_planks}
MODELS.update({f'Slope rocks {k+1}':slope(k) for k in range(PARTS)});MODELS.update({f'Hill grass {k+1}':lambda k=k:meadow(k) for k in range(4)});MODELS.update({f'Road edge {k+1}':lambda k=k:skirt(k) for k in range(PARTS)})
if __name__=='__main__':save(FOLDER,'track',MODELS,('Kick 4 • deck','Dam derby • gate'),None,{f'Slope rocks {k+1}_Solid':stop(k) for k in range(PARTS)});print([len(q) for q in SOLID],'rocks stop the car')
