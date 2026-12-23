"""The giant dam in metres, +Y north. Everything that has a place on the map stands here."""
from math import *
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path('../map-coast/source').resolve()))
from layout import Group                                              # the coast's 18 m tower groups and numbering
X0,X1,Y0,Y1=-392,392,-336,344
# ---- The lake. The king steals it: water level by stage, the wave each stage starts with, and how high his own wave stands by then
LEVELS=[20.,15.,10.,5.,-50.];FROM_WAVE=[1,4,7,11,15];WAVE_HEIGHT=[14.,28.,46.,66.,90.]
lake=(10,255,318,210)                                                 # middle and half sizes of the full lake; it runs on past the north edge
# ---- The dam: an arc round (0, 260), open to the lake. s is metres past its middle line, positive is downstream
OX,OY,RAD=0,260,460;CREST=44.;HALF=12.
def on_dam(deg,s=0.):t=radians(deg);return OX+(RAD+s)*sin(t),OY-(RAD+s)*cos(t)      # 0 degrees is due south, plus is east
gates=[-44,-20,20,44]                                                 # degrees: wide openings with a bridge over them
GATE_W,GATE_L=60,26
humps=[-53,-34.5,-28.5,-11.5,11.5,28.5,34.5,53]                       # rollers on the crest road
names=['Boat House','Fish Ladder','Sunken Town','King\'s Road']
roads=[
 [(-220,106),(-236,62),(-203,16),(-150,-6),(-108,-46),(-66,-64),(-33,-56),(-17,-32),(-14,-9)],
 [(204,132),(216,92),(190,56),(150,38),(116,-2),(76,-22),(38,-54),(18,-34),(14,-9)],
 [(-120,182),(-165,150),(-160,98),(-112,78),(-95,38),(-50,42),(-14,9)],
 [(45,275),(88,235),(72,185),(108,140),(85,92),(45,62),(14,9)]]
def curve(pts):
 pts=np.array(pts,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
 return CubicSpline(s,pts,bc_type='natural')(np.linspace(0,s[-1],ceil(s[-1]*2)+1))
paths=[curve(p) for p in roads]
crest=np.array([on_dam(a) for a in np.linspace(-56,56,1800)])
# The road from the canyon race: through the arrival gate, under the dam, to the tank
gate=(-345,-250)
arrival=curve([(-386,-250),(-345,-250),(-285,-246),(-215,-243),(-174,-218),on_dam(-20),(-141,-128),(-110,-92),(-66,-64)])
# Route numbers here only keep the coast's numbering. The map file gets the road each square really stands at.
groups=[
 Group('East bank','pair',128,39,52,(0, 0)),
 Group('Boat house','pair',-253,60,101,(1, 1)),
 Group('West bank','trio',-130,3,291,(1, 1, 1)),
 Group('Under the wall','quad',0,-73,45,(2, 1, 1, 2)),
 Group('Last bend','pair',78,-46,244,(2, 2)),
 Group('Old orchard','pair',-177,97,300,(3, 3)),
 Group('Second bend','pair',-69,19,225,(3, 3)),
 Group('Town view','trio',51,97,8,(4, 3, 3)),
 Group('Tank pair','pair',51,34,261,(4, 4)),
 Group('Throne view','pair',93,266,314,(4, 4))]
pads=[[(-32, -8), (-90, 76), (-103, -28)], [(-218, -3)], [(44, -33), (163, 65), (232, 83)], [(-101, 22), (-122, 63)], [(97, 77), (22, 65)]]
def numbered():
 out=[]
 for r in range(5):
  alone=[(r,a,b,0.,0) for a,b in pads[r]]
  linked=[(r,a,b,t,i) for i,g in enumerate(groups,1) for (a,b,t),q in zip(g.squares(),g.routes) if q==r]
  shared=[q for q in linked if len(set(groups[q[4]-1].routes))>1];own=[q for q in linked if q not in shared]
  out+=alone+own+shared if r%2 else shared+own+alone
 return out
# Eight more single squares 40 to 56 m from the tank, for surfers who leave the roads and come from all sides. Numbers 36 to 43, so the older ones keep theirs
extra=[(39, 9), (-14, 49), (-42, 19), (-53, 1), (-49, -22), (-35, -37), (38, -15), (56, -4)]
sites=numbered()+[(0,x,y,0.,0) for x,y in extra]
# ---- The sunken town: three rows of flat roofs. When the lake is full only the roofs look out of it.
# The eastern half stands 6 m further north, so the streets bend. In between lies the square with its fountain,
# open to the lake.
STREET=14.6;SHIFT=6
ROWS=[(98,24.7,[-70,-58,-38,-26],[-6,6]),(122,22.9,[-70,-58,-46],[-10,2]),(146,21.1,[-70,-58,-46],[-6,6])]      # y, roof, houses west, houses east
houses=[(x,y+(SHIFT if x>-16 else 0),z,(k+r)%3) for r,(y,z,w,e) in enumerate(ROWS) for k,x in enumerate(w+e)]
town_box=(-78,14,90,160);square=(-28,125)
wedges=[(-32,98,24.7),(-64,122,22.9),(-4,128,22.9),(-64,146,21.1),(0,152,21.1)]      # launch humps, 18 m wide. The first throws you over the square
bridges=[(-48,98,24.7)]
banks=[(-76,-40,140,152,'N',21.1),(-12,12,146,158,'N',21.1)]           # long backs up to the last row; the street ends stay open
# Ramps from the tank side, as wide as the first row, and a chute through the gap between its two halves down to the square
fronts=[(-76,-20,92,104,'S',24.7),(-12,12,98,110,'S',24.7)];chute=(-19.7,-12.3,94,118,22.6)
# A sandbar from the last western roof to the Lonely island: somewhere dry to land in every wave. West of the square, so that stays open to the lake
sandbar=((-65,152),(-47,216),11,20.9)
roofboat=(-46,122,22.9)                                                 # a boat that sank into a roof: drive up its deck and fly over the square
spit=((-52,46),(-52,90),17.,24.7)                                      # the tongue of land you race down to the first roof: from, to, half width, height
# ---- Islands and hills: x, y, radius of the top, height, bench half way
mesas=[(-325,165,18,38.,1),(-236,232,17,32.,1),(-38,238,15,27.,1),(290,62,17,38.,1),(302,205,17,36.,1),(-172,-74,17,32.,0)]
buttes=[(-150,296,5,17.),(118,308,5,16.),(262,300,5,20.),(-300,300,5,28.),(-70,-296,5,31.),(90,-300,5,31.),(-250,-300,5,31.),(255,-298,5,31.),(360,-130,5,31.),(-358,-150,5,31.)]
bigplug=(136,268)                                                       # the bathtub plug of the Plughole, lying on the lake floor: a round ramp
plug=(188,238,25,28.5,20.6)                                           # the Plughole: x, y, rim radius, rim height, floor
catch=(108,-96);FLIGHT=8.
# Waves turned to stone on the lake floor, longer hills on land: x, y, direction, crest spacing. They come at you whichever way you drive
wind=[(-90,250,-70,44),(20,310,100,46),(130,260,30,44),(-200,280,20,46),(260,250,-40,46),(-180,130,60,46),(60,150,-20,42),(250,140,75,48),(-320,240,-60,52),(-330,80,40,54),(330,130,120,54),(-240,-40,-30,52),(-60,-105,15,46),(120,-90,65,50),(230,0,100,52),(-300,-240,20,54),(-120,-270,75,50),(0,-300,-10,52),(140,-275,110,50),(300,-230,-35,54),(350,-120,70,54)]
# Kickers and ferries: found by land.py on open ground, then written down, so later changes of the ground don't move them
cones=[(-271.0, -17.0), (273.0, -29.0), (133.0, -115.0), (164.0, -27.0), (-170.0, 44.0), (29.0, -97.0), (222.0, -274.0), (329.0, 128.0), (360.0, 209.0), (230.0, 31.0), (-4.0, -290.0)]
barges=[(-172.0, 258.0), (-116.0, 306.0), (-206.0, 169.0), (152.0, 118.0), (-222.0, 315.0), (80.0, 307.0)]
# Round humps in the ring around the tank, part of the ground, at least 5 m from every tower square: x, y, radius
rounds=[(-74,-32,12.),(76,13,12.),(0,78,12.),(-56,-52,9.2),(81,51,11.),(111,-33,11.)]
lips=[(-52,92,90),on_dam(6,11)+(276,),(-58,152,90),(188+25,238,0)]
# Trees are solid and stop cars, so only three small groves stand inside the map: x, y, how many, radius. The rest line its edge.
groves=[(-262,-30,5,8),(170,-62,5,8),(258,122,5,8)];edge_trees=150
# ---- Things to find
# Landmarks from pieces/: folder, x, y, height or None for the ground there, turn in degrees. A turn of 0 looks south
landmarks=[('boat-house',-212,80,None,240),('fish-ladder',206,156,15.,15),('gift-shop',-282,-222,None,285),('lake-gauge',12,293,3.,-67.5),('dam-horn',152.8,-159.9,44.35,200)]
feet={'boat-house':(-9,9,-8,9),'fish-ladder':(-6,6,-11,14),'gift-shop':(-7,7,-8,6),'lake-gauge':(-4,4,-4,4)}      # level ground they need, in their own axes: x from, to, y from, to
duck=(-296,112);pond=(226,-22);wheel=(-66,-116);castle=mesas[5][:3];leap=-6;cartwheel=(33.,31.)      # cartwheel: degrees along the dam, metres downstream
# ---- The finale
kingpool=(32,322,20,2.6)                                              # the last pool: x, y, radius, floor. He rises here with only his crown showing, like a shark fin
king=[(24,428,20),(26,410,11.6),(28,392,6.6),(30,368,5),(32,345,5),(32,322,5),(38,296,5.6)]        # down the face of his wave, into the pool, onto the King's Road
# The last ride, on the flooded lake: from the breaking wave round the Plughole, over the town's roofs, past the tank, up the dam and off the top
RIDE_LEVEL=26.5;ride=[(40,330),(105,326)]+[(188+66*cos(radians(a)),238+66*sin(radians(a))) for a in range(95,-125,-24)]+[(98,176),(40,200),(-8,192),(-30,150),(-36,98),(-52,44),(-54,-6),(-38,-58),(-12,-105),(0,-150),(0,-188)]
def barriers():
 return [('Garage wall',d*8,0,5,28,0,37) for d in (-1,1)]+[('Race post',gate[0],gate[1]+d*12,3,3,0,34) for d in (-1,1)]+[('LOCK • rising barrier',*gate,1,21,0,33.9)]
resets=[(0,-43,90),(0,38,270),(-30,28,150),(28,-27,-60),(-236,84,-120),(-176,2,-10),(-84,-60,0),(56,-32,-150),(134,14,-120),(214,84,-120),(-150,128,-90),(-104,58,-70),(-60,40,-10),(98,116,-110),(82,212,-100),(-300,40,0),(300,120,180),(0,-116,90),(-215,-243,0),(-60,-262,90),(60,-262,90),(215,-240,150),(320,-190,120),(-330,-190,60),(-142,-130,70),(142,-130,110),(250,-60,150),(-52,60,90),(-290,205,-20),(330,20,150)]
if __name__=='__main__':
 print('roads',[round(float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()),1) for q in paths]);trees=[cKDTree(q) for q in paths]
 for i,(r,x,y,_,g) in enumerate(sites):
  near=[float(t.query((x,y))[0]) for t in trees]
  if min(near[:3])<14.3 or near[3]<17.8:print('close to a road',i+1,(r,round(x),round(y)),np.round(near,1))
  for j,(_,u,v,_,f) in enumerate(sites[:i]):
   if hypot(x-u,y-v)<(23.9 if i<35 else 18.5) and (not g or g!=f):print('space',i+1,j+1,round(hypot(x-u,y-v),1))
