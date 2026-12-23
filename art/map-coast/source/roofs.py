"""Every hop between the roofs, both ways, one at a time: does the car get across, and how much speed does it keep?

  python source/roofs.py work/collision-new.npz"""
import sys;sys.path[:0]=['source'];import numpy as np,roam
from math import pi
HOPS=[(x,191,10.8,12.8) for x in(124,128,132,136,152,156)]+[(x,167,9.4,10.8) for x in(130,134,138,152,156,160,164)]+[(x,66,10.8,12.8) for x in(-108,-104,-101,-97,-90)]
def run(A,x,y0,y1,v,z):
 t=np.full((900,4),np.nan);r=roam.drive(*A,x,y0,-pi/2 if y1<y0 else pi/2,v,14.,t,np.array([[x,y1]]),13.,v,np.ones((1,1)),.02,.45,z);return r,t[~np.isnan(t[:,0])]
def table(A):
 """x and y of the lower roof's middle, its height, and the height of the next roof up north."""
 bad=0
 for d in('south','north'):
  for v in(16.7,21.,26.4):
   low=[];miss=[]
   for x,y,r,up in HOPS:
    if d=='south':q,t=run(A,x,y+23,y-40,v,up);k=t[:,1]-y;on=(k<16)&(k>-5);end=(k<4)&(k>-5);want=r
    else:q,t=run(A,x,y-5.5,y+60,v,r);k=t[:,1]-y;on=(k>7)&(k<28);end=(k>20)&(k<28);want=up
    if not end.any() or t[end][:,2].min()<want-.4:miss.append((x,y))
    else:low.append(t[on][:,3].min()*3.6)
   bad+=len(miss);print('%-5s at %2.0f km/h: %2d of %d get across, slowest moment %2.0f, on average %2.0f km/h'%(d,v*3.6,len(low),len(HOPS),min(low+[999]),np.mean(low or [0])),'missed '+str(miss) if miss else '')
 return bad
if __name__=='__main__':print('missed',table(roam.args(roam.load(sys.argv[1]))))
