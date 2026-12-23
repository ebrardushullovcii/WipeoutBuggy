"""Desert plants in the nursery's format (art/plants): one mesh per plant, four levels of detail, paint in Dye, wind in its alpha.

They grow in thick clumps with big readable shapes and a flower colour each, because thin grey scrub looks like dirt at speed."""
import sys,os
sys.path.append(os.path.abspath('../plants/source'))
from math import *
from random import Random
from forms import *
def pad(f,p,up,side,s,cols,w,n,h,fruit,lod,r):
 """One flat cactus paddle: broad, thin, rounder at the top."""
 q=up.cross(side).normalized();rows=[]
 for i in range(h+1):
  t=i/h;wide=sin(pi*t**.8)**.72 if 0<i<h else 0;rows.append((p+up*(s*1.25*t),wide*s*.52,ramp(cols,.15+.85*t),w*(.4+.6*t)))
 f.lathe(rows,n,side,q*.3,lambda k,j,th,d:(O,1.32 if abs(sin(th))<.4 else (1.0 if j%2 else .9)))
 if lod<2 and fruit:
  for i in range(2):
   a=(-.45+.8*i)*.8+r.uniform(-.1,.1);b=p+up*(s*1.2*(1-.23*abs(a)**1.3))+side*(a*s*.5);d=(up+side*a).normalized()
   if (i+int(p.x*7))%3:f.egg(b+d*.05*s,(.075*s,.075*s,.12*s),['8f1d4d','d8306a','ff6d86'],w,6,3,d)
   else:
    for e in range(4 if lod==0 else 0):v=side*cos(e*tau/4)+q*sin(e*tau/4);f.egg(b+d*.13*s+v*.07*s,(.05*s,.05*s,.1*s),['ff9a2e','ffc93a','fff08a'],w,4,3,(d+v).normalized())
    f.egg(b+d*.12*s,(.06*s,.06*s,.08*s),['f0a01e','ffd84a'],w,5,3,d)
def paddle(k,lod):
 f=Form();r=Random(k+5);cols=[['1f6f6a','3fae93','7fd6a4','d9f0a8'],['27705c','4aa873','93cf7a','f0e58c'],['31607a','4f9fa0','8fd0b4','f7c9c0']][k];n,h=[(10,6),(8,5),(6,4),(5,3)][lod]
 def grow(p,up,yaw,s,d,w):
  side=(ray(yaw)-up*ray(yaw).dot(up)).normalized();last=d==0;pad(f,p,up,side,s,cols,w,n,h,last or r.random()<.4,lod,r)
  if last:return
  for i in range(2 if d<2 or lod>1 else 3):
   a=((-1,1,0)[i])*r.uniform(.45,.8);top=p+up*(s*1.25*(1-.2*abs(a)))+side*(a*s*.42);grow(top-up*.06*s,(up+side*a*.85+ray(yaw+pi/2)*r.uniform(-.4,.4)).normalized(),yaw+r.uniform(-.7,.7),s*r.uniform(.7,.85),d-1,min(1,w+.12))
 for i in range((3,2,3)[k]):
  t=i*tau/3+k;grow(ray(t)*(.42 if i else .1)-Z*.18,(Z+ray(t)*.3).normalized(),t+pi/2+r.uniform(-.4,.4),(1.12,1.3,.95)[k]*(1 if i==0 else .82),2 if i==0 and lod<3 else 1,.03)
 return f,[]
def barrel(k,lod):
 f=Form();r=Random(k);n,h=[(24,9),(16,6),(10,4),(7,3)][lod];cols=['1d5b4a','36946a','7cc46a','d8e27a']
 for i,(x,y,s) in enumerate([[(0,0,.85),(1.15,.3,.55),(.2,1.0,.42)],[(0,0,1.05)],[(0,0,.65),(.95,-.1,.72),(-.65,.7,.5),(.4,.95,.36)]][k]):
  p=V((x,y,s*.62));rows=[]
  for a in range(h+1):
   t=pi*a/h;rows.append((p-Z*(s*.95*cos(t)),sin(t)**.85*s if 0<a<h else 0,ramp(cols,a/h),0))
  f.lathe(rows,n,X,Y,lambda q,j,th,d:(-d*(.085*s if j%2 else 0),(.62 if j%2 else 1.18)) if lod<2 else (O,1))
  if lod<2:                                                            # a crown of flowers
   m=9 if lod==0 else 6
   for j in range(m):d=ray(j*tau/m+i);f.egg(p+Z*(s*.93)+d*s*.34,(.1*s,.1*s,.2*s),['e0338a','ff5fa0','ffd0dc'],.05,5,3,(Z+d*.55).normalized())
   f.egg(p+Z*s*.95,(.24*s,.24*s,.12*s),['ffb12e','ffe06a'],.05,7,3)
 return f,[]
def ocotillo(k,lod):
 """Tall wands with flames at the tips. Slim enough to drive through."""
 f=Form();r=Random(k+30);N=[13,11,8,6][lod];m=[7,5,3,2][lod]
 for i in range(N):
  t=i*2.4+k;L=r.uniform(3.4,4.8);out=r.uniform(.55,1.25)*(.5+.5*((i%5)/4+.3));path=lambda u:ray(t)*(.12+out*(u**1.5)*1.25)+Z*(L*u-.35*u*u*out)
  f.lathe([(path(u)-Z*.12,.07*(1-.62*u)*(1+lod*.25),ramp(['5a3a34','6f7a48','7f9f52'],u),.75*u*u) for u in [j/m for j in range(m+1)]],[6,5,4,3][lod],X,Y)
  if lod<3:
   for j in range([15,7,0][lod]):
    u=.16+.75*j/[15,7,1][lod];d=ray(j*2.4+i);p=path(u);side=d.cross(Z);f.blade(lambda q:p+(d*.3+Z*.16)*q*1.15,side,lambda q:.085*sin(pi*min(q*.9+.1,1)),['3f8a52','8fcf5a','d9ec86'],[0,.5,1],(.75*u*u,.8*u*u),.2)
  e=path(1.);g=(path(1.)-path(.93)).normalized();f.egg(e+g*.28,(.14,.14,.5),['c42a3a','ff4a34','ffb04a'],.85,[8,6,5,4][lod],[5,4,3,2][lod],g)
 return f,[]
def joshua(k,lod):
 """The desert's palm tree: thick shaggy arms with spiky pompoms. Its trunk stops the car."""
 f=Form();r=Random(k+60);n=[10,8,6,5][lod];bark=['5c3a35','8a5b46','b98058']
 def arm(a,b,r0,r1,bend):
  m=[5,4,2,1][lod];pt=lambda u:a.lerp(b,u)+bend*sin(pi*u)
  f.lathe([(pt(u),r0+(r1-r0)*u,ramp(bark,.2+.7*u),.12*max(0,pt(u).z/5)) for u in [i/m for i in range(m+1)]],n,X,Y,lambda q,j,th,d:(d*(.05 if (q+j)%2 else 0),1.15 if (q+j)%2 else .84) if lod<2 else (O,1))
 def pom(p,up,s):
  N=[44,26,13,8][lod];steps=[[0,.35,.75,1],[0,.5,1],[0,.5,1],[0,.6,1]][lod]
  f.egg(p,(.24*s,.24*s,.28*s),['1f5f52','3a8a5c'],.2,6,3,up)
  for i in range(N):
   z=1-1.5*(i+.5)/N;a=i*2.39996;q=sqrt(max(0,1-z*z));d=(Z.rotation_difference(up)@V((q*cos(a),q*sin(a),z))).normalized();side=d.cross(Z if abs(d.z)<.95 else X).normalized();l=s*r.uniform(.82,1.08)*(1.0 if z>-.2 else .8);c=[['1f6b5c','4fa968','b7dd72'],['24705a','62b066','dbe57c']][i%2] if z>-.25 else ['7a5a3c','b98a50','d9b06c']
   f.blade(lambda t:p+d*(l*t+.1)-Z*(.12*l*t*t),side,lambda t:(.105+.03*lod)*s*(1-.75*t),c,steps,(.2,.55),.35)
 T=[[(0,0,-.6),(.15,.05,2.7)],[(0,0,-.6),(-.2,.1,2.1)]][k];a,b=map(V,T);arm(a,b,.42,.31,V((.1,0,0)))
 for i,(x,y,z,s) in enumerate([[(1.5,.4,4.4,1.15),(-1.2,-.5,4.9,1.25),(.1,1.2,3.9,1.),(.3,-.9,5.8,1.2)],[(1.3,-.5,3.5,1.1),(-1.5,.3,3.9,1.2),(-.1,.3,5.1,1.2)]][k]):
  e=V((x,y,z));arm(b-Z*.1,e,.27,.2,Z*-.25+V((x,y,0))*.18);pom(e+Z*.1,(e-b+Z*1.4).normalized(),s*1.28)
 hull=[(cos(tau*i/6)*.4*q+x,sin(tau*i/6)*.4*q+y,z) for x,y,z,q in ((a.x,a.y,-.4,1),(b.x,b.y,2.4,.8)) for i in range(6)]
 return f,[hull]
def marigold(k,lod):
 """A cushion of blue-green leaves full of golden flowers. The bush of this map."""
 f=Form();r=Random(k+90);S=(1.,1.25,.8)[k];N=[56,30,14,8][lod];pal=[['ff8c1e','ffc02e','ffe679'],['ff6f2a','ff9f38','ffd76a'],['f0509a','ff86b0','ffd0d8']][k]
 f.egg(-Z*.06*S,(.66*S,.66*S,.5*S),['20504e','2a6a5e','3f8a70'],.1,[10,8,6,5][lod],[6,5,4,3][lod])
 for i in range(N):
  z=.98-.93*(i+.5)/N;a=i*2.39996+k;q=sqrt(1-z*z);d=V((q*cos(a),q*sin(a),z*.72+.12)).normalized();base=d*.42*S;l=S*r.uniform(.56,.78);side=d.cross(Z).normalized() if abs(d.z)<.98 else X
  f.blade(lambda t:base+d*l*t+Z*(.1*l*sin(pi*t)-.14*l*t*t*q),side,lambda t:(.155+.05*lod)*S*sin(pi*min(1,t*.82+.16)),['2f7a72','5fb08c','b4dca0'],[[0,.3,.65,1],[0,.5,1],[0,.5,1],[0,.55,1]][lod],(.15,.5),.24)
 for i in range([17,11,6,3][lod]):
  z=.95-.62*(i+.5)/[17,11,6,3][lod];a=i*2.39996+k*2+.9;q=sqrt(1-z*z);d=V((q*cos(a),q*sin(a),z*.8+.1)).normalized();p=d*S*r.uniform(1.0,1.14)+Z*.04;e=S*(.15+.05*lod)
  if lod==0:
   s1=d.orthogonal().normalized();s2=d.cross(s1)
   for j in range(7):v=s1*cos(j*tau/7)+s2*sin(j*tau/7);f.egg(p+v*e*.72,(e*.38,e*.38,e*.62),pal,.55,4,2,(v+d*.45).normalized())
   f.egg(p+d*.03,(e*.42,e*.42,e*.3),['8a3a1e','d9822a'],.55,6,3,d)
  else:f.egg(p,(e*1.05,e*1.05,e*.5),pal,.5,[6,6,5,4][lod],2,d)
 return f,[]
def gold(k,lod):
 """Golden grass with pink feathers, in one full tuft."""
 f=Form();r=Random(k+120);S=(1.,1.3,.8)[k];N=[46,26,13,8][lod]
 for i in range(N):
  a=i*2.39996+k;o=sqrt((i+.5)/N);d=ray(a);l=S*r.uniform(.95,1.45)*(1.12-.35*o);out=.1+1.*o;b=d*o*.17*S;side=ray(a+pi/2);c=[['9a5a2e','e0a040','ffdf7e'],['8a5a3a','d98a3c','ffcf6a'],['7f6a3a','c9a848','f5ec9a']][i%3]
  f.blade(lambda t:b+Z*(l*t*(1-.28*t*o)-.05)+d*(out*l*.75*t*t),side,lambda t:(.052+.024*lod)*S*(.42+2.3*t*(1-t)),c,[[0,.3,.65,1],[0,.45,1],[0,.5,1],[0,.55,1]][lod],(0,1),.2)
 for i in range([9,6,3,2][lod]):
  a=i*2.4+k;d=ray(a);t=V((d.x*.42*S,d.y*.42*S,S*r.uniform(1.45,1.8)));
  if lod<3:f.stem(d*.1,t,.018*S,.012*S,['c98f45','f0cf80'],4 if lod<2 else 3,0,.85)
  f.egg(t+Z*.14*S+d*.05,(.085*S*(1+.2*lod),.085*S*(1+.2*lod),.3*S),['e0607a','ffa09a','ffe0c0'],.95,[6,5,4,3][lod],[4,3,2,2][lod],(Z+d*.35).normalized())
 return f,[]
def tumble(k,lod):
 """A ball of twigs. Origin in its middle, so the game can roll it."""
 f=Form();r=Random(200)
 for i in range([30,18,10,7][lod]):
  u=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();v=u.orthogonal().normalized();q=r.uniform(.72,1.);A=r.uniform(2.2,3.6);n=[7,5,4,3][lod];last=None;c=ramp(['6f4630','a8743f','dba95c'],r.random())
  for j in range(n+1):
   t=A*j/n;p=(u*cos(t)+v*sin(t))*q*(.92+.08*sin(5*t));s=u.cross(v)*(.026+.016*lod);row=[f.v(p-s,c*.8,0),f.v(p+(p.normalized()*.045),c*1.15,0),f.v(p+s,c*.8,0)]
   if last:f.join(last,row)
   last=row
 return f,[]
KINDS=dict(Paddle=(paddle,3),Barrel=(barrel,3),Ocotillo=(ocotillo,2),Joshua=(joshua,2),Marigold=(marigold,3),Goldgrass=(gold,3),Tumbleweed=(tumble,1))
def make(mat):
 out={};hulls={}
 for n,(fn,count) in KINDS.items():
  for k in range(count):
   for lod in range(4):f,h=fn(k,lod);q='%s_%02d_LOD%d'%(n,k,lod);out[q]=f.mesh(q,mat)
   hulls['%s_%02d'%(n,k)]=h
 return out,hulls
