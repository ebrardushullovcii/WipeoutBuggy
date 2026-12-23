"""Places a car can get into and not out of: crawl spaces under solids, and gaps narrower than the car.
python source/traps.py work/collision-new.npz"""
import sys,json,time;sys.path[:0]=['source'];import numpy as np
from scipy import ndimage as nd
from numba import njit
import roam
@njit(cache=True)
def survey(T,N,ids,start,items,m,lo,G,X,Y,first,step,low=-1.1):
 """For every cell: clearance above the ground, and which solid is in the way between 0.45 and 1.7 m."""
 up=np.full((len(Y),len(X)),99.,np.float32);who=np.full((len(Y),len(X)),-1,np.int32);shut=np.zeros((len(Y),len(X)),np.bool_);U=np.array([0.,0.,1.])
 for j in range(len(Y)):
  for i in range(len(X)):
   z=roam.ground(G,lo,X[i],Y[j])
   if z<low:continue
   t,k=roam.ray(T,start,items,m,lo,np.array([X[i],Y[j],z+.06]),U,8.)
   if k>=0:
    up[j,i]=t+.06
    if N[k,2]>.05 and t<8:up[j,i]=0.;who[j,i]=ids[k] if t>.3 else -1       # already inside something solid
   if who[j,i]<0:
    for h in (.5,.9,1.4):
     for d in ((1.,0.),(0.,1.)):
      q,k=roam.ray(T,start,items,m,lo,np.array([X[i]-d[0]*step/2,Y[j]-d[1]*step/2,z+h]),np.array([d[0],d[1],0.]),step)
      if k>=0:
       shut[j,i]=True
       if abs(N[k,2])<.64:who[j,i]=ids[k]
 return up,who,shut
if __name__=='__main__':
 for p in sys.argv[1:]:
  w=roam.load(p);step=.25;X=np.arange(-235,250,step);Y=np.arange(-85,300,step)
  if w['water']<0:X=np.arange(w['ax'][0]+8,w['ax'][-1]-8,step);Y=np.arange(w['ay'][0]+8,w['ay'][-1]-8,step)       # a dry map: look everywhere
  up,who,shut=survey(*roam.args(w),X,Y,0,step,-1.1 if w['water']>=0 else -99.);a=step*step
  open_=~shut&(up>.5);ol,_=nd.label(open_);main=ol==np.bincount(ol[open_]).argmax()                            # sealed insides don't count
  crawl=(up>.55)&(up<2.6)&main;lab,n=nd.label(nd.binary_closing(crawl,np.ones((3,3))));size=nd.sum(crawl,lab,range(1,n+1))*a;big=size>1.5
  mid=nd.center_of_mass(crawl,lab,range(1,n+1));free=who<0
  room=nd.distance_transform_edt(free)*step>1.25;cover=nd.distance_transform_edt(~room)*step<=1.27;tight=free&~cover
  tl,tn=nd.label(tight);gaps=[]
  grown=nd.maximum_filter(who,3)
  for i,s in enumerate(nd.find_objects(tl),1):
   s=tuple(slice(max(0,q.start-2),q.stop+2) for q in s);z=nd.binary_dilation(tl[s]==i,iterations=2);v=set(who[s][z])-{-1}
   if len(v)>1 and (main[s]&(tl[s]==i)).sum()*a>.35 and (tl[s]==i).sum()*a>.35:gaps.append((sorted({roam.kind(w['names'][q]) for q in v}),round(float(X[s[1].start+(s[1].stop-s[1].start)//2])),round(float(Y[s[0].start+(s[0].stop-s[0].start)//2]))))
  print(p.split('collision-')[-1][:-4],'| crawl spaces lower than the car:',int(big.sum()),'places,',round(size[big].sum()),'m2 | gaps narrower than the car:',len(gaps))
  print('   largest crawl',[(round(size[i]),round(float(X[int(mid[i][1])])),round(float(Y[int(mid[i][0])]))) for i in np.argsort(-size)[:12] if size[i]>1.5])
  c={}
  for g in gaps:c['+'.join(g[0])]=c.get('+'.join(g[0]),0)+1
  print('   gaps',c);print('   at',[g[1:] for g in gaps][:40])
