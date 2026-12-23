"""Test drives over the corners beside the houses that used to be walls of earth. Writes Game/Tests/drives-hills.json for Test-Drive.ps1 (-DriveFile).
Straight through each corner in every direction that has room: flat out, slowly, and from a standstill at the foot of the slope.
python source/drives_hills.py work/collision-drive.npz        also drives them with the simple test car"""
import sys,os,json;sys.path[:0]=['source'];import numpy as np,roam,playplan as pp
from math import *
C=dict(town_1=(116,219),town_2=(170,180),town_3=(156,204),town_4=(170,200),town_5=(121,162),village_1=(-81,94),village_2=(-117,94),village_3=(-83,76))
w=roam.load(sys.argv[1]);A=roam.args(w);g=lambda x,y:float(roam.ground(w['G'],w['lo'],x,y));runs=[]
def room(x,y,c,s,a,b):return all(max(abs(x+c*t-hx),abs(y+s*t-hy))>7.4 for t in np.arange(a,b,.5) for hx,hy,_,_ in pp.houses)
for n,(x0,y0) in C.items():
 # the nearest spot outside the houses where the slope is
 q=[(x0+a,y0+b) for a in np.arange(-7,7.5,.5) for b in np.arange(-7,7.5,.5) if all(max(abs(x0+a-h[0]),abs(y0+b-h[1]))>7.6 for h in pp.houses)];x,y=min(q,key=lambda p:hypot(p[0]-x0,p[1]-y0));got=0
 for deg in range(0,360,30):
  c,s=cos(radians(deg)),sin(radians(deg))
  if not room(x,y,c,s,-22,27):continue
  P=[[round(x+c*t,1),round(y+s*t,1)] for t in (-22,-8,0,8,24)];up=g(x+4*c,y+4*s)-g(x-4*c,y-4*s);way='up' if up>.6 else 'down' if up<-.6 else 'along';got+=1
  for label,v,v0,first in (('fast',21,16,0),('boost',28,21,0),('slow',7,5,0),('standing',12,0,1)):runs.append(dict(name='hill_%s_%s_%03d_%s'%(n,way,deg,label),path=P[first:],speed=v,v0=v0,time=9 if v<10 else 6,**({'boost':1} if v>22 else {})))
 print(n,'at %.1f, %.1f:'%(x,y),got,'directions')
json.dump(dict(note='Points are [east, north] in metres. Speeds are m/s.',runs=runs),open('../../Game/Tests/drives-hills.json','w'),separators=(',',':'));print(len(runs),'runs')
def sim(f):
 w=roam.load(f);A=roam.args(w);bad={};lost=[]
 for r in runs:
  p=np.array(r['path'],float);t=np.full((720,4),np.nan);a=atan2(p[1,1]-p[0,1],p[1,0]-p[0,0]);o=roam.drive(*A,p[0,0],p[0,1],a,float(r['speed']),float(r['time']),t,p[1:].copy(),10.,float(max(r['v0'],.01)));k=r['name'].split('_')[-1];b=bad.setdefault(k,[0,0]);b[1]+=1;b[0]+=o[0]==2
 return {k:'%d of %d stopped'%tuple(v) for k,v in bad.items()}
for f in sys.argv[1:]:print(os.path.basename(f),sim(f))
