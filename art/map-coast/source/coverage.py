"""Ground access estimate in plan view. Re-run against the saved scene."""
import bpy,sys,os
sys.path.insert(0,os.path.abspath('source'))
from land import *
s=bpy.context.scene
ground=bpy.data.objects['Sunbreak • ground']
coords=np.empty(H.size*3,dtype='f')
ground.data.vertices.foreach_get('co',coords)
assert np.allclose(coords.reshape(H.shape+(3,))[...,2],H)
dry=(H>0)&~((pool_dist<1.06)&(H<15.96)&(y>12))
gentle=grad<=tan(radians(30))
blocked=np.zeros_like(dry)
def obstacle(u,v,r):
 i,j=np.searchsorted(g,[u-r-1,u+r+1]);k,l=np.searchsorted(g,[v-r-1,v+r+1])
 q=np.s_[k:l,i:j];blocked[q]|=((x[q]-u)**2+(y[q]-v)**2<=r*r)
for o in s.objects:
 if o.users_collection[0].name.startswith('09') or (o.name.startswith('Bridge • capstan') and height(*o.location.xy)<8):continue
 u,v,h=o.location
 for name,r in [('Climb •',.89),('Sunbreak Light',5),('Boathouse',5.3),('Tuff',1.05),('Drum',.51),('Bridge • capstan',.28),('Salvage',1.4),('Coconut',.79),('Parasol',1.7),('Bend',1.18),('Course stake',.16),('Sail',.18)]:
  if o.name.startswith(name):
   obstacle(u,v,max(.36,r*max(o.scale.xy)));break
obstacle(30,-3,4)
base=dry&gentle&~blocked
bridge=(abs(y+22)<4.45)&(abs(x-1.5)<15.25)
drive=base|bridge
# 1.5 m radial margin, including a fully curved wheel envelope at the sides
fits=drive.copy()
for i in range(-3,4):
 for j in range(-3,4):
  if i*i+j*j<=9:fits&=np.roll(drive,(i,j),axis=(0,1))
from collections import deque
queue=deque([(int(2*(-22+108)),int(2*(0+108)))])
connected=np.zeros_like(fits)
while queue:
 i,j=queue.popleft()
 if not fits[i,j] or connected[i,j]:continue
 connected[i,j]=True
 queue.extend([(i+1,j),(i-1,j),(i,j+1),(i,j-1)])
print('max/min',H.max(),H.min(),'dry m²',dry.sum()*.25,'5-20m',np.mean((H[dry]>=5)&(H[dry]<=20)))
for tag,mask in [('all',dry),('offroad',dry&(D>5.35)&(E>2.65))]:
 for what,group in [('slope',gentle),('including props',base),('centre clearance',fits),('connected centres',connected)]:
  print(tag,what,round(group[mask].mean()*100,2),'%',.25*(group&mask).sum(),'m²')
obs=blocked.astype(float)
for label,u,v,du,dv,travel in [('gorge',-37,-44,1,0,73),('orchard',-31,-32,0,1,67),('north',-25,34,0,1,41)]:
 for lateral in [-2,0,2]:
  print(label,lateral,'plan overlap including buried rocks',[(u+du*t-dv*lateral,v+dv*t+du*lateral) for t in range(travel) if at(obs,u+du*t-dv*lateral,v+dv*t+du*lateral)])
# Vehicle-width bands across each landing zone, grounded alternatives and roads.
for label,x0,x1,y0,y1 in [('gorge landing',13,42,-47.5,-40.5),('west meadow',-34.5,-27.5,-31,34),('north cut',-28.5,-21.5,34,75)]:
 patch=(x>=x0)&(x<=x1)&(y>=y0)&(y<=y1)
 print(label,'max slope',round(degrees(atan(grad[patch].max())),2),'solid samples',int(blocked[patch].sum()),'dry',bool(dry[patch].all()))
for name,points in [('main',main),('lighthouse',spur),('runout',runout)]:
 gaps=[(round(a,1),round(b,1)) for a,b,_ in points if not connected[int(round((b+108)*2)),int(round((a+108)*2))]]
 print(name,'points outside connected centre area',gaps)
# The lower level is a separate graph from the bridge deck.
from collections import deque
def inset(mask,r=3):
 ok=mask.copy()
 for i in range(-r,r+1):
  for j in range(-r,r+1):
   if i*i+j*j<=r*r:ok&=np.roll(mask,(i,j),axis=(0,1))
 return ok
def components(ok):
 rest=ok.copy();result=[]
 for i,j in zip(*np.nonzero(ok)):
  if not rest[i,j]:continue
  queue=deque([(i,j)]);rest[i,j]=False;points=[]
  while queue:
   m,n=queue.popleft();points.append((m,n))
   for ij in [(m+1,n),(m-1,n),(m,n+1),(m,n-1)]:
    if rest[ij]:queue.append(ij);rest[ij]=False
  result.append(points)
 return sorted(result,key=len,reverse=True)
for u in [-7.5,10.5]:
 for v in [-26.59,-17.41]:obstacle(u,v,.55)
for u,v,r in [(-45,-93,10.2),(-70,-101,7.6)]:
 if r:obstacle(u,v,r)
for rad in [3,4]:
 safe=inset((H>=-.31)&gentle&~blocked,rad)
 groups=components(safe)
 print('margin',rad*.5,'main',len(groups[0])*.25,'isolated areas',len(groups)-1)
 route=np.zeros_like(dry);route[tuple(np.array(groups[0]).T)]=True
 for group in groups[1:12]:
  jj=tuple(np.array(group).T)
  print('pocket',len(group)*.25,'m² near',round(x[jj].mean(),1),round(y[jj].mean(),1),'min z',round(H[jj].min(),2))
 for label,a,b,c,d,h in exits+[('channel',1,-68,1,3,0),('flight deck',-38,-44,-9,-44,0),('catch',13,-44,41,-44,0),('waves',-31,-27,-31,35,0),('north',-25,34,-25,78,0)]:
  missed=[(u,v) for u,v in zip(np.linspace(a,c,1+int(hypot(c-a,d-b)*2)),np.linspace(b,d,1+int(hypot(c-a,d-b)*2))) if not route[round(216+2*v),round(216+2*u)]]
  print('recovery',label,'misses',len(missed),missed[:2])
 fringe=(H<.12)&(H>-.13)&(outer<103)&(outer>63)
 print('connected',round(100*np.mean(route[fringe]),2),'% of shoreline samples')
 if rad==3:np.savez('work/access.npz',route=route,blocked=blocked,steep=~gentle,safe=safe)
