"""Where towers can stand: single squares, and groups of squares that can merge.

Every group is built round its centre. The squares sit on a circle, face the centre
and keep SPACING metres between neighbouring centres."""
from math import *
import numpy as np
SPACING=18.
MARGIN=1.   # foundation past the outer edge of the squares
class Group:
 def __init__(self,name,kind,x,y,deg,routes,level=None):
  self.name=name;self.kind=kind;self.x=x;self.y=y;self.deg=deg;self.level=level
  self.n={'pair':2,'trio':3,'quad':4}[kind];self.routes=routes   # one route per square
  self.radius=SPACING/2/sin(pi/self.n)
 def local(self):
  """Square centres and headings, before the group itself is turned."""
  return [(self.radius*cos(t),self.radius*sin(t),t) for t in [tau*k/self.n for k in range(self.n)]]
 def world(self,u,v):
  c,s=cos(radians(self.deg)),sin(radians(self.deg));return self.x+u*c-v*s,self.y+u*s+v*c
 def squares(self):
  return [(*self.world(u,v),(t+radians(self.deg))%tau) for u,v,t in self.local()]
 def corners(self,grow=MARGIN):
  """Outline of the shared foundation in the group's own axes."""
  r=self.radius+4+grow;w=4+grow
  return [(r*cos(t)-j*w*sin(t),r*sin(t)+j*w*cos(t)) for _,_,t in self.local() for j in (-1,1)]
 def outside(self,x,y,grow=MARGIN):
  """Metres past the foundation edge. Zero or less is inside."""
  c,s=cos(radians(self.deg)),sin(radians(self.deg))
  u=(x-self.x)*c+(y-self.y)*s;v=(y-self.y)*c-(x-self.x)*s
  q=self.corners(grow);out=None
  for (a,b),(d,e) in zip(q,q[1:]+q[:1]):
   l=hypot(d-a,e-b);w=((u-a)*(e-b)-(v-b)*(d-a))/l
   out=w if out is None else np.maximum(out,w)
  return out
# Single squares by route: 0 is the ring round the tank.
pads=[[(11,130),(-3,103),(13,72)],
 [(-59,-35)],
 [(185,39),(161,6),(115,92)],
 [(-137,170),(-38,83)],
 [(58,258),(-6,210)]]
groups=[
 Group('Garage Pair','pair',54,129,135,(0,0),16.34),
 Group('Shipwreck Pair','pair',-99,-15,165,(1,1),8.96),
 Group('Bridgehead Three','trio',33,10,80,(1,1,1),11.24),
 Group('Crossroads Four','quad',84,50,75,(2,1,1,2),13.9),
 Group('Beacon Pair','pair',154,69,120,(2,2),13.6),
 Group('Orchard Pair','pair',-162,118,10,(3,3),12.07),
 Group('Citrus Pair','pair',-95,133,90,(3,3),10.28),
 Group('Twin Roads Three','trio',-37,132,50,(4,3,3),11.95),
 Group('Windmill Pair','pair',31,185,90,(4,4),13.64),
 Group('North Cove Pair','pair',30,224,50,(4,4),11.15)]
def numbered():
 """Squares 01 to 35 in route order: (route, x, y, heading, group number or 0)."""
 out=[]
 for r in range(5):
  alone=[(r,a,b,0.,0) for a,b in pads[r]]
  linked=[(r,a,b,t,i) for i,g in enumerate(groups,1) for (a,b,t),q in zip(g.squares(),g.routes) if q==r]
  shared=[q for q in linked if len(set(groups[q[4]-1].routes))>1]
  own=[q for q in linked if q not in shared]
  # A group on two roads takes the last numbers of one road and the first of the next.
  out+=alone+own+shared if r%2 else shared+own+alone
 return out
