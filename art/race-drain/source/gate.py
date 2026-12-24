"""Where can the dam's gate for this race stand? Reads the dam's own export, tries the suggested place and others near it, and changes nothing.
First, in map-dam: blender -b map-dam.blend -P ../../Game/Tools/export_art.py -- map work
Then here: python source/gate.py   (half a minute; writes gate.json)"""
import sys,json,struct;sys.path[:0]=['source'];import numpy as np,numba;sys.path.append('../map-coast/source');import roam
from math import *
from pathlib import Path
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
Path('work').mkdir(exist_ok=True);base=Path('../map-dam/work/map');doc=json.loads((base/'layout.json').read_text())
def load(file):
 raw=(base/(file+'.glb')).read_bytes();n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);data=memoryview(raw)[28+n:];V=[];F=[]
 def array(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];w=3 if a['type']=='VEC3' else 1;return np.frombuffer(data,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=w*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
 for p in g['meshes'][0]['primitives']:q=array(p['attributes']['POSITION']);F.append(array(p['indices']).reshape(-1,3).astype(int)+sum(map(len,V)));V.append(np.c_[q[:,0],-q[:,2],q[:,1]])
 return np.vstack(V),np.vstack(F)
gv,_=load(next(m['file'] for m in doc['meshes'].values() if m['role']=='ground'));gx,gy=np.unique(gv[:,0].round(2)),np.unique(gv[:,1].round(2));H=np.zeros((len(gy),len(gx)));H[np.rint(gv[:,1]-gy[0]).astype(int),np.rint(gv[:,0]-gx[0]).astype(int)]=gv[:,2]
T=[];I=[];N=[];cache={}
for p in doc['places']:
 m=np.array(p['matrix'])
 if p['role'] in('solid','gate','tank'):
  if p['mesh'] not in cache:a,b=load(p['mesh']);cache[p['mesh']]=a[b]
  t=cache[p['mesh']]@m[:3,:3].T+m[:3,3]
 elif p['mesh'].startswith(('Maple','Birch','Fir')):a=np.arange(8)*pi/4;q=np.c_[.3*np.cos(a),.3*np.sin(a),0*a-1];w=q+[0,0,4.5];t=np.array([k for j in range(8) for e in [(j+1)%8] for k in ([q[j],q[e],w[e]],[q[j],w[e],w[j]])])@m[:3,:3].T+m[:3,3]
 else:continue
 T.append(t.astype('f4'));I.append(np.full(len(t),len(N),'i4'));N.append(p['mesh'])
np.savez('work/collision-dam.npz',tri=np.vstack(T),id=np.concatenate(I),names=np.array(N),gx=gx,gy=gy,H=H,water=-50.)
w=roam.load('work/collision-dam.npz');A=roam.args(w)
ht=lambda q:map_coordinates(H,[np.asarray(q)[...,1]-gy[0],np.asarray(q)[...,0]-gx[0]],order=1,mode='nearest')
def curve(p):
 p=np.array(p,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(s,p,bc_type='natural')(np.linspace(0,s[-1],ceil(s[-1])+1))
bridge=lambda deg,s=0.:((460+s)*sin(radians(deg)),260-(460+s)*cos(radians(deg)))
# name: gate x, y, heading in degrees, and the way there from the tank's side of the dam
WAYS=dict(
 suggested=((345,-250),0,[bridge(44,-55),bridge(44),bridge(44,40),(372,-150),(352,-196),(318,-232),(330,-250),(345,-250),(386,-250)]),
 valley=((354,-254),-107,[bridge(44,-55),bridge(44),bridge(44,40),(366,-140),(374,-172),(376,-200),(368,-222),(357,-245),(351,-265),(340,-286),(323,-310),(305,-334)]))
out={}
marks={n:np.array(m['matrix'])[:3,3] for n,m in doc['markers'].items()}
for name,(g,deg,way) in WAYS.items():
 c,s=cos(radians(deg)),sin(radians(deg));P=curve(way);t=cKDTree(P);g=np.array(g,float)
 grid=np.array([[(l,u) for u in np.arange(-14,14.1,2)] for l in np.arange(-30,31,2.)]);q=g+np.stack([grid[...,0]*c+grid[...,1]*s,grid[...,0]*s-grid[...,1]*c],-1);z=ht(q)
 # a road 24 m wide along the way: how much ground has to move for a middle line of at most 12 %, level across
 zc=ht(P);z2=zc.copy()
 for _ in range(400):
  z2=np.convolve(np.pad(z2,8,'edge'),np.ones(17)/17,'valid')
  if abs(np.diff(z2)).max()<.12:break
 yy,xx=np.mgrid[gy[0]:gy[-1]+1,gx[0]:gx[-1]+1];d,i=t.query(np.stack([xx,yy],-1));l=np.arange(len(P))[i];k=(d<12)&(l>70);dz=z2[i]-H;f=np.clip((24-d)/12,0,1);side=(d<24)&(l>70)
 r=[]
 for v in (15.3,16.7,21.,26.4):
  n=0;stop=[]
  for off in np.linspace(-7,7,15):
   nrm=np.gradient(P,axis=0);nrm/=np.linalg.norm(nrm,axis=1)[:,None];L=(P+np.c_[nrm[:,1],-nrm[:,0]]*off)[::7];a=L[1]-L[0]
   e=roam.drive(*A,*L[0],atan2(a[1],a[0]),v,60.,np.zeros((0,4)),L[1:].copy(),13.);n+=e[0] in(3,4)
   if e[0] not in(3,4):stop.append('%s at %d %d'%(w['names'][int(e[6])] if e[6]>=0 else 'ground',e[4],e[5]))
  r.append((round(v*3.6),n,sorted(set(stop))))
 near=sorted((round(float(t.query(m[:2])[0]),1),n) for n,m in marks.items() if n.split('_')[0] in('TowerSquare','Loot','Spawn','Shrine','CartWheel','Hoop','Recovery','Garage'))[:4]
 o=dict(gate=g.tolist(),heading=deg,ground_under_the_arch=[round(float(z[15].min()),1),round(float(z[15].max()),1)],height_range_60x28m=round(float(np.ptp(z)),1),steepest_on_the_way_now=round(float(np.abs((zc[8:]-zc[:-8])/8).max()),2),
  road_ground_to_move_m3=round(float(np.abs(dz[k]).sum())),with_banks_m3=round(float((np.abs(dz)*f)[side].sum())),most_cut_m=round(float(-dz[k].min()),1),most_fill_m=round(float(dz[k].max()),1),length_from_bridge_m=len(P)-55,
  drives_of_15={('%d km/h'%a):b for a,b,_ in r},stopped_by=sorted({x for *_,x_ in r for x in x_}),nearest_markers=near)
 out[name]=o;print(name,json.dumps(o,ensure_ascii=False,indent=1))
Path('gate.json').write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
