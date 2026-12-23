"""Can a new, slow car (60 km/h, 75 with boost) use every main way? And which loot needs an upgraded one?
python source/newcar.py work/collision-new.npz"""
import sys;sys.path[:0]=['source'];import numpy as np,json
from math import *
import roam,playplan as pp
import roundland as R
w=roam.load(sys.argv[1]);A=roam.args(w);NONE=np.zeros((0,4));WHY=['ran out of time','sea','STOPPED','edge','arrived'];POWER=9.
def go(path,v,first=-1.,limit=60,trace=False):
 p=np.array(path,float);a=atan2(p[1,1]-p[0,1],p[1,0]-p[0,0]);t=np.full((int(limit*60),4),np.nan) if trace else NONE
 r=roam.drive(*A,p[0,0],p[0,1],a,v,limit,t,p[1:].copy(),POWER,first);return (r,t[~np.isnan(t[:,0])]) if trace else r
def thin(q,d=6.):
 out=[q[0]]
 for p in q:
  if hypot(p[0]-out[-1][0],p[1]-out[-1][1])>d:out.append(p)
 return [p[:2] for p in out if hypot(p[0]-32,p[1]-104)>25]
fine=lambda r:'%s%s after %.0f m'%(WHY[r[0]],' by '+(w['names'][int(r[6])] if r[6]>=0 else 'steep ground') if r[0]==2 else '',r[1])
bad=0
for i,q in enumerate(R.lines,1):
 for d,p in (('in',thin(q)),('out',thin(q)[::-1])):
  for v in pp.NEW_CAR:r=go(p,v,first=0.);bad+=r[0]!=4;print('Road %d %-3s %3.0f km/h: %s, longest jump %.0f m'%(i,d,v*3.6,fine(r),r[7]))
for label,p in [('Bridge',[(-24,-22),(-10,-21.5),(8,-21.5),(30,-20.5)]),('Bridge, back',[(30,-20.5),(8,-21.5),(-10,-21.5),(-24,-24)]),('Bridge, south lane',[(-22,-26),(-10,-26),(14,-26),(22,-25)]),('Race road',[(32,150),(60,160),(90,146),(110,136),(135,138),(160,146),(186,146)]),('Garage',[(32,60),(32,80)])]:
 r=go(p,pp.NEW_CAR[0],first=0.);bad+=r[0]!=4;print(label,fine(r))
for name,a,b,c,d,h in R.exits:                                     # from a standstill in the water
 r=go([(a,b),(a+(c-a)*.5,b+(d-b)*.5),(c,d)],pp.NEW_CAR[0],first=0.);bad+=r[0]!=4;print('Out of the gorge,',name,fine(r))
for i,((sx,sy,ang,dx,dy),q) in enumerate(zip(R.ships,R.lines),1):
 for v in pp.NEW_CAR+pp.UPGRADED:
  a,b=q[0,:2];r=roam.drive(*A,a-14*dx,b-14*dy,atan2(dy,dx),v,6.,NONE);bad+=r[0]==2;print('Ship %d %3.0f km/h: %s, flew %.0f m'%(i,v*3.6,fine(r),r[7]))
  if v==pp.NEW_CAR[0]:                                              # and home again from the sandbank, through the shallows
   s=pp.SPIT[i-1];c=pp.BANK_AT;back=[(c,0),(c*.93,s*24),(c*.62,s*41),(c*.3,s*41),(0,s*34),(-9,s*20)];r=go([(a+t*dx-u*dy,b+t*dy+u*dx) for t,u in back],v,first=0.,limit=40);bad+=r[0]!=4;print('   back from its sandbank:',fine(r))
loot={o[0]:o[1:] for o in json.load(open('work/layout.json'))['loot']}
runs=dict([('Pearl Key',((131,16),-90)),('Gull Key',((-126,180),90)),('Net Loft',((-176,66),0)),('Sun Loft',((62,191),0)),('Light Ledge',((66,-34),-85)),('Gorge Flight',((-42,-44),0)),('North Cut',((-25,30),90)),('West Bluff',((-106,-6),90)),('Spring',((1,44),-90)),('East Knoll',((94,-6),90)),('Windmill',((66,160),90))])
can={}
for n,(x,y,z) in loot.items():
 if n=='Spray':can[n]='any (the blowhole throws you there)';continue
 (a,b),q=runs[n];ok=[]
 for v in (13.,)+pp.NEW_CAR+pp.UPGRADED:
  for dq in (-2,0,2):
   t=np.full((420,4),np.nan);roam.drive(*A,a,b,radians(q+dq),v,7.,t,np.zeros((0,2)),13.);t=t[~np.isnan(t[:,0])];d=np.hypot(t[:,0]-x,t[:,1]-y);near=d<2.6
   if (near&(t[:,2]-z>-2.6)&(t[:,2]-z<1.7)).any():ok.append(round(v*3.6));break
 can[n]=ok or 'NOT REACHED';bad+=not ok
print('Loot, by speeds that reach it in km/h:')
for n,o in can.items():print('  ',n,o)
slow=sum(isinstance(o,str) and o.startswith('any') or any(k<=round(pp.NEW_CAR[1]*3.6) for k in o if not isinstance(k,str)) for o in can.values());print('A new car reaches',slow,'of',len(can),'| only an upgraded one:',[n for n,o in can.items() if not isinstance(o,str) and min(o)>round(pp.NEW_CAR[1]*3.6)+2]);print('PROBLEMS',bad)
