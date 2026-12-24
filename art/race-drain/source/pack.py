"""Race a pack over Down the Drain with the coast's test car, on the shapes the game collides with (source/verify.py writes them). Drivers weave,
cut corners and get shoved sideways, as in a fight. Every test runs twice: on dead water, and with the flood pushing. The push raises the test
car's top speed on the water by route.flow(), up to PUSH_CAP, the same rule as game/DrainFlood.h.
python source/pack.py [test ...]   (about a minute on 4 cores; writes drive-results.json)"""
import sys,json;sys.path[:0]=['source'];import numpy as np,numba;sys.path.append('../map-coast/source');import roam   # numba first: map-coast has a coverage.py too
from math import *
from multiprocessing import Pool
from scipy.spatial import cKDTree
import route as R
w=roam.load('work/collision-game.npz');A=roam.args(w);Q=np.zeros((0,4));WHY=['time','sea','STOPPED','edge','arrived']
S=np.arange(-30,R.L+60,1.);tree=cKDTree(np.c_[R.line(S)[0],R.line(S)[1]])
PUSH_CAP=29.
SPEEDS=(15.3,17.2,21.,26.4,27.5,29.)                                    # 55, 62, 76, 95, 99 and 104 km/h
_y,_x=np.meshgrid(w['ay'][::4],w['ax'][::4],indexing='ij');_d,_i=tree.query(np.c_[_x.ravel(),_y.ravel()],workers=4);_F=np.where(_d<R.shoulder(S[_i])+2,R.flow(S[_i]),0).reshape(_x.shape).repeat(4,0).repeat(4,1)[:w['G'].shape[0],:w['G'].shape[1]]
FAST={0:np.ones((1,1))}
def current(v):
 "How much faster the car is on every half metre of the map with the flood pushing."
 if v not in FAST:FAST[v]=np.maximum(1,np.minimum(1+_F/v,PUSH_CAP/v))
 return FAST[v]
FLOW=0
def xy(a,u):x,y,t=R.line(a);return np.c_[x+np.sin(t)*u,y-np.cos(t)*u]
def go(p,v,limit):
 t=np.full((int(limit*60),4),np.nan);r=roam.drive(*A,p[0,0],p[0,1],atan2(p[1,1]-p[0,1],p[1,0]-p[0,0]),v,limit,t,p[1:].copy(),13.,-1.,current(v if FLOW else 0),0.,above=float(p0z(p[0])));return r
def p0z(p):s=S[tree.query(p)[1]];return R.grade(s)
def main(g,u0,u1,wob,ph,push,a0=6,a1=R.L-4):
 a=np.arange(a0,a1,8.);u=u0+(u1-u0)*(a/R.L)+wob*np.sin(a/41+ph)+.6*wob*np.sin(a/17+2*ph)
 for p,d in push:u=u+d*np.exp(-((a-p)/16)**2)
 return xy(a,np.clip(u,-R.shoulder(a)+2.5,R.shoulder(a)-2.5))
def cut(i,off,wob,ph):
 a0,a1=R.cuts[i];l=np.arange(0,R.cutlen(i)+1,6.);W=np.clip(R.shortcut_width(i,l)-1.6,0,99);x,y,_=R.short(i,l,np.clip(off+wob*np.sin(l/23+ph),-W,W))
 return np.r_[xy(np.arange(max(a0-90,2),a0-12,8.),0),np.c_[x,y],xy(np.arange(a1+14,a1+90,8.) if i==0 else np.arange(a1+14,a1+40,8.),0)]
def why(r):
 s=int(S[tree.query((r[4],r[5]))[1]]);return '%s %s near %d'%(WHY[r[0]],w['names'][int(r[6])] if r[6]>=0 else 'ground' if r[0]==2 else '',s//10*10)
def tally(rs):
 o={}
 for r in rs:
  if r[0]!=4:k=why(r);o[k]=o.get(k,0)+1
 return dict(sorted(o.items(),key=lambda t:-t[1]))
def job(j):
 global FLOW
 FLOW=j[0];o=run(j[1:]);return dict(flood='pushing' if FLOW else 'still',**o)
def run(j):
 kind,v=j[:2];g=np.random.default_rng(int(v*10)+len(kind));kmh=round(v*3.6)
 if kind=='lap':
  rs=[go(main(g,g.uniform(-7,7),g.uniform(-7,7),g.uniform(0,4),g.uniform(0,6),[(g.uniform(60,R.L-60),g.choice([-1,1])*g.uniform(5,11)) for _ in range(5)]),v,240.) for _ in range(100)]
  d=sum(r[1] for r in rs);return dict(test='full laps with shoves',kmh=kmh,arrived=sum(r[0]==4 for r in rs),of=100,seconds=round(float(np.median([r[8]/60 for r in rs if r[0]==4] or [0])),1),air_percent=round(100*sum(r[2] for r in rs)/(d/v)),metres_between_jumps=round(d/max(1,sum(r[9] for r in rs))),stopped=tally(rs))
 if kind=='cut':
  i=j[2];rs=[go(cut(i,g.uniform(-4,4),g.uniform(0,3.5),g.uniform(0,6)),v,40.) for _ in range(60)];return dict(test=R.cut_names[i],kmh=kmh,arrived=sum(r[0]==4 for r in rs),of=60,seconds=round(float(np.median([r[8]/60 for r in rs])),1),stopped=tally(rs))
 if kind=='jump':
  i=j[2];p,*_,gap=R.jumps[i];o=[];bad=[]
  for u in np.linspace(-13,13,9):
   for q in (-14,-7,0,7,14):
    x,y,t=R.line(p-34.);r=roam.drive(*A,float(x+sin(t)*u),float(y-cos(t)*u),float(t+radians(q)),v,4.2,Q,np.zeros((0,2)),13.,-1.,current(v if FLOW else 0),0.,above=float(R.grade(p-34.)));s=S[tree.query((r[4],r[5]))[1]];o.append((r[0] not in(1,2) and s>p+gap,r[7]))
    if not o[-1][0]:bad.append(r)
  return dict(test='jump %d, %d m gap'%(i+1,gap),kmh=kmh,arrived=sum(k[0] for k in o),of=45,flight_m=round(float(np.median([k[1] for k in o]))),stopped=tally(bad))
 if kind=='crest':
  out=[]
  for p,q in R.crests:
   n=0
   for u in np.linspace(-6,6,7):
    for wob in (0.,1.5,3.):
     a=np.arange(p-45,min(p+100,R.L+30),8.);r=go(xy(a,u+wob*np.sin(a/15)),v,3.);d,i=tree.query((r[4],r[5]));n+=r[0] in(1,2) or d>R.shoulder(float(S[i]))+3
   if n:out.append('station %d: %d of 21'%(p,n))
  return dict(test='crests',kmh=kmh,arrived=len(R.crests)-len(out),of=len(R.crests),stopped=out)
 if kind=='gate':
  rs=[go(xy(np.arange(R.L-70,R.L+(37 if q else 100),6.),u),v,12.) for u in np.linspace(-8,8,9) for q in (0,1)];return dict(test='over the finish and on along the deck',kmh=kmh,arrived=sum(r[0]==4 for r in rs),of=18,stopped=tally(rs))
if __name__=='__main__':
 jobs=[('lap',v) for v in SPEEDS]+[('cut',v,i) for i in (0,1) for v in SPEEDS]+[('jump',v,i) for i in range(4) for v in SPEEDS]+[('crest',26.4),('crest',29.)]+[('gate',v) for v in (17.2,26.4)]
 jobs=[(f,*j) for f in (0,1) for j in jobs if not sys.argv[1:] or j[0] in sys.argv[1:]]
 job((0,'gate',17.2))
 with Pool(4) as p:out=p.map(job,jobs,1)
 for o in out:print(*['%s=%s'%k for k in o.items()])
 if not sys.argv[1:]:json.dump(out,open('drive-results.json','w'),indent=1,ensure_ascii=False,default=int)
