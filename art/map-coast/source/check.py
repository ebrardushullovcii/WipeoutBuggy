import sys,os
sys.path.insert(0,os.path.abspath('source'))
from roundland import *

def audit(p,name,bridge=False):
 d=np.hypot(*np.diff(p[:,:2],axis=0).T);s=np.r_[0,np.cumsum(d)]
 t=np.arange(0,s[-1],.25)
 a,b=[np.interp(t,s,q) for q in p.T[:2]]
 ang=np.arctan2(np.gradient(b),np.gradient(a))
 for off in [-1.22,0,1.22]:
  u=a+off*np.sin(ang);v=b-off*np.cos(ang)
  elev=np.array([12.04 if bridge and -13.5<X<16.5 and abs(Y+22)<4.9 else height(X,Y) for X,Y in zip(u,v)])
  grade=(elev[8:]-elev[:-8])/2
  k=np.argmax(abs(grade))
  print(name,round(s[-1],2),'track',off,'max 2m grade',round(grade[k],3),'deg',round(degrees(atan(abs(grade[k]))),2),'at',round(u[k],1),round(v[k],1))
for index,seq in enumerate(lines):audit(seq,names[index],index==0)
audit(spur,'light');audit(np.array([[-37,-44,0],[-9,-44,0]]),'launch')
audit(runout,'return')
print('tower',np.min(H[pad<=0]),np.max(H[pad<=0]))
for name,u,v,dx,dy,run,out in [('gorge',-9,-44,1,0,28,47),('wave1',-31,-12,0,1,15,20),('wave2',-31,6,0,1,9,20),('wave3',-31,24,0,1,9,20),('north',-25,49,0,1,14,27)]:
 audit(np.array([[u-dx*run,v-dy*run,0],[u,v,0]]),name+' approach')
 for offset in [-2,0,2]:
  def point(t):return u+dx*t-offset*dy,v+dy*t+offset*dx
  def elevation(t):return height(*point(t))
  h=elevation(0);slope=(h-elevation(-2))/2
  for speed in [12,13,14,15,16,17,18,19,20,21,22,23]:
   peak=0
   for d in np.arange(.05,65,.05):
    z=h+slope*d-4.905*d*d*(1+slope*slope)/speed**2
    peak=max(peak,z-elevation(d))
    if d>0.6 and z<=elevation(d):break
   a,b=point(d)
   print(name,'offset',offset,'slope',round(slope,3),'speed',speed,'rise',round(speed**2*slope**2/(19.62*(1+slope**2)),2),'span',round(d,1),'xy',round(a,1),round(b,1),'terrain angle',round(degrees(atan(at(grad,a,b))),1),'max clearance',round(peak,2))
for name,a,b,c,d,h in exits:
 audit(np.array([[a,b,0],[c,d,h]]),name)
vx,vz=7.3,17.2
for d in np.arange(.05,30,.05):
 z0=height(6,-12.55)+vz*d/vx-4.905*(d/vx)**2
 if z0<=height(6+d,-12.55):break
print('Blowhole spring speed',hypot(vx,vz),'rise',vz*vz/19.62,'span',d,'landing',6+d,-12.55)
