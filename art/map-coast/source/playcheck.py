"""Check the saved terrain and reserved air volumes against placed meshes."""
import os,sys,bpy
sys.path.insert(0,os.path.abspath('source'))
from roundland import *
s=bpy.context.scene
ground=s.objects['Sunbreak • ground'].data
co=np.empty((len(ground.vertices),3),np.float32);ground.vertices.foreach_get('co',co.ravel())
assert np.allclose(co.reshape((*H.shape,3))[:,:,2],H,atol=1e-5)
print('Terrain matches authoring surface',H.shape)
obstacles=[o for col in s.collection.children if col.name[:2] in ('03','04','06','07','12') for o in col.objects if o.type=='MESH' and not o.name.startswith(('Berth','Salvage','Cache','Foundation','Link • chain','Link • lamp'))]
def worldverts(o):
 co=np.empty((len(o.data.vertices),3),np.float32);o.data.vertices.foreach_get('co',co.ravel())
 mat=np.array(o.matrix_world);return co@mat[:3,:3].T+mat[:3,3]
def near(o,u,v,n):
 p=o.matrix_world.translation
 return abs(p.x-u)<n+o.dimensions.length and abs(p.y-v)<n+o.dimensions.length
for j,(_,a,b,h,turn,group) in enumerate(sites,1):
 for o in obstacles:
  if not near(o,a,b,12) or o.name.startswith('Link'):continue   # bollards are tested against the towers in neighbours.py
  u,v,z0=worldverts(o).T;u,v=(u-a)*cos(turn)+(v-b)*sin(turn),(v-b)*cos(turn)-(u-a)*sin(turn)
  bad=(abs(u)<7.5)&(abs(v)<7.5)&(z0>h+.4)&(z0<h+26)
  if bad.any():print('air intrusion',j,a,b,o.name,round(float(max(z0[bad])),1))
for g,h in foundations:
 for o in obstacles:
  if o.name.startswith('Link') or not near(o,g.x,g.y,24):continue
  u,v,z0=worldverts(o).T
  if np.any((g.outside(u,v)<0)&(z0>h+.3)&(z0<h+26)):print('over foundation',g.name,o.name)
print('Garage and approach')
for o in obstacles:
 if not near(o,32,104,67):continue
 u,v,z0=worldverts(o).T
 mask=(abs(u-32)<2.25)&(abs(v-104)<55)
 if not mask.any():continue
 hits=[(i,j,k) for i,j,k in zip(u[mask],v[mask],z0[mask]) if .15<k-height(i,j)<3.2]
 if hits:print('garage obstruction',o.name,len(hits))
# Path volume by bands. Exclude underside of the bridge, deck and the last attack step.
for j,q in enumerate(lines):
 print('road',j+1,'3D length',distance(q),'seconds',distance(q)/4,'pitch',degrees(atan(max(abs(q[4:,2]-q[:-4,2]))/2)))
 for o in obstacles:
  if o.name.startswith(('The stitch','Ironwood','Regatta')):continue
  a,b,h=o.matrix_world.translation
  dist=np.hypot(q[:,0]-a,q[:,1]-b)
  if dist.min()>o.dimensions.length+7:continue
  pts=worldverts(o)
  for k in np.nonzero(dist<o.dimensions.length+6)[0][::3]:
   if k>=len(q)-6:continue
   u,v,h=q[k];w=3.5 if j==0 and -16<u<19 and abs(v+22)<5 else 5
   if np.any((np.hypot(pts[:,0]-u,pts[:,1]-v)<w)&(pts[:,2]>h+.32)&(pts[:,2]<h+3.25)):
    print('road obstacle',j+1,o.name,round(u,1),round(v,1));break
for name,a,v,dx,dy,l,h in stunts:
 for speed in (16,17,18,19,20):
  z0=height(a,v);m=(z0-height(a-dx*2,v-dy*2))/2
  for step0 in range(14,1050):
   t=step0*.05;z1=z0+m*t-4.905*t*t*(1+m*m)/speed**2
   if z1<=max(h if 'Loft' in name and abs(t-l)<=12 else -50,height(a+t*dx,v+t*dy)):break
  print(name,speed,'m/s',round(t,2),'metres to touchdown',round(z1,2),'z')
# Triangle intersections on the new launch lines, roofs and open race bridge.
from mathutils.bvhtree import BVHTree
def castline(label,points,nearby,span):
 hits=set()
 for o in nearby:
  points3=worldverts(o)
  bvh=BVHTree.FromPolygons(points3.tolist(),[f.vertices[:] for f in o.data.polygons])
  for a,b,h,dx,dy in points:
   if not near(o,a,b,span+1):continue
   for shift in np.arange(-span,span+.1,.25):
    f=bvh.ray_cast((a+dy*shift,b-dx*shift,h+3.17),(0,0,-1),3.03)[2]
    if f!=None:hits.add(o.name);break
   if o.name in hits:break
 print(label,'triangle hits',sorted(hits))
for name,a,b,dx,dy,l,h in stunts:
 speed=18 if 'Key' in name else 17
 nearset=[o for o in obstacles if near(o,a+dx*6,b+dy*6,37) and not o.name.startswith(('Port flag','Course stake','Sail'))]
 points=[]
 for offset in [-1.75,0,1.75]:
  u=a+offset*dy;v=b-offset*dx
  start=height(u,v);m=(start-height(u-2*dx,v-2*dy))/2
  for i in range(-180,400):
   t=i/10;ax=u+dx*t;ay=v+dy*t
   z0=height(ax,ay) if t<0 else start+m*t-4.905*t*t*(1+m*m)/speed**2
   if t>.6 and z0<=max(h if 'Loft' in name and abs(t-l)<=12 else -50,height(ax,ay)):break
   points.append((ax,ay,z0,dx,dy))
 castline(name,points,nearset,1.25)
castline('Salt Rush unlocked',[(a,146,3.03 if a>=192 else height(a,146),1,0) for a in np.arange(176,232,.2)],[o for o in obstacles if near(o,204,146,35) and not o.name.startswith(('LOCK','Salt Rush • departure pier'))],3.25)
