"""The rule for every map: a car can drive on all the ground it can reach. This measures it and names every place that breaks the rule.

  python source/steep.py collision.npz [steep-on-purpose.json]        ends with an error if a place is left

collision.npz holds the ground and the solid shapes, as solids.py writes them. Two things are checked wherever no solid piece covers the ground:
the slope, and sharp feet, where the ground turns up so suddenly that a car bounces off. The json lists what's steep on purpose:
[{"name": ..., "x": [from, to], "y": [from, to], "why": ...}]. If a car hits such a place while driving normally, that isn't a reason."""
import sys,os,json;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))];import numpy as np,roam
from numba import njit
from math import hypot,atan,degrees
STEEP=40.;SHARP=38.;LEAST=3.          # degrees, degrees within the length of a car, square metres
@njit(cache=True)
def measure(T,ids,start,items,m,lo,G,water):
 """Per half metre: slope, how sharply the ground turns up, and what covers it (a triangle, or -1)."""
 ny,nx=G.shape;S=np.zeros((ny,nx));K=np.zeros((ny,nx));C=np.full((ny,nx),-1);dn=np.array([0.,0.,-1.]);R=((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1))
 for j in range(4,ny-4):
  for i in range(4,nx-4):
   if G[j,i]<water-1.1:continue
   a=max(abs(G[j,i+1]-G[j,i]),abs(G[j,i]-G[j,i-1]))*2;b=max(abs(G[j+1,i]-G[j,i]),abs(G[j,i]-G[j-1,i]))*2;S[j,i]=degrees(atan(hypot(a,b)))
   for u,v in R:
    d=hypot(u,v);f=degrees(atan((G[j+2*v,i+2*u]-G[j,i])/d))-degrees(atan((G[j,i]-G[j-2*v,i-2*u])/d))
    if f>K[j,i]:K[j,i]=f
   if S[j,i]>25 or K[j,i]>25:
    x=lo[0]+i*.5;y=lo[1]+j*.5
    for p in (-.45,0.,.45):
     for q in (-.45,0.,.45):
      s,t=roam.ray(T,start,items,m,lo,np.array([x+p,y+q,G[j,i]+60.]),dn,60.6)
      if t>=0:C[j,i]=t
 return S,K,C
def places(mask,S,lo):
 from scipy import ndimage as nd
 L,n=nd.label(nd.binary_dilation(mask,iterations=3));L=L*mask;out=[]
 for k,w in enumerate(nd.find_objects(L),1):
  if w is None:continue
  q=L[w]==k;a=q.sum()/4.
  if a>=LEAST:j,i=np.nonzero(q);x=lo[0]+(i+w[1].start)*.5;y=lo[1]+(j+w[0].start)*.5;out.append((a,x,y,S[w][q].max()))
 return sorted(out,key=lambda o:-o[0])
def check(f,purpose=None):
 w=roam.load(f);T,N,ids,start,items,m,lo,G=roam.args(w);S,K,C=measure(T,ids,start,items,m,lo,G,w['water']);open_=C<0;bad=0
 print('open ground steeper than 30, 35, 40, 50 degrees:',[int((open_&(S>d)).sum()/4) for d in(30,35,40,50)],'m2')
 y,x=np.mgrid[0:G.shape[0],0:G.shape[1]]*.5;x+=lo[0];y+=lo[1];left=np.ones(G.shape,bool)
 for p in json.load(open(purpose,encoding='utf8')) if purpose else []:
  b=(x>=p['x'][0])&(x<=p['x'][1])&(y>=p['y'][0])&(y<=p['y'][1]);left&=~b;print('  on purpose: %s, %.0f m2 up to %.0f degrees. %s'%(p['name'],(b&open_&(S>STEEP)).sum()/4,S[b&open_].max(),p['why']))
 for what,V,lim in (('too steep',S,STEEP),('sharp foot',K,SHARP)):
  o=places(open_&left&(V>lim),V,lo);bad+=len(o);print('%s: %d places, %.0f m2'%(what,len(o),sum(q[0] for q in o)))
  for a,X,Y,v in o[:int(os.getenv('SHOW','25'))]:print('  %5.0f m2 at %4.0f,%4.0f   x %.0f..%.0f  y %.0f..%.0f   up to %.0f degrees'%(a,X.mean(),Y.mean(),X.min(),X.max(),Y.min(),Y.max(),v))
 return bad
if __name__=='__main__':
 n=check(*sys.argv[1:]);print('PASSED' if not n else '%d PLACES LEFT'%n);sys.exit(bool(n))
