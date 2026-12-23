"""Widen the island around the original half-metre stunt terrain."""
import os
from land import *
import land as core
gx=np.r_[np.arange(-272,-76),np.arange(-76,86,.5),np.arange(86,273)]
gy=np.r_[np.arange(-126,-78),np.arange(-78,80,.5),np.arange(80,327)]
x,y=np.meshgrid(gx,gy)
def at(field,a,b):
 i=min(len(gx)-2,max(0,int(a//1+272 if a< -76 else (a+76)*2+196 if a<86 else a//1+434)))
 j=min(len(gy)-2,max(0,int(b//1+126 if b< -78 else (b+78)*2+48 if b<80 else b//1+284)))
 t=(a-gx[i])/(gx[i+1]-gx[i]);u=(b-gy[j])/(gy[j+1]-gy[j])
 return float(mix(mix(field[j,i],field[j,i+1],t),mix(field[j+1,i],field[j+1,i+1],t),u))
def height(a,b):return at(H,a,b)
def orig(f):return f[np.clip((y*2+216).astype(int),0,432),np.clip((x*2+216).astype(int),0,432)]
def bump(a,b,w,h):return np.exp(-((x-a)/w)**2-((y-b)/h)**2)
N=noise(x,y);M=noise(x*.23,y*.23);Q=noise(x*3,y*3)
outer=np.maximum(abs(x),abs(y-100)+46)
rim=197*((abs(x-4)/238)**2.75+(abs(y-103)/188)**2.75)**(1/2.75)+7*S(x*.053+y*.015)+6*C(.081*y+.021*x)+2*M+N*.41
rim+=24*bump(-190,66,37,35)+25*bump(200,146,33,61)+26*bump(-35,265,40,38)+24*bump(122,-45,35,40)+31*bump(-118,257,44,45)
swell=10.8+2.4*S(x*.08+y*.035)+2.1*C(y*.111-.031*x)+1.4*M+.09*N+.024*Q+1.2*S(.142*x-.05*y)
for a,b,w,h,l in [(-106,29,22,24,6),(-112,192,22,35,7),(-68,119,22,25,-4),(134,82,21,29,6),(71,204,32,26,5.5),(-139,118,25,20,4.4),(94,28,16,14,6),(-176,26,36,12,-4)]:
 swell+=l*bump(a,b,w,h)
H=mix(-.23+.028*M,swell,smooth(198,140,rim))
H+=smooth(203,187,rim)*smooth(141,184,rim)*(.54+.43*M)
# The whole south cove, falls, rollers and launch are in their approved positions.
retain=smooth(104,58,abs(x))*smooth(91,55,y)*smooth(-100,-80,y)
retain=np.maximum(retain,smooth(41,18,np.hypot(x-75,y+52)))
H=mix(H,orig(core.H),retain)
J=abs(y+44);pool_dist=orig(core.pool_dist);marks=orig(core.marks)*retain;fan=orig(core.fan)*retain
F=orig(core.F);E=orig(core.E);U=orig(core.U);B=orig(core.B)
old=orig(core.D);T0=orig(core.T);A0=orig(core.A)
tank=(32,104,17)
# Designs use a plan-view centreline. Heights are resampled on the finished mesh.
approach=path([(-157,-46,.26),(-145,-38,2.2),(-121,-32,5.3),(-97,-39,6.9),(-79,-51,5.6),(-57,-50,5),(-37,-46,5.8),(-25,-29,10.4)])
r1=np.vstack([approach[:-1],main[36:121],path([(55,17,12.3),(49,34,12.1),(56,54,13.8),(60,69,15.4),(53,84,17),(43,93,17)])[1:]])
r2=path([(226,21,.23),(208,25,2.4),(181,19,5.7),(156,23,9.1),(141,43,12.6),(141,63,13.9),(124,78,12.1),(99,74,13.6),(80,83,15.6),(69,100,17),(58,106,17),(50,107,17)])
r3=path([(-219,168,.26),(-204,162,2.7),(-181,141,7.3),(-152,137,11.2),(-132,153,12.7),(-108,166,10.1),(-85,157,9.5),(-74,130,12),(-52,108,13.4),(-30,99,14.5),(-16,92,16.5),(1,88,17),(21,94,17)])
r4=path([(113,283,.21),(108,265,3.1),(89,245,8.4),(64,241,10.6),(38,248,11.8),(14,236,9.8),(9,208,11.7),(17,186,13.6),(2,164,14.3),(-7,142,15),(-2,123,16.8),(10,113,17),(20,114,17)])
routes=[r1,r2,r3,r4];names=['Shipwreck','Beacon','Orchard','High Tide']
race=path([(32,161,13.6),(63,165,13.9),(93,157,12.2),(121,135,9.5),(152,133,6.1),(178,146,3.1),(205,146,3),(230,146,3)])
D=np.full_like(x,1.e6);A=D.copy();T=D.copy()
def roadbed(pts,wt=1,width=6):
 global H,D,A,T
 dist,along,side,level=nearest(x,y,pts)
 H=mix(H,level+.045*N+.012*Q,smooth(22,width,dist)*wt)
 near=dist<D
 D=np.minimum(dist,D);A=np.where(near,along,A);T=np.where(near,side,T)
roadbed(r1,np.maximum(smooth(-39,-74,x),smooth(21,51,y)))
for seq in routes[1:]:roadbed(seq)
roadbed(race,smooth(229,195,x))
# Blend the shipping channels down to the shoal outside each landing.
moor=[]
for pts in routes:
 a,b=pts[0,:2];dx,dy=pts[1,:2]-pts[0,:2];ang=atan2(dy,dx);dx,dy=cos(ang),sin(ang)
 d=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy)
 H=mix(H,np.maximum(-.21,.2+.16*d)+.04*N,smooth(38,10,w)*smooth(16,1,d)*smooth(-60,-23,d))
 moor.append((a-16.4*dx,b-16.4*dy,ang-pi/2))
# Old road remains a narrower player shortcut across the meadow.
alt=np.maximum(old,np.maximum(0,y-71));alt=np.where((y>23)|(x< -29),alt,100)
E=np.minimum(E,alt);U=np.where(alt<E+.001,T0,U);B=np.where(alt<E+.001,A0,B)
# Garage aprons and an uninterrupted lap around the tank.
circle=np.hypot(x-32,y-104);lane=abs(x-32)
H=mix(H,17-.072*np.maximum(0,abs(y-104)-32),smooth(20,6,lane)*smooth(72,51,abs(y-104)))
H=mix(H,17,smooth(57,33,circle))
# Sand fingers carry the gate out onto the timber pier.
H=mix(H,3,smooth(21,10,abs(y-146))*smooth(163,179,x)*smooth(201,194,x))
H=mix(H,-.22+.02*M,smooth(31,12,abs(y-146))*smooth(195,209,x))
# Two detached keys, two jumpable net sheds. The barrel roofs are flat at the crown.
stunts=[('Pearl Key',131,-20,0,-1,32,5.1),('Gull Key',-126,217,0,1,32,5.1),
        ('Net Loft',-139,66,1,0,28,10.8),('Sun Loft',100,191,1,0,28,10.8)]
for label,a,b,dx,dy,l,h in stunts:
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy);rad=np.hypot(t-l,w)
 if 'Key' in label:
  H=mix(H,-.21+.026*M,smooth(41,18,w)*smooth(-6,9,t)*smooth(80,47,t))
  H=mix(H,h*smooth(31,7,t-l)-.17,smooth(12,4,w)*smooth(3,10,t-l)*smooth(40,30,t-l))
  H=mix(H,h+.084*N,smooth(15,7.3,rad+.9*M)*(1-smooth(6,10,t-l)*smooth(10,5,w)))
 else:H=mix(H,h-5.2,smooth(22,8,rad))
 line=profile([(-39,h-.9,0),(-19,h-1.15,0),(-10,h-.46,.19),(0,h+3.45,.49),(1,h+3.69,0),(7,h-3,0)],t)
 H=mix(H,line+.022*N,smooth(-38,-19,t)*smooth(8,1,t)*smooth(17,4.8,w+.42*M))
# Northern counterbank, and a fast little jump on the west coast.
for a,b,dx,dy in [(66,191,0,1),(-157,99,1,0),(-101,1,1,0),(170,92,0,1),(-33,200,-1,0)]:
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy)
 H+=profile([(-17,0,0),(-7,.7,.23),(0,3.15,.4),(1,3.36,0),(12,0,.03)],t)*smooth(15,5,w)*smooth(6,15,D)*smooth(196,163,rim)
# Berm sites are independent to reserve a 16 m diameter above each plot.
# SUNBREAK_PADS=original gives the first layout of 35 separate squares, which the
# planting was grown around. groups.py then moves the finished map to the layout below.
original=os.environ.get('SUNBREAK_PADS')=='original'
if original:
 pads=[
  [(71,74),(68,119),(11,130),(-3,103),(13,72),(52,130)],
  [(-116,-16),(-90,-26),(-59,-35),(-52,-19),(31,-3),(72,20),(15,42),(74,56)],
  [(185,39),(161,6),(126,42),(158,65),(115,92),(97,60)],
  [(-180,122),(-157,154),(-137,170),(-101,149),(-85,113),(-49,125),(-38,83),(-10,70)],
  [(80,227),(58,258),(27,225),(-6,210),(34,189),(-16,161),(-23,133)]]
 groups=[]
else:
 from layout import pads,groups
pad=np.full_like(H,1e6);plots=[];foundations=[]
for family,row in enumerate(pads):
 for a,b in row:
  w=np.maximum(abs(x-a),abs(y-b))
  h=round(height(a,b),2)
  H=mix(H,h,smooth(13,4.6,w)*smooth(6,10,D)*smooth(.6,6,pad))
  H=np.where(w<=4.5,h,H);pad=np.minimum(pad,w-4)
  plots.append((family,a,b,h))
# Linked groups share one level terrace. Past its rim the hill is only trimmed or filled
# where it would climb or drop faster than SKIRT, so the ground beyond stays as it was.
SKIRT=.37
def soft(a,b,k):return np.maximum(a,b)+np.maximum(0,k-abs(a-b))**2/(4*k)   # maximum with a rounded corner
square=pad.copy()
# Terraces never reach the gorge, spring, ramps, light trail or jump lanes.
keep_out=smooth(0,.05,fan)+smooth(18,14.5,abs(x-1.5))*smooth(33,28,y)*smooth(-90,-80,y)+smooth(5,3,E)*(y<0)+smooth(6,4,F)+smooth(8,6,abs(x+31))*smooth(-36,-30,y)*smooth(42,36,y)
for _,a,b,dx,dy,l,_h in stunts:
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy);keep_out=keep_out+smooth(8,6,w)*smooth(-42,-38,t)*smooth(l+30,l+26,t)
for a,b in [(69,-52),(-25,61),(-106,29),(1,18),(66,202)]:keep_out=keep_out+smooth(8,5,np.hypot(x-a,y-b))   # loot on the ground
keep_out=np.minimum(1,keep_out)
for g in groups:
 w=g.outside(x,y);core0=w<=0;run=np.maximum(0,w-1.7)
 h=round(float(.5*(np.median(H[core0])+.5*(H[core0].min()+H[core0].max()))),2) if g.level is None else g.level
 near=w<28;low0,high0=h-SKIRT*run,h+SKIRT*run
 trimmed=-soft(-soft(H,low0,.7),-high0,.7)
 H=np.where(near,mix(H,trimmed,smooth(26,17,w)*smooth(5.6,7.4,D)*smooth(.6,4,pad)*(1-keep_out)),H)
 H=np.where(w<=1.7,h,H);pad=np.minimum(pad,w-1.35)
 for a,b,t in g.squares():
  c,s=cos(t),sin(t);square=np.minimum(square,np.maximum(abs((x-a)*c+(y-b)*s),abs((y-b)*c-(x-a)*s))-4)
 foundations.append((g,h))
if groups:
 from layout import numbered
 sites=[(r,a,b,round(height(a,b),2),t,i) for r,a,b,t,i in numbered()]
else:sites=[(*q,0.,0) for q in plots]
plots=[q[:4] for q in sites]
# Protect the original crests and landing profiles through the joins.
for ax,lo,hi in [(-31,-31,36),(-25,34,76)]:
 wt0=smooth(9,4,abs(x-ax))*smooth(lo-6,lo,y)*smooth(hi+10,hi,y)*smooth(3.8,6.1,D)
 H=mix(H,orig(core.H),wt0)
huts=[q for q in core.huts if q[2]<70 and at(D,q[1],q[2])>11]
huts+= [(j%3,a,b,t,r) for j,(a,b,t,r) in enumerate([(-132,-49,.42,1.2),(-117,-51,.14,.9),(-102,-58,.43,1.1),(-190,178,2.6,1.1),(-174,181,3,1.05),(202,6,-.4,1),(176,-3,.3,1.15),(160,154,-.16,1.18),(175,162,.2,1.04),(188,163,.34,1.2),(171,126,2.9,1.2),(186,129,3.2,1.09),(201,131,3,1),(90,269,-1.9,1.1),(78,268,-2,1),(-62,202,.45,1.2)])]
for i,a,b,t,r in huts:H=mix(H,height(a,b),smooth(10*r,4.5*r,np.hypot(x-a,y-b))*smooth(5,10,D))
# Fair the flanks of the outer hills. Keep deliberate crests, platforms and lanes.
extra=1-smooth(46,84,np.maximum(abs(x),abs(y)))
extra=np.maximum(extra,smooth(40,20,np.hypot(x-74,y+54)))
for label,a,b,dx,dy,l,h in stunts:
 t=(x-a)*dx+(y-b)*dy;w=abs((y-b)*dx-(x-a)*dy)
 extra=np.maximum(extra,smooth(25,14,w)*smooth(-39,-25,t)*smooth(l+29,l+16,t))
for _,a,v,t,r in huts:extra=np.maximum(extra,smooth(10*r,5*r,np.hypot(x-a,y-v)))
extra=np.maximum(extra,smooth(44,30,np.hypot(x-186,y-146)))
extra=np.maximum(extra,smooth(44,34,circle))
extra=np.maximum(extra,smooth(14,8,lane)*smooth(81,65,abs(y-104)))
# A broader shoulder beside the southwest berth.
extra*=1-.95*bump(-44,-27,9,6)
freeboard=smooth(.25,3.2,pad)*smooth(5.6,11,D)*(1-extra)*smooth(.36,2.6,H)
soft=H.copy()
for _ in range(25):
 soft=mix(soft,(np.roll(soft,1,0)+np.roll(soft,-1,0)+np.roll(soft,1,1)+np.roll(soft,-1,1))*.25,freeboard)
H=soft
H=np.maximum(H,-.23+.032*M)
H=mix(H,-4.8+.28*M,smooth(266,272,outer))
grad=np.hypot(*np.gradient(H,gy,gx))
def floorz(a,b):return 12.05 if -13.5<a<16.5 and abs(b+22)<4.65 else height(a,b)
def sample(seq):
 arc=np.r_[0,np.cumsum(np.hypot(*np.diff(seq[:,:2],axis=0).T))]
 u,v=[np.interp(np.linspace(0,arc[-1],ceil(arc[-1]*2)+1),arc,c) for c in seq.T[:2]]
 return np.c_[u,v,[floorz(a,b) for a,b in zip(u,v)]]
lines=list(map(sample,routes))
def distance(q):return np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
# The playground: open hills, two neighborhoods, wider jumps and a real sea floor.
if os.environ.get('SUNBREAK_PADS') not in ('original','groups'):
 exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'playland.py'),encoding='utf8').read(),'playland.py','exec'))
if __name__=='__main__':
 for i,p in enumerate(lines):
  print(names[i],distance(p), 'peak grade',max(abs(p[4:,2]-p[:-4,2]))/2,'spawn',p[0],'ship',moor[i])
 for _,a,b,h in plots:
  print(a,b,h,'road',round(at(D,a,b),1),'sep',round(min(hypot(a-u,b-v) for _,u,v,_ in plots if (a,b)!=(u,v)),2))
 print('heights',H.min(),H.max(),H.shape)
