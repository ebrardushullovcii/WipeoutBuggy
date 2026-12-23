"""verify.py [nudge] <car>: takes the finished ../places.json and tests every place again on real triangles, with the space he needs in the clips as they are now: against the body, everything that moves, the drivers, and every weapon place that is not in blocked_by. With nudge, it moves places that graze something by a few centimetres and saves them."""
import bpy,itertools,json,os,random,sys,time
import numpy as np
from math import radians,sin,cos,ceil
from mathutils.bvhtree import BVHTree
from mathutils import Vector
SRC=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(SRC);ART=os.path.dirname(ROOT);sys.dont_write_bytecode=True;sys.path.insert(0,ART+'/car-places/source');import spots
from parts import PARTS
car=sys.argv[-1];Q=spots.CARS[car];SIZE=Q['size'];CW=ART+'/car-places/work/';SP=ROOT+'/work/space/';T0=time.time();J=json.load(open(ROOT+'/places.json'))['cars'][car];K=J['size'];C=.05;LIST=json.load(open(ART+'/'+{'hero-buggy':'more-weapons/places.json','shopping-cart':'finds/cart-places.json'}.get(car,car+'/places.json')))['parts']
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
def test(p,at,a,quick=False):
 """What he bumps into there. quick stops at the first one."""
 k=p['clip'][-1];r=RIDE[k];at=np.array(at,float);u=BVHTree.FromPolygons((turn(r['up'][0],a)+at).tolist(),r['up'][1].tolist());t=BVHTree.FromPolygons((turn(r['v'],a)+at).tolist(),r['f'].tolist());b=[]
 for w,x,L in(('body',u,BODY),('moving',t,MOVE)):
  for s in L:
   n=len(x.overlap(s.tree()))
   if n:
    b.append((w,n))
    if quick:return b
 for (n,i),s in PART.items():
  if '%s %d'%(n,i+1) not in p['blocked_by'] and t.overlap(s.tree()):
   b.append((n,i+1))
   if quick:return b
 return b
bad=[];moved=0
for p in J['places']:
 b=test(p,p['at'],p['turn_z'])
 if b and 'nudge' in sys.argv:
  # a few centimetres are enough where only a corner grazes something
  for dx,dy,dz,da in sorted(itertools.product((0,.03,-.03,.06,-.06),(0,.03,.06),(0,.03,-.03,.06),(0,4,-4)),key=lambda q:q[0]**2+q[1]**2+q[2]**2+(q[3]/150)**2):
   at=[round(x+y,3) for x,y in zip(p['at'],(dx,dy,dz))]
   if not test(p,at,p['turn_z']+da,True):print('RESULT moved',p['name'],b,(dx,dy,dz,da));p['at']=at;p['turn_z']+=da;moved+=1;b=[];break
 bad+=[(p['name'],*x) for x in b]
print('RESULT',car,len(J['places']),'places against',len(PART),'weapon places: PROBLEMS',bad)
if moved:a=json.load(open(ROOT+'/places.json'));a['cars'][car]=J;json.dump(a,open(ROOT+'/places.json','w'),indent=1)
