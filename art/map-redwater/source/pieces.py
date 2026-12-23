"""Everything that stands on Redwater's ground, as plain points and faces. No Blender needed, so the test car can drive it too.
Every edge a car can reach slopes. Only house walls, the tank and the gate stand upright. Front faces point out."""
from math import *
import numpy as np
orange='e86636';rust='ac422c';gold='ffbc31';navy='17314a';mint='32d4be';teal='138995';cream='ffe1a2';wood='c98048';red='c8452c'
class Shape:
 """Faces with their own points, so every face keeps one flat colour."""
 def __init__(s):s.v=[];s.f=[];s.c=[]
 def face(s,pts,col):
  k=len(s.v);s.v+=[tuple(map(float,p)) for p in pts];s.f.append(tuple(range(k,k+len(pts))));s.c+=[col]*len(pts)
 def box(s,p,d,col,open_=()):
  x,y,z=p;a,b,h=d[0]/2,d[1]/2,d[2]/2;q=lambda i,j,k:(x+i*a,y+j*b,z+k*h)
  for n,c in dict(top=[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],bottom=[(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)],south=[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)],east=[(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)],north=[(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)],west=[(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)]).items():
   if n not in open_:s.face([q(*k) for k in c],col)
 def data(s):return np.array(s.v),s.f,s.c
def turn(p,k):
 x,y,z=p;return [(x,y,z),(-y,x,z),(-x,-y,z),(y,-x,z)][k]
def house(hue,band):
 """12 x 12 m, origin in the middle of the roof, wall to wall with its neighbours. A sloping eave runs all round."""
 s=Shape();h=6.
 s.face([(-h,-h,0),(h,-h,0),(h,h,0),(-h,h,0)],wood)
 for u,c in ((-1.5,band),(0,cream),(1.5,band)):s.face([(u-.55,-4.8,.02),(u+.55,-4.8,.02),(u+.55,4.8,.02),(u-.55,4.8,.02)],c)
 for k in range(4):
  t=lambda *q:[turn(p,k) for p in q];o=h+1.15
  for i in range(6):
   a,b=-h+2*i,-h+2*i+2;ao,bo=(-o if i==0 else a),(o if i==5 else b);c=cream if i%2 else band
   s.face(t((ao,-o,-.74),(bo,-o,-.74),(b,-h,0),(a,-h,0)),c);s.face(t((ao,-o,-1.),(bo,-o,-1.),(bo,-o,-.74),(ao,-o,-.74)),c);s.face(t((a,-h,-1.25),(b,-h,-1.25),(bo,-o,-1.),(ao,-o,-1.)),c)
  s.face(t((-h,-h,-9.),(h,-h,-9.),(h,-h,-1.2),(-h,-h,-1.2)),hue)
  for u in (-3.7,3.7):s.face(t((u-1.1,-h-.03,-3.6),(u+1.1,-h-.03,-3.6),(u+1.1,-h-.03,-2.),(u-1.1,-h-.03,-2.)),navy)
  s.face(t((-1.4,-h-.03,-9.),(1.4,-h-.03,-9.),(1.4,-h-.03,-2.2),(-1.4,-h-.03,-2.2)),band)
 return s.data()
def wedge(w):
 """Launch hump on a roof's north edge, 1.3 m high, for both ways. Its back reaches 4.5 m out over the street
 at 14 degrees, so a car from the north lands on it softly. The same shape as on the coast map."""
 s=Shape();h=w/2;c=3.6;shade=.24;n=int(w/2);roof=lambda y:-.02 if y<=6 else -.02-(y-6)*.63
 prof=[(c-7.2,-.02),(c-5.7,.07),(c-4.2,.24),(c-2.7,.52),(c-1.3,.88),(c,1.32),(c+.7,1.32),(c+1.5,1.15),(6.,.92),(7.2,.47),(8.9,.05),(10.5,-.35)]
 for i in range(n):
  u,v=-h+w*i/n,-h+w*(i+1)/n;col=cream if i%2 else orange
  for (a,p),(b,q) in zip(prof,prof[1:]):s.face([(u,a,p),(v,a,p),(v,b,q),(u,b,q)],col)
  for (a,p),(b,q) in zip(prof[-3:],prof[-2:]):s.face([(v,a,p-shade),(u,a,p-shade),(u,b,q-shade),(v,b,q-shade)],col)   # seen from the street
  a,p=prof[-3];s.face([(u,a,p-shade),(v,a,p-shade),(v,a,roof(a)),(u,a,roof(a))],col)                                     # closes the hollow
  a,p=prof[-1];s.face([(u,a,p),(v,a,p),(v,a,p-shade),(u,a,p-shade)],gold)
 for k in (-1,1):
  side=lambda f:s.face(f if k>0 else f[::-1],gold)
  for (a,p),(b,q) in zip(prof,prof[1:]):
   if b>7.3:side([(k*h,a,p),(k*h,a,p-shade),(k*h,b,q-shade),(k*h,b,q)])
   else:side([(k*h,a,p),(k*(h+2.2*(p-roof(a))+.02),a,roof(a)),(k*(h+2.2*(q-roof(b))+.02),b,roof(b)),(k*h,b,q)])
  a,p=prof[-3];side([(k*h,a,p),(k*(h+2.2*(p-roof(a))+.02),a,roof(a)),(k*h,a,roof(a))])
 return s.data()
def plank():
 """Bridge over an 8 m alley, level with the roofs."""
 s=Shape()
 for i in range(9):s.box((-4+i,0,-.2),(1.,11.8,.4),wood if i%2 else cream)
 return s.data()
def span(length,width,reach,rise,colour):
 """A slab of rock from hill to hill. Local X is the way through underneath, Y runs over the top. Origin at crown height."""
 s=Shape();st=np.linspace(-width/2-reach,width/2+reach,13);a=length/2
 def ring(v):
  k=min(1,abs(v)/(width/2));top=(rise+.35)*(1-min(1,abs(v)/(width/2+reach))**2)-.35;low=top-1.7-2.6*k**4
  return [(-a,v,low),(a,v,low),(a,v,top-.9),(a-1.7,v,top),(-a+1.7,v,top),(-a,v,top-.9)]
 rows=[ring(v) for v in st]
 for i,(p,q) in enumerate(zip(rows,rows[1:])):
  for j in range(6):n=(j+1)%6;s.face([p[n],p[j],q[j],q[n]],[rust,colour,gold if i%2 else cream,wood,gold if i%2 else cream,colour][j])
 s.face(rows[0],rust);s.face(rows[-1][::-1],rust);return s.data()
def cone():
 """Tailings cone: 24 m across, throws you up whichever way you come."""
 s=Shape();prof=[(13.5,-.75),(12,-.02),(10.9,.2),(9.8,.5),(8.7,.88),(7.6,1.33),(6.5,1.84),(5.6,2.28),(4.2,2.28)];n=36;p=lambda r,z,i:(r*cos(tau*i/n),r*sin(tau*i/n),z)
 for i in range(n):
  hue=[orange,cream,teal,cream][(i//3)%4]
  for j,((r,z),(q,w)) in enumerate(zip(prof,prof[1:])):s.face([p(r,z,i),p(r,z,i+1),p(q,w,i+1),p(q,w,i)],navy if j==7 else hue)
 s.face([p(4.2,2.28,i) for i in range(n)],gold);return s.data()
def lay(plan,height):
 """Shapes by name, and where they stand: (name, x, y, z, turn, up or None)."""
 shapes={'Mining house 0':house('b75735',teal),'Mining house 1':house(teal,orange),'Mining house 2':house(gold,red),'Tailings cone':cone()};put=[]
 for x,y,z,k in plan['houses']:put.append(('Mining house %d'%k,x,y,z,0.,None))
 shapes['Roof wedge']=wedge(18);shapes['Roof bridge']=plank()
 for x,y,z in plan['wedges']:put.append(('Roof wedge',x,y,z,0.,None))
 for x,y,z in plan['bridges']:put.append(('Roof bridge',x,y,z,0.,None))
 for x,y,z,a,b in plan['cones']:n=np.array([-a,-b,1.]);put.append(('Tailings cone',x,y,z,.3*x,tuple(n/np.linalg.norm(n))))
 for i,(x,y,deg,w,l,c,_) in enumerate(plan['arches'],1):
  n='Rock arch %d'%w;shapes[n]=span(l,w,6.5,1.1,orange);put.append((n,x,y,c,radians(deg),None))
 x,y,l,w,lo,hi=plan['mine_hall'];shapes['Mine roof']=span(l,w,4.2,.5,rust);put.append(('Mine roof',x,y,hi,0.,None))
 return shapes,put
def matrix(t,up=None):
 c,s=cos(t),sin(t);M=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
 if up is not None:w=np.array(up);x=np.cross([0,1,0],w);x/=np.linalg.norm(x);M=np.c_[x,np.cross(w,x),w]@M
 return M
def box_at(x,y,w,d,t,z0,z1,col):
 s=Shape();s.box((0,0,(z0+z1)/2),(w,d,z1-z0),col);v,f,c=s.data();M=matrix(radians(t));return v@M.T+[x,y,0],f,c
def triangles(f):return np.array([(q[0],q[i],q[i+1]) for q in f for i in range(1,len(q)-1)])
