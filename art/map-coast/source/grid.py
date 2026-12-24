"""The walking grid of a map, for surfers who come from all sides: height, what's in the way, and how far it is to the tank.

  python source/grid.py Coast collision.npz roads.json [out.png]        writes data/ground-coast.bin.gz

collision.npz holds the solid shapes the game collides with, as solids.py writes them. roads.json is a map.json with "roads", or the
layout.json of the game's import. One cell per metre. The format is described in data/README.md, the rules are the constants below.

steep.py runs first. If a car can reach ground that's too steep, nothing is written. If all is well, data/ground-checked.json remembers which grid
and which map file passed, and sim/check-data.mjs compares them. So run this last, once the map's .blend is saved and cleaned."""
import sys,os,json,csv,gzip,struct,hashlib;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE];import numpy as np
import roam,steep
from numba import njit
from math import hypot
import heapq
STEP=.84;SMALL=.35        # a neighbour connects if the height step is at most .84 times its distance, or 35 cm
DEEP=.9                   # water people can wade through
TANK=12.                  # everything this close to the tank's middle counts as the tank
HEAD=1.9                  # headroom, and how high something lying on the ground may be to count as ground: kickers, ramps
SIDE=((.17,.23),(-.31,.11))   # where look() measures as well as in the middle of a cell, in metres
STAGES=dict(Coast=[(1,.02)],Redwater=[(1,-50.)],Dam=[(1,20.),(4,15.),(7,10.),(11,5.),(15,-50.)],Ship=[(1,.02)],Corn=[(1,-50.)],Airport=[(1,-50.)],Ski=[(1,-50.)],Moon=[(1,-50.)])      # first wave, height of the water in metres
ART=os.path.join(HERE,'..','..');MAPS=dict(Coast='map-coast/map-coast.blend',Redwater='map-redwater/redwater-look.blend',Dam='map-dam/map-dam.blend',Ship='map-ship/map-ship.blend',Corn='map-corn/map-corn.blend',Airport='map-airport/map-airport.blend',Ski='map-ski/map-ski.blend',Moon='map-moon/moon-look.blend')      # what the game imports
def drivable(name,npz):
 """Stops here if a car can reach ground that's too steep. What's steep on purpose stands in art/map-<name>/source/steep-<name>.json, with the reason."""
 f=os.path.join(ART,os.path.dirname(MAPS[name]),'source','steep-%s.json'%name.lower());f=f if os.path.exists(f) else None;bad=steep.check(npz,f)
 if bad:sys.exit('%s: %d places are too steep to drive on, so no grid was written. art/map-coast/source/drivable.py makes ground drivable.'%(name,bad))
 return [p['name'] for p in json.load(open(f,encoding='utf8'))] if f else []
def remember(name,grid,purpose):
 f=os.path.join(ART,'..','data','ground-checked.json');o=json.load(open(f,encoding='utf8')) if os.path.exists(f) else {};sha=lambda q:hashlib.sha256(open(q,'rb').read()).hexdigest()
 o[name]=dict(grid=sha(grid),map='art/'+MAPS[name],mapFile=sha(os.path.join(ART,MAPS[name])),steepOnPurpose=purpose);open(f,'w',encoding='utf8',newline='\n').write(json.dumps(dict(sorted(o.items())),indent=1)+'\n')
@njit(cache=True)
def look(T,start,items,m,lo,G,nx,ny):
 """In each cell: the ground in the middle, the highest solid thing with its triangle, and the room between the ground and the first solid thing above it. sides: how much of the cell something tall fills."""
 g=np.zeros((ny,nx));top=np.zeros((ny,nx));tri=np.full((ny,nx),-1);room=np.full((ny,nx),99.);full=np.zeros((ny,nx))
 up=np.array([0.,0.,1.]);dn=np.array([0.,0.,-1.])
 for j in range(ny):
  for i in range(nx):
   x=lo[0]+i+.5;y=lo[1]+j+.5;h=roam.ground(G,lo,x,y);g[j,i]=h;top[j,i]=h
   s,t=roam.ray(T,start,items,m,lo,np.array([x,y,h+80.]),dn,80.)
   if t>=0:top[j,i]=h+80.-s;tri[j,i]=t
   s,t=roam.ray(T,start,items,m,lo,np.array([x,y,h+.05]),up,60.)                 # what's buried doesn't count
   if t>=0:room[j,i]=s+.05
   e=np.full(2,-1e9);c=-1;r=99.                                                  # a ray can fall through a gap, like between the planks of the coast's bridge. If both sides of it are equally high, the gap doesn't count
   for k in range(2):
    a,b=SIDE[k];q=roam.ground(G,lo,x+a,y+b);s,t=roam.ray(T,start,items,m,lo,np.array([x+a,y+b,q+80.]),dn,80.)
    if t>=0:
     e[k]=q+80.-s;c=t;s,t=roam.ray(T,start,items,m,lo,np.array([x+a,y+b,q+.05]),up,60.);r=s+.05 if t>=0 else 99.
   if e.min()>top[j,i]+.3 and e.max()-e.min()<.3:top[j,i]=e.max();tri[j,i]=c;room[j,i]=r
   for a in (-.3,.3):
    for b in (-.3,.3):
     q=roam.ground(G,lo,x+a,y+b);s,t=roam.ray(T,start,items,m,lo,np.array([x+a,y+b,q+1.9]),dn,1.85)
     if t>=0 and 1.9-s>.7:full[j,i]+=.25
 return g,top,tri,room,full
@njit(cache=True)
def walls(T,N,start,items,m,lo,H,nx,ny):
 """Cells with an upright wall in them, at knee, hip and chest height. From above a wall has no width, so look() can't see it, and houses would seem open."""
 wall=np.zeros((ny,nx),np.bool_);ways=((-.5,0.,1.,0.),(0.,-.5,0.,1.))
 for j in range(ny):
  for i in range(nx):
   for h in (.6,1.,1.5):
    for a,b,u,v in ways:
     for e in (-.25,.25):
      s,t=roam.ray(T,start,items,m,lo,np.array([lo[0]+i+.5+a+e*v,lo[1]+j+.5+b+e*u,H[j,i]+h]),np.array([u,v,0.]),1.)
      if t>=0 and abs(N[t,2])<.5:wall[j,i]=True
 return wall
@njit(cache=True)
def between(T,start,items,m,lo,H,shut,tank):
 """Steps that go through something solid, from each cell to its neighbours east, north, north-east and north-west. walls() leaves out anything that slopes, because that may be a ramp, so people could still step into the ferries, whose hollow hulls lean outwards."""
 ny,nx=H.shape;W=np.zeros((4,ny,nx),np.bool_)
 for j in range(ny):
  for i in range(nx):
   if shut[j,i]:continue
   for k,(a,b) in enumerate(((0,1),(1,0),(1,1),(1,-1))):
    v=j+a;u=i+b
    if v>=ny or u<0 or u>=nx or shut[v,u] or tank[j,i] or tank[v,u]:continue
    f=hypot(a,b);s=H[v,u]-H[j,i];L=hypot(f,s)
    if abs(s)>max(STEP*f,SMALL):continue
    for h in (.6,1.3):
     if roam.ray(T,start,items,m,lo,np.array([lo[0]+i+.5,lo[1]+j+.5,H[j,i]+h]),np.array([b/L,a/L,s/L]),L)[1]>=0:W[k,j,i]=True
 return W
@njit(cache=True)
def walk(H,shut,wet,seed,W):
 """Metres to the tank along the ground, over the 8 neighbours, without cutting corners or going through something solid (W, from between())."""
 ny,nx=H.shape;D=np.full((ny,nx),np.inf);q=[(0.,0,0)];q.pop()
 for j in range(ny):
  for i in range(nx):
   if seed[j,i]:D[j,i]=0.;heapq.heappush(q,(0.,j,i))
 while q:
  d,j,i=heapq.heappop(q)
  if d>D[j,i]:continue
  for a in (-1,0,1):
   for b in (-1,0,1):
    v=j+a;u=i+b
    if (a==0 and b==0) or v<0 or u<0 or v>=ny or u>=nx or shut[v,u] or wet[v,u]:continue
    if a and b and (shut[j,u] or shut[v,i] or wet[j,u] or wet[v,i]):continue
    f=hypot(a,b);s=abs(H[v,u]-H[j,i])
    if s>max(STEP*f,SMALL):continue
    y,x,p,w=(j,i,a,b) if a>0 or (a==0 and b>0) else (v,u,-a,-b)                 # W has every pair once
    if W[0 if p==0 else 1 if w==0 else 2 if w>0 else 3,y,x]:continue
    e=d+hypot(f,s)
    if e<D[v,u]-1e-6:D[v,u]=e;heapq.heappush(q,(e,v,u))
 return D
def roads_of(f):
 o=json.load(open(f,encoding='utf8'));return [np.array(r) for r in o['roads']] if 'roads' in o else [np.array(m['points'])[:,:3] for n,m in sorted(o['markers'].items()) if n.startswith('SurferPath')]
def make(name,npz,roads,png=None):
 purpose=drivable(name,npz)
 w=roam.load(npz);T,N,ids,start,items,m,lo,G=roam.args(w);nx,ny=(G.shape[1]-1)//2,(G.shape[0]-1)//2;data=os.path.join(HERE,'..','..','..','data')
 row=next(r for r in csv.DictReader(open(os.path.join(data,'maps.csv'),encoding='utf8')) if r['Name']==name);tx,ty=float(row['TankX']),float(row['TankY'])
 g,top,tri,room,full=look(T,start,items,m,lo,G,nx,ny);cell=lambda p:(np.clip((p[:,1]-lo[1]).astype(int),0,ny-1),np.clip((p[:,0]-lo[0]).astype(int),0,nx-1))
 owner=np.where(tri>=0,ids[np.maximum(tri,0)],-1);decks=set()
 for r in roads_of(roads):                                             # a road that runs over something solid makes it ground, like the coast's bridge
  j,i=cell(r);on=(tri[j,i]>=0)&(abs(r[:,2]-top[j,i])<1.2)&(top[j,i]-g[j,i]>1.)
  if tri[j[0],i[0]]>=0 and top[j[0],i[0]]-g[j[0],i[0]]>.35:decks.add(int(owner[j[0],i[0]]))      # surfers come off a ship: they start on its deck
  for o in set(owner[j[on],i[on]].tolist()):
   if (owner[j[on],i[on]]==o).sum()>=2:decks.add(o)
 deck=np.isin(owner,list(decks));low=(tri>=0)&(top-g<=3.2)&(room<HEAD);H=np.where(deck|low,top,g)
 shut=((full>=.5)&~deck&~low)|((room<HEAD)&~deck&~low)
 shut|=walls(T,N,start,items,m,lo,H,nx,ny)
 y,x=np.mgrid[0:ny,0:nx];tank=np.hypot(lo[0]+x+.5-tx,lo[1]+y+.5-ty)<=TANK;H=np.where(tank,g,H);shut&=~tank;W=between(T,start,items,m,lo,H,shut,tank)
 out=[];ever=np.zeros((ny,nx),bool)
 for wave,level in STAGES[name]:D=walk(H,shut,(level-H)>DEEP,tank,W);ever|=np.isfinite(D);out.append((wave,level,D))
 blocked=shut|~ever
 # cliff tops, roofs and hollow spots nobody ever gets to are blocked too
 h=np.round(H*100).clip(-32768,32767).astype('<i2');b=struct.pack('<4s7i',b'WBGR',1,nx,ny,100,round(lo[0]*100),round(lo[1]*100),len(out))+h.tobytes()+blocked.astype('u1').tobytes()
 for wave,level,D in out:b+=struct.pack('<2i',wave,round(level*100))+np.where(np.isfinite(D),np.minimum(np.round(D*10),65534),65535).astype('<u2').tobytes()
 f=os.path.join(data,'ground-%s.bin.gz'%name.lower());open(f,'wb').write(gzip.compress(b,9,mtime=0));remember(name,f,purpose)
 print(name,nx,'x',ny,'cells from',lo.round(2),'|',os.path.getsize(f)//1024,'kB | decks:',[w['names'][o] for o in decks])
 for wave,level,D in out:
  k=np.isfinite(D);rs=[]
  for r in roads_of(roads):j,i=cell(r[:1]);q=D[j[0],i[0]];rs.append('%.0f of %.0f m'%(q,np.linalg.norm(np.diff(r,axis=0),axis=1).sum()) if np.isfinite(q) else 'no way')
  print('  from wave %d, water at %g m: walkable %.1f%%, longest walk %.0f m, from the four road starts:'%(wave,level,100*k.mean(),D[k].max()),rs)
 if png:
  from PIL import Image
  ims=[]
  for wave,level,D in out:
   k=np.isfinite(D);t=np.where(k,D/max(D[k].max(),1),0)[...,None];c=(1-t)*np.array([1.,.85,.4])+t*np.array([.15,.3,.6]);c*=(.75+.25*np.sin(np.where(k,D,0)/20*2*np.pi))[...,None];c[blocked]=(.25,.1,.1);c[~blocked&~k]=(1,0,1);c[(level-H)>DEEP]=(.1,.45,.7);ims.append(np.uint8(c[::-1]*255))
  Image.fromarray(np.hstack(ims)).save(png)
if __name__=='__main__':make(*sys.argv[1:])
