"""Does the game's own code for the plane do what the layout says? Compiles Game/Source/WipeoutBuggy/RacePlaneRules.h on its own, compares its timing with route.py and its boxes
with the plane in the picture, and saves the boxes for the driving tests, because they are what cars bump into. Needs clang++ or g++.
python source/plane_code.py   (a second; writes work/plane-boxes.npz)"""
import sys,subprocess,shutil;sys.path[:0]=['source'];import numpy as np
import route as R
from math import *
cc=shutil.which('clang++') or shutil.which('g++');subprocess.run([cc,'-std=c++20','-Wall','-Wextra','-Werror','-O1','game/test-rules.cpp','-o','work/test-rules'],check=True)
def run(*a):
 o={}
 for l in subprocess.run(['work/test-rules',*map(str,a)],check=True,capture_output=True,text=True).stdout.splitlines():k,*v=l.split();o.setdefault(k,[]).append([float(x) for x in v])
 return {k:np.array(v) for k,v in o.items()}
o=run(60);call,length,parked,last,ramp,hold,floor=o['fixed'][0]
def near(a,b,e,what):
 d=np.abs(np.asarray(a)-b);assert d.max()<=e,(what,a,b)
near((call,length,parked,last),(R.CALL,R.L,4,R.LAST),.02,'stations');near(o['numbers'][0],(R.PLANE-R.CALL,R.ROLL,R.GO,R.DOOR,R.LIFT),.02,'numbers')
for hz in (20,30,60,144):
 t=run(hz)['t'];p,v=R.plane(t[:,0]);k=t[:,0]<=R.DOOR-.1;near(t[k,1],p[k],.3,'where the tail is at %d frames'%hz);near(t[k,2],v[k],.2,'its speed');shut=t[t[:,5]>0][0];near(shut[0],R.DOOR,.12,'when the door closes')
w=t[t[:,5]>0];w=w[:,1:4];z=np.load('work/land.npz');from scipy.ndimage import map_coordinates
# clear of the ground after take-off: wheels 1 m under the floor's edge, from the tail to the nose, and 16 m to either side for the engines
worst=99
for tail,_,high in w[::6]:
 a=tail+np.arange(0,65,4.);x,y,h=R.line(a)
 for u in (-20,0,20):
  c=((y-cos(h[0])*u-z['y'][0,0])/1.5,(x+sin(h[0])*u-z['x'][0,0])/1.5);g=map_coordinates(z['z'],c,order=1,cval=-999.);d=R.RUNWAY+high-g;worst=min(worst,d[a>R.L+60].min() if (a>R.L+60).any() else 99)
assert worst>-.7,('flies into the hill',worst)
for args in ((40,3,2.5,60,4),(250,20,10,90,12),(100,0,2.5,30,4)):
 t=run(60,*args)['t'];s=t[t[:,5]>0][0];assert s[1]<=last+.4 and s[0]<=args[3]+.1,(args,s);assert np.all(np.diff(t[:,1])>=-1e-4)       # any setting of the F1 menu: it never rolls past the last call with its door open
P=np.load('work/plane.npz')['tri'];F=[(i,j,k) for i in (-1,1) for j in (-1,1) for k in (-1,1)];T=[];K=[]
quads=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
for part,x,y,zz,hx,hy,hz,yaw,pitch in o['box']:
 if part==3:continue                                                    # only for the camera
 # the plane's X runs to the nose and Y to the right. In the drawing Y runs to the nose and X to the right
 q=np.array([(i*hx,j*hy,k*hz) for i,j,k in F]);c,s=cos(pitch),sin(pitch);q=np.c_[q[:,0]*c-q[:,2]*s,q[:,1],q[:,0]*s+q[:,2]*c];c,s=cos(yaw),sin(yaw);q=np.c_[q[:,0]*c-q[:,1]*s,q[:,0]*s+q[:,1]*c,q[:,2]]+(x,y,zz)
 v=np.c_[q[:,1],q[:,0],q[:,2]]
 for a,b,c_,d in quads:T+=[(v[a],v[c_],v[b]),(v[a],v[d],v[c_])];K+=[int(part)]*2
T=np.array(T);K=np.array(K)
# the floor you see and the floor you drive on, every half metre
def top(tri,x,y):
 a,b,c=tri[:,0],tri[:,1],tri[:,2];d=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);ok=abs(d)>1e-6;a,b,c,d=a[ok],b[ok],c[ok],d[ok];l=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/d;m=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/d;i=(l>=-1e-6)&(m>=-1e-6)&(l+m<=1+1e-6)
 h=l*a[:,2]+m*b[:,2]+(1-l-m)*c[:,2];return h[i].max() if i.any() else -9
gap=0
for y in np.arange(.25,45.5,.5):
 for x in np.arange(-6,6.1,1.):gap=max(gap,abs(top(P,x,y)-top(T[K<2],x,y)))
assert gap<.12,('the floor you drive on is not the floor you see',gap)
np.savez('work/plane-boxes.npz',tri=T.astype('f4'),part=K,seats=o['seat'])
print('timing fits route.py at 20 to 144 frames, door closes after %.1f s'%shut[0],'| at least %.1f m over the hill behind the runway'%worst,'| floor within %.0f cm of the one you see'%(gap*100),'|',len(o['box']),'boxes')
