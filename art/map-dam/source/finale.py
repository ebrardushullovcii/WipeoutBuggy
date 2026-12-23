"""The last 50 seconds in numbers. land.py takes the path of the ride from here.
python source/finale.py checks it against the map and writes finale.json: water level, wave, board and camera cues over time."""
import json,sys
from math import *
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from design import ride,curve,RIDE_LEVEL,Y1,LEVELS,WAVE_HEIGHT
SPEED=31.;START=7.6;G=9.81                                               # metres a second on the water; the ride starts this long after the king is beaten
FRONT=[(0,Y1,90),(2.4,Y1,86),(7.6,230,46),(11,90,30),(15,-60,18),(18,-150,8),(20,-175,0)]   # the breaking wave: seconds, how far south its foot is, height
WATER=[(0,-50),(6.9,-50),(7.,2.),(8.6,14.),(12,24.),(15,RIDE_LEVEL),(43,RIDE_LEVEL),(57,2.),(57.1,-50)]                      # one level for the whole map
def path(height):
 """Along the flood, up the dam, then a free flight. Points every half metre: x, y, z."""
 q=gaussian_filter1d(curve(ride),16,axis=0,mode='nearest');z=np.maximum(RIDE_LEVEL,height(*q.T))+.9;k=np.ones(25)/25;z=np.maximum(np.convolve(np.pad(z,12,'edge'),k,'valid'),z)
 d=q[-1]-q[-3];d/=np.hypot(*d);n=8;m=float(np.clip((z[-1]-z[-1-n])/np.linalg.norm(q[-1]-q[-1-n]),.42,.5));vx=24./hypot(1,m);out=[]
 for l in np.arange(.5,200,.5):
  h=z[-1]+m*l-G/2*(l/vx)**2
  if h<RIDE_LEVEL+.6:break
  out.append([*(q[-1]+d*l),h])
 return np.vstack([np.c_[q,z],out])
if __name__=='__main__':
 plan=json.loads(Path('work/map.json').read_text());Z=np.load('work/map.npz')['z'];X0,_,Y0,_=plan['extent'];P=np.array(plan['ride']);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
 import parts;T=[v[parts.triangles(f)] for n,v,f,c in parts.solids(plan)];C=np.vstack([t.mean(1) for t in T]);V=np.vstack([t.reshape(-1,3) for t in T])
 from scipy.spatial import cKDTree
 lip=len(curve(ride))-1;v=np.full(len(P),SPEED);up=np.maximum(0,P[:lip,2]-RIDE_LEVEL-.9);v[:lip]=np.sqrt(np.maximum(24.**2,SPEED**2-2*G*up*.8));v[lip:]=24.
 t=START+np.r_[0,np.cumsum(np.diff(s)/((v[1:]+v[:-1])/2))];ground=Z[np.rint(P[:,1]-Y0).astype(int).clip(0,Z.shape[0]-1),np.rint(P[:,0]-X0).astype(int)]
 d1=np.gradient(P[:lip,:2],axis=0);d2=np.gradient(d1,axis=0);R=np.hypot(*d1.T)**3/np.maximum(1e-9,abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]));W=np.interp(t,*np.array(WATER).T)
 high=V[V[:,2]>RIDE_LEVEL+.4];hit=cKDTree(high[:,:2]).query(P[:lip,:2])[0];roofs=C[(C[:,2]>20)&(C[:,2]<RIDE_LEVEL)]
 print('ride %.0f m in %.1f s, from %.1f s to %.1f s; flight %.0f m in %.1f s, top %.0f m; lands at'%(s[-1],t[-1]-t[0],t[0],t[-1],s[-1]-s[lip],t[-1]-t[lip],P[:,2].max()),P[-1].round())
 print('above the ground: %.1f m at least; tightest curve %.0f m, sideways pull %.1f g; nearest solid thing above the water %.1f m'%((P[:lip,2]-ground[:lip]).min(),R[20:-20].min(),SPEED**2/R[20:-20].min()/G,hit.min()))
 calm=t>15;print('water under the board from 15 s on: %.1f to %.1f m below it'%((P[calm&(np.arange(len(P))<lip-90),2]-W[calm&(np.arange(len(P))<lip-90)]).min(),(P[calm&(np.arange(len(P))<lip-90),2]-W[calm&(np.arange(len(P))<lip-90)]).max()))
 def when(x,y,r):m=np.hypot(P[:,0]-x,P[:,1]-y)<r;return (round(float(t[m][0]),1),round(float(t[m][-1]),1))
 cues={'round the Plughole':when(188,238,74),'over the roofs':when(-31,122,26),'past the tank':when(0,0,62),'off the dam':(round(float(t[lip]),1),round(float(t[-1]),1))};print(cues);step=np.arange(START,t[-1]+.01,.25)
 Path('finale.json').write_text(json.dumps(dict(note='Seconds since the king was beaten. Metres, +Y north, Z up.',water_level=WATER,breaking_wave_foot_y_height=FRONT,board=[[round(float(u),2),*[round(float(np.interp(u,t,P[:,k])),2) for k in range(3)]] for u in step],cues=cues))+'\n')
 assert (P[:lip,2]-ground[:lip]).min()>.3 and t[-1]<43 and hit.min()>5 and R[20:-20].min()>30
