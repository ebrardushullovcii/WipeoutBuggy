exec(compile(open('build.py').read(),'build.py','exec'))
import numpy as np
from mathutils.bvhtree import BVHTree as BV
from collections import defaultdict
static=[base]+[o for o in base.children if o!=head]
yaw=[head]+[o for o in head.children if o!=tilt]
pitch=list(tilt.children)
def compatible(a,b):
 return any(visible(a,f,p) and visible(b,f,p) for f,p in mixes)
def pts(o):
 return np.array([o.matrix_world@v.co for v in o.data.vertices])
def tree(o,arr):
 return BV.FromPolygons(arr,[p.vertices[:] for p in o.data.polygons])
at={o:pts(o) for o in s.objects if o.type=='MESH'}
dr={o:tree(o,at[o]) for o in static+yaw}
for o in static:
 print('DOCK',o.name,np.amax(np.abs(at[o]),axis=0))
 assert np.abs(at[o][:,:2]).max()<4
for o in yaw:
 print('SLEW',o.name,at[o][:,2].min(),np.abs(at[o][:,:2]).max())
 for d in static:
  if not compatible(d,o) or (o==head and d==base):continue
  assert at[o][:,2].min()>at[d][:,2].max()
# Test the seam at the stock turntable at all 360 degrees
for k in range(360):
 mov=at[head]@np.array(Matrix.Rotation(radians(k),3,'Z')).T
 for i,j in dr[base].overlap(tree(head,mov)):
  assert min(head.data.vertices[t].co.z for t in head.data.polygons[j].vertices)<.0001
print('stock bearing OK',flush=True)
# Conservative check for all yaw angles. Compare the inscribed radius of
# each low triangle against every dock triangle whose Z interval overlaps.
def bins(o):
 t=at[o][np.array([t.vertices[:] for t in o.data.loop_triangles])]
 return t[:,:,2].max(axis=1),np.linalg.norm(t[:,:,:2],axis=2).max(axis=1)
envelopes={o:bins(o) for o in static}
contacts=defaultdict(list)
for b in pitch:
 checked=[a for a in yaw if compatible(a,b)]
 sc=99
 faces=np.array([t.vertices[:] for t in b.data.loop_triangles])
 docks=[a for a in static if compatible(a,b)]
 for i in range(-18,27):
  m=np.array(Matrix.Rotation(radians(i),3,'X'))
  v=(at[b]-np.array(H))@m.T+np.array(H)
  assert v[:,2].min()>=5.75
  if v[:,2].min()<8.96:
   pt=v[faces];pt=pt[pt[:,:,2].min(axis=1)<8.96]
   for a in docks:
    top,r=envelopes[a]
    for z in np.arange(5.75,9.01,.05):
     q=pt[pt[:,:,2].min(axis=1)<=z+.05]
     if len(q) and (top>=z).any():
      # nearest distance to axis of a conservative bounding rectangle
      xy=q[:,:,:2];nearest=np.maximum(np.maximum(xy.min(axis=1),-xy.max(axis=1)),0)
      gap=np.linalg.norm(nearest,axis=1).min()-r[top>=z].max()
      sc=min(sc,gap)
      if gap<0:
       # Fall back to actual meshes for close passes.
       for yaw_i in range(0,360,5):
        if dr[a].overlap(tree(b,v@np.array(Matrix.Rotation(radians(yaw_i),3,'Z')).T)):
         raise RuntimeError((a.name,b.name,i,yaw_i))
       break
  bt=tree(b,v)
  for a in checked:
   co=dr[a].overlap(bt)
   if a==head:
    co=[(k,l) for k,l in co if abs(a.data.polygons[k].center.x)>1.955 or abs(a.data.polygons[k].center.x)<1.50 or (a.data.polygons[k].center.y**2+(a.data.polygons[k].center.z-3.61)**2)>.84**2]
   if co:
    k,l=co[0]
    contacts[(a.name,b.name)].append((i,len(co),tuple(round(x,3) for x in (a.matrix_world@a.data.polygons[k].center))))
 print('SWEEP',b.name,round(sc,3),flush=True)
for k,q in contacts.items():print('CONTACT',k,q[0],q[-1],max(q,key=lambda x:x[1]))
assert not contacts
# Check independent movements. The main shaft seats the rotor and the
# gimbal rides in its side pins. Allow contact with these bearings only.
for name,axis in [('P6_Rotor','Y'),('P6_Gimbal','X'),('P6_Core','Y')]:
 o=s.objects[name]
 others=[a for a in pitch if compatible(a,o) and a!=o]
 bvh={a:tree(a,at[a]) for a in others}
 center=np.array(o.matrix_world.translation)
 for i in range(0,360,5):
  m=np.array(Matrix.Rotation(radians(i),3,axis))
  v=(at[o]-center)@m.T+center
  bt=tree(o,v)
  for a in others:
   co=bvh[a].overlap(bt)
   if a.name=='P6_SolarLance':
    if name=='P6_Gimbal':co=[(k,l) for k,l in co if abs(a.data.polygons[k].center.x)<3.29]
    if name=='P6_Rotor':co=[(k,l) for k,l in co if abs(a.data.polygons[k].center.y+5.435)>.28 and abs(a.data.polygons[k].center.y+7.865)>.41 and abs(o.data.polygons[l].center.y)<.982]
   assert not co,(o.name,i,a.name,len(co))
print('Tested all',len(mixes),'configurations')
# A continuous cylinder encloses the rotating muzzle at any spin angle.
# The forward distance to the centerline is a lower bound on the radius
# from the turntable. Check this even at the most depressed gun angle.
rot=s.objects['P6_Rotor']
q=at[rot]-np.array(H)
yr=-q[:,1].min()
rear=-q[:,1].max()
r=np.linalg.norm(q[:,[0,2]]-np.array([0,.306]),axis=1).max()
for i in range(-18,27):
 a=radians(i)
 for j in np.arange(rear,yr,.02):
  y=j*cos(a)+.306*sin(a)-abs(sin(a))*r
  z=H.z-(j+.02)*sin(a)+(.306-r)*cos(a)
  for o in static:
   if compatible(o,rot):
    top,rad=envelopes[o]
    if (top>=z).any():
     assert y>rad[top>=z].max(),(o.name,i,y,z,rad[top>=z].max())
print('Rotating muzzle clears dock at all spins')
