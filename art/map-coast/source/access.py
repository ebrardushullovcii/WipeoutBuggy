"""Ground connectivity, measured relief, clearance-qualified reinforcement drives."""
import json,math,heapq
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from roundland import *
q=json.load(open('work/solids.json'))
import playplan as pp
a0=np.arange(-364,374.1,.5);b0=np.arange(-156,436.1,.5)
xx,yy=np.meshgrid(a0,b0)
def field(f):
 u=np.interp(a0,gx,np.arange(len(gx)));v=np.interp(b0,gy,np.arange(len(gy)))
 return nd.map_coordinates(f,np.array(np.meshgrid(v,u,indexing='ij')),order=1)
def rc(a,b):return (round((b+156)*2),round((a+364)*2))
def xy(i,j):return (j*.5-364,i*.5-156)
elev=field(H)
dry=elev>0
slope=np.hypot(*np.gradient(elev,.5))
blocked=np.zeros_like(dry)
for a,b,r,label in q['obs']:
 i,j=rc(a,b);k=ceil(r*2)+2
 w=np.s_[i-k:i+k+1,j-k:j+k+1]
 blocked[w]|=(xx[w]-a)**2+(yy[w]-b)**2<=r*r
blocked|=(abs(xx-198)<1)&(abs(yy-146)<10)
for a,b,_,_ in pp.houses:blocked|=(abs(xx-a)<=6)&(abs(yy-b)<=6)
blocked|=((xx-32)**2+(yy-104)**2<14**2)&(abs(xx-32)>3.34)
blocked|=(abs(xx-32)<18)&(abs(yy-104)<5)&(abs(xx-32)>3.34)
blocked|=(abs(xx-32)<5.5)&(abs(yy-104)<20)&(abs(xx-32)>3.34)
print('dry area',dry.sum()/4,'height',elev.min(),elev.max())
print('dry extent',np.ptp(xx[dry]),np.ptp(yy[dry]))
print('plot separation',min(hypot(a-u,v-w) for _,a,v,_ in plots for _,u,w,_ in plots if (u,w)!=(a,v)))
for family,a,v,h in plots:
 dist=[min(np.hypot(l[:,0]-a,l[:,1]-v)) for l in lines]
 print('pad',a,v,'range',np.round(dist,1),'nearest solid',round(min(hypot(a-u,v-w)-r for u,w,r,n in q['obs']),2))
cap=tan(radians(30))
gentle=(slope<cap)&(elev>-.62)
print('gentle',gentle[dry].mean())
allbuilt=field(square)<=0
def large(mask):
 labels,n=nd.label(mask);sizes=np.bincount(labels.ravel());sizes[0]=0
 out=labels==sizes.argmax()
 for k in sizes.argsort()[::-1][1:6]:
  if sizes[k]==0:break
  i,j=np.mean(np.argwhere(labels==k),axis=0)
  print('isolated',sizes[k]/4,xy(round(i),round(j)))
 return out
for built in (False,True):
 for rad in (2,1.5):
  fit=nd.distance_transform_edt(gentle&~blocked&(~allbuilt if built else True))>rad*2
  ok=large(fit)
  print('margin',rad,'built',built,'dry connected centres',ok[dry].mean(),'connected all eligible',ok.sum()/fit.sum())
  print('missed recovery',[xy(*rc(a,b)) for a,b,z in q['recovery'] if not ok[rc(a,b)]])
  for name,a,b,c,d,h in exits+[('ford',1,-69,1,2,0),('garage',32,48,32,161,0),('rollers',-31,-27,-31,34,0),('north',-25,34,-25,76,0),('catch',13,-44,41,-44,0)]:
   miss=[(round(u,1),round(v,1)) for u,v in zip(np.linspace(a,c,201),np.linspace(b,d,201)) if not ok[rc(u,v)]]
   if miss:print('miss',name,len(miss),miss[:1])
  if built:
   # Every lane through a group: from the hub, between two towers and 3.5 m past the foundation.
   for g,h in foundations:
    lanes=[tau*(k+.5)/g.n for k in range(g.n)] if g.n>2 else [pi/2,-pi/2]
    shut=[round(degrees(a)) for a in lanes if any(not ok[rc(*g.world(r*cos(a),r*sin(a)))] for r in np.arange(0,30,.5) if g.outside(*g.world(r*cos(a),r*sin(a)))<3.5)]
    w=g.outside(x,y);print('through',g.name,'lanes open',len(lanes)-len(shut),'of',len(lanes),shut or '','road centre to foundation edge',round(float(D[w<=0].min()),1),'steepest within 12 m',round(float(np.degrees(np.arctan(grad[(w>1.7)&(w<12)&(D>6)])).max()),1))
   for n,a,b,h in json.load(open('work/layout.json'))['loot']:
    if h-height(a,b)<.6:print('ground loot',n,'reachable' if ok[tuple(np.s_[c-4:c+5] for c in rc(a,b))].any() else 'CUT OFF')
# Test a terrain-only sight ray from a 1.55 m eye to top of main tank, at 2 m spacing.
ii,jj=np.nonzero((ok&dry)[::4,::4]);ii*=4;jj*=4
seen=np.ones(len(ii),bool)
for k in np.linspace(0,1,150):
 rr=np.rint(ii*(1-k)+rc(32,104)[0]*k).astype(int);cc=np.rint(jj*(1-k)+rc(32,104)[1]*k).astype(int)
 seen&=elev[rr,cc]<(elev[ii,jj]+1.55)*(1-k)+46.5*k
print('terrain view',seen.mean())
# Find a comfortable driving path from repair centre to each landing. Forbid the wet shortcut.
safe=nd.distance_transform_edt((slope<tan(radians(27)))&~blocked&~allbuilt&(elev>.0))
# Last few metres are on the foreshore.
for pts in lines:
 a,b=pts[0,:2];i,j=rc(a,b)
 safe[i-12:i+13,j-12:j+13]=np.maximum(safe[i-12:i+13,j-12:j+13],4)
def travel(goal):
 start=rc(32,130 if goal[0]>rc(32,104)[0] else 78);i0,j0=goal
 def heuristic(i,j):return hypot(i-i0,j-j0)*.5
 queue=[(0,0,start)];pred={start:None};cost={start:0}
 while queue:
  _,d,p=heapq.heappop(queue)
  if p==goal:break
  if cost[p]<d:continue
  i,j=p
  for u,v in ((-1,-1),(-1,0),(-1,1),(0,1),(0,-1),(1,0),(1,-1),(1,1)):
   r=i+u;c=j+v;pt=(r,c)
   if safe[pt]<=3:continue
   length=hypot(hypot(u,v)*.5,elev[pt]-elev[p])
   s0=d+length*(1+max(0,9-safe[pt])*.021+slope[pt]**2*.66)
   if s0<cost.get(pt,1e9):
    cost[pt]=s0;pred[pt]=p;heapq.heappush(queue,(s0+heuristic(*pt),s0,pt))
 if goal not in pred:print('unreachable',goal);return []
 path=[];p=goal
 while p is not None:path.append(p);p=pred[p]
 path.reverse()
 out=[start];k=0
 while k<len(path)-1:
  i,j=path[k]
  for l in range(min(k+150,len(path)-1),k,-1):
   a,b=path[l]
   ids=np.rint(np.linspace([i,j],[a,b],2*(l-k)+1)).astype(int).T
   if min(safe[tuple(ids)])>3:break
  out.append(path[l]);k=l
 return [(32,104)]+[xy(i,j) for i,j in out]
drives=[]
for seq in lines:
 pts=travel(rc(*seq[0,:2]))
 if not pts:continue
 q1=sample(np.array(pts))
 print('drive',pts,'m',distance(q1),'sec',distance(q1)/20,'steepest',degrees(atan(max(abs(q1[4:,2]-q1[:-4,2]))/2)))
 drives.append(q1.tolist())
json.dump(drives,open('work/drives.json','w'))
# Priority flood to find depressions, including those too small to drive into.
seen=elev<-.1;pool=elev.copy();queue=[(elev[i,j],i,j) for i,j in zip(*np.where(seen&nd.binary_dilation(~seen)))]
heapq.heapify(queue)
while queue:
 level,i,j=heapq.heappop(queue)
 for m,n in [(i-1,j),(i+1,j),(i,j+1),(i,j-1)]:
  if seen[m,n]:continue
  seen[m,n]=True;pool[m,n]=max(level,elev[m,n]);heapq.heappush(queue,(pool[m,n],m,n))
labels,count=nd.label(pool-elev>.35)
print('basins',count)
for k,r in enumerate(nd.find_objects(labels),1):
 sel=labels[r]==k
 if not np.any(ok[r]&sel):
  print('unlinked basin m2',sel.sum()*.25,'at',xx[r][sel].mean(),yy[r][sel].mean(),'solid fraction',blocked[r][sel].mean())
