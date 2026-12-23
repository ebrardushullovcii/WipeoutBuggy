"""Drives cars over the ramp with the coast map's own driving simulation (map-coast/source/roam.py).
python drive.py base|springy [km/h ...]   Needs numpy, scipy and numba. Writes work/drive-<shape>.json"""
import sys,os,json,numpy as np
from math import *
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/../../map-coast/source'];sys.dont_write_bytecode=True
import roam,ramp
kind=sys.argv[1];SPEEDS=[float(a) for a in sys.argv[2:]] or [60,75,95];os.makedirs(H+'/work',exist_ok=True)
def world():                                                 # exactly the shapes the game gets
 z=np.load(H+'/work/collision.npz');names=[('S1_Col_Ramp' if kind=='springy' else 'KK_Col_Ramp')]+[n for n in z.files if 'Ramp' not in n];T=[z[n] for n in names];I=[np.full(len(t),i,'i4') for i,t in enumerate(T)]
 gx=np.arange(-150.,151.,10.);p=H+'/work/world-%s.npz'%kind;np.savez(p,tri=np.concatenate(T),id=np.concatenate(I),names=np.array(names),gx=gx,gy=gx,H=np.zeros((len(gx),len(gx)))+1.);return p
def lift(p):
 z=dict(np.load(p));z['tri'][:,:,2]+=1.;np.savez(p,**z);return roam.load(p)   # ground at 1 m, so nothing counts as sea
w=lift(world());A=roam.args(w)
def go(v,off,deg,side=-1,run=30,limit=6):
 "aims at a point `off` metres beside the middle of the gate, coming in `deg` degrees crooked"
 t=radians(deg)+(pi/2 if side<0 else -pi/2);c,s=cos(t),sin(t);x=off-run*c;y=-run*s;tr=np.full((int(limit*60),4),np.nan)
 r=roam.drive(*A,x,y,t,v/3.6,limit,tr);tr=tr[~np.isnan(tr[:,0])];return r,tr,(c,s)
def flight(tr):
 z=tr[:,2]-1.;y=tr[:,1];up=np.array([ramp.height(a,b,kind) for a,b in tr[:,:2]]);fly=np.where((z>up+.15)&(np.abs(y)<90))[0]
 if not len(fly):return 0,0,0
 k=fly[0];e=k
 while e<len(z)-1 and z[e]>up[e]+.05:e+=1
 return float(np.hypot(*(tr[e,:2]-tr[k,:2]))),(e-k)/60,float(z[k:e+1].max())
out={'crest':ramp.crest(kind),'straight':{},'crooked':{}}
for v in SPEEDS:
 r,tr,_=go(v,0,0);d,t,h=flight(tr);keep=tr[np.argmax(np.abs(tr[:,1]+2)<.5),3]*3.6
 out['straight'][int(v)]=dict(far_m=round(d,1),air_s=round(t,2),wheels_high_m=round(h,1),speed_at_the_lip=round(float(keep)),stopped=int(r[0]==2));print(kind,int(v),out['straight'][int(v)])
 res=[]
 for deg in range(-20,21,5):
  for off in np.arange(-6,6.01,.5):
   for side in(-1,1):r,tr,_=go(v,off,deg,side,limit=4);res.append((deg,off,r[0]==2,r[3],flight(tr)[0],r[6]))
 R=np.array(res,float);inside=(np.abs(R[:,1])<=2.);out['crooked'][int(v)]=dict(tries=len(R),stopped=int(R[:,2].sum()),inside_tries=int(inside.sum()),inside_stopped=int(R[inside,2].sum()),inside_clipped=int((R[inside,3]>0).sum()),inside_flew=int((R[inside,4]>6).sum()))
 print('   ',out['crooked'][int(v)]);bad=R[R[:,2]>0]
 if len(bad):print('    stops (angle, offset):',sorted({(int(a),float(b)) for a,b in bad[:,:2]}))
json.dump(out,open(H+'/work/drive-%s.json'%kind,'w'),indent=1)
# how high the monster truck's roof gets at every metre, for check.py: plain cab, and with the tallest weapons on it
R={}
for name,pts in(('plain',[(-2.86,2.0),(-.9,3.04),(1.2,3.04),(2.86,1.7)]),('weapons',[(-1.2,4.05),(1.0,4.05)])):
 env={}
 for v in(60,75,95):
  r,tr,_=go(v,0,0);y=tr[:,1];z=tr[:,2]-1
  for i in range(1,len(tr)-1):
   if abs(y[i])>16 or y[i+1]==y[i-1]:continue
   a=atan2(z[i+1]-z[i-1],y[i+1]-y[i-1])
   for l,h in pts:k=round((y[i]+l*cos(a)-h*sin(a))*2)/2;env[k]=max(env.get(k,0),round(float(z[i]+l*sin(a)+h*cos(a)),2))
 R[name]=sorted(env.items())
json.dump(R,open(H+'/work/roof-%s.json'%kind,'w'))
