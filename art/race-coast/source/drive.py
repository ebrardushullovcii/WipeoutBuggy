"""Eight-car, fixed-speed geometric replay of both saved tracks. Run after snapshot.py."""
from pathlib import Path
import json, importlib.util
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
import route as new

root=Path('work')
spec=importlib.util.spec_from_file_location('old_route',root/'before/route.py')
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
speed_set=(60,75,95)
# Two larger vehicles flank the same six buggies on each run.
sizes=np.array([3.2,2.5,2.5,2.5,2.5,2.5,2.5,3.2])
def local(points,d):
 x,y,t=new.line(d)
 dx,dy=points[:,0]-x,points[:,1]-y
 return dx*np.cos(t)+dy*np.sin(t),dx*np.sin(t)-dy*np.cos(t)

class Track:
 def __init__(self,name,r):
  self.name,self.r=name,r
  self.scene=json.loads((root/(name+'.json')).read_text())
  self.z=np.load(root/('before/work/land.npz' if r==old else 'land.npz'))['z']
  self.solids=np.array([p[:5] for p in self.scene['solids']])
  self.kind=[p[-1] for p in self.scene['solids']]
  def mesh(k):return np.load(root/(name+'-'+k+'.npy'))
  self.bridge=[]
  for i,k in enumerate(['Needle Pier','Flume Nine']):
   # Measure minimum full span across the straight central planks.
   along,u=local(mesh(k),r.cuts[i][0])
   self.bridge.append(float(np.max(abs(u[abs(along-92)<5]))))
  self.ramp=[]
  self.seams=[]
  for i,(p,*_) in enumerate(r.jumps):
   pts=mesh('Kick %d'%(i+1))
   if r==new:
    assert abs(np.max(abs(local(pts,p)[1]))-15)<.001
    pts=np.vstack((pts,mesh('Runout %d'%(i+1))))
   l,u=local(pts,p)
   self.ramp.append(float(np.max(abs(u))))
   if r==new:
    # Side entry from the bare hill. At one ramp grid step test every edge
    # vertex and its real terrain height, including the four corners.
    edge=abs(u)>26.99
    seam=pts[edge]
    col,row=(seam[:,0]+174)/1.5,(seam[:,1]+270)/1.5
    ix,iy=col.astype(int),row.astype(int)
    dx,dy=col-ix,row-iy
    z=self.z
    floor=np.where(dx>=dy,z[iy,ix]*(1-dx)+z[iy,ix+1]*(dx-dy)+z[iy+1,ix+1]*dy,
                   z[iy,ix]*(1-dy)+z[iy+1,ix]*(dy-dx)+z[iy+1,ix+1]*dx)
    self.seams.append(float(np.max(abs(seam[:,2]-floor))))
    assert self.seams[-1]<.001,self.seams
    interior=abs(u)<25.99
    assert np.max(abs(pts[interior,2]-r.ramp_z(i,p+np.clip(l[interior],-20,0),u[interior])))<.002
   assert abs(pts[:,2].max()-r.grade(p))<.06
   assert abs(self.ramp[-1]-(r.width(p) if r==old else 27))<.04
  # Verify full length and widths of the sampled strips used to steer the cars.
  for start,end in [(-37,362),(400,992),(1024,1636),(1672,new.L+30)]:
   xyz=mesh('Salt road.%04d'%start).reshape(-1,35 if r==old else 57,3)
   a=np.linspace(start,end,len(xyz))
   assert np.max(abs(np.linalg.norm(xyz[:,0,:2]-xyz[:,-1,:2],axis=1)*.5-r.width(a)))<.001
   assert np.max(abs(xyz[:,xyz.shape[1]//2,2]-r.grade(a)))<.001

 def ground(self,x,y):
  return map_coordinates(self.z,[(y+270)/1.5,(x+174)/1.5],order=1)

 def contact(self,x,y,z,theta,w):
  # Capsule-shaped chassis, 4.5 m stem-to-stern. Cull by centre, then project
  # each sphere onto the car's longitudinal segment for an oriented footprint.
  points=np.column_stack([x,y])
  tree=cKDTree(points)
  runs=tree.query_ball_point(self.solids[:,:2],self.solids[:,2]+2.26)
  hit=np.zeros(len(x),bool)
  for (a,b,r,lo,hi),indices in zip(self.solids,runs):
   if not indices:continue
   j=np.asarray(indices)
   dx=a-x[j];dy=b-y[j]
   l=dx*np.cos(theta[j])+dy*np.sin(theta[j])
   u=dy*np.cos(theta[j])-dx*np.sin(theta[j])
   hit[j]|=(u*u+np.maximum(abs(l)-(2.25-w/2),0)**2<(r+w/2)**2)&(hi>z[j]+.22)&(lo<z[j]+2.4)
  return hit

 def flight(self,i,v,u,yaw,w):
  # Launch on the secant beneath a 2.8 m wheelbase. Continue tangent to
  # the lip until the centre meets the landing or the front strikes the shelf.
  r=self.r
  p,g,m,h,gap=r.jumps[i]
  t=np.radians(yaw)
  def top(l):
   off=u+l*np.tan(t)
   return r.grade(p+l) if r==old else r.ramp_z(i,p+l,off)
  # Trace front and rear axle paths from 20 m back. Outside the timber the
  # packed sand may feed the ramp. A step above wheel reach is a stopped run.
  lead=np.linspace(-20,0,101)
  lateral=u+lead*np.tan(t)
  ax,ay,_=r.cross(p+lead,lateral)
  trace=np.where(abs(lateral)<=self.ramp[i],top(lead),self.ground(ax,ay))
  if np.max(np.diff(trace))>.34:return 'step',0,0
  slope=(top(0)-top(-2.8*np.cos(t)))/2.8
  vx=v*np.cos(t)/np.hypot(1,slope)
  l=np.arange(0,94.001,.10);off=u+l*np.tan(t)
  z=top(0)+l*slope/np.cos(t)-4.905*(l/vx)**2
  # Transform the free-flight horizontal chord into the receiving road frame
  # after it starts bending. Iterate station to project the point onto the curve.
  x0,y0,t0=r.line(p)
  x=x0+l*np.cos(t0)+off*np.sin(t0);y=y0+l*np.sin(t0)-off*np.cos(t0)
  station=p+l
  for _ in range(4):
   cx,cy,ct=r.line(station)
   station=station+(x-cx)*np.cos(ct)+(y-cy)*np.sin(ct)
  cx,cy,ct=r.line(station)
  lat=(x-cx)*np.sin(ct)-(y-cy)*np.cos(ct)
  deck=r.surface(station,lat)
  if r==new:
   # The earth beneath the nose must also release the wheels. Check both
   # permissible diagonals of every terrain quad up to the receiving ledge.
   col,row=(x[:gap*10+1]+174)/1.5,(y[:gap*10+1]+270)/1.5
   ix,iy=col.astype(int),row.astype(int)
   dx,dy=col-ix,row-iy
   a,b,c,d=self.z[iy,ix],self.z[iy,ix+1],self.z[iy+1,ix],self.z[iy+1,ix+1]
   da=np.minimum(dx,dy)
   db=np.maximum(dx+dy-1,0)
   floor=np.maximum(*[a*(1-dx-dy+f)+b*(dx-f)+c*(dy-f)+d*f for f in (da,db)])
   margin=np.min(z[:len(floor)]-floor)
   assert margin>0,(i,v,u,yaw,margin)
  clearance=z[gap*10]-deck[gap*10]
  j=np.flatnonzero((l>=gap)&(z<=deck))
  if not len(j):return 'miss',0,0
  j=j[0]
  if abs(u)+w*.4>self.ramp[i]:return 'edge',0,0
  if clearance<0 or abs(lat[j])+w*.4>r.width(station[j]):return 'miss',0,0
  if self.contact(x[:j+1],y[:j+1],z[:j+1],np.full(j+1,t0-t),w).any():return 'solid',0,0
  return 'ok',float(clearance),float(l[j])

 def pack(self,km,branch):
  r=self.r
  # Eight simultaneous trajectories, with distance advanced at 100 Hz along
  # each lane's own arc. Four rows of two on each shortcut, eight abreast on sand.
  v=km/3.6
  lanes=[]
  for car,w in enumerate(sizes):
   if branch<0:
    s=np.arange(0,r.L,.16)
    u=np.full_like(s,(car-3.5)*3.45)
    x,y,z=r.cross(s,u);theta=r.line(s)[2]
    airborne=np.zeros(len(s),bool)
    for p,_,_,_,gap in r.jumps:
     airborne|=(s>=p-20)&(s<p+gap+17)
    # Do not count leaving paint as a stop. The shoulder can still be driven.
    z=np.where(abs(u)>r.width(s),self.ground(x,y),z)
    loss=np.zeros(len(s),bool)
    delay=0
   else:
    s=np.arange(0,r.cutlen(branch),.16)
    # Opposite lanes sweep across their own half as they fight for the apex.
    u=(-1 if car%2==0 else 1)*(1.82+.47*np.sin(s*.085+car*.53))
    x,y,z=r.short(branch,s,u)
    theta=np.full_like(s,r.line(r.cuts[branch][0])[2])-np.arctan(np.gradient(u,s))
    airborne=np.zeros(len(s),bool)
    half=self.bridge[branch]
    if r==new:half=r.shortcut_width(branch,s)
    else:half=half+.94*r.ease(45,6,np.minimum(s,r.cutlen(branch)-s))
    loss=(abs(u)+w*.40>half)&(z-self.ground(x,y)>.65)
    delay=car//2*8.
   distance=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
   lanes.append((distance+delay,x,y,z,theta,airborne,loss))
  clock=np.arange(0,max(l[0][-1] for l in lanes)/v,.01)
  totals=dict(stopped=0,solid=0,fall=0,wedged=0)
  for w,(dist,x,y,z,theta,air,loss) in zip(sizes,lanes):
   run=v*clock
   run=run[(run>=dist[0])&(run<=dist[-1])]
   idx=np.minimum(len(dist)-1,np.searchsorted(dist,run))
   x,y,z,theta=[np.interp(run,dist,q) for q in (x,y,z,theta)]
   hit=self.contact(x,y,z,theta,w)&~air[idx]
   fail=np.flatnonzero(hit|loss[idx])
   if not len(fail):continue
   k=fail[0]
   totals['stopped']+=1
   if loss[idx[k]]:totals['fall']+=1;continue
   totals['solid']+=1
   # A wedge means all three short backing paths also strike a solid,
   # starting at the last clear pose. A fall is a reset, never a wedge.
   j=max(0,k-1)
   d=np.linspace(.20,4,20)
   blocked=[]
   for direction in [-.46,0,.46]:
    th=theta[j]+direction*d/4
    bx=x[j]-d*np.cos(th);by=y[j]-d*np.sin(th)
    blocked.append(self.contact(bx,by,np.full_like(d,z[j]),th,w).any())
   totals['wedged']+=int(all(blocked))
  return totals

def compare(mark):
 print(mark.name,'half widths',mark.bridge,mark.ramp,'seams',mark.seams,flush=True)
 result={}
 for km in speed_set:
  runs={}
  for branch,key in enumerate(['main','pier','flume']):
   runs[key]=mark.pack(km,branch-1)
  result[km]=runs
  for i in range(3):
   runs['jump%d'%(i+1)]={}
   for group,positions in [('straight',[(j*3.45,0) for j in np.arange(-3.5,4)]),
       ('left',[(j*3.45,-16) for j in np.arange(-3.5,4)]),
       ('right',[(j*3.45,16) for j in np.arange(-3.5,4)]),
       ('left corner',[(u,16) for u in range(-24,5,4)]),
       ('right corner',[(u,-16) for u in range(24,-5,-4)])]:
    trials=[mark.flight(i,km/3.6,u,angle,w) for w,(u,angle) in zip(sizes,positions)]
    ok=[r for r in trials if r[0]=='ok']
    stats={k:sum(r[0]==k for r in trials) for k in ['ok','edge','miss','solid','step']}
    if ok:stats.update(clear=round(min(r[1] for r in ok),2),land=[min(round(r[2],1) for r in ok),max(round(r[2],1) for r in ok)])
    runs['jump%d'%(i+1)][group]=stats
  print(km,[runs[k] for k in ('main','pier','flume')],[[v['ok'] for v in runs['jump%d'%j].values()] for j in (1,2,3)],flush=True)
 return result
if __name__=='__main__':
 report={name:compare(Track(name,r)) for name,r in [('before',old),('after',new)]}
 for course,data in report.items():
  packs=[v[k] for v in data.values() for k in ('main','pier','flume')]
  flights=[trial for speed in data.values() for key,group in speed.items() if key.startswith('jump') for trial in group.values()]
  print(course,'packs',{key:sum(trial[key] for trial in packs) for key in packs[0]})
  print(course,'flights',{key:sum(trial[key] for trial in flights) for key in ['ok','edge','miss','solid','step']})
  if course=='after':
   assert all(trial['stopped']==0 for trial in packs)
   assert all(trial['ok']==8 for trial in flights)
 Path('drive-results.json').write_text(json.dumps(report,indent=2)+'\n')
 # Both wooden corners, each with a straight, inward and outward approach.
 revised=Track('after',new)
 corners=[]
 for i in range(3):
  for u in [-15,15]:
   for yaw in [-16,0,16]:
    result,margin,landing=revised.flight(i,60/3.6,u,yaw,3.2)
    assert result=='ok',(i,u,yaw,result)
    corners.append(dict(jump=i+1,offset=u,yaw=yaw,margin_m=round(margin,3),landing_m=round(landing,2)))
 print('Timber corners at 60',len(corners),'worst',min(c['margin_m'] for c in corners))
 Path('timber-corners.json').write_text(json.dumps(corners,indent=2)+'\n')
