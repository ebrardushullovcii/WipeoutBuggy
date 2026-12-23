"""Redwater blockout in metres, +Y north. XY design lives here."""
from math import *
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
# Reuse Sunbreak's 18 m spacing, rotated outlines and numbering convention.
sys.path.insert(0,str(Path('../map-coast/source').resolve()))
from layout import Group
names=['Salt Flats','Kiln Bend','Old Mine','North Rim']
roads=[
 [(-254,-126),(-210,-111),(-164,-113),(-114,-81),(-84,-55),(-39,-60),(-28,-37),(-14,-9)],
 [(250,-72),(207,-55),(162,-76),(117,-65),(86,-32),(39,-59),(27,-38),(14,-9)],
 [(-255,72),(-207,66),(-168,110),(-128,120),(-92,90),(-70,54),(-27,45),(-14,9)],
 [(105,203),(67,179),(68,134),(42,103),(53,69),(37,38),(14,9)]]
def curve(pts,closed=False):
 pts=np.array(pts,float)
 if closed:pts=np.vstack([pts,pts[0]])
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
 return CubicSpline(s,pts,bc_type='periodic' if closed else 'natural')(np.linspace(0,s[-1],ceil(s[-1]*2)+1))
paths=[curve(p) for p in roads]
river=curve([(-207,0),(-184,-93),(-85,-153),(38,-157),(152,-119),(200,-30),(182,72),(113,132),(4,156),(-100,147),(-202,91)],True)
# Drive-through shortcut from the flats to the north attack.
mine=curve([(-209,66),(-179,67),(-132,67),(-100,65),(-70,54)])
# Membership per road mirrors Sunbreak, including the two crossing groups.
groups=[
 Group('Tank pair','pair',55,14,5,(0,0)),
 Group('Salt flats','pair',-173,-92,0,(1,1)),
 Group('Spur','trio',-102,-97,90,(1,1,1)),
 Group('South junction','quad',0,-77,45,(2,1,1,2)),
 Group('Kiln','pair',156,-51,0,(2,2)),
 Group('Rail','pair',-201,108,60,(3,3)),
 Group('Ore','pair',-128,95,0,(3,3)),
 Group('Switchyard','trio',-26,71,30,(4,3,3)),
 Group('Wind gap','pair',71,93,75,(4,4)),
 Group('High road','pair',43,148,95,(4,4))]
pads=[ [(-38,12),(-45,-18),(33,-11)], [(-219,-138)], [(213,-83),(121,-91),(79,-57)], [(-153,139),(-64,29)], [(20,108),(107,177)] ]
def numbered():
 out=[]
 for r in range(5):
  alone=[(r,a,b,0.,0) for a,b in pads[r]]
  linked=[(r,a,b,t,i) for i,g in enumerate(groups,1) for (a,b,t),q in zip(g.squares(),g.routes) if q==r]
  shared=[q for q in linked if len(set(groups[q[4]-1].routes))>1]
  own=[q for q in linked if q not in shared]
  out+=alone+own+shared if r%2 else shared+own+alone
 return out
sites=numbered()
if __name__=='__main__':
 print('roads',[round(np.linalg.norm(np.diff(q,axis=0),axis=1).sum(),1) for q in paths])
 a=np.array(sites);tree=cKDTree(np.vstack(paths))
 for i,(_,x,y,_,g) in enumerate(sites):
  near=tree.query((x,y))[0]
  if near<12 or near>42:print('road',i+1,x,y,near)
  for j,(_,u,v,_,f) in enumerate(sites[:i]):
   if hypot(x-u,y-v)<24 and (not g or g!=f):print('space',i+1,j+1,hypot(x-u,y-v))
# Full width, depth and roof height. 7.5 m clear alleys, 1.55 m steps down.
town=[(x,-113,18,20,13.2-j*1.55) for j,x in enumerate([-48,-22.5,3])]
# Jump crests are open on every side. Eastbound, measured from the lip.
lips=[(-67,-113,13.32),(-43,-181,9.),(90,45,15.),(-148,15,13.)]
mesas=[(-117,10,22,14), (111,54,25,16),(150,164,21,15),(-62,176,24,16),(-233,-32,19,13),(84,-125,18,14)]
# Horizontal mine span; free passage between y=55 and 79. Piers also bound two arches.
spans=[(-137,67,68,24,0,10),(-7,156,13,34,0,15),(190,45,13,38,105,14)]
gate=(224,14)
cannon=(-172,24)
catch=(141,24)
# Axis-aligned tank drive-through, vertical walls under the roofs and portal supports.
def barriers():
 out=[]
 for x,y,w,h,z in town:out.append(('Mill roof',x,y,w,h,0,z))
 for j,(x,y,l,w,t,h) in enumerate(spans):
  for side in (-1,1):
   dx,dy=-sin(radians(t)),cos(radians(t))
   out.append(('Mine pier' if not j else 'Arch pier',x+side*(w/2+2)*dx,y+side*(w/2+2)*dy,l,4,t,h+2))
 for d in (-1,1):out.append(('Garage wall',d*8,0,5,28,0,19))
 for d in (-1,1):out.append(('Race post',gate[0],gate[1]+d*12,3,3,0,15))
 out.append(('LOCK • rising barrier',*gate,1,21,0,8.5))
 return out
resets=[(0,-43,90),(0,38,90),(-42,26,180),(28,-27,0),(-221,-105,10),(-154,-102,20),(-89,-58,20),(77,-33,-30),(147,-74,0),(223,-58,160),(-215,68,0),(-150,114,0),(-83,76,-55),(44,94,110),(72,156,90),(92,194,-155),(-180,67,0),(-93,64,180),(-45,157,0),(139,114,-30),(202,8,90),(193,-76,-115),(92,-150,180),(-59,-154,180),(-192,-77,90),(-110,-113,0),(-74,-181,0),(141,24,0),(-189,25,0),(220,14,0)]
