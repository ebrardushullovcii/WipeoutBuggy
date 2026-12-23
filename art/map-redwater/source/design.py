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
river=curve([(-207,0),(-184,-93),(-88,-163),(-20,-178),(50,-174),(152,-119),(200,-30),(182,72),(113,132),(4,156),(-100,147),(-202,91)],True)
# Drive-through shortcut from the flats to the north attack.
mine=curve([(-209,66),(-179,67),(-132,67),(-100,65),(-70,54)])
# Membership per road mirrors Sunbreak, including the two crossing groups.
groups=[
 Group('Tank pair','pair',55,14,5,(0,0)),
 Group('Salt flats','pair',-165,-86,120,(1,1)),
 Group('Spur','trio',-102,-97,90,(1,1,1)),
 Group('South junction','quad',0,-77,45,(2,1,1,2)),
 Group('Kiln','pair',156,-51,0,(2,2)),
 Group('Rail','pair',-209,114,45,(3,3)),
 Group('Ore','pair',-128,101,0,(3,3)),
 Group('Switchyard','trio',-26,71,30,(4,3,3)),
 Group('Wind gap','pair',71,93,75,(4,4)),
 Group('High road','pair',41,174,165,(4,4))]
pads=[ [(-38,12),(-45,-18),(33,-11)], [(-219,-138)], [(213,-83),(121,-91),(79,-57)], [(-157,149),(-64,29)], [(20,108),(107,177)] ]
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
# ---- The playground. Hard ground lies high, the dune seas are sunk between its rims.
X0,X1,Y0,Y1=-352,352,-268,292     # the whole ground
# Dunes. Everything outside the dry river is one sea; these are the pockets inside it: x, y, half sizes.
pockets=[(-150,-58,64,44),(-54,104,52,30),(74,-92,62,36),(150,-22,66,36),(146,100,60,36),(-38,30,20,16)]
# The wind turns over the map: x, y, direction (degrees), crest spacing. Whatever way you drive, crests come at you.
wind=[(-300,-60,-70,44),(-270,120,35,46),(-240,240,60,48),(-60,250,15,46),(110,260,-30,48),(290,190,80,46),(300,20,100,48),(270,-150,-35,46),(110,-220,20,48),(-90,-220,-15,46),(-260,-210,45,48),(-150,-58,75,38),(-54,104,-35,38),(74,-92,130,38),(150,-22,10,40),(146,100,-60,38)]
SAND=3.3
# Mesas: x, y, radius of the top, height, and whether a bench runs round half way up
mesas=[(-117,10,18,21.,1),(111,54,19,22.,1),(168,176,18,21.,1),(-72,198,19,22.,1),(-256,-38,15,19.,0),(92,-205,16,20.,1),(262,-92,13,18.,0)]
# Buttes: small round hills in the dunes that throw you off any side
buttes=[(-160,-196,4.5,8.5),(-300,46,4.5,8.5),(20,238,4.5,8.5),(292,-14,4.5,8.5),(186,-218,4.5,8.5),(-206,214,4.5,8.5),(262,214,4.5,8.5)]
# Natural arches: x, y, the way through (degrees), opening, length, crown, floor. Both feet are hills, so you drive over the top as well.
arches=[(-7,156,0,46,14,13.8,None),(190,45,105,46,14,13.8,None),(-222,-192,20,42,13,10.5,.2),(222,-200,-50,42,13,10.5,.2),(-272,178,65,42,13,10.5,.2),(296,112,100,42,13,10.5,.2),(-92,-221,88,42,13,10.5,.2)]
# Crests across the dry river, as shares of one lap from its western end. They throw you in both directions.
rollers=[.045,.125,.215,.265,.335,.385,.52,.60,.665,.735,.80,.895,.945]
# The mine: x, y, length, width, floor and roof. Hills lean against both long sides, so its roof is a runway.
mine_hall=(-137,67,68,24,5.4,13.6)
# Mining town. Houses are 12 x 12 m, wall to wall inside a block. (x, y, roof, colour)
STREET=3.6
houses=[(x,-107,11.0,k%3) for k,x in enumerate([-54,-42,-22,-10,10,22])]+[(x,-131,9.2,(k+1)%3) for k,x in enumerate(range(-54,19,12))]
town_box=(-62,30,-138,-100)
# Banks up to a roof edge: x0, x1, y0, y1 of the block, side it climbs from, roof height
banks=[(-60,28,-113,-101,'N',11.0),(-60,-36,-107,-101,'W',11.0),(4,28,-107,-101,'E',11.0),(-60,24,-137,-131,'W',9.2),(-60,24,-137,-131,'E',9.2),(-60,24,-137,-125,'S',9.2)]
# Launch humps at the north edge of the southern row, and plank bridges over the alleys of the northern one
wedges=[(-48,-131,9.2),(-16,-131,9.2),(12,-131,9.2)]
bridges=[(-32,-107,11.0),(0,-107,11.0)]
# Tailings cones: round kickers, 24 m across, on hard ground
cones=[(53.0, -12.0), (-65.0, -10.0), (31.0, 69.0), (64.0, 36.0), (55.0, -138.0), (-93.0, -125.0)]
# Launch markers: x, y, heading
lips=[(-60,-107,0),(-43,-203,0),(132,54,0),(-137,10,180)]
gate=(224,14)
# How far the ferry at the end of each road is turned from the road, in degrees. At Kiln Bend a mesa is in the way
ferry_turn=(0,25,0,0)
# The submarine in the great dune sea: x, y, bow (degrees), height of the sand round its hull
submarine=(-258,16,15,1.5)
# The Regatta's start on the racetrack: x, y, direction, and how high its stand is above the track. The stand's place comes from pieces/regatta
regatta=(159,-112,48,3.5)
regatta_stand_at=(8.,20.5)
cannon=(-172,24)
catch=(141,24)
def barriers():
 """Upright volumes: tank, gate and houses. Everything else in the map can be climbed."""
 out=[('Garage wall',d*8,0,5,28,0,19) for d in (-1,1)]+[('Race post',gate[0],gate[1]+d*12,3,3,0,15) for d in (-1,1)]
 return out+[('LOCK • rising barrier',*gate,1,21,0,8.5)]
resets=[(0,-43,90),(0,38,90),(-42,26,180),(28,-27,0),(-221,-105,10),(-154,-102,20),(-89,-58,20),(77,-33,-30),(147,-74,0),(223,-58,160),(-215,68,0),(-150,114,0),(-83,76,-55),(44,94,110),(72,156,90),(92,194,-155),(-180,67,0),(-93,64,180),(-45,157,0),(139,114,-30),(202,8,90),(193,-76,-115),(92,-155,180),(-59,-163,180),(-192,-77,90),(-110,-113,0),(-74,-203,0),(141,24,0),(-189,25,0),(220,14,0)]
