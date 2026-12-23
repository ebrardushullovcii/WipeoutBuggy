"""Let a simple car drive off from many random spots in random directions, flat out, and see what stops it.

  python source/roam.py work/collision-old.npz work/collision-new.npz

Both maps get the same spots and headings. Each file holds the solid triangles exactly as the game collides
with them, plus the ground (source/solids.py writes it). The car has the game's hull, speeds and hill climbing:
it follows the ground, flies off crests, lands, slides along anything it clips and stops when a hit takes more
than half its speed. Needs numpy, scipy and numba."""
import sys,json,time,numpy as np
from numba import njit
from math import sqrt,hypot,floor
CELL=1.
def load(path):
 z=np.load(path,allow_pickle=False);T=z['tri'].astype('f8');gx,gy,H=z['gx'],z['gy'],z['H'].astype('f8')
 lo=np.array([gx[0],gy[0]]);n=np.round((np.array([gx[-1],gy[-1]])-lo)/.5).astype(int)+1
 ax,ay=lo[0]+np.arange(n[0])*.5,lo[1]+np.arange(n[1])*.5
 i=np.clip(np.searchsorted(gx,ax,'right')-1,0,len(gx)-2);j=np.clip(np.searchsorted(gy,ay,'right')-1,0,len(gy)-2)
 u=((ax-gx[i])/(gx[i+1]-gx[i]))[None];v=((ay-gy[j])/(gy[j+1]-gy[j]))[:,None]
 G=(H[np.ix_(j,i)]*(1-u)+H[np.ix_(j,i+1)]*u)*(1-v)+(H[np.ix_(j+1,i)]*(1-u)+H[np.ix_(j+1,i+1)]*u)*v
 N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(N,axis=1);ok=l>1e-9;T,N,ids=T[ok],N[ok]/l[ok,None],z['id'][ok]
 m=np.maximum(1,np.ceil((np.array([gx[-1],gy[-1]])-lo)/CELL).astype(int));a=np.clip(((T[:,:,:2].min(1)-lo)//CELL).astype(int),0,m-1);b=np.clip(((T[:,:,:2].max(1)-lo)//CELL).astype(int),0,m-1)
 start,items=bucket(a,b,m[0],m[1])
 return dict(T=T,N=N,id=ids,names=[str(s) for s in z['names']],G=G,lo=lo,start=start,items=items,m=m,ax=ax,ay=ay,soft=z['soft'].astype('f8') if 'soft' in z else np.ones((1,1)),water=float(z['water']) if 'water' in z else .02)
@njit(cache=True)
def bucket(a,b,mx,my):
 c=np.zeros(mx*my+1,np.int64)
 for t in range(len(a)):
  for j in range(a[t,1],b[t,1]+1):
   for i in range(a[t,0],b[t,0]+1):c[j*mx+i+1]+=1
 c=np.cumsum(c);out=np.empty(c[-1],np.int32);p=c[:-1].copy()
 for t in range(len(a)):
  for j in range(a[t,1],b[t,1]+1):
   for i in range(a[t,0],b[t,0]+1):k=j*mx+i;out[p[k]]=t;p[k]+=1
 return c,out
@njit(cache=True)
def ground(G,lo,x,y):
 u=(x-lo[0])*2;v=(y-lo[1])*2;i=min(max(int(u),0),G.shape[1]-2);j=min(max(int(v),0),G.shape[0]-2);u-=i;v-=j
 return (G[j,i]*(1-u)+G[j,i+1]*u)*(1-v)+(G[j+1,i]*(1-u)+G[j+1,i+1]*u)*v
@njit(cache=True)
def ray(T,start,items,m,lo,o,d,L):
 """Nearest hit along d within L metres: distance and triangle."""
 best=L;hit=-1
 x0=min(o[0],o[0]+d[0]*L);x1=max(o[0],o[0]+d[0]*L);y0=min(o[1],o[1]+d[1]*L);y1=max(o[1],o[1]+d[1]*L)
 for j in range(max(0,int((y0-lo[1])//CELL)),min(m[1]-1,int((y1-lo[1])//CELL))+1):
  for i in range(max(0,int((x0-lo[0])//CELL)),min(m[0]-1,int((x1-lo[0])//CELL))+1):
   k=j*m[0]+i
   for q in range(start[k],start[k+1]):
    t=items[q];ax,ay,az=T[t,0];e1x=T[t,1,0]-ax;e1y=T[t,1,1]-ay;e1z=T[t,1,2]-az;e2x=T[t,2,0]-ax;e2y=T[t,2,1]-ay;e2z=T[t,2,2]-az
    px=d[1]*e2z-d[2]*e2y;py=d[2]*e2x-d[0]*e2z;pz=d[0]*e2y-d[1]*e2x;det=e1x*px+e1y*py+e1z*pz
    if abs(det)<1e-12:continue
    sx=o[0]-ax;sy=o[1]-ay;sz=o[2]-az;u=(sx*px+sy*py+sz*pz)/det
    if u<-1e-9 or u>1+1e-9:continue
    qx=sy*e1z-sz*e1y;qy=sz*e1x-sx*e1z;qz=sx*e1y-sy*e1x;v=(d[0]*qx+d[1]*qy+d[2]*qz)/det
    if v<-1e-9 or u+v>1+1e-9:continue
    s=(e2x*qx+e2y*qy+e2z*qz)/det
    if 0<=s<best:best=s;hit=t
 return best,hit
@njit(cache=True)
def floor_at(T,N,start,items,m,lo,G,x,y,z):
 """Highest surface a wheel can stand on that is no more than 0.9 m above z."""
 h=ground(G,lo,x,y);top=z+.9;tri=-1
 if h>top:top=h+.05
 s,t=ray(T,start,items,m,lo,np.array([x,y,top]),np.array([0.,0.,-1.]),top-h)
 if t>=0 and abs(N[t,2])>.28:return top-s,t
 return h,-1
@njit(cache=True)
def drive(T,N,ids,start,items,m,lo,G,x,y,a,speed,limit,trace,path=np.zeros((0,2)),power=13.,first=-1.,soft=np.ones((1,1)),water=.02,kink=.45,above=-99.):
 """Returns why it ended (0 time, 1 sea, 2 stopped, 3 map edge, 4 end of the path), distance, time in the air, hits, x, y, what, longest jump, last step, jumps over 6 m.
 above: start on the surface at this height, such as a roof, instead of on the ground."""
 dt=1/60.;c,s=np.cos(a),np.sin(a);v=speed if first<0 else first;leg=0;z,_=floor_at(T,N,start,items,m,lo,G,x,y,max(ground(G,lo,x,y),above));vz=0.;air=False
 dist=0.;fly=0.;bumps=0;hops=0;leap=0.;x0=y0=0.;what=-1;lat=np.array([-.95,0.,.95]);k=0
 d=np.zeros(3);o=np.zeros(3);tall=np.array([.62,1.,1.7]);n=np.zeros(3);wet=0.
 for step in range(int(limit*60)):
  if trace.shape[0]>step:trace[step,0]=x;trace[step,1]=y;trace[step,2]=z;trace[step,3]=v;k=step
  if len(path):                                       # steer for the point 9 m further along the path
   while leg<len(path)-1 and hypot(path[leg,0]-x,path[leg,1]-y)<9:leg+=1
   if leg==len(path)-1 and hypot(path[leg,0]-x,path[leg,1]-y)<5:return 4,dist,fly,bumps,x,y,-1,leap,k,hops
   if not air:
    gx_=path[leg,0]-x;gy_=path[leg,1]-y;l=hypot(gx_,gy_)+1e-9;turn=np.arctan2(c*gy_-s*gx_,c*gx_+s*gy_);most=min(2.2,24./max(v,4.))*dt;turn=min(max(turn,-most),most)
    cc=c*np.cos(turn)-s*np.sin(turn);s=c*np.sin(turn)+s*np.cos(turn);c=cc
  # Front and rear axle: the slope under the car
  f=0.;r=0.
  for q in (-.95,.95):
   f+=.5*floor_at(T,N,start,items,m,lo,G,x+c*1.05-s*q,y+s*1.05+c*q,z)[0];r+=.5*floor_at(T,N,start,items,m,lo,G,x-c*1.05-s*q,y-s*1.05+c*q,z)[0]
  base=max(.5*(f+r),floor_at(T,N,start,items,m,lo,G,x,y,z)[0]-.35)
  slope=(max(f,z-.6)-max(r,z-.6))/2.1                # a wheel hanging over an edge doesn't tilt the car
  if air:
   vz-=9.81*dt;z+=vz*dt;fly+=dt
   if z<=base:
    run=vz-v*slope                                  # speed into the ground, soaked up by the springs
    v=max(v+run*slope/(1+slope*slope)*.35,0.);z=base;vz=v*slope;air=False;leap=max(leap,hypot(x-x0,y-y0));hops+=hypot(x-x0,y-y0)>6.
  else:
   fall=z+vz*dt-4.905*dt*dt
   if base<fall:                                    # the ground drops away faster than the car falls
    z=fall;vz-=9.81*dt
    if z>base+.2:air=True;x0,y0=x,y
   else:
    z=base;up_=vz;vz+=(v*slope-vz)*.45;v=max(v-kink*max(0.,vz-up_-.5),0.)
    if vz>up_:v=sqrt(max(v*v-(vz*abs(vz)-up_*abs(up_)),0.)) if vz>0 else v      # climbing speed is taken from forward speed
   if not air:
    m1=1.                                           # slow sand, on maps that have it
    if soft.shape[0]>1:m1=soft[min(max(int((y-lo[1])*2+.5),0),soft.shape[0]-1),min(max(int((x-lo[0])*2+.5),0),soft.shape[1]-1)]
    top=speed*m1;pull=power*m1*min(max((1-v/top)*2.4,0.),1.)-9.81*slope/sqrt(1+slope*slope)*.4
    if v>top:pull-=min((v-top)*.9,7.)
    v=max(v+pull*dt,0.)
   wet=water-ground(G,lo,x,y) if z<water+.3 else 0.
   if wet>.25:v-=v*min((wet-.25)*2.,1.6)*dt
   if wet>1.1:return 1,dist,fly,bumps,x,y,-1,leap,k,hops
  if z<water-1.5:return 1,dist,fly,bumps,x,y,-1,leap,k,hops
  # Body against walls, along the way it moves
  p=vz/max(v,1.) if air else slope;l=sqrt(1+p*p);d[0]=c/l;d[1]=s/l;d[2]=p/l;reach=1.62+v*dt;near=reach;who=-9
  for h in tall:
   for q in lat:
    if h>1.5 and q!=0:q*=.6
    o[0]=x-s*q;o[1]=y+c*q;o[2]=z+h
    t,j=ray(T,start,items,m,lo,o,d,reach)
    if j>=0 and t<near and abs(N[j,2])<.64:near=t;who=ids[j];n[0]=N[j,0];n[1]=N[j,1]
  g0=ground(G,lo,x+c*1.6,y+s*1.6);g1=ground(G,lo,x+c*2.6,y+s*2.6)
  if g1-g0>1.2 and g1-z>1.5:
   e=.5;n[0]=ground(G,lo,x+c*2.1-e,y+s*2.1)-ground(G,lo,x+c*2.1+e,y+s*2.1);n[1]=ground(G,lo,x+c*2.1,y+s*2.1-e)-ground(G,lo,x+c*2.1,y+s*2.1+e);who=-1
  if who>-9:
   l=hypot(n[0],n[1])+1e-9;nx=n[0]/l;ny=n[1]/l;into=c*nx+s*ny
   if into>0:nx=-nx;ny=-ny;into=-into
   what=who;tx=c-into*nx;ty=s-into*ny;keep=hypot(tx,ty)
   if keep<.5 or (v<4. and first<0):return 2,dist,fly,bumps,x,y,what,leap,k,hops          # head on: it lost more than half its speed
   bumps+=1;v*=keep;tx+=nx*.12;ty+=ny*.12;l=hypot(tx,ty);c=tx/l;s=ty/l   # clipped: slide along it
   x+=nx*.08;y+=ny*.08
  x+=c*v*dt;y+=s*v*dt;dist+=v*dt
  if v<2.5 and not air and step>(60 if first<0 else 200):return 2,dist,fly,bumps,x,y,-1,leap,k,hops
  if x<lo[0]+6 or y<lo[1]+6 or x>lo[0]+G.shape[1]*.5-6.5 or y>lo[1]+G.shape[0]*.5-6.5:return 3,dist,fly,bumps,x,y,-1,leap,k,hops
 return 0,dist,fly,bumps,x,y,-1,leap,k,hops
@njit(cache=True)
def batch(T,N,ids,start,items,m,lo,G,S,speed,limit,soft=np.ones((1,1)),water=.02):
 out=np.zeros((len(S),10));tr=np.zeros((0,4))
 for i in range(len(S)):
  r=drive(T,N,ids,start,items,m,lo,G,S[i,0],S[i,1],S[i,2],speed,limit,tr,np.zeros((0,2)),13.,-1.,soft,water)
  out[i,0],out[i,1],out[i,2],out[i,3],out[i,4],out[i,5],out[i,6],out[i,7],out[i,8],out[i,9]=r
 return out
def args(w):return w['T'],w['N'],w['id'],w['start'],w['items'],w['m'],w['lo'],w['G']
@njit(cache=True)
def clear(T,N,ids,start,items,m,lo,G,S):
 """Is there room for the car to stand here with nothing within 2.5 m?"""
 ok=np.ones(len(S),np.bool_)
 for i in range(len(S)):
  z=ground(G,lo,S[i,0],S[i,1])
  if ray(T,start,items,m,lo,np.array([S[i,0],S[i,1],z+30]),np.array([0.,0.,-1.]),29.5)[1]>=0:ok[i]=False;continue
  for k in range(16):
   a=k*np.pi/8
   if ray(T,start,items,m,lo,np.array([S[i,0],S[i,1],z+.8]),np.array([np.cos(a),np.sin(a),0.]),2.5)[1]>=0:ok[i]=False;break
 return ok
def starts(maps,n,seed=5):
 """Dry, gentle spots that are open on every map."""
 r=np.random.default_rng(seed);S=np.c_[r.uniform(-230,235,n*8),r.uniform(-80,295,n*8),r.uniform(0,2*np.pi,n*8)];ok=np.ones(len(S),bool)
 for w in maps:
  gy,gx=np.gradient(w['G'],.5);i=np.round((S[:,0]-w['lo'][0])*2).astype(int);j=np.round((S[:,1]-w['lo'][1])*2).astype(int)
  ok&=(w['G'][j,i]>.3)&(np.hypot(gx[j,i],gy[j,i])<.4)
 S=S[ok]
 for w in maps:S=S[clear(*args(w),S)]
 return S[:n]
def kind(n):return n.split(' ')[0].split('_')[0] if n.startswith(('Coconut','Calamansi','Palm','Citrus','Tuff','Boathouse','Bend','Drum')) else n
def report(name,w,S,speed,limit=25):
 r=batch(*args(w),S,speed,limit,w['soft'],w['water']);why,d=r[:,0],r[:,1];stop=why==2;km=d.sum()/1000
 names=[kind(w['names'][int(i)]) if i>=0 else 'steep ground' for i in r[stop,6]];top={}
 for q in names:top[q]=top.get(q,0)+1
 order=np.argsort(d);at=np.cumsum(stop[order]/(len(d)-np.arange(len(d))));S50=np.exp(-at);half=d[order][np.searchsorted(-S50,-.5)] if S50[-1]<.5 else None
 o=dict(map=name,kmh=round(speed*3.6),drives=len(d),stopped_pct=round(100*stop.mean(),1),stops_per_km=round(stop.sum()/km,2),metres_between_stops=round(1000*km/max(1,stop.sum())),
  half_stopped_by_m=None if half is None else round(float(half)),clean_100m_pct=round(100*(1-(stop&(d<100)).mean()),1),clean_200m_pct=round(100*(1-(stop&(d<200)).mean()),1),bumps_per_km=round(r[:,3].sum()/km,2),air_pct=round(100*r[:,2].sum()/(d.sum()/speed),1),jumps_over_12m_per_km=round((r[:,7]>12).sum()/km,2),what=dict(sorted(top.items(),key=lambda t:-t[1])[:14]))
 return o,r
if __name__=='__main__':
 t=time.time();paths=[a for a in sys.argv[1:] if a.endswith('.npz')];maps=[load(p) for p in paths];S=starts(maps,4000);res=[]
 speeds=[float(a) for a in sys.argv[1:] if not a.endswith('.npz')] or [16.7,21.,26.4]
 for v in speeds:
  for p,w in zip(paths,maps):
   o,r=report(p.split('collision-')[-1][:-4],w,S,v);res.append(o);print(json.dumps(o,ensure_ascii=False));np.save(p.replace('collision','roam').replace('.npz','-%d.npy'%round(v)),np.c_[S,r])
 json.dump(res,open('work/roam-%s.json'%'-'.join('%d'%round(v) for v in speeds),'w'),indent=1,ensure_ascii=False);print('seconds',round(time.time()-t))
