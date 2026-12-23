import bpy,sys,os
sys.path.insert(0,os.path.abspath('source'))
from land import *
for o in bpy.context.scene.objects:
 a,v,h=o.location
 if o.name.startswith('Boathouse'):
  print(o.name,tuple(o.location),'ground',round(height(a,v),3),[round(height(*(o.matrix_world@pt.co).xy)-h,1) for pt in o.data.vertices[:50][::10]])
 if o.name.startswith(('Tuff','Coconut','Boathouse','Drum','Bend','Wax','Heliconia','Parasol')):
  for label,arr in [('main',main),('spur',spur),('ret',runout)]:
   d=np.hypot(arr[:,0]-a,arr[:,1]-v);i=d.argmin()
   if min(d)>10 or abs(h-arr[i,2])>14:continue
   q=arr[i];dx,dy=arr[min(len(arr)-1,i+1),:2]-arr[max(0,i-1),:2]
   ang=atan2(dy,dx)
   if min(d)>(4 if label=='main' else 2)+o.scale.x*(7 if o.name.startswith(('Coconut','Boathouse')) else 1.5):continue
   for vert in o.data.vertices:
    x0,y0,w0=o.matrix_world@vert.co
    if -0.14<w0-q[2]<3.15 and hypot(x0-q[0],y0-q[1])<(3.06 if label=='main' else 1.65):
     print('close',o.name,label,tuple(round(u,2) for u in o.location),q.round(1));break
