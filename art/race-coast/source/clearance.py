"""Geometric checks before vehicle simulation. Run from race-coast after route.py."""
from route import *
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
z=np.load('work/land.npz')['z']
def ground(x,y):return map_coordinates(z,[(y+270)/1.5,(x+174)/1.5],order=1)
a=np.arange(-24,L,.25)
for d,g,m,h,gap in jumps:a=a[(a<=d-20)|(a>=d+gap)]
for v in [-1,-.9,-.5,0,.5,.9,1]:
 x,y,h=cross(a,v*width(a));dh=ground(x,y)-h
 print('road',v,'max intrusion',round(np.max(dh),3),'at',a[np.argmax(dh)],'samples >2cm',sum(dh>.02))
 assert np.max(dh)<.02
for i in [0,1]:
 a=np.arange(0,cutlen(i),.25)
 for v in [-1,-.9,-.5,0,.5,.9,1]:
  x,y,h=short(i,a,v*shortcut_width(i,a));dh=ground(x,y)-h
  print('cut',i,v,'max intrusion',round(np.max(dh),3),'at',a[np.argmax(dh)],'samples >2cm',sum(dh>.02))
  assert np.max(dh)<.02
# natural prop check uses transformed vertices against a swept corridor. Low foliage is permeable.
from pathlib import Path
if Path('work/props.npz').exists():
 v=np.load('work/props.npz')
 for i in [-1,0,1]:
  a=np.arange(-27 if i<0 else 0,L if i<0 else cutlen(i),.4)
  x,y,h=cross(a) if i<0 else short(i,a)
  tree=cKDTree(np.c_[x,y])
  pts=v['points'];dist,ii=tree.query(pts[:,:2])
  hit=(dist<(width(a[ii]) if i<0 else shortcut_width(i,a[ii])))&(pts[:,2]>h[ii]+.26)&(pts[:,2]<h[ii]+3.6)
  intrusions=set(v['names'][v['indices'][hit]].tolist())
  cosmetic={name for name in intrusions if name.startswith(('Sail ','PASS_','FLY_'))}
  print('route',i,'decorative flags',len(cosmetic),'other intrusions',sorted(intrusions-cosmetic))
  assert not intrusions-cosmetic
from scipy.ndimage import distance_transform_edt
distance=distance_transform_edt(z<0)*1.5
depths=[]
for a,b in [(0,9),(9,30),(30,60),(60,np.inf)]:
 depths.append(round(float(np.median(-z[(distance>a)&(distance<=b)])),2))
print('median water depth by distance from shore',depths)
assert 0<depths[0]<.5 and depths[0]<depths[1]<depths[2]<depths[3]
