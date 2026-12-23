"""Which ground of the coast stays, and which becomes drivable. Writes the change to source/drivable-coast.npz, which playland.py adds.
python source/drivable_coast.py        from map-coast"""
import sys,os,time;os.environ['RAW_GROUND']='1';sys.path[:0]=['work','source'];import numpy as np
from dev import R
import drivable as d
pp=R.pp;H,gx,gy=R.H.astype(float),R.gx,R.gy;x,y=R.x,R.y;x=np.broadcast_to(x,H.shape);y=np.broadcast_to(y,H.shape)
wall=np.zeros(H.shape,bool)
for a,b,_,_ in pp.houses:wall|=(abs(x-a)<5.9)&(abs(y-b)<5.9)
fix=(R.pad<=1.15)|(R.D<4.6)
for a,b in pp.kickers:fix|=np.hypot(x-a,y-b)<12.8
roof=np.zeros(H.shape,bool)
for x0,x1,y0,y1,side,z,far in pp.banks:
 ns=side in 'NS';run={'N':y-y1,'S':y0-y,'E':x-x1,'W':x0-x}[side];q=x if ns else y;l0,l1=(x0,x1) if ns else (y0,y1);roof|=(run>-.2)&(run<far*.4)&(q>l0+.4)&(q<l1-np.where((y<158)&(x>160),4.,.4))
gorge=(y>-57)&(y<19)&(x<np.where((y>-26.5)&(y<19),16.5,10.5))&(x>np.where((y>-28)&(y<-12),-13.5,-8.5))   # rock walls and the stream between them
lane=((x>-46)&(x<-10.5)|(x>10.5)&(x<46))&(y>-50.5)&(y<-37.5)    # the big jump: run-up, lip and landing
deck=(abs(x-1.5)<16)&(y>pp.DECK[0])&(y<pp.DECK[1])
fix=fix|lane|deck
sea=H<-.6
t=time.time();N,m=d.make(H,gx,gy,fix|roof|gorge|sea,wall,reach=44)
# A rounded foot where the stream bed meets the rock, so a car is turned back instead of stopped
bed=gorge&(N<1.2);cliff=d.grow(gorge&(N>3.2),1)&gorge;J,I=np.nonzero(cliff);j,i=np.nonzero(bed&d.grow(cliff,9))
q=np.array([np.min(np.hypot(gx[I]-gx[b],gy[J]-gy[a])) for a,b in zip(j,i)]);F=N.copy();F[j,i]=np.maximum(N[j,i],np.where((q<3)&(np.abs(gx[i]-1.5)>2.6),N[j,i]+.14*np.maximum(0,3-q)**2,N[j,i]));N=F;m=N-H
print('seconds',round(time.time()-t,1))
A=np.outer(np.gradient(gy),np.gradient(gx));s0,s1=d.slope(H,gx.astype(float),gy.astype(float),wall),d.slope(N,gx.astype(float),gy.astype(float),wall);ok=~wall&~gorge&~sea;print('of what is left, in the lane %.0f m2'%A[(s1>.75)&ok&lane].sum())
for deg in(31,35,38,45,60):k=np.tan(np.radians(deg));print('steeper than %d: %.0f -> %.0f m2'%(deg,A[(s0>k)&ok].sum(),A[(s1>k)&ok].sum()))
print('changed %.0f m2, up to +%.1f and %.1f m'%(A[abs(m)>.05].sum(),m.max(),m.min()))
from scipy import ndimage as nd
left=(s1>np.tan(np.radians(36)))&ok;L,n=nd.label(nd.binary_dilation(left,iterations=3));L*=left
for k in range(1,n+1):
 q=L==k;a=A[q].sum()
 if a>1:print('  left %.0f m2 at %.0f,%.0f box %.0f..%.0f %.0f..%.0f max %.0f deg fixed %.0f%% roof %.0f%%'%(a,x[q].mean(),y[q].mean(),x[q].min(),x[q].max(),y[q].min(),y[q].max(),np.degrees(np.arctan(s1[q].max())),100*fix[q].mean(),100*roof[q].mean()))
np.savez_compressed('source/drivable-coast.npz',d=np.round(m*100).astype('i2'),was=np.round(H[::16,::16],2).astype('f4'))
np.savez('work/ground1.npz',H=N,old=H,gorge=gorge,wall=wall,gx=gx,gy=gy)
h=lambda a,b:N[np.abs(gy-b).argmin(),np.abs(gx-a).argmin()]
X=range(-32,37,4);print('  y\\x '+' '.join('%4d'%q for q in X))
for b in range(12,-63,-6):print('%5d '%b+' '.join('%4.0f'%h(q,b) for q in X))
