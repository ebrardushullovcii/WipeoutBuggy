"""Driver's-seat cameras: the game's chase camera, 6.6 m behind and 2.9 m above the car, 78 degrees wide.
(name, car x, y, heading, look up by). The same spots work on the old and the new map."""
from math import *
spots=[('seat-town',196,196,186,1.2),('seat-roofs',134,240,-90,.4),('seat-village',-52,66,180,.6),('seat-ship',-143,-35,217,1.2),('seat-hills',-172,66,35,1.2),('seat-pasture',86,150,55,1.5),('seat-bridge',-24,-24,5,1.),('seat-gate',172,146,0,1.6),('seat-meadow',118,30,150,1.6)]
def views(height):
 for n,a,b,q,up in spots:
  t=radians(q);z=height(a,b);e=max(z+2.9,height(a-6.6*cos(t),b-6.6*sin(t))+1.7)
  yield n,(a-6.6*cos(t),b-6.6*sin(t),e),(a+9*cos(t),b+9*sin(t),z+up),22.2
