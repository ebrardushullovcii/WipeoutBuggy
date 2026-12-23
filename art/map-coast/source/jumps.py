"""Drive the set pieces: ships, kickers, roofs, bridge, banks and the loot jumps, straight and from odd angles.
python source/jumps.py work/collision-new.npz [old]"""
import sys;sys.path[:0]=['source'];import numpy as np
from math import *
import roam
w=roam.load(sys.argv[1]);old='old' in sys.argv;A=roam.args(w);zero=np.zeros((0,4))
def go(x,y,deg,v,limit=9,trace=False):
 t=np.full((int(limit*60),4),np.nan) if trace else zero;r=roam.drive(*A,x,y,radians(deg),v,limit,t);return (r,t[~np.isnan(t[:,0])]) if trace else r
WHY=['kept going','sea','STOPPED','edge'];name=lambda i:w['names'][int(i)] if i>=0 else 'steep'
def tell(label,x,y,deg,speeds,limit=6,goal=None):
 for v in speeds:
  r,t=go(x,y,deg,v,limit,True);g=np.array([roam.ground(w['G'],w['lo'],a,b) for a,b in t[:,:2]]);s=''
  if goal:d=np.hypot(t[:,0]-goal[0],t[:,1]-goal[1]);i=d.argmin();s=' passes goal at %.1f m, height %.1f (goal %.1f)'%(d[i],t[i,2]-goal[2],goal[2])
  print('%-22s %3d km/h  %-11s after %3.0f m, longest jump %2.0f m, air %.1f s%s%s'%(label,v*3.6,WHY[r[0]]+(' '+name(r[6]) if r[0]==2 else ''),r[1],r[7],r[2],s,''))
SP=(15.,21.,26.4)
moor=[(-170.7,-55.1,-157,-46),(242.0,17.4,226,21),(-234.3,173.9,-219,168),(117.4,298.8,113,283)]
for i,(a,b,c,d) in enumerate(moor,1):
 L=hypot(a-c,b-d);dx,dy=(a-c)/L,(b-d)/L;tell('Ship %d'%i,c-dx*12,d-dy*12,degrees(atan2(dy,dx)),SP,8)
# Board from anywhere on the beach, up to 40 degrees off and 7 m to the side
for v in (21.,26.4):
 res=[]
 for a,b,c,d in moor:
  L=hypot(a-c,b-d);dx,dy=(a-c)/L,(b-d)/L
  for q in np.linspace(-40,40,9):
   for s in np.linspace(-7,7,8):
    t=radians(q);ux,uy=dx*cos(t)-dy*sin(t),dx*sin(t)+dy*cos(t);x,y=c+dx*2-dy*s-ux*14,d+dy*2+dx*s-uy*14
    if roam.ground(w['G'],w['lo'],x,y)>-.3:r=go(x,y,degrees(atan2(uy,ux)),v,6);res.append((r[0]==2,r[7]>8))
 res=np.array(res);print('Boarding at an angle, %d km/h: %d tries, stopped %.0f%%, jumped more than 8 m %.0f%%'%(v*3.6,len(res),100*res[:,0].mean(),100*res[:,1].mean()))
if not old:
 import playplan as pp
 for v in (13.,21.,26.4):
  res=[]
  for a,b in pp.kickers:
   for q in range(0,360,15):
    for s in (-7,-4,0,4,7):
     t=radians(q);x,y=a-17*cos(t)-s*sin(t),b-17*sin(t)+s*cos(t);r=go(x,y,q,v,3.2);res.append((r[0]==2,r[7],r[2],abs(s)))
  res=np.array(res,float);[print('   kicker',k,'stopped',int(res[i*120:i*120+120,0].sum())) for i,k in enumerate(pp.kickers) if res[i*120:i*120+120,0].sum()>3];print('Kickers from every side (up to 8 m off the middle), %d km/h: %d tries, stopped %.1f%%, flew over 6 m %.0f%%, middle jump %.0f m and %.1f s in the air'%(v*3.6,len(res),100*res[:,0].mean(),100*(res[:,1]>6).mean(),np.median(res[res[:,3]==0,1]),np.median(res[res[:,3]==0,2])))
 for v in (13.,21.):
  res=[]
  for x,y,z,_ in pp.houses:                # drop onto each roof and leave it in 24 directions
   for q in range(0,360,15):
    r=go(x,y,q,v,3);res.append(r[0]==2)
tell('Sun Loft and east',66,191,0,(15.,17.,19.,21.,26.4),7,(128,191,10.8));tell('Net Loft and east',-172,66,0,(15.,17.,19.,21.,26.4),7,(-111,66,10.8))
if not old:
 for n,x,y,q in [('Town from the north',134,246,-90),('Town from the south',154,142,90),('Town from the beach',198,191,180),('Town NE bank',186,215,180),('Village from road 3',-99,112,-90),('Village from the east',-48,66,180),('Bluff to village',-108,22,90)]:tell(n,x,y,q,SP,6)
for n,x,y,q,v,g in [('Pearl Key',131,12,-90,18.,(131,-52,5.1)),('Gull Key',-126,186,90,18.,(-126,249,5.1)),('Gorge flat out',-38,-44,0,23.4,(55,-44,8.4)),('Gorge',-38,-44,0,20.,(21,-44,22.5)),('Windmill',66,165,90,18.,(66,221,21.)),('East Knoll',94,-5,90,17.,(94,28,16)),('West Bluff',-106,-4,90,17.,(-106,29,16)),('North Cut',-25,34,90,17.,(-25,61,14.8)),('Light Ledge',66,-38,-85,15.,(69,-69,14))]:tell(n,x,y,q,(v,v+3,26.4),7,g)
tell('Bridge west to east',-22,-21.5,0,(21.,26.4),7);tell('Bridge east to west',50,-20,180,(21.,26.4),7)
