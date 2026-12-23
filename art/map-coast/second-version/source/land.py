import numpy as np
from math import *
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def path(points,n=12):
 p=np.array([points[0]]+points+[points[-1]],float)
 a,b,c,d=[p[i:i+len(p)-3,None,:] for i in range(4)]
 t=np.arange(n)[None,:,None]/n
 q=(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-a-3*c+d)))).reshape(-1,3)
 return np.vstack((q,p[-1]))
main=path([(-44,-78,-.15),(-43,-64,1.6),(-37,-46,5.8),(-25,-29,10.4),(-13,-22,12),(1,-22,12),(16,-22,12),(32,-20,10.6),(48,-12,8.9),(56,2,11.7),(55,17,12.3),(45,31,9.5),(28,42,10.7),(10,46,14.6),(-8,40,13.1),(-23,34,9.9),(-39,35,11.6),(-55,47,13.4),(-58,61,10.9),(-45,71,9.2),(-23,74,11.5),(-3,84,13.2)])
spur=path([(51,-9,9.5),(52,-21,8.2),(58,-32,10.5),(63,-42,12.8),(73,-52,14)])
def nearest(x,y,points):
 shape=x.shape
 dist=np.full(shape,1e9);along=dist.copy();cross=dist.copy();z=dist.copy()
 length=0
 for (a,b,h),(c,d,f) in zip(points[:-1],points[1:]):
  dx=c-a;dy=d-b;l=hypot(dx,dy)
  if x.ndim==2:
   i,j=np.searchsorted(x[0],[min(a,c)-23,max(a,c)+23]);k,m=np.searchsorted(y[:,0],[min(b,d)-23,max(b,d)+23]);idx=np.s_[k:m,i:j]
  else:idx=np.s_[:]
  u=x[idx]-a;v=y[idx]-b;t=np.clip((u*dx+v*dy)/(l*l),0,1);ds=(u-t*dx)**2+(v-t*dy)**2
  mask=ds<dist[idx]
  for w,r in zip([dist,along,cross,z],[ds,length+t*l,(v*dx-u*dy)/l,h+t*(f-h)]):np.copyto(w[idx],r,where=mask)
  length+=l
 return np.sqrt(dist),along,cross,z
step=.5
g=np.arange(-108,108.01,step);x,y=np.meshgrid(g,g)
S=np.sin;C=np.cos
def bump(a,b,w,h):return np.exp(-((x-a)/w)**2-((y-b)/h)**2)
def mix(a,b,t):return a+(b-a)*t
def noise(x,y):return .46*S(.45*x+.33*y)+.32*S(.33*x-.76*y)+.22*S(.93*x+.29*y)
N=noise(x,y);M=noise(x*.23,y*.23);Q=noise(x*3,y*3)
shore=-76+4*S(x*.10)+2*C(x*.19)+N*.7
D,A,T,R=nearest(x,y,main)
E,B,U,K=nearest(x,y,spur)
# Wind-rolled dunes on a low coastal shelf.
z=10.42+1.43*S(.114*x+.045*y)+1.55*C(y*.127-.039*x)+1.19*M+.135*N+.031*Q
for a,b,w,h,l in [(-75,7,15,21,4.9),(-89,54,15,18,3),(-56,-33,18,15,3),(-22,18,15,14,-2),(1,20,20,15,6.8),(36,22,13,12,1.92),(73,37,14,15,7),(46,73,21,18,4),(0,65,18,11,-2.8),(-45,62,13,15,1.6),(71,-15,15,13,3.6),(32,-42,18,17,1.7)]:
 z+=bump(a,b,w,h)*l
for a,b,w,h,l in [(-44,-6,9,11,2.15),(-52,19,12,8,2.16),(-24,19,13,11,-1.21),(-60,-19,12,13,-2.13),(31,60,9,13,2.8),(68,15,14,12,-2.33),(3,68,11,8,2.5)]:
 z+=bump(a,b,w,h)*l
beach=(y-shore)*.134+.13*N+.029*Q+.23*M
z=mix(beach,z,smooth(-66,-25,y+M*3+S(x*.14)*5+11*bump(-75,-54,14,16)))
# Irregular coves alternate with headlands. Ease the northwest shore down to sand.
rim=(abs(x)**4.8+abs(y*.96)**4.8)**(1/4.8)+2.45*M+.39*N+3*S(x*.077+y*.097)+2.3*C(y*.21)
rim+=10*bump(-90,-22,15,20)+9*bump(83,10,17,16)+7*bump(30,85,23,18)
z=mix(z,-4.8+M*.8,smooth(90,97,rim)*.68+.32*smooth(60,92,rim))
# A sand bar on each side runs down to water level
z=mix(z,(94-rim)*.29,smooth(58,82,rim)*smooth(.62,1.06,S(.077*x-.04*y))*smooth(-63,-36,y))
L=np.hypot(x-74,y+54)
z=mix(z,14+M+.12*N,smooth(24,10,L+.3*N))
z=mix(z,K+.064*N,smooth(14,2.35,E))
z=mix(z,14,smooth(11,8,L))
z=mix(z,R+.045*N+.012*Q,smooth(17+1.8*M,4.3,D))
pad=np.maximum(abs(x-30)-12,abs(y-1)-8)
z=mix(z,11.25,smooth(11,0,pad))
# gorge
stream=1.5+1.6*S((y+22)*.128)+1.8*S((y+22)*.055)
w=abs(x-stream)+N*.98+M
w+=np.maximum(0,y-3)**2*.073
w-=2.4*bump(0,0,20,12)+smooth(-46,-70,y)*5
z=mix(-2+.25*N,z,smooth(5.7,13.2,w))
# carve cascade spillway
z=mix(z,15.42+M*.36,smooth(10,4,abs(x-1))*smooth(8,13,y)*smooth(32,21,y))
pool_dist=np.hypot((x-1+.42*C(.63*y))/6.95,(y-18.25)/6.7)+.044*N
z=mix(z,16.33+.15*N,smooth(1.56,1.04,pool_dist)*smooth(11,15,y))
z=mix(z,14.9,smooth(1.09,.86,pool_dist)*smooth(10,13,y))
z=mix(z,14.87,smooth(6.7,4.9,abs(x-1))*smooth(10,12,y)*smooth(18,15,y))
# west kicker and receiving bank
J=abs(y+44)
take=5.9+.118*(x+36)+.0031*(x+36)**2
land=7.5+.063*(x-14)+1.18*S((x-14)*.125)
z=mix(z,take+.038*N,smooth(11,4,J)*smooth(-38,-32,x)*smooth(-3,-8.5,x)*smooth(1.7,6.4,D))
z=mix(z,land+.055*N,smooth(12,4,J)*smooth(7,13,x)*smooth(52,33,x))
runout=path([(20,-44,8.69),(31,-44,9.62),(40,-41,8.98),(45,-32,7.9),(45,-22,8.28),(43,-15,9.32)])
F,_,_,FR=nearest(x,y,runout)
z=mix(z,FR+.082*N,smooth(9.5,3.55,F)*smooth(1.78,5.39,E)*smooth(20,27,x)*smooth(1.8,5.8,D))
# A pair of broad transverse folds cuts across the S-bends. Rounded shoulders blend into the neighbouring hills.
def profile(points):
 # cubic Hermite with deliberately asymmetric upwind and lee faces
 out=np.zeros_like(y)
 for (a,h,m),(b,k,n) in zip(points,points[1:]):
  t=np.clip((y-a)/(b-a),0,1)
  out+=t*(1-t)*((1-t)*m-t*n)*(b-a)+(k-h)*t*t*(3-2*t)
 return points[0][1]+out
for a,controls,width in [
 (-31,[(-37,8,0),(-23,9.6,-.06),(-18,9.43,0),(-7,12.07,.32),(-4.5,12.51,0),(9,8.15,0),(21,9.8,.22),(33,10.6,0)],20),
 (-25,[(33,10,-.06),(41,10.1,.05),(48,11.85,.31),(50.5,12.27,0),(61,9.1,0),(74,11.35,.10)],17)]:
 z=mix(z,profile(controls)+.052*N+.016*Q+(.35+.48*S(y*.23))*S((x-a)*.205),smooth(width,2,abs(x-a)+1.26*S(.24*y))*smooth(controls[0][0],controls[0][0]+9,y)*smooth(controls[-1][0],controls[-1][0]-9,y)*smooth(3.9,10,D))
z=np.where(pad<=0,11.25,z)
huts=[(0,-57,-61,.43,1),(2,-64,-55,.63,.86),(1,-57,-70,-.22,.7),(2,38,-56,-.9,.78),(0,48,-56,.12,.77),(0,-73,38,.17,1.05),(2,63,57,-1,1),(0,-18,86,2.6,.91)]
for i,a,v,t,r in huts:
 z=mix(z,z[int(2*v+216),int(2*a+216)],smooth(9*r,4.6*r,np.hypot(x-a,y-v))*smooth(4.28,5.38,D)*smooth(3.34,5.7,F)*smooth(3.4,5,E))
# Make the margins meet the sea before the end of the grid.
z=mix(z,-5+.42*M,smooth(99,107,np.maximum(abs(x),abs(y))))
H=z
def at(field,a,b):
 i=min(len(g)-1.001,max(0.,(a+108)*2));j=min(len(g)-1.001,max(0.,(b+108)*2));u,v=int(i),int(j)
 return float(mix(mix(field[v,u],field[v,u+1],i-u),mix(field[v+1,u],field[v+1,u+1],i-u),j-v))
def height(a,b):return at(H,a,b)
grad=np.hypot(*np.gradient(H,step))
if __name__=='__main__':
 print(H.min(),H.max())
 for arr in [main,spur]:
  print('path', np.linalg.norm(np.diff(arr[:,:2],axis=0),axis=1).sum())
  print('slope',max(abs(np.diff(arr[:,2])/np.linalg.norm(np.diff(arr[:,:2],axis=0),axis=1))))
 for a in range(-36,46,2):print(a,round(height(a,-44),2))
 for b in range(0,26):print('falls',b,round(height(1,b),2))
