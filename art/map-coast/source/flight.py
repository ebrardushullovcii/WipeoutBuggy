"""Vertical clearance against actual mesh triangles, including buried cliff columns.
Running gear follows the surface on approach. No suspension or pitch in the air."""
import bpy,sys,os
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.abspath('source'))
from roundland import *
verts=[];faces=[];labels=[]
for o in [ob for col in bpy.context.scene.collection.children if col.name[:2] in ('03','04','06','07') for ob in col.objects]:
 if o.type!='MESH' or o.name.startswith(('Salvage','Cache','Berth')):continue
 if not (-53<o.location.x<55 and -82<o.location.y<95):continue
 k=len(verts);verts.extend(o.matrix_world@p.co for p in o.data.vertices)
 faces.extend(tuple(k+j for j in f.vertices) for f in o.data.polygons)
 labels.extend([o.name]*len(o.data.polygons))
tree=BVHTree.FromPolygons(verts,faces)
def scan(name,u,v,dx,dy,run,speed,jet=False):
 hits=set();minhead=99;distances=[]
 for off in ([-.5,0,.5] if jet else [-2,0,2]):
  def coord(d,w=0):return (u+dx*d-dy*(off+w),v+dy*d+dx*(off+w))
  h=height(*coord(0));slope=(h-height(*coord(-2)))/2
  vx,vz=(7.3,17.2) if jet else (speed/hypot(1,slope),speed*slope/hypot(1,slope))
  for i in range(-int(10*run),660):
   t=i*.1
   z0=h+vz*t/vx-4.905*(t/vx)**2
   if t>.6 and z0<=height(*coord(t)):
    distances.append(round(t,1));break
   for j in range(-5,6):
    a,b=coord(t,j*.25)
    base=height(a,b) if t<=0 else z0
    p,n,f,d=tree.ray_cast((a,b,base+3.1),(0,0,-1),3.06)
    if f is not None:hits.add(labels[f])
    p,n,f,d=tree.ray_cast((a,b,base+.04),(0,0,1),3.06)
    if f is not None:hits.add(labels[f])
 print(name,speed,'m/s','run-up and flight solid hits',sorted(hits),'touchdown distances',distances)
for v in range(14,23):scan('Channel',-9,-44,1,0,28,v)
for b in [-12,6,24]:scan('Roller '+str(b),-31,b,0,1,9,13)
scan('North',-25,49,0,1,14,17)
import playplan as pp
scan('Blowhole',6,pp.GEYSER_Y,1,0,0,hypot(7.3,17.2),True)
for name,a,b,c,d,h in exits+[('Ford',1,-69,1,2,0)]:
 hits=set()
 for u,v in zip(np.linspace(a,c,int(hypot(c-a,d-b)*10)+1),np.linspace(b,d,int(hypot(c-a,d-b)*10)+1)):
  for j in range(-8,9):
   p=u+(j*.25 if a==c else 0);q=v+(j*.25 if b==d else 0)
   f=tree.ray_cast((p,q,height(p,q)+3.12),(0,0,-1),3.08)[2]
   if f is not None:hits.add(labels[f])
 print(name,'4 m corridor mesh hits',sorted(hits))
channel=(abs(x-1)<=2)&(y>=-69)&(y<=2)
water=.039*N+.018*Q
print('Ford depth range',np.min((water-H)[channel]),np.max((water-H)[channel]))
print('Sea floor, share by depth',{n:round(float(((H<-a)&(H>=-b)).sum()/(H<0).sum()),2) for n,a,b in [('splash 0-0.6 m',0,.6),('0.6-1.1 m',.6,1.1),('deeper, the car is put back',1.1,99)]},'deepest',round(float(H.min()),1))
