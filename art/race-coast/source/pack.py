"""Race a pack over Salt Rush with the coast's test car, on the shapes the game collides with. Drivers weave, cut corners
and get shoved sideways, as in a fight. Shows what stops them and where the car is in the air.
python source/pack.py work/collision-race.npz"""
import sys,json;sys.path[:0]=['../map-coast/source','source'];import numpy as np,roam
from math import *
import route as R
w=roam.load(sys.argv[1]);A=roam.args(w);Q=np.zeros((0,4));g=np.random.default_rng(8);WHY=['time','sea','STOPPED','edge','arrived']
def main(u0,u1,wob,ph,push=()):
 a=np.arange(6,R.L-4,8.);u=u0+(u1-u0)*(a/R.L)+wob*np.sin(a/41+ph)+.6*wob*np.sin(a/17+2*ph)
 for p,d in push:u=u+d*np.exp(-((a-p)/16)**2)
 u=np.clip(u,-R.shoulder(a)+2.5,R.shoulder(a)-2.5);x,y,_=R.line(a);t=R.line(a)[2];return np.c_[x+np.sin(t)*u,y-np.cos(t)*u]
def cut(i,off,wob,ph):
 a0,a1=R.cuts[i];l=np.arange(0,R.cutlen(i)+1,6.);W=np.clip(R.shortcut_width(i,l)-1.6,0,99);x,y,_=R.short(i,l,np.clip(off+wob*np.sin(l/23+ph),-W,W));b=np.arange(a0-90,a0-12,8.);e=np.arange(a1+14,a1+90,8.)
 f=lambda s:np.c_[R.line(s)[0],R.line(s)[1]];return np.r_[f(b),np.c_[x,y],f(e)]
def go(p,v,limit,trace=False):
 a=atan2(p[1,1]-p[0,1],p[1,0]-p[0,0]);t=np.full((int(limit*60),4),np.nan) if trace else Q;r=roam.drive(*A,p[0,0],p[0,1],a,v,limit,t,p[1:].copy(),13.,-1.);return (r,t[~np.isnan(t[:,0])]) if trace else r
from scipy.spatial import cKDTree
S=np.arange(0,R.L,1.);tree=cKDTree(np.c_[R.line(S)[0],R.line(S)[1]])
for v in (16.7,20.8,26.4):
 n=arr=0;stops={};air=dist=0.;hops=0
 for k in range(100):
  p=main(g.uniform(-7,7),g.uniform(-7,7),g.uniform(0,4),g.uniform(0,6),[(g.uniform(60,R.L-60),g.choice([-1,1])*g.uniform(5,11)) for _ in range(5)]);r=go(p,v,190.);n+=1;arr+=r[0]==4;air+=r[2];dist+=r[1];hops+=r[9]
  if r[0]!=4:
   s=int(S[tree.query((r[4],r[5]))[1]]);key=(WHY[r[0]]+' '+(w['names'][int(r[6])] if r[6]>=0 else 'ground' if r[0]==2 else ''),s//20*20);stops[key]=stops.get(key,0)+1
 print('%3.0f km/h main road: %d of %d finish, %.0f%% of the time in the air, a jump every %.0f m'%(v*3.6,arr,n,100*air/(dist/v),dist/max(1,hops)),sorted(stops.items(),key=lambda t:-t[1])[:12])
 for i,name in enumerate(('Needle Pier','Flume Nine')):
  res=[go(cut(i,g.uniform(-4,4),g.uniform(0,3.5),g.uniform(0,6)),v,40.) for _ in range(60)];bad={}
  for r in res:
   if r[0]!=4:q=(WHY[r[0]]+' '+(w['names'][int(r[6])] if r[6]>=0 else ''),round(r[4],-1),round(r[5],-1));bad[q]=bad.get(q,0)+1
  print('   ',name,'%d of 60'%sum(r[0]==4 for r in res),bad)
for j,(p,*_,gap) in enumerate(R.jumps,1):
 for v in (15.3,16.7,20.8,26.4):
  o=[]
  for u in np.linspace(-13,13,9):
   for q in (-14,-7,0,7,14):
    x,y,t=R.line(p-34.);h=t+radians(q);x+=np.sin(t)*u;y-=np.cos(t)*u;r=roam.drive(*A,float(x),float(y),float(h),v,4.2,Q);s=S[tree.query((r[4],r[5]))[1]];o.append((r[0]!=2 and r[0]!=1,r[7],s>p+gap))
  o=np.array(o,float);print('Jump %d (%d m gap) at %d km/h: %.0f%% across and still driving, middle flight %.0f m'%(j,gap,v*3.6,100*(o[:,0]*o[:,2]).mean(),np.median(o[:,1])))
print('Each crest with boost, 95 km/h from 45 m before it, for 3 seconds: runs that hit something or leave the shoulder')
for p,q in R.crests:
 bad=0
 for u in np.linspace(-6,6,7):
  for wob in (0.,1.5,3.):
   a=np.arange(p-45,p+100,8.);v=u+wob*np.sin(a/15);x,y,t=R.line(a);r=go(np.c_[x+np.sin(t)*v,y-np.cos(t)*v],26.4,3.)
   d,i=tree.query((r[4],r[5]));bad+=r[0]==2 or r[0]==1 or d>R.shoulder(float(S[i]))+3
 print('  station %4d, %.1f m high: %d of 21'%(p,q,bad))
