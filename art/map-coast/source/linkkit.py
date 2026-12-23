"""Kit pieces that tie a group together. Local +X points from the hub to the group's first square."""
from layout import Group
LIFT=.05   # squares on a shared foundation sit this much higher
def ringpath(b,q,r,c,n=8):
 """Smooth closed tube through q. The path must be flat."""
 q=[V(p) for p in q];up=(q[1]-q[0]).cross(q[len(q)//3]-q[0]).normalized();rows=[]
 for i,p in enumerate(q):
  side=(q[(i+1)%len(q)]-q[i-1]).normalized().cross(up)
  rows.append([p+r*(side*cos(tau*k/n)+up*sin(tau*k/n)) for k in range(n)])
 b.rows(rows+rows[:1],c,True,True)
def slab(b,q,z0,z1,c,bev=.05):
 m=V((sum(p[0] for p in q)/len(q),sum(p[1] for p in q)/len(q),0))
 def row(z,k):return [V((p[0],p[1],0))+(m-V((p[0],p[1],0))).normalized()*k+Z*z for p in q]
 b.rows([row(z0,0),row(z1-bev,0),row(z1,bev*1.4)],c,False,True,True)
def chamfer(q,d):
 out=[]
 for i,p in enumerate(q):
  p=V(p);a=V(q[i-1])-p;e=V(q[(i+1)%len(q)])-p
  out+=[p+a.normalized()*d,p+e.normalized()*d]
 return out
def link(b,p,ang,l,w,r,c):
 """One flat chain link, l long and w wide over all, lying on the ground."""
 d=polar(ang);s=polar(ang+pi/2);k=w/2-r;h=l/2-r-k
 q=[V(p)+d*(h+k*cos(t))+s*k*sin(t) for t in np.linspace(-pi/2,pi/2,8)]+[V(p)-d*(h+k*cos(t))-s*k*sin(t) for t in np.linspace(-pi/2,pi/2,8)]
 ringpath(b,q,r,c,8)
def inside(q,p,d):
 return all(((p[0]-a[0])*(e[1]-a[1])-(p[1]-a[1])*(e[0]-a[0]))/hypot(e[0]-a[0],e[1]-a[1])<-d for a,e in zip(q,q[1:]+q[:1]))
hues=['e2b678','dcab6c','e9c288','d5a266','e5bb80']
ran.seed(1851)
for kind in ('pair','trio','quad'):
 g=Group('',kind,0,0,0,None);sq=g.local();gap=g.radius-4
 b=Batch()
 slab(b,chamfer(g.corners(1),1.1),-.9,.03,'9c6b48')
 slab(b,chamfer(g.corners(.8),1.02),-.1,.045,navy,.012)
 # Dashed marine edging, then sandstone setts laid square to the hub.
 e=chamfer(g.corners(.55),.92)
 for a,c0 in zip(e,e[1:]+e[:1]):
  l=(c0-a).length;n=max(1,round(l/1.5))
  for k in range(n):
   m=a.lerp(c0,(k+.5)/n);b.box((m.x,m.y,.045),(l/n*.72 if n>1 else l*.8,.2,.03),butter if n>1 else milk,atan2(c0.y-a.y,c0.x-a.x),.008)
 e=[p[:] for p in chamfer(g.corners(.25),.8)]
 slab(b,[V(p) for p in e],-.1,.053,'b98a5a',.01)
 half=ceil((g.radius+6)/1.6)
 for i in range(-half,half+1):
  for j in range(-half,half+1):
   u=i*1.6+(j%2)*.8;v=j*1.6
   if not all(inside(e,(u+du,v+dv),.08) for du in (-.76,.76) for dv in (-.76,.76)):continue
   if any(abs((u-a)*cos(t)+(v-c0)*sin(t))<3.1 and abs((v-c0)*cos(t)-(u-a)*sin(t))<3.1 for a,c0,t in sq):continue
   b.box((u,v,.056),(1.52,1.52,.022),rgb(pick(hues))*rand(.9,1.06),0,.02)
 b.save('Foundation • '+kind,paint)
 # Navy channels carry a heavy brass chain from every square into one ring.
 b=Batch();hub=2.45 if kind=='pair' else 3.1
 for a,c0,t in sq:
  d=polar(t);b.box(d*(gap/2+.1)+Z*.066,(gap+.2,2.5,.03),navy,t,.01)
  for side in (-1,1):b.box(d*(gap/2+.1)+polar(t+pi/2)*side*1.32+Z*.068,(gap+.2,.16,.044),mint,t,.01)
 b.pole(Z*.02,Z*.09,hub,navy,n=48)
 for k in range(16):
  t0=tau*k/16;rows=[[polar(t0+tau/16*f)*r+Z*z for f in np.linspace(0,1,5)] for r,z in [(hub-.02,.09),(hub-.08,.135),(hub-.62,.135),(hub-.68,.09)]]
  b.rows(rows,coral if k%2 else milk,False)
 b.pole(Z*.05,Z*.115,hub-.7,aqua,n=40)
 r0=1.02 if kind=='pair' else 1.3
 ringpath(b,[polar(tau*k/28)*r0+Z*.2 for k in range(28)],.2,butter,10)
 b.pole(Z*.08,Z*.2,.46,butter,.4,20);b.pole(Z*.2,Z*.26,.27,navy,.24,16)
 run=gap-.5-(r0-.42);n=max(2,round(run/1.5));l=(run+.42*(n-1))/n
 for a,c0,t in sq:
  for k in range(n):link(b,polar(t)*(r0-.42+l/2+k*(l-.42))+Z*(.2 if k%2 else .165),t,l,1.12,.15,butter if k%2==0 else 'ffd75a')
  d=polar(t);b.box(d*(gap-.44)+Z*.13,(.42,1.7,.16),coral,t,.05)
  for side in (-1,1):b.pole(d*(gap-.44)+polar(t+pi/2)*side*.6+Z*.2,d*(gap-.44)+polar(t+pi/2)*side*.6+Z*.25,.11,navy,n=10)
 b.save('Link • chain '+kind,paint)
# Knee-high from the air, head-high from the car. The loop on top is the same link again.
b=Batch()
for z0,z1,r0,r1,c0 in [(-.6,.16,.42,.4,navy),(.16,.3,.36,.33,butter),(.3,1.5,.19,.17,navy),(.52,.7,.235,.235,coral),(.7,.88,.235,.235,milk),(.88,1.06,.235,.235,coral),(1.5,1.62,.26,.26,butter)]:b.pole(Z*z0,Z*z1,r0,c0,r1,14)
q=[V((.0+.3*cos(t),0,2.24+.23*(1 if sin(t)>0 else -1)+.3*sin(t))) for t in np.linspace(0,tau,21)[:-1]]
ringpath(b,q,.105,butter,8)
b.save('Link • bollard',paint)
b=Batch();b.ball(Z*2.24,(.15,.15,.24),mint,12,8);b.save('Link • lamp',light)
def bollards(g):
 """Two at the inner corners of every square, clear of the towers and of the lanes between them."""
 for _,_,t in g.local():
  r=g.radius-4.45
  for side in (-1,1):
   u,v=r*cos(t)-side*4.5*sin(t),r*sin(t)+side*4.5*cos(t)
   yield (*g.world(u,v),t+radians(g.deg)+pi/2)
