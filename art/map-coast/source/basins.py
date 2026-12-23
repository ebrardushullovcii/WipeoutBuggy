"""Check depressions including cells too small for the footprint flood fill.
Spill depth is the climb needed to reach the lower surrounding shelf."""
import sys,os,heapq
sys.path.insert(0,os.path.abspath('source'))
from land import *
from collections import deque
edge=(outer==103)
seen=outer>=103
water=H.copy()
queue=[(H[i,j],i,j) for i,j in zip(*np.nonzero(edge))]
heapq.heapify(queue)
while queue:
 h,i,j=heapq.heappop(queue)
 for m,n in [(i-1,j),(i+1,j),(i,j+1),(i,j-1)]:
  if seen[m,n]:continue
  seen[m,n]=True
  water[m,n]=max(h,H[m,n])
  heapq.heappush(queue,(water[m,n],m,n))
depth=water-H
q=np.load('work/access.npz')
route=q['route']
basin=depth>.35
features=[]
while np.any(basin):
 i,j=np.unravel_index((depth*basin).argmax(),depth.shape)
 fifo=deque([(i,j)]);basin[i,j]=False;points=[]
 while fifo:
  m,n=fifo.popleft();points.append((m,n))
  for ij in [(m+1,n),(m-1,n),(m,n+1),(m,n-1)]:
   if basin[ij]:fifo.append(ij);basin[ij]=False
 patch=tuple(np.array(points).T)
 print('low point',x[i,j],y[i,j],'spill depth',round(depth[i,j],2),'area >35cm deep',len(points)/4,'m²','linked centre samples',route[patch].sum(),'solid samples',q['blocked'][patch].sum())
