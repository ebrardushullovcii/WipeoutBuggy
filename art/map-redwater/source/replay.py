"""Planar rejection, height sampling, wheelbase takeoffs and a connected-space test.
Run with Python, NumPy and SciPy after building the terrain.
"""
from land import *
from scipy.ndimage import label,distance_transform_edt
from scipy.spatial import cKDTree
from collections import Counter
def grid(x,y):return np.rint(y+198).astype(int),np.rint(x+282).astype(int)
def field(a,x,y):
 # Bilinear sampling, including at the lip of the hill.
 return map_coordinates(a,[y+198,x+282],order=1,mode='nearest')
# 2.5 by 4.5 m, rotate inside a circumscribed circle during the reachability test.
def footprint(u,v,pad=0,opened=False):
 clear=np.full_like(u,999.,dtype=float)
 for name,x,y,w,h,t,z in barriers():
  if opened and name.startswith('LOCK'):continue
  c,s=cos(radians(t)),sin(radians(t))
  a=abs((u-x)*c+(v-y)*s)-w/2;b=abs((v-y)*c-(u-x)*s)-h/2
  clear=np.minimum(clear,np.hypot(np.maximum(0,a),np.maximum(0,b))-pad)
 return clear
clear=footprint(X,Y)
limits=(abs(X)<276)&(Y>-192)&(Y<218)
slope=np.hypot(*np.gradient(Z))
def flood(opened=False):
 walls=footprint(X,Y,2.58,opened)
 free=limits&(walls>.01)&(slope<.62)
 groups,count=label(free)
 reached=groups==groups[grid(0,-44)]
 print('islands',count,'detached cells',int((free&~reached).sum()),'of',int(free.sum()))
 return reached, int((free&~reached).sum())
reached,detached=flood()
def check(q,key):
 q=np.array(q); bad=q[~reached[grid(*q[:,:2].T)]]
 if len(bad):print('missed',key,len(bad),bad[0],bad[-1])
 return len(bad)
fails=0
for i,q in enumerate(paths+[mine,river,np.array([(0,y) for y in range(-54,58)])]):
 fails+=check(q,'route '+str(i+1))
fails+=check([(x,y) for _,x,y,*_ in sites],'square')
fails+=check([(g.x,g.y) for g in groups],'group')
fails+=check([(x,y) for i,(n,x,y,z) in enumerate(loot) if i not in (2,3,11)],'ground loot')
fails+=check([(x,y) for x,y,t in resets],'reset')
fails+=check([(x-20,y) for x,y,h in lips]+[cannon,catch],'approach')
assert flood(True)[0][grid(258,14)]
for k,(_,x,y,_,g) in enumerate(sites):
 for _,u,v,_,j in sites[:k]:assert hypot(x-u,y-v)>=(17.99 if g and g==j else 23.99)
 for angle in np.arange(4)*pi/2+pi/4+sites[k][3]:
  assert abs(height(x+5.657*cos(angle),y+5.657*sin(angle))-height(x,y))<.02
print('Connectivity failures',fails)
def jumps():
 # Follow the front-axle path across the descending roof line, re-launching
 # horizontally from flat roofs. Ignore the 35 mm non-blocking colour skins.
 rows=[]
 for speed in [60,75,95]:
  x,y,h=lips[0]
  pos=x;z=float(height(x,y));m=launch(x,y);v=speed/3.6
  result=[];gaps=[]
  for a,b,w,d,roof in town:
   begin=a-w/2;end=a+w/2
   def arc(l):return z+m*l-4.905*l*l*(1+m*m)/v**2
   gap=arc(begin-pos)-roof
   gaps.append(round(gap,2))
   impact=v*v/(9.81*(1+m*m))*(m+sqrt(m*m+19.62*(1+m*m)*(z-roof)/v**2))
   if pos+impact<=end:
    result.append(round(pos+impact,2));pos=end;z=roof;m=0
   else:result.append(None)
  x,y,_=lips[1];u=np.arange(1,70,.1)
  t=flight(x,y,speed,u)-height(x+u,y)
  touch=u[t<=0][0]
  rows.append(dict(speed=speed,roof_clearance_m=gaps,roof_touchdown_x=result,south_range_m=round(float(touch),1),south_prize_delta_m=round(float(flight(x,y,speed,31)+.82-loot[-1][3]),2)))
  print(rows[-1])
 return rows
rows=jumps()
def drive(q,km):
 xy=q[:,:2];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
 a=np.arange(0,s[-1],km/3.6/60)
 u,v=[np.interp(a,s,k) for k in xy.T]
 blocked=(field(clear,u,v)<2.58)|(field(slope,u,v)>.62)
 return int(blocked.any())
lines={str(v):[drive(q,v) for q in paths+[mine,river]] for v in (60,75,95)}
print('line stops',lines)
assert not any(sum(q) for q in lines.values()) and not fails and not detached
assert min(g for row in rows for g in row['roof_clearance_m'])>0
assert all(all(t is not None for t in row['roof_touchdown_x']) for row in rows[:2])
assert rows[-1]['south_range_m']>31 and abs(rows[-1]['south_prize_delta_m'])<1
# Check the explicit cannon vector against the highest terrain and all overhead clearance.
x,y=cannon;tx,ty=catch
t=np.linspace(0,6,601);u=x+(tx-x)*t/6
air=height(x,y)+(height(tx,ty)-height(x,y))*t/6+4.905*t*(6-t)
assert np.min(air-height(u,y))>-.001
assert min(air[(abs(u)<14)])>42
velocity=[(tx-x)/6.,0.,round(float((height(tx,ty)-height(x,y))/6+9.81*3),5)]
print('cannon apex',air.max(),'velocity',velocity)
Path('launch.json').write_text(json.dumps(dict(geyser_launch_mps=velocity),indent=2)+'\n')
# The verified export gives material IDs per terrain quad. The stock buggy
# uses 0.87 top speed on sand in DefaultBuggy.ini.
slow=np.load('work/sand.npy')
# Same starts and headings per speed. 60 Hz follow the local surface until
# negative curvature releases the wheels; airborne cars ignore low obstacles.
rng=np.random.default_rng(4407)
iy,ix=np.where(reached&(clear>4.5))
samples=rng.choice(len(iy),4000,False)
u0=ix[samples]-282.;v0=iy[samples]-198.;angle=rng.uniform(0,tau,len(samples))
# Palm-free prototype has only boxes. Cache ceiling and obstacle grids for the replay.
tops=np.zeros_like(Z)
for tag,x,y,w,d,t,z in barriers():
 c,s=cos(radians(t)),sin(radians(t))
 occ=(abs((X-x)*c+(Y-y)*s)<=w/2+1.25)&(abs((Y-y)*c-(X-x)*s)<=d/2+1.25)
 tops[occ]=np.maximum(tops[occ],z)
def roam(km):
 du,dv=np.cos(angle),np.sin(angle);n=len(du);velocity=km/3.6
 end=np.zeros(n,int);dist=np.zeros(n);speed=np.full(n,velocity)
 z=height(u0,v0);vz=np.zeros(n);flying=np.zeros(n,bool)
 for frame in range(1000):
  k=np.flatnonzero(end==0)
  if not len(k):break
  u=u0[k]+du[k]*dist[k];v=v0[k]+dv[k]*dist[k]
  sand_here=slow[np.floor(v+198).astype(int),np.floor(u+282).astype(int)]&~flying[k]
  speed[k]+=np.clip(velocity*np.where(sand_here,.87,1.)-speed[k],-.18,.08)
  step=speed[k]/60;dist[k]+=step
  x=u+du[k]*step;y=v+dv[k]*step
  floor=height(x,y)
  # If wheels crossed the edge above a roof it is a landing, not a wall.
  # Test the nose before advancing to avoid counting the inside as a wedge.
  obstacle=tops[grid(x,y)]
  previous=tops[grid(u,v)]
  rise=(floor-height(u,v))/step
  lift=(z[k]+vz[k]/60-4.905/3600)
  hit=(obstacle>np.maximum(z[k],lift)+.27)&(obstacle>previous+.1)
  floor=np.maximum(floor,obstacle)
  air=lift>floor+.013
  rise=np.where(previous>0,0,rise)
  steep=(rise>.62)&~flying[k]
  vz[k]=np.where(air,vz[k]-9.81/60,rise*speed[k])
  z[k]=np.where(hit|steep,z[k],np.where(air,lift,floor));flying[k]=air
  end[k]=np.select([hit,steep,(abs(x)>=275)|(y<=-191)|(y>=217),dist[k]>=160],[1,2,3,4],0)
 # Fan of reverse and turning manoeuvres from the last safe pose. The direct
 # return path is included, since a hard stop should never become a softlock.
 ids=np.flatnonzero((end==1)|(end==2))
 x=u0[ids]+du[ids]*(dist[ids]-speed[ids]/60);y=v0[ids]+dv[ids]*(dist[ids]-speed[ids]/60)
 out=np.zeros(len(ids),bool)
 for turn in np.linspace(-pi,pi,17):
  th=angle[ids]+turn;d=np.arange(.3,4.1,.3)
  u=x[:,None]+np.cos(th)[:,None]*d;v=y[:,None]+np.sin(th)[:,None]*d
  surf=tops[grid(u,v)]
  # Same obstacle mask on the way out. Count a roof as a way out only
  # when the vehicle is already on it and can leave on its own level.
  out|=((surf<=tops[grid(x,y)][:,None]+.27)&(field(slope,u,v)<.62)).all(axis=1)
 if (~out).any():print('possible wedges',np.c_[x,y][~out][:5])
 return dict(kmh=km,runs=n,solid=int((end==1).sum()),grade=int((end==2).sum()),boundary=int((end==3).sum()),clear_160m=int((end==4).sum()),mean_m=round(float(np.mean(dist)),1),median_m=round(float(np.median(dist)),1),wedges=int((~out).sum()))
if __name__=='__main__':
 results=[roam(v) for v in (60,75,95)]
 assert all(r["wedges"]==0 and sum(r[k] for k in ("solid","grade","boundary","clear_160m"))==r["runs"] for r in results)
 print(results)
 Path('drive-results.json').write_text(json.dumps(dict(random=results,jumps=rows,route_stops=lines,sand_quads=int(slow.sum()),fast_quads=int((~slow).sum()),connected_cells=int(reached.sum()),unreachable_cells=detached,failed_targets=fails),indent=2)+'\n')
