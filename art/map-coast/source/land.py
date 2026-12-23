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
z=mix(-.18+.024*N,z,smooth(6.0,13.2,w))
# carve cascade spillway
z=mix(z,15.42+M*.36,smooth(10,4,abs(x-1))*smooth(8,13,y)*smooth(32,21,y))
pool_dist=np.hypot((x-1+.42*C(.63*y))/6.95,(y-18.25)/6.7)+.044*N
z=mix(z,16.33+.15*N,smooth(1.56,1.04,pool_dist)*smooth(11,15,y))
z=mix(z,15.73,smooth(1.09,.86,pool_dist)*smooth(10,13,y))
z=mix(z,15.72,smooth(6.7,4.9,abs(x-1))*smooth(10,12,y)*smooth(18,15,y))
# Longitudinal sections with continuous slopes, the same grid as the meadow.
def profile(points,t0=y):
 out=np.zeros_like(t0)
 for (a,h,m),(b,k,n) in zip(points,points[1:]):
  t=np.clip((t0-a)/(b-a),0,1)
  out+=t*(1-t)*((1-t)*m-t*n)*(b-a)+(k-h)*t*t*(3-2*t)
 return points[0][1]+out
J=abs(y+44)
take=profile([(-41,5.86,.1),(-32,6.6,.06),(-26,6.85,.11),(-17,9.75,.51),(-9,14.02,.55),(-7.5,14.45,0)],x)
land=profile([(8,10.6,0),(15,10.55,-.05),(35,7.55,-.12),(43,7.35,.06),(52,8.7,.16)],x)
z=mix(z,take+.026*N,smooth(15,4.55,J+.44*M)*smooth(-40,-31,x)*smooth(-4.4,-7.5,x)*smooth(2.7,7,D))
runout=path([(24,-44,9.35),(35,-44,7.55),(42,-42,7.39),(46,-33,7.93),(45,-22,8.28),(43,-15,9.32)])
F,_,_,FR=nearest(x,y,runout)
z=mix(z,FR+.063*N,smooth(9.5,3.75,F)*smooth(1.78,5.39,E)*smooth(20,27,x)*smooth(1.8,5.8,D))
z=mix(z,land+.032*N,smooth(12,5.2,J+.4*M)*smooth(5.8,12.5,x)*smooth(48,38,x))
# Three scalloped crests, spaced to allow the suspension to load before the next one.
waves=[(-32,10,0),(-21,8.45,0)]
for j in range(3):
 lip=-12+j*18
 level=10.8+j*.42-(.21 if j==2 else 0)
 waves.extend([(lip-4,level-1.34,.31),(lip,level,.345),(lip+1.4,level+.26,0)])
 if j<2:waves.append((lip+9,level-2.29,0))
waves.extend([(30,10.31,-.08),(40,11,.1)])
north=[(32,10,0),(39,9.91,-.02),(44,10.31,.335),(49,12.41,.47),(50.5,12.82,0),(60.5,9.51,.03),(69,11.11,.09),(76,11.73,.1)]
for a,controls,width in [(-31,waves,17),(-25,north,16)]:
 z=mix(z,profile(controls)+.019*N+(.29+.39*S(y*.23))*S((x-a)*.176)*smooth(2.5,9,abs(x-a)),smooth(width,4.65,abs(x-a)+.86*S(.24*y))*smooth(controls[0][0],controls[0][0]+8,y)*smooth(controls[-1][0],controls[-1][0]-7,y)*smooth(2.1,7,D))
# Silt fans at the falls, below the bridge and either side of the estuary.
# Roll both ends level. Paths are defined from the shallows towards dry ground.
exits=[('Falls west',-3,-3,-31,-3,8.51),('Bridge east',4,-32,37,-32,8.96),
       ('Beach west',-6,-62,-29,-62,2.17),('Beach east',7,-62,28,-62,1.75)]
fan=np.zeros_like(x);marks=fan.copy()
for label,a,b,c,d,h in exits:
 sign=np.sign(c-a);t=(x-a)*sign;l=abs(c-a);offset=abs(y-b)
 m=(h+.18)/(l-5)
 ramp=profile([(0,-.18,0),(5,-.18+2.5*m,m),(l-5,h-2.5*m,m),(l,h,0)],t)
 end=1 if b==-3 else 8
 wt=smooth(-5,0,t)*smooth(l+end,l-5,t)*smooth(10.4 if b!=-32 else 6.55,3.9,offset+.25*N)
 if b==-32:wt*=smooth(4.1,5.95,D)
 if b==-3:
  wt*=smooth(4.5,7.8,D)*smooth(9,3.2,offset+smooth(18,27,t)*2.1)
  # Let the roller valley itself become the high end of the ramp.
  ramp+=(profile(waves)-h)*smooth(12,26,t)
 z=mix(z,ramp+.018*N,wt)
 fan=np.maximum(fan,wt)
 marks=np.maximum(marks,wt*smooth(4.5,2,offset+.41*N)*smooth(l+2,l-5,t))
# A level ford under a single clear bridge span. Keep a broad turning circle beneath the falls.
channel=smooth(7.5,4.7,abs(x-1.4+.58*S(y*.19)))*smooth(7,3,y)*smooth(-78,-67,y)
channel*=1-fan
z=mix(z,-.18+.023*N,channel)
z=np.where(pad<=0,11.25,z)
huts=[(0,-57,-61,.43,1),(2,-64,-55,.63,.86),(1,-57,-70,-.22,.7),(2,38,-56,-.9,.78),(0,48,-56,.12,.77),(0,-73,38,.17,1.05),(2,63,57,-1,1),(0,-18,86,2.6,.91)]
for i,a,v,t,r in huts:
 z=mix(z,z[int(2*v+216),int(2*a+216)],smooth(9*r,4.6*r,np.hypot(x-a,y-v))*smooth(4.28,5.38,D)*smooth(3.34,5.7,F)*smooth(3.4,5,E))
# Round the coastal approaches. Cut back the top of each bluff and spread its
# foot out onto a shallow sand apron. Keep the light and the exit gate high.
outer=np.maximum(abs(x),abs(y))
coast=smooth(57,85,outer)*smooth(-72,-48,y)*smooth(9,23,L)*smooth(4.9,14,D)
# Diffuse only along the rim, then carry the apron past the new beach line.
shoal=np.maximum(z,-.23+.032*M)
for _ in range(205):
 shoal=.25*(np.roll(shoal,1,0)+np.roll(shoal,-1,0)+np.roll(shoal,1,1)+np.roll(shoal,-1,1))
z=mix(z,shoal-.29,coast)
z=mix(z,-.235+.032*M,smooth(96,103,outer))
z=np.maximum(z,-.235+.032*M)
# Submerged margin. Tide shading is independent of the driveable shelf.
z=mix(z,-4.8+.28*M,smooth(103,108,outer))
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
