"""Do her feet push a car back onto the ramp? Whole car outlines against the guides, seen from above.
A car aims `off` metres beside the middle, `deg` degrees crooked. It slides along whatever it touches, loses the speed that points into it
plus a fifth of that as friction, and swings round to where it slides. python hull.py [file.json]   Needs numpy."""
import sys,json,numpy as np
from math import *
import ramp
CARS={'buggy':(2.5,4.1),'monster truck':(3.62,5.72)};G=np.array(ramp.guide());GUIDES=[G,(G*[-1,1])[::-1]]
def split(A,B):
 "shortest way to push outline A out of outline B, or None"
 best=(9e9,None)
 for P in(A,B):
  e=np.roll(P,-1,0)-P;n=np.c_[e[:,1],-e[:,0]];n/=np.linalg.norm(n,axis=1)[:,None];a=A@n.T;b=B@n.T
  o=np.minimum(a.max(0),b.max(0))-np.maximum(a.min(0),b.min(0));k=o.argmin()
  if o[k]<=0:return None
  if o[k]<best[0]:best=(o[k],n[k] if (A.mean(0)-B.mean(0))@n[k]>0 else -n[k])
 return best
def run(w,l,off,deg,v,dt=1/120):
 t=pi/2+radians(deg);d=np.array([cos(t),sin(t)]);p=np.array([off,0.])-d*(9/abs(sin(t)));u=d*v;hit=0;worst=1.
 for _ in range(int(26/v/dt)):
  p=p+u*dt;c,s=cos(t),sin(t);box=p+np.array([(l/2,-w/2),(l/2,w/2),(-l/2,w/2),(-l/2,-w/2)])@np.array([[c,s],[-s,c]])
  for g in GUIDES:
   m=split(box,g)
   if m:
    hit=1;p=p+m[1]*m[0];i=-(u@m[1])
    if i>0:u=u+m[1]*i;q=np.linalg.norm(u);u=u*max(0,q-.2*i)/max(q,1e-9)
    if np.linalg.norm(u)<.15*v:return 'stopped',0.,p
    a=atan2(u[1],u[0]);t+=max(-.05,min(.05,(a-t+pi)%tau-pi))
  if p[1]>7.5:break
 return('through' if abs(p[0])<4.2+w/2 and hit<2 else 'beside') if abs(p[0])<ramp.DECK+1 else 'beside',np.linalg.norm(u)/v,p
if __name__=='__main__':
 out={}
 for car,(w,l) in CARS.items():
  for name,degs in(('up to 15 degrees',range(-15,16,3)),('straight',(0,))):
   for lo,hi in((0,1),(1,2),(2,3),(3,4),(4,5)):
    r=[run(w,l,o*s,d,20.8) for d in degs for o in np.arange(lo,hi,.25) for s in(1,-1)]
    out[f'{car}, {name}, {lo}-{hi} m off']=o=dict(tries=len(r),through=sum(q[0]=='through' for q in r),beside=sum(q[0]=='beside' for q in r),stopped=sum(q[0]=='stopped' for q in r),keeps_at_least=round(min(q[1] for q in r),2));print(f'{car:14s}{name:18s}{lo}-{hi} m off',o)
 json.dump(out,open('work/hull.json','w'),indent=1)
