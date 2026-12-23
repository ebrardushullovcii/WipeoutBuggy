"""Read the game's own export back: are markers, solids and ground exactly the plan? Also writes work/collision-game.npz, the solids as the game collides with them.
blender -b map-dam.blend -P ../../Game/Tools/export_art.py -- map work   then   python source/verify.py"""
import json,struct,numpy as np
from pathlib import Path
import parts
base=Path('work/map');doc=json.loads((base/'layout.json').read_text());plan=json.loads(Path('work/map.json').read_text());X0,X1,Y0,Y1=plan['extent'];M=doc['markers'];z=np.load('work/map.npz')['z'];pos=lambda n:np.array(M[n]['matrix'])[:3,3]
def load(file):
 """Points in map axes and triangles of one exported mesh."""
 raw=(base/(file+'.glb')).read_bytes();size=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+size]);data=memoryview(raw)[28+size:];V=[];F=[];mats=[]
 def array(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];w=3 if a['type']=='VEC3' else 1;return np.frombuffer(data,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=w*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
 for p in g['meshes'][0]['primitives']:q=array(p['attributes']['POSITION']);F.append(array(p['indices']).reshape(-1,3).astype(int)+sum(map(len,V)));V.append(np.c_[q[:,0],-q[:,2],q[:,1]]);mats.append(g['materials'][p['material']]['name'] if 'material' in p else '')
 return np.vstack(V),F,mats
new=[n for n in M if n.startswith('TowerSquare_') and int(n[-2:])>35 or n.startswith(('LakeGauge','Shrine','Hoop','CartWheel','LakeStage','King','VictoryRide'))];assert len(M)-len(new)==121,len(M)
for i,(q,L) in enumerate(zip(plan['roads'],plan['levels']),1):assert np.allclose(M['SurferPath_%02d'%i]['points'],q,atol=1e-3);assert np.allclose(pos('Spawn_%02d'%i),q[0],atol=1e-3) and np.allclose(pos('Attack_%02d'%i),q[-1],atol=1e-3);assert pos('Spawn_%02d'%i)[2]>L
for j,(r,x,y,t,g) in enumerate(plan['sites'],1):m=M['TowerSquare_%02d'%j]['props'];assert (m['route'],m['group'])==(r,g) and np.allclose(pos('TowerSquare_%02d'%j)[:2],[x,y],atol=1e-3)
for j,(_,*q) in enumerate(plan['loot'],1):assert np.allclose(pos('Loot_%02d'%j),q,atol=1e-3)
roles={r:sum(p['role']==r for p in doc['places']) for r in {p['role'] for p in doc['places']}};assert roles['geyser']==1 and roles['gate']==1,roles
ground=next(m['file'] for m in doc['meshes'].values() if m['role']=='ground');v,F,mats=load(ground);x,y=np.rint(v[:,0]-X0).astype(int),np.rint(v[:,1]-Y0).astype(int);assert abs(z[y,x]-v[:,2]).max()<2e-3
kinds=dict(zip(mats,map(len,F)));cache={};T=[];I=[];names=[]
title={m['file']:n for n,m in doc['meshes'].items()}
for p in doc['places']:
 if p['role'] not in('solid','gate','tank'):continue
 f=p['mesh']
 if f not in cache:a,b,_=load(f);cache[f]=a[np.vstack(b)]
 m=np.array(p['matrix']);t=cache[f]@m[:3,:3].T+m[:3,3];T.append(t.astype('f4'));I.append(np.full(len(t),len(names),'i4'));names.append(title[f])
np.savez('work/collision-game.npz',tri=np.vstack(T),id=np.concatenate(I),names=np.array(names),gx=np.arange(X0,X1+1.),gy=np.arange(Y0,Y1+1.),H=z,water=-50.)
ours=np.load('work/collision.npz')
# every solid shape of the plan stands in the export: same name, same place, same size (the tank and the gate's arch aside; tree trunks come with the plants)
import re
def boxes(tri,ids,names):
 out={}
 for k,n in enumerate(names):
  n=re.sub(r'\.\d+$','',str(n))
  if n.startswith(('Tree trunk','Garage','Tank','Water_tank','Arch')):continue
  t=tri[ids==k].reshape(-1,3);out.setdefault(n,[]).append((*t.min(0),*t.max(0)))
 return {n:np.array(sorted(v)) for n,v in out.items()}
A,B=boxes(ours['tri'],ours['id'],ours['names']),boxes(np.vstack(T),np.concatenate(I),names);assert A.keys()==B.keys(),A.keys()^B.keys()
for n in A:assert A[n].shape==B[n].shape and abs(A[n]-B[n]).max()<.02,(n,A[n].shape,B[n].shape)
print('Solid shapes compared:',sum(map(len,A.values())),'of',len(A),'kinds, all in place. Tree trunks from the plan:',sum(str(n)=='Tree trunk' for n in ours['names']),' plants in the export:',roles.get('plant',0))
print('Export checked:',len(M),'markers, of which',len(new),'new;',len(doc['meshes']),'meshes; roles',roles);print('ground kinds',kinds);print('solid things: plan',len(ours['names']),'game',len(names),' triangles',len(ours['tri']),sum(map(len,T)))
