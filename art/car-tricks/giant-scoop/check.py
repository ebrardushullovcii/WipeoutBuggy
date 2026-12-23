"""Measures the giant scoop: python check.py        Stops with an error if anything is off."""
import os,sys
OWN=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(OWN,'..'),os.path.join(OWN,'../../map-dam/pieces')]
import check as C,ground
from check import ok
C.MATERIALS|={'Ice cream','Waffle','Scoop flag'};N=['Giant Scoop 1','Giant Scoop 2','Giant Scoop 3'];S=C.run(OWN,'giant-scoop',{**{n:(8400,(5.8,5.8,5.4)) for n in N},'Giant Scoop Splat':(8000,(8,8,2.8)),'Giant Scoop Blob':(200,(.8,.8,.8))},[])
import numpy as np
for n in N:                                                              # hands are 1.4 m up, and tuggers stand 0.4 m from the side
 P,T=S[n];q=P[(P[:,2]>1.0)&(P[:,2]<1.75)&(np.hypot(P[:,0],P[:,1])<1.75)];a=np.degrees(np.arctan2(q[:,0],-q[:,1]))%360;r=np.hypot(q[:,0],q[:,1]);w=[r[(a//30)==k].max() for k in range(12) if ((a//30)==k).any()];ok(n+': side at the height of the hands',max(w)<1.75,'%.2f to %.2f m, so tuggers stand %.2f m from the middle'%(min(w),max(w),np.median(w)+.4))
ground.follows(*S['Giant Scoop 3'],.2,ok);ground.follows(*S['Giant Scoop Splat'],.3,ok);ground.lies(1.6,2.3,.10,.60,ok);C.done()
