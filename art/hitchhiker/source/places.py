"""places.py <car>: looks for places where he can sit on the car or hang on behind it, on real triangles: against the body, wheels, cranes and lids in motion, all ten drivers, and all 41 weapon parts in all their places, everything through all its clips.
RS says how big he is drawn on this car: 1.1 is his size on the ground, and on the small ones he and his luggage make themselves small. 2 per cent more here as a little air. Then it picks the list with which the most of them find room beside six random weapons. -> ../work/ride_<car>.json
Needs first: ../../car-places/source/cars.py <car>, racks.py (motorcycle), part_space.py and ride_space.py."""
import bpy,itertools,json,os,random,sys,time
import numpy as np
from math import radians,sin,cos,ceil
from mathutils.bvhtree import BVHTree
from mathutils import Vector
SRC=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(SRC);ART=os.path.dirname(ROOT);sys.dont_write_bytecode=True;sys.path.insert(0,ART+'/car-places/source');import spots
from parts import PARTS
car=sys.argv[-1];Q=spots.CARS[car];SIZE=Q['size'];CW=ART+'/car-places/work/';SP=ROOT+'/work/space/';T0=time.time();RS={'hero-buggy':.85,'motorcycle':.8,'monster-truck':1.1}.get(car,1.);K=RS*1.02;C=.05;LIST=json.load(open(ART+'/'+{'hero-buggy':'more-weapons/places.json','shopping-cart':'finds/cart-places.json'}.get(car,car+'/places.json')))['parts']
def turn(v,a):c,s=cos(radians(a)),sin(radians(a));return v@np.array(((c,s,0),(-s,c,0),(0,0,1)))
def dots(v,f):
 # points on the triangles, close enough together that no cell of the grid is missed
 t=v[f];e=np.linalg.norm(np.stack((t[:,1]-t[:,0],t[:,2]-t[:,0],t[:,2]-t[:,1])),axis=2).max(0);n=np.clip(np.ceil(e/(C*.8)),1,60).astype(int);o=[]
 for k in np.unique(n):g=t[n==k];ij=np.array([(i,j) for i in range(k+1) for j in range(k+1-i)])/k;o.append((g[:,None,0]+(g[:,1]-g[:,0])[:,None]*ij[None,:,:1]+(g[:,2]-g[:,0])[:,None]*ij[None,:,1:]).reshape(-1,3))
 return np.concatenate(o)
LO=np.array((-4.5,-6.,-1.));NN=np.array((180,280,140))
def cells(p):i=np.floor((p-LO)/C).astype(int);i=i[((i>=0)&(i<NN)).all(1)];return np.unique(i[:,0]*NN[1]*NN[2]+i[:,1]*NN[2]+i[:,2])
class Shape:
 def __init__(s,v,f):s.v,s.f=np.asarray(v,float),np.asarray(f);s.c=cells(dots(s.v,s.f));s.g=np.zeros(NN.prod(),bool);s.g[s.c]=True;s.t=None;s.lo,s.hi=s.v.min(0),s.v.max(0)
 def tree(s):
  if s.t is None:s.t=BVHTree.FromPolygons(s.v.tolist(),s.f.tolist())
  return s.t
z=np.load(CW+'car_%s.npz'%car);CAR={k[:-2]:(z[k].astype(float),z[k[:-2]+'|f']) for k in z.files if k.endswith('|v')};BODY=[Shape(*q) for n,q in CAR.items() if n.startswith('body')];MOVE=[Shape(*q) for n,q in CAR.items() if not n.startswith('body')]
gb=np.logical_or.reduce([s.g for s in BODY]);gm=np.logical_or.reduce([s.g for s in MOVE]);RACK={}
if car=='motorcycle':
 for k in('Tail','Low','Side_L','Side_R','Rear_L','Rear_R','Front_L','Front_R','Shelf'):r=np.load(CW+'rack_%s.npz'%k);RACK['Rack_'+k]=Shape(r['v'],r['f'])
print('RESULT loaded %.0f s'%(time.time()-T0),flush=True)
def part(n,p):
 q=np.load(SP+n+'.npz');v,f=q['v'].astype(float),q['f'];at=np.array(p['at'],float)
 if n=='SawFish':L=[(turn(v*SIZE,h['turn_z'])+h['at'],f) for h in LIST[n]['each']]
 elif n in('Ant_L','WaveTaps'):
  m=-.493 if n=='Ant_L' else -1.12;lf=(v[f][:,:,0]>m).all(1);L=[(v*SIZE+at,f[lf]),((v+(-2*m,0,0))*SIZE+at*(-1,1,1),f[~lf])]
 elif n=='TsunamiFlippers' and at[0]:L=[(v*SIZE+np.where(v[:,:1]>0,at,at*(-1,1,1)),f)]
 else:L=[(turn(v*SIZE,p['turn_z'])+at,f)]
 k=0;V,F=[],[]
 for a,b in L:V.append(a);F.append(b+k);k+=len(a)
 return Shape(np.concatenate(V),np.concatenate(F))
PART={(n,i):part(n,p) for n in PARTS for i,p in enumerate(LIST[n]['places'])};NEED={(n,i):p.get('needs',[]) for n in PARTS for i,p in enumerate(LIST[n]['places'])}
for s_ in PART.values():s_.g=None      # the lists of cells are enough, and a hundred times smaller
print('RESULT',len(PART),'weapon places %.0f s'%(time.time()-T0),flush=True)
RIDE={}
for k in 'AB':
 q=np.load(SP+'ride_%s.npz'%k);v,f=q['v'].astype(float)*K,q['f'];t=v[f]
 # what may touch the car: the cup, and everything he sits on
 m=~(((t[:,:,2]<.115)).any(1)&(np.abs(t[:,:,0])<.80).all(1)&(t[:,:,1]>-.85).all(1)) if k=='A' else (np.linalg.norm(t,axis=2)>.28).all(1);f2=f[m];u,inv=np.unique(f2,return_inverse=True);RIDE[k]=dict(v=v,f=f,up=(v[u],inv.reshape(-1,3)),dots=dots(v[u],inv.reshape(-1,3)),all=dots(v,f))
FULL=[BVHTree.FromPolygons(s.v.tolist(),s.f.tolist()) for s in BODY]
def drop(x,y,z0=9.):h=[t.ray_cast(Vector((x,y,z0)),Vector((0,0,-1)),12) for t in FULL];h=[q for q in h if q[0]];return max(h,key=lambda q:q[0].z) if h else None
RG={k:v for k,v in RACK.items()};lo=np.min([s.lo for s in BODY],0);hi=np.max([s.hi for s in BODY],0);CAND=[]
# seats: any place that carries him, seen from above, and one under a roof if there is room
for x in np.arange(max(lo[0],-1.8),min(hi[0],1.8)+.01,.10):
 for y in np.arange(-.2 if car!='motorcycle' else .3,hi[1]+.01,.10):
  zs=set()
  for z0 in(9.,2.1,1.5,1.1):
   H=[drop(x+a,y+b,z0) for a,b in((0,0),(.14,0),(-.14,0),(0,.14),(0,-.14))]
   if all(H):
    h=[q[0].z for q in H]
    if max(h)-min(h)<.13 and max(h)>.35:zs.add(round(max(h),2))
  for z_ in zs:CAND+=[('A',(round(x,2),round(y,2),z_),a,()) for a in(0,30,-30,60,-60,90,-90,120,-120,150,-150,180)]
if car=='motorcycle':
 for n,(p,_) in Q['flat'].items():
  for dx in(-.1,0,.1):
   for dy in(-.1,0,.1,.2):CAND+=[('A',(round(p[0]+dx,2),round(p[1]+dy,2),p[2]+.01),a,tuple('Rack_'+k for k in Q['rack'][n])) for a in range(-150,181,30)]
# handles: any surface that looks backwards. The cup needs something to hold on to all around
for x in np.arange(max(lo[0],-1.7),min(hi[0],1.7)+.01,.10):
 for z_ in np.arange(.5,hi[2],.08):
  for a in(0,14,-14,28,-28):
   d=Vector((sin(radians(a)),-cos(radians(a)),0));o=Vector((x,0,z_))-d*4.5;L_=[(t.ray_cast(o+Vector((q*d.y*-1,q*d.x,w)),d,9)) for t in FULL for q,w in((0,0),(.07,0),(-.07,0),(0,.07),(0,-.07))];L_=[[q[0] and (q[3],q[0],q[1]) for q in L_[i*5:i*5+5]] for i in range(len(FULL))];b=[min((q for q in c if q),key=lambda q:q[0],default=None) for c in zip(*L_)]
   if b[0] and sum(q is not None and abs(q[0]-b[0][0])<.10 for q in b)>2 and -(b[0][2].dot(d))>.35 and b[0][1].y>.3:CAND.append(('B',tuple(round(q,2) for q in b[0][1]),a,()))
print('RESULT candidates',len(CAND),'%.0f s'%(time.time()-T0),flush=True)
def put(P,p,a):return turn(P,a)+np.array(p)
def free(P,p,a,g):q=np.floor((put(P,p,a)-LO)/C).astype(int);q=q[((q>=0)&(q<NN)).all(1)];return not g[q[:,0]*NN[1]*NN[2]+q[:,1]*NN[2]+q[:,2]].any()
for r in RIDE.values():
 for k in('dots','all'):i=np.floor(r[k]/(C*.9)).astype(int);_,j=np.unique(i,axis=0,return_index=True);r[k+'_few']=r[k][j];r[k+'_test']=r[k][j][::9]
EYE=[(Vector(Q['eye']),az,el) for az in np.linspace(-24,24,17) for el in np.linspace(-13,5,10)];CAM=[(Vector(Q['cam']),az,el) for az in np.linspace(-13,13,17) for el in np.linspace(-10,-1.5,10)]
def ray(az,el):a,e=radians(az),radians(el);return Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
good=[];WHY={}
def no(k,w):WHY[k+' '+w]=WHY.get(k+' '+w,0)+1
def many(P,p,a,g):q=np.floor((put(P,p,a)-LO)/C).astype(int);q=q[((q>=0)&(q<NN)).all(1)];return int(g[q[:,0]*NN[1]*NN[2]+q[:,1]*NN[2]+q[:,2]].sum())
def low(k,p,a):q=put(RIDE[k]['all_few'],p,a);return q[:,2].min()
for k,p,a,need in CAND:
 r=RIDE[k]
 if low(k,p,a)<.16:no(k,'ground');continue
 if many(r['dots_few'],p,a,gb)>10:no(k,'car');continue
 if many(r['all_few'],p,a,gm)>10:no(k,'moving');continue
 # a few cells may touch, the real triangles decide
 S=Shape.__new__(Shape);S.v=put(r['v'],p,a);S.f=r['f'];t=BVHTree.FromPolygons(S.v.tolist(),S.f.tolist());u=BVHTree.FromPolygons(put(r['up'][0],p,a).tolist(),r['up'][1].tolist())
 if any(u.overlap(q) for q in FULL) or any(t.overlap(q.tree()) for q in MOVE):no(k,'touch');continue
 see=[sum(t.ray_cast(o,ray(x,e),40)[0] is not None for o,x,e in L)/len(L) for L in(EYE,CAM)]
 if see[0]>.10 or see[1]>(.27 if k=='A' else .15):
  no(k,'view')
  if os.getenv('SHOW') and k=='A':print('RESULT view',p,a,np.round(see,2))
  continue
 good.append(dict(clip='Hitch_Ride_'+k,at=p,turn_z=a,needs=list(need),eye=round(see[0],3),cam=round(see[1],3)))
print('RESULT clean',WHY,sum(g['clip'][-1]=='A' for g in good),'seats,',sum(g['clip'][-1]=='B' for g in good),'handles %.0f s'%(time.time()-T0),flush=True)
for g in good:
 r=RIDE[g['clip'][-1]];q=np.floor((put(r['all_few'],g['at'],g['turn_z'])-LO)/C).astype(int);q=q[((q>=0)&(q<NN)).all(1)];g['c']=np.unique(q[:,0]*NN[1]*NN[2]+q[:,1]*NN[2]+q[:,2]);b=set()
 for key,s in PART.items():
  if np.isin(g['c'],s.c,assume_unique=True).any() or any(RACK[n].g[g['c']].any() for n in NEED[key] if n not in g['needs']) or any(np.isin(RACK[n].c,s.c,assume_unique=True).any() for n in g['needs'] if n not in NEED[key]):b.add(key)
 g['b']=b;g['set']=set(g['c'].tolist())
print('RESULT compared %.0f s'%(time.time()-T0),flush=True)
import pickle;pickle.dump(good,open(ROOT+'/work/good_%s.pickle'%car,'wb'))
# six random weapons, in the places that the game gives them
random.seed(7);names=list(PARTS)
def solve(L,got=()):
 k=len(got)
 if k==len(L):return got
 for i,p in enumerate(LIST[L[k]]['places']):
  if not any('%s %d'%(L[j],got[j]+1) in p['blocked_by'] for j in range(k)):
   r=solve(L,got+(i,))
   if r is not None:return r
SETS=[]
while len(SETS)<900:
 L=random.sample(names,6)
 if any(g_ in L for x in L for g_ in LIST[x]['replaces']):continue
 r=solve(L)
 if r is not None:SETS.append(frozenset(zip(L,r)))
OK=np.array([[not(g['b']&s) for s in SETS] for g in good]) if good else np.zeros((0,900),bool)
def apart(a,b):return len(good[a]['set']&good[b]['set'])==0
AP={};pick=[]
def seated(idx):
 # how many of them get a place, first come first served, never more than four
 n=np.zeros(len(SETS),int);T=[[] for _ in SETS]
 for i in idx:
  for s in np.nonzero(OK[i]&(n<4))[0]:
   if all(AP.setdefault((i,j),apart(i,j)) for j in T[s]):T[s].append(i);n[s]+=1
 return n
def worth(n,i):g=good[i];return n.mean()+1.5*(n>0).mean()+.8*(n>1).mean()-.4*g['cam']-.4*g['eye']-.02*(abs(g['at'][0])>1.4)
def spread(k):
 # the best ones, but not fifty times the same corner
 o=[]
 for i in sorted((i for i in range(len(good)) if good[i]['clip'][-1]==k),key=lambda i:good[i]['cam']-OK[i].mean()):
  if sum(sum((a-b)**2 for a,b in zip(good[i]['at'],good[j]['at']))<.09 for j in o)<2:o.append(i)
 return o[:45]
A_,B_=spread('A'),spread('B')
for step in range(7):
 pool=B_ if step in(0,2) and B_ else A_ if step in(1,3) and A_ else A_+B_;pool=[i for i in pool if i not in pick and (step>3 or all(apart(i,j) for j in pick))]
 if not pool:continue
 w=[(worth(seated(pick+[i]),i),i) for i in pool];b=max(w)
 if step>3 and seated(pick+[b[1]]).mean()-seated(pick).mean()<.03:break
 pick.append(b[1]);n=seated(pick);print('RESULT',car,step+1,{k:good[b[1]][k] for k in('clip','at','turn_z','needs','eye','cam')},'free %.0f%%'%(100*OK[b[1]].mean()),'| room for at least 1: %.1f%%, 2: %.0f%%, 3: %.0f%%, 4: %.0f%%'%tuple(100*(n>=q).mean() for q in(1,2,3,4)),'%.0f s'%(time.time()-T0),flush=True)
n=seated(pick);json.dump(dict(car=car,size=RS,seated=[round(float((n>=q).mean()),3) for q in range(5)],places=[dict({k:good[i][k] for k in('clip','at','turn_z','needs','eye','cam')},blocked_by=['%s %d'%(a,b+1) for a,b in sorted(good[i]['b'])],not_with=[pick.index(j)+1 for j in pick if j!=i and not apart(i,j)]) for i in pick]),open(ROOT+'/work/ride_%s.json'%car,'w'),indent=1)
