"""Makes every bit of ground drivable: nothing steeper than a car climbs from a standstill, and no sharp foot to bounce off.
Changes as little as possible. Works for every map. steep.py measures the result."""
import numpy as np
from numba import njit
from math import hypot
STEEP=.57                 # 30 degrees: what the ground is brought down to. The check in steep.py allows a little more
@njit(cache=True)
def relax(H,gx,gy,lock,wall,steep,rounds):
 """Pulls neighbours together wherever the step between them is too big: the high one goes down and the low one up by the same amount, or only one of them if the other is locked.
 wall: cells inside houses. Ground on two sides of a house has nothing to do with each other."""
 ny,nx=H.shape;J=[];I=[]
 for j in range(ny):                                                   # only cells that can move, and their neighbours
  for i in range(nx):
   if wall[j,i]:continue
   for a,b in ((0,0),(0,1),(1,0),(1,1),(1,-1)):
    v=j+a;u=i+b
    if v<ny and 0<=u<nx and not lock[v,u]:J.append(j);I.append(i);break
 c=len(J);worst=0.;mark=1e9
 for n in range(rounds):
  worst=0.
  for q in range(c):
   k=q if n%2==0 else c-1-q;j=J[k];i=I[k]
   for a,b in ((0,1),(1,0),(1,1),(1,-1)):
    v=j+a;u=i+b
    if v>=ny or u<0 or u>=nx or wall[v,u] or (lock[j,i] and lock[v,u]):continue
    m=steep*hypot(gx[u]-gx[i],gy[v]-gy[j]);e=H[v,u]-H[j,i]
    if abs(e)<=m:continue
    x=(abs(e)-m)*(1. if e>0 else -1.);worst=max(worst,abs(x))
    if lock[j,i]:H[v,u]-=x
    elif lock[v,u]:H[j,i]+=x
    else:H[j,i]+=x*.5;H[v,u]-=x*.5
  if worst<.01:break
  if n%150==149:                                                       # locked ground that contradicts itself never settles
   if worst>mark*.97:break
   mark=worst
 return worst
@njit(cache=True)
def soft(H,gx,gy,where,wall,passes):
 """Rounds feet and edges where the ground was changed."""
 ny,nx=H.shape
 for _ in range(passes):
  P=H.copy()
  for j in range(1,ny-1):
   for i in range(1,nx-1):
    if not where[j,i]:continue
    s=0.;w=0.
    for a,b in ((0,1),(1,0),(0,-1),(-1,0)):
     v=j+a;u=i+b
     if wall[v,u]:continue
     k=1./(abs(gx[u]-gx[i])+abs(gy[v]-gy[j]));s+=k*P[v,u];w+=k
    if w>0:H[j,i]=.45*P[j,i]+.55*s/w
@njit(cache=True)
def slope(H,gx,gy,wall):
 """Steepest slope at every point, towards any of its neighbours, but not through a house."""
 ny,nx=H.shape;S=np.zeros((ny,nx))
 for j in range(ny):
  for i in range(nx):
   if wall[j,i]:continue
   a=0.;b=0.
   for u in (i-1,i+1):
    if 0<=u<nx and not wall[j,u]:a=max(a,abs(H[j,u]-H[j,i])/abs(gx[u]-gx[i]))
   for v in (j-1,j+1):
    if 0<=v<ny and not wall[v,i]:b=max(b,abs(H[v,i]-H[j,i])/abs(gy[v]-gy[j]))
   S[j,i]=hypot(a,b)
 return S
def grow(m,n):
 for _ in range(n):
  k=m.copy();k[1:]|=m[:-1];k[:-1]|=m[1:];k[:,1:]|=m[:,:-1];k[:,:-1]|=m[:,1:];m=k
 return m
@njit(cache=True)
def feet(H,gx,gy,wall,limit):
 """Where the ground turns up sharply within the length of a car."""
 ny,nx=H.shape;K=np.zeros((ny,nx),np.bool_)
 for j in range(2,ny-2):
  for i in range(2,nx-2):
   if wall[j,i]:continue
   for a,b in ((0,1),(1,0),(1,1),(1,-1)):
    k=1 if max(abs(b)*(gx[i+1]-gx[i]),abs(a)*(gy[j+1]-gy[j]))>=.9 else 2
    if wall[j+k*a,i+k*b] or wall[j-k*a,i-k*b]:continue
    f=np.arctan((H[j+k*a,i+k*b]-H[j,i])/hypot(gx[i+k*b]-gx[i],gy[j+k*a]-gy[j]))+np.arctan((H[j-k*a,i-k*b]-H[j,i])/hypot(gx[i]-gx[i-k*b],gy[j]-gy[j-k*a]))
    if f>limit:K[j,i]=True
 return K
def make(H,gx,gy,fixed,wall,steep=STEEP,reach=30,deep=-1.2):
 """fixed: stays exactly as it is. Returns the new ground and how far it moved. Ground deeper than `deep` under the sea is left alone."""
 H0=H.astype(float);H=H0.copy();gx,gy=gx.astype(float),gy.astype(float);bad=(slope(H,gx,gy,wall)>steep*1.12)&~wall&(H>deep);near=grow(bad,reach);lock=fixed|~near
 relax(H,gx,gy,lock,wall,steep,1200);moved=grow(abs(H-H0)>.04,3)&~lock&~wall;soft(H,gx,gy,moved,wall,14);relax(H,gx,gy,lock,wall,steep*1.02,600)
 for _ in range(6):                                                     # round what's still sharp
  k=feet(H,gx,gy,wall,.56)&(H>deep)&~fixed
  if not k.any():break
  k=grow(k,4)&~fixed&~wall;soft(H,gx,gy,k,wall,12);relax(H,gx,gy,fixed|~grow(k,20),wall,steep*1.02,300)
 relax(H,gx,gy,lock,wall,steep*1.03,4000);return H,H-H0
