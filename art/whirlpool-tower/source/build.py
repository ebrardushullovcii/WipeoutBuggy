# Gurgle and all his upgrade parts. blender -b --factory-startup -P build.py -- save
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
from kit import *
from tiers import PARTS,visible,legal
if __name__=='__main__' and 'keep' not in sys.argv:bpy.ops.wm.read_factory_settings(use_empty=True)
scn=bpy.context.scene;scn.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
MATS=materials();P={};WM={};rng=random.Random
def link(name,me,parent,M):
 o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.rotation_mode='QUATERNION'
 L=WM[parent].inverted()@M if parent else M
 if parent:o.parent=P[parent]
 o.location,o.rotation_quaternion,o.scale=L.decompose();P[name]=o;WM[name]=M;return o
def done(name,parent=None,origin=O,angle=50):
 'the mesh was made in world space, origin is its pivot'
 origin=V(origin);G.vs=[V(p)-origin for p in G.vs];return link(name,finish(name,MATS,angle),parent,Matrix.Translation(origin))
def put(name,parent,M,angle=50):return link(name,finish(name,MATS,angle),parent,M)   # the mesh was made in its own space

# ───────── the shape of a toilet, seen from above: round nose in front, flatter at the back ─────────
def plan(a,sx,f,b,y0=0):
 'a=0 is the front, + goes to +X. sx half width, f reach to the front, b reach to the back'
 s,c=sin(a),cos(a);e=.80 if c<0 else 1
 return V((sx*copysign(abs(s)**e,s),y0-(f*c if c>0 else -b*abs(c)**e),0))
def loft(L,m,n=48,k=5,cols=None,uv=None,closed=False,cap=(False,False),raw=False):
 'L: (z,sx,f,b) from bottom to top, smoothly joined'
 Q=[]
 for i in range(len(L)-1):
  p0,p1,p2,p3=L[max(0,i-1)],L[i],L[i+1],L[min(len(L)-1,i+2)]
  for j in range(k):
   t=j/k;Q.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)))
 Q.append(tuple(L[-1]));N=len(Q)-1
 sheet_grid(lambda u,v:(lambda q:plan(tau*(u-.5),q[1],q[2],q[3])+Z*q[0])(Q[int(round(v*N))]),n,N,m,uv or (lambda u,v:(tw(u*6+1e-6) if 0<u<1 else 0,v)),True,raw)
 for on,q,f in((cap[0],Q[0],-1),(cap[1],Q[-1],1)):
  if on:b=len(G.vs);G.vs.extend([plan(tau*i/n,q[1],q[2],q[3])+Z*q[0] for i in range(n)]);face(list(range(b,b+n))[::f],m,smooth=False)
 return Q
def ringo(z,sx,f,b,r,m,n=48,k=8,rz=None,w=None):
 'a roll that follows the shape'
 pts=[plan(tau*i/n,sx,f,b)+Z*z for i in range(n)];rows=[]
 for i,p in enumerate(pts):
  t=(pts[(i+1)%n]-pts[i-1]).normalized();o=t.cross(Z);rows.append([p+o*(r*cos(tau*j/k))+Z*((rz or r)*sin(tau*j/k)) for j in range(k)])
 join(rows,m,n=k,closed=True,cap=False,rep=1)
# ───────── ground ─────────
start()
box(Z*.05,(7.9,7.5,.10),navy,.02);
for i in(0,1):
 for j in(0,1):sheet_grid(lambda u,v:V((-3.85+3.85*(i+u),-3.65+3.65*(j+v),.112)),1,1,marble,smooth=False)

for s in(-1,1):box(V((0,s*3.72,.10)),(7.9,.10,.09),gold,.01);box(V((s*3.92,0,.10)),(.10,7.4,.09),gold,.01)
done('GU_Ground')
# ───────── plinth on lion paws ─────────
start()
loft([(1.42,2.5,2.75,2.75),(1.50,2.85,3.05,3.0),(1.78,2.85,3.05,3.0),(1.86,2.5,2.75,2.75)],navy,44,2,cap=(True,True));ringo(1.64,2.86,3.06,3.01,.10,gold,44,6);ringo(1.88,2.44,2.66,2.7,.09,gold,44,6)
def paw(a,fw):
 d=polar(a);u=Z.cross(d);p=d*3.05
 pts=[d*2.1+Z*1.72,d*2.75+Z*1.75,d*3.15+Z*1.30,d*2.98+Z*.80,d*3.08+Z*.42];pipe(pts,[.34,.52,.50,.38,.46],gold,12)
 for s in(-1,1):pipe([d*2.45+u*s*.35+Z*1.72,d*2.75+u*s*.62+Z*1.55,d*2.62+u*s*.66+Z*1.25,d*2.50+u*s*.52+Z*1.32],[.16,.17,.13,.05],gold,7)
 ball(p+Z*.36+d*.10,(.66,.62,.36),gold,14,8,(u,d,Z))
 for i in range(4):
  x=(i-1.5)*.31;q=p+u*x+d*(.62-.10*abs(i-1.5))+Z*.27;ball(q,(.19,.34,.25),gold,10,6,(u,d,Z));pipe([q+d*.20+Z*.05,q+d*.42+Z*.02,q+d*.52-Z*.12],[.10,.075,.01],ivory,6)
for a in(-pi*.27,-pi*.73,pi*.27,pi*.73):paw(a,1)
done('GU_Body','GU_Ground')
# ───────── the bowl: his belly ─────────
RIM=6.35;RS=(3.02,3.72,2.25)                      # rim height, and its half width, front, back
BL=[(1.86,2.0,2.05,2.35),(2.15,1.95,2.0,2.3),(2.55,1.42,1.38,2.05),(3.15,1.30,1.22,1.95),(3.75,1.75,1.85,2.0),(4.6,2.55,3.02,2.12),(5.5,2.95,3.60,2.22),(6.2,3.02,3.72,2.25)]
def basin(m=porc,deco=True,band=gold,q_=1.):
 N_56=int(56*q_)
 loft(BL,m,N_56,5 if q_==1 else 3);loft([(RIM-.15,*RS),(RIM,*[r-.06 for r in RS]),(RIM+.02,2.5,3.15,1.75),(RIM-.35,2.36,3.0,1.6),(5.3,2.0,2.55,1.35),(4.7,1.1,1.5,.8)],porc2 if m==porc else m,N_56,2)
 for z,r in((2.0,.09),(6.02,.10)):q=[x for x in BL if abs(x[0]-z)<.3][0];ringo(z,q[1]+.02,q[2]+.02,q[3]+.02,r,band,N_56,6)
 ringo(3.0,1.31,1.23,1.95,.10,band,N_56-8,6)
 if deco:                                          # the painted band sits just above the porcelain
  def f(u,v):
   z=4.32+1.45*v;i=next(i for i in range(len(BL)-1) if BL[i+1][0]>=z);a,b=BL[i],BL[i+1];t=(z-a[0])/(b[0]-a[0]);t=t if i!=5 else t;q=[x+(y-x)*t for x,y in zip(a,b)];return plan(tau*(u-.5)*.86,q[1]+.075,q[2]+.075,q[3]+.075)+Z*z
  sheet_grid(f,N_56,5 if q_==1 else 3,TN['bowl'],raw=True)
 for s in(-1,1):                                   # the trap: the curl every toilet has on its side
  pts=[V((s*1.05,-.2,3.3)),V((s*1.35,.55,2.75)),V((s*1.45,1.25,2.9)),V((s*1.42,1.6,3.6)),V((s*1.40,2.0,4.1)),V((s*1.35,2.45,3.6)),V((s*1.25,2.6,2.7)),V((s*1.2,2.6,2.0))]
  C=[]
  for i in range(len(pts)-1):
   a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)];C+=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in((0,.33,.67) if q_==1 else(0,.5))]
  pipe(C+[pts[-1]],[.35]+[.48]*(len(C)-1)+[.46],m,12 if q_==1 else 9)
start();basin();done('GU_Bowl','GU_Body')
start();basin(q_=.68);BOWL2=finish('C3_Bowl',MATS)
# ───────── seat, water, tongue ─────────
HINGE=V((0,2.05,7.02))
def seat():
 n=56;pr=[(1.05,0),(1.10,.14),(1.08,.34),(.98,.46),(.84,.44),(.75,.30),(.75,.06),(.82,0)]
 rows=[[plan(tau*i/n,RS[0]*k,RS[1]*k,RS[2]*(k if k>.9 else k*.94))+Z*(RIM+.03+h) for k,h in pr] for i in range(n)]
 join(rows[::-1],purple,len(pr),True,False,True,rep=1);ringo(RIM+.28,RS[0]*1.10,RS[1]*1.10,RS[2]*1.10,.075,gold,56,6)
 for s in(-1,1):rod(V((s*1.15,2.35,RIM+.1)),V((s*1.15,2.35,RIM+.85)),.20,gold,12,.03);rod(V((s*.75,2.2,RIM+.66)),V((s*1.6,2.2,RIM+.66)),.24,gold,14,.04)
start();seat();done('GU_Seat','GU_Body',V((0,2.3,RIM+.2)))
def pool(r=(2.28,2.92,1.55),z=0):
 n=40;K=(1,.66,.33,.03);b=len(G.vs)
 for q in K:
  for i in range(n):G.vs.append(plan(tau*i/n,r[0]*q,r[1]*q,r[2]*q)+Z*(z-.35*(1-q)**2+.05*sin(i*tau*5/n)*q))
 for j in range(3):
  for i in range(n):
   p=(i+1)%n;f=lambda J,I:(.5+.47*K[J]*sin(tau*I/n),.5-.47*K[J]*cos(tau*I/n));face([b+j*n+i,b+j*n+p,b+(j+1)*n+p,b+(j+1)*n+i],TN['whirl'],[f(j,i),f(j,i+1),f(j+1,i+1),f(j+1,i)],True,True)
start();n=40;K=(1,.66,.33,.03)                     # a round disc, so it can spin inside the oval
b=len(G.vs)
for q in K:
 for i in range(n):a=tau*i/n;G.vs.append(V((2.35*q*sin(a),-2.35*q*cos(a),-.30*(1-q)**2+.06*sin(a*5+q*4)*q)))
for j in range(3):
 for i in range(n):p=(i+1)%n;f=lambda J,I:(.5+.47*K[J]*sin(tau*I/n),.5-.47*K[J]*cos(tau*I/n));face([b+j*n+i,b+j*n+p,b+(j+1)*n+p,b+(j+1)*n+i],TN['whirl'],[f(j,i),f(j,i+1),f(j+1,i+1),f(j+1,i)],True,True)
put('GU_Water','GU_Body',Matrix.Translation((0,-.55,6.02)))
start()
sheet_grid(lambda u,v:V(((1.05-.25*v**3)*(2*u-1)*(1 if v<.99 else .6),1.2-4.15*v,.05+.55*sin(pi*(.15+.8*v))+.16*(2*u-1)**2-.10*exp(-((2*u-1)/.16)**2))),12,12,tongue,flip=True)
sheet_grid(lambda u,v:V(((1.05-.25*v**3)*(2*u-1)*(1 if v<.99 else .6),1.2-4.15*v,-.22+.55*sin(pi*(.15+.8*v))+.02)),6,8,tongue)
# and the back of his throat, so nobody can look through him
sheet_grid(lambda u,v:plan(pi*.5+pi*u,2.75,3.4,1.75)+Z*(.05+2.0*v*sin(pi*u)**.5),20,4,mouth,flip=True)
put('GU_Tongue','GU_Body',Matrix.Translation((0,0,6.25)))
# ───────── the lid: his head. Made shut, opened by its hinge ─────────
OPEN=-17
LS=(3.32,4.02,2.0);LZ=RIM+.62-HINGE.z
def lid(n=56):
 'in the space of the hinge, y goes back'
 off=V((0,-HINGE.y,LZ))
 def lay(k,h):return [plan(tau*(i/n-.5),LS[0]*k,LS[1]*k,LS[2]*(k*.55+.45))+off+Z*h for i in range(n+1)]
 prof=[(.90,.0),(1.0,.02),(1.045,.16),(1.045,.40),(1.0,.56),(.965,.66),(.95,1.05),(.90,1.55),(.78,1.98),(.58,2.26),(.32,2.40),(.02,2.44)]
 R_=[lay(*q) for q in prof];N=len(R_)-1
 sheet_grid(lambda u,v:R_[int(round(v*N))][int(round(u*n))],n,N,porc,lambda u,v:(tw(u*6+1e-6) if 0<u<1 else 0,v))
 b0=len(G.fs)-n*N                                   # the rim is his upper lip: purple
 x,y,w,h=RECT[purple]
 for j in range(0,5):
  for i in range(n):
   f=b0+j*n+i;s=f*4
   for q,(uu,vv) in enumerate(((i/n,j/5),((i+1)/n,j/5),((i+1)/n,(j+1)/5),(i/n,(j+1)/5))):G.uvs[s+q]=(x+w*(.02+.96*uu),y+h*(.02+.96*vv))
 for kk,hh,rr in((1.0,.60,.085),(.905,1.55,.05)):pipe([p for p in lay(kk,hh)[:-1]],rr,gold,6,True)
 I_=[lay(.90,.0),lay(.86,.10),lay(.84,.8),lay(.6,1.5),lay(.05,1.7)];sheet_grid(lambda u,v:I_[int(round(v*4))][int(round(u*n))],n,4,mouth,flip=True)
 for i in range(9):                                  # good teeth, he can afford it
  a=(i-4)*.245;q=plan(a,LS[0]*.90,LS[1]*.90,LS[2])+off+Z*.06;q2=plan(a+.02,LS[0]*.90,LS[1]*.90,LS[2])+off+Z*.06;t=(q2-q).normalized();d=t.cross(Z);g=.62-.10*abs(i-4)/4
  slab(q,t,Z,d,[(-.33,.12),(-.31,-g*.72),(-.22,-g),(.22,-g),(.31,-g*.72),(.33,.12)],.20,gold if i==6 else ivory,.05)
 return off
def head_(n=56,e_=1.):
 off=lid(n)
 FD_=lambda x,z:None
 # nose: a brass push button, turned up a little
 q=plan(0,LS[0]*.95,LS[1]*.95,LS[2])+off+Z*1.02;nd=V((0,-1,.38)).normalized();rod(q-nd*.2,q+nd*.22,.52,brass,int(24*e_),.05);rod(q+nd*.18,q+nd*.40,.40,gold,int(24*e_),.08);ball(q+nd*.38,(.30,.30,.10),gold,16,6,(X,nd.cross(X)*-1,nd))
 global EP,ER
 EP={s:V((s*1.22,-HINGE.y-2.55,LZ+2.28)) for s in(-1,1)};ER={-1:1.0,1:1.0}
 for s in(-1,1):
  e=EP[s];rod(e-Z*.9+Y*.35,e-Z*.15+Y*.12,1.12,porc,int(26*e_),.10);ring(e+Y*.02-Z*.18,V((0,-.25,1)),1.06,.10,gold,int(28*e_),6 if e_==1 else 5)
  b=len(G.vs)                                          # lower lids
  def low(u,v):a=pi*(1+u);z=-(1.25-.72*v);r=ER[s]+.05;return e+V((r*cos(z)*cos(a),r*cos(z)*sin(a),r*sin(z)))
  sheet_grid(low,16,3,purple);pipe([low(i/14,1) for i in range(15)],.045,navy,5)
 for s in(-1,1):rod(V((s*.75,0,.05)),V((s*1.6,0,.05)),.17,gold,12,.03);box(V((s*1.15,.12,.10)),(.5,.34,.14),gold,.03)
 
start();head_()
LIDM=Matrix.Translation(HINGE)@turn(OPEN,'X')
put('GU_Lid','GU_Body',LIDM);start();head_(38,.7);LID2=finish('C3_Lid',MATS)
start();ball(O,1.0,ivory,30,16)
def disc(r,m,off,cx=0,cz=0,n=28,k=(1,.72,.4,.02),R0=1.0):
 b=len(G.vs)
 for q in k:
  for i in range(n):x,z=cx+r*q*cos(tau*i/n),cz+r*q*sin(tau*i/n);G.vs.append(V((x,-sqrt(max(.01,(R0+off)**2-x*x-z*z)),z)))
 for j in range(len(k)-1):
  for i in range(n):q=(i+1)%n;f=lambda jj,ii:(.5+.5*k[jj]*cos(tau*ii/n),.5+.5*k[jj]*sin(tau*ii/n));face([b+j*n+i,b+j*n+q,b+(j+1)*n+q,b+(j+1)*n+i],m,[f(j,i),f(j,i+1),f(j+1,i+1),f(j+1,i)])
disc(.52,iris,.015);disc(.30,rub,.03);disc(.12,ivory,.045,.15,.15,14,(1,.5,.02));disc(.06,ivory,.045,-.15,-.15,10,(1,.02))
E1=finish('GU_Eye',MATS)
start()
def lidf(u,v):a=pi*(1+u);e=pi/2*v*.96;r=1.07;return V((r*cos(e)*cos(a),r*cos(e)*sin(a),r*sin(e)))
sheet_grid(lidf,26,8,purple);pipe([lidf(u/18,0)*1.01 for u in range(19)],.055,navy,6);L1=finish('GU_Upper',MATS)
start();pts=[V((x*1.05,-.05-.14*(1-x*x),.26*(1-x*x)-.1)) for x in[-1+j/8 for j in range(17)]];pipe(pts,[.07+.17*(1-abs(j/8-1)**2.6) for j in range(17)],purple,12);B1=finish('GU_Brow',MATS)
start();ring(O,Y,1.13,.10,gold,32,7);b=len(G.vs);lat(Y*-.02,-Y,[(0,1.10),(.06,.6),(.09,.02)],glass+porc2,24,False);pipe([V((1.13,0,-.1)),V((1.55,.1,-.9)),V((1.9,.5,-1.7)),V((1.95,1.2,-1.9)),V((1.9,1.9,-1.35))],.045,gold,6);MO=finish('GU_Monocle',MATS)
FIX=turn(-OPEN*.9,'X')                                # the eyes look straight ahead although the lid is open
for s,n in((-1,'L'),(1,'R')):
 E=LIDM@Matrix.Translation(EP[s]);link('GU_Eye_'+n,E1,'GU_Lid',E@FIX@turn(-6-s*4,'Z')@turn(5,'X'));link('GU_Upper_'+n,L1,'GU_Lid',E@FIX@turn(s*8,'Z')@turn(-22 if s<0 else -32,'X'))
 link('GU_Brow_'+n,B1,'GU_Lid',E@FIX@Matrix.Translation((0,-.35,1.22 if s<0 else 1.48))@turn(-10 if s<0 else -16,'Y'))
link('GU_Monocle',MO,'GU_Lid',LIDM@Matrix.Translation(EP[1])@FIX@Matrix.Translation((.02,-.86,0)))
def crown(k=1.,n=24,q=1):
 lat(O,Z,[(0,.95*k),(.10*k,1.02*k),(.30*k,1.02*k),(.38*k,.96*k)],gold,n,False);lat(O,Z,[(0,.95*k),(.38*k,.90*k)],velvet,n,False);b=len(G.vs)
 for sgn in(1,-1):
  sheet_grid(lambda u,v:(lambda a,h:polar(a)*(.98+.10*v+.02*sgn)*k+Z*(.36+h*v)*k)(tau*u,.18+.72*(1-abs(((u*7)%1)*2-1))**1.0),(70,42)[q!=1],2,gold,flip=sgn<0)
 for i in range(7):a=tau*(i+.5)/7;ball(polar(a)*1.10*k+Z*1.32*k,.13*k,purple,8,6);ball(polar(a+tau/14)*1.03*k+Z*.20*k,(.10*k,.10*k,.10*k),(red,teal)[i%2],8,5)
 ball(Z*.30*k,(.88*k,.88*k,.50*k),velvet,20,8)
start();ball(V((0,0,-.12)),(1.28,1.05,.34),velvet,20,9);[ball(V((s*1.18,-.1,-.12)),(.12,.12,.16),gold,8,5) for s in(-1,1)];crown(.98);CROWNM=LIDM@Matrix.Translation((0,-HINGE.y-1.55,LZ+4.15))@turn(-OPEN,'X')@turn(-6,'Y');rod(V((0,.1,-1.9)),V((0,0,-.3)),.55,porc,16,.05);put('GU_Crown','GU_Lid',CROWNM);start();ball(V((0,0,-.12)),(1.28,1.05,.34),velvet,14,6);crown(.98,16,.6);rod(V((0,.1,-1.5)),V((0,0,-.3)),.55,porc,12,.05);CROWN2=finish('C3_Crown',MATS)
# ───────── cistern, lever, chain ─────────
start();CB,CT=11.5,14.5;CW,CD=2.45,1.0;CY=3.85
for s in(-1,1):pipe([V((s*.95,2.68,1.9)),V((s*.95,2.68,4.6)),V((s*.95,2.8,5.6)),V((s*.95,3.3,7.0)),V((s*.95,3.62,8.2)),V((s*.95,3.7,9.2)),V((s*.95,3.7,CB+.1))],.20,brass,14);[level(z,.29,.22,gold,.04,14,V((s*.95,y,0))) for z,y in((2.6,2.68),(4.5,2.68),(9.3,3.7),(11.1,3.7))]
pipe(curve(V((0,1.7,5.0)),V((0,3.1,4.9)),V((0,3.1,5.6)),V((0,3.3,7.0)),7)+[V((0,3.62,8.2)),V((0,3.72,9.2)),V((0,3.72,CB+.1))],.36,brass,16);[level(z,.47,.26,gold,.05,18,V((0,3.72,0))) for z in(9.3,11.2)]
box(V((0,3.7,10.1)),(2.4,.24,.24),brass,.04);box(V((0,2.7,3.6)),(2.4,.2,.2),brass,.04)
sq=lambda k,h=0:[(k*a,k*b+h) for a,b in rect(1,1,.10,3)]
def tank(z,w,d,m):return [V((x*w*2,CY+y*d*2,z)) for x,y in rect(1,1,.10,3)]
rows=[tank(z,w,d,0) for z,w,d in((CB-.15,1.6,.6),(CB,2.2,.85),(CB+.35,2.38,.95),(CB+.5,CW,CD),(CT-.35,CW,CD),(CT-.2,CW+.12,CD+.1),(CT,CW+.22,CD+.18),(CT+.18,CW+.22,CD+.18),(CT+.30,CW+.05,CD+.05),(CT+.42,1.9,.72))]
join(rows,porc,len(rows[0]),True,True,False,lambda i,j:gold if j in(1,5,6,7) else porc)
for sg in(-1,1):b=len(G.vs);yy=CY+sg*(CD+.012);G.vs.extend([V((x*sg*-1,yy,z)) for x,z in((-2.12,CB+.62),(2.12,CB+.62),(2.12,CT-.45),(-2.12,CT-.45))]);face([b,b+1,b+2,b+3],TN['cistern'],[(0,0),(1,0),(1,1),(0,1)],False)
c=V((0,CY,CT+.42));slab(c+Z*.62,X,Z,F,[(-1.25,-.65),(1.25,-.65),(1.0,.1),(.55,.55),(0,.95),(-.55,.55),(-1.0,.1)],.36,gold,.06);sticker(c+Z*.52+F*.19,F,1.15,1.15,crest,True);sticker(c+Z*.52-F*.19,Y,1.15,1.15,crest,True)
for s in(-1,1):ball(V((s*2.2,CY,CT+.55)),.28,gold,12,8);rod(V((s*2.2,CY,CT+.2)),V((s*2.2,CY,CT+.4)),.16,gold,10)
rod(V((CW-.1,CY,CT-.75)),V((CW+.42,CY,CT-.75)),.24,brass,14,.03)
# number plate hangs on the cistern
b=V((-1.55,CY-CD-.12,CB+1.02))
done('GU_Cistern','GU_Body')
LV=V((CW+.40,CY,CT-.75));start();beam(LV-X*.45,LV+X*1.25-Z*.12,(.26,.18),gold,.03);ball(LV,.30,gold,12,8);ball(LV+X*1.25-Z*.12,.20,gold,10,6);done('GU_Lever','GU_Body',LV)
CP=LV+X*1.25-Z*.12;start();nL=21;LEN=6.9
for i in range(nL):
 z=-.18-(LEN/nL)*i;a=(X if i%2 else Y);pts=[Z*(z-.17+.24*cos(tau*q/8)*1.0)+a*.115*sin(tau*q/8) for q in range(8)];pipe(pts,.042,gold,5,True)
zb=-LEN-.25;lat(Z*zb,-Z,[(-.12,.05),(0,.16),(.12,.15),(.30,.26),(.75,.40),(1.15,.36),(1.38,.18),(1.42,.02)],porc,18,True,lambda i,j:gold if j<2 else purple if j==3 else porc)
for s in(-1,1):b=len(G.vs);c=V((.0,s*.0,zb+.0))
slab(V((0,-.12,zb+1.15)),X,Z,F,rect(1.15,1.15,.12,2),.06,gold,.01);sticker(V((0,-.155,zb+1.15)),F,1.10,1.10,flush);sticker(V((0,-.085,zb+1.15)),Y,1.10,1.10,flush)
done('GU_Chain','GU_Body',CP) if 0 else put('GU_Chain','GU_Body',Matrix.Translation(CP))
# ───────── arms: brass pipes, white gloves, perfect manners. Each part points down its own -Z ─────────
AL=2.5;SH={s:V((s*3.55,.15,5.15)) for s in(-1,1)}
start()
pipe([V((0,2.55,5.0)),V((-2.2,2.5,5.05)),V((-3.2,2.0,5.12)),V((-3.35,1.0,5.15)),V((-3.35,.15,5.15))],.24,brass,12);pipe([V((0,2.55,5.0)),V((2.2,2.5,5.05)),V((3.2,2.0,5.12)),V((3.35,1.0,5.15)),V((3.35,.15,5.15))],.24,brass,12)
for s in(-1,1):rod(V((s*3.1,.15,5.15)),V((s*3.42,.15,5.15)),.58,gold,20,.05);pins(V((s*3.4,.15,5.15)),X*s,.44,8,.06,navy)
done('GU_Yoke','GU_Body')
def aim(p,f,n):
 z=-V(f).normalized();y=-V(n);y=(y-z*y.dot(z)).normalized();x=y.cross(z);M=Matrix((x,y,z)).transposed().to_4x4();M.translation=p;return M
def elbow(S,W,pole,a=AL,b=AL):
 d=W-S;L=min(d.length,a+b-.01);w=d.normalized();t=(a*a-b*b+L*L)/(2*L);h=sqrt(max(0,a*a-t*t));q=V(pole)-w*V(pole).dot(w);return S+w*t+q.normalized()*h
def arm(s,W,pole,fingers,palm):
 'world matrices of upper arm, forearm and hand. Each turns the short way from the one before, so nothing flips'
 S=SH[s];E_=elbow(S,W,pole);u=(E_-S).normalized();w=(W-E_).normalized();W=E_+w*AL;d0=V((s*.8,0,-.6))
 U=d0.rotation_difference(u).to_matrix().to_4x4()@aim(O,d0,F);L=u.rotation_difference(w).to_matrix().to_4x4()@U
 return Matrix.Translation(S)@U,Matrix.Translation(E_)@L,aim(W,fingers,palm)
start();ball(O,.46,gold,16,10);lat(O,-Z,[(.1,.30),(AL,.28)],brass,16,True,rep=2)
for z in(.55,AL-.45):rod(-Z*(z-.11),-Z*(z+.11),.38,gold,16,.03)
ball(-Z*AL,.38,gold,14,9);UA=finish('GU_ArmU',MATS)
start();lat(O,-Z,[(.1,.27),(AL-.1,.25)],brass,16,True,rep=2);rod(-Z*.5,-Z*.7,.36,gold,16,.03);FA=finish('GU_ArmF_R',MATS)
start();lat(O,-Z,[(.1,.27),(AL-.1,.25)],brass,16,True,rep=2);lat(-Z*.75,-Z,[(0,.32),(0,.78),(.05,.84),(1.0,.84),(1.05,.78),(1.05,.32)],paper,26,False,rep=2);rod(-Z*.60,-Z*.75,.42,gold,16,.03);rod(-Z*1.80,-Z*1.95,.42,gold,16,.03);FL=finish('GU_ArmF_L',MATS)   # the roll lives on his forearm
def cuff():lat(O,-Z,[(-.14,.40),(-.08,.52),(.12,.54),(.18,.44),(.30,.32)],purple,18,True,lambda i,j:gold if j==2 else purple)
def fist(s):
 'closed around a rod that runs along local X, 0.75 below the wrist'
 start();cuff();ball(V((0,.02,-.66)),(.46,.34,.46),paper,18,11)
 for i in range(4):x=(i-1.5)*.24;pipe([V((x,.05,-.95)),V((x,-.20,-1.08)),V((x,-.46,-.90)),V((x,-.44,-.62)),V((x,-.28,-.52))],[.15,.16,.15,.13,.07],paper,9)
 pipe([V((-.30,-.05,-.42)),V((-.42,-.34,-.45)),V((-.34,-.56,-.62)),V((-.12,-.62,-.70))],[.15,.16,.14,.07],paper,9);return finish('GU_HandG_R',MATS)
def pinch(s):
 'thumb and finger hold the paper, the little finger stays out, of course'
 start();cuff();ball(-Z*.66,(.44,.27,.46),paper,18,11)
 pipe([V((s*.30,0,-.95)),V((s*.32,-.22,-1.25)),V((s*.30,-.42,-1.36))],[.15,.15,.09],paper,9);pipe([V((s*.10,0,-1.0)),V((s*.08,-.20,-1.36)),V((s*.05,-.42,-1.42))],[.15,.15,.08],paper,9)
 pipe([V((s*-.12,.0,-1.0)),V((s*-.16,-.10,-1.42)),V((s*-.16,-.30,-1.58))],[.15,.14,.07],paper,9);pipe([V((s*-.34,.02,-.88)),V((s*-.60,.08,-1.24)),V((s*-.78,.10,-1.58))],[.13,.13,.06],paper,9)
 pipe([V((s*.34,-.05,-.45)),V((s*.52,-.30,-.78)),V((s*.42,-.48,-1.18))],[.16,.16,.08],paper,9);return finish('GU_HandG_L',MATS)
HM={1:fist(1),-1:pinch(-1)};LRN={-1:'L',1:'R'}
REST={-1:arm(-1,V((-5.2,-3.15,6.4)),V((-1,.4,-.5)),V((.55,-.55,.35)),V((.2,-.3,-1))),1:arm(1,V((5.35,-1.9,5.85)),V((1,.5,-.6)),V((-.25,-1,0)),V((-1,.25,0)))}
for s in(-1,1):
 n=LRN[s];M=REST[s];link('GU_Arm_'+n,UA,'GU_Yoke',M[0]);link('GU_Fore_'+n,FL if s<0 else FA,'GU_Arm_'+n,M[1]);link('GU_Hand_'+n,HM[s],'GU_Fore_'+n,M[2])
GRIP=REST[1][2]@Matrix.Translation((0,-.20,-.78))
start();rod(-X*2.2,X*2.1,.13,gold,12,.03);ball(-X*2.2,.24,gold,10,7);lat(X*-.9,X,[(0,.13),(.1,.20),(.2,.13)],gold,12);lat(X*2.0,X,[(0,.13),(.18,.24),(.36,.16)],gold,12)
pipe([X*2.2,X*2.55],[.16,.18],gold,10)
for i in range(4):
 y=(i-1.5)*.42;pipe([V((2.5,0,0)),V((2.75,0,y*.8)),V((3.1,-.05,y)),V((3.8,-.10,y)),V((4.35,.02,y*.96))],[.15,.14,.12,.10,.02],gold,8)
put('GU_Fork','GU_Hand_R',GRIP)
start();TIP=REST[-1][2]@V((-.18,-.46,-1.30))
sheet_grid(lambda u,v:TIP+V((.05+(u-.5)*1.25+.10*sin(v*5),-.06+.16*sin(v*4+u*2.2),.10-1.75*v)),6,10,paper,lambda u,v:(u*.5,v),flip=True);sheet_grid(lambda u,v:TIP+V((.05+(u-.5)*1.25+.10*sin(v*5),-.03+.16*sin(v*4+u*2.2),.10-1.75*v)),6,10,paper,lambda u,v:(u*.5,v))
done('GU_Paper','GU_Hand_L',TIP)
exec(compile(open(os.path.join(SRC,'upgrades.py')).read(),'upgrades.py','exec'))
def tri(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def total(a,s):return sum(tri(P[n]) for n in visible(a,s))
assert set(P)=={n for n,_,_ in PARTS},set(P)^{n for n,_,_ in PARTS}
if __name__=='__main__':
 for n in P:print(f'{n:16} {tri(P[n]):6}')
 for a,s in((0,0),(3,0),(6,0),(6,2),(0,3),(0,6),(2,6),(5,2),(2,5)):print('TOTAL',a,s,total(a,s))
 if 'save' in sys.argv:
  from save import save;save(P,WM)
