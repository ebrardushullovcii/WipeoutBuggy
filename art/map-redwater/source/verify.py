"""Read the actual game export. Check the ground against the replay and keep its traction mask."""
import struct,json,numpy as np
from pathlib import Path
base=Path('work/map')
doc=json.loads((base/'layout.json').read_text())
plan=json.loads(Path('work/map.json').read_text(encoding='utf8'));X0,X1,Y0,Y1=plan['extent'];markers=doc['markers']
assert len(markers)==121
assert all((base/(m['file']+'.glb')).exists() for m in doc['meshes'].values())
for i,line in enumerate(plan['roads'],1):
 path=markers['SurferPath_%02d'%i]
 assert np.allclose(path['points'],line,atol=.0001)
 assert path['props']['route']==i and path['props']['speed_mps']==4
 for tag,pt in [('Spawn',line[0]),('Attack',line[-1])]:
  assert np.allclose(np.array(markers['%s_%02d'%(tag,i)]['matrix'])[:3,3],pt)
for j,(r,x,y,t,g) in enumerate(plan['sites'],1):
 m=markers['TowerSquare_%02d'%j]
 assert (m['props']['route'],m['props']['group'],m['props']['side_m'])==(r,g,8)
 assert np.allclose(np.array(m['matrix'])[:2,3],[x,y])
for j,(_,x,y,z) in enumerate(plan['loot'],1):
 assert np.allclose(np.array(markers['Loot_%02d'%j]['matrix'])[:3,3],[x,y,z])
assert len([m for m in doc['places'] if m['role']=='geyser'])==1
assert len([m for m in doc['places'] if m['role']=='gate'])==1
raw=(base/'Redwater_ground.glb').read_bytes()
assert raw[:4]==b'glTF'
size=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+size]);data=memoryview(raw)[28+size:]
def array(i):
 a=g['accessors'][i];view=g['bufferViews'][a['bufferView']]
 dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
 width=3 if a['type']=='VEC3' else 1
 return np.frombuffer(data,dtype=dtype,count=width*a['count'],offset=view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,width)
z=np.load('work/map.npz')['z']
mask=np.zeros((Y1-Y0,X1-X0),'i');names=[]
for part in g['meshes'][0]['primitives']:
 name=g['materials'][part['material']]['name'];names.append(name)
 p=array(part['attributes']['POSITION'])
 x,y=np.rint(p[:,0]-X0).astype(int),np.rint(-Y0-p[:,2]).astype(int)
 assert np.max(abs(z[y,x]-p[:,1]))<.0001
 f=array(part['indices']).reshape(-1,3)
 iy=np.min(y[f],axis=1);ix=np.min(x[f],axis=1)
 mask[iy,ix]=2 if name=='Ground_Sand' else 1
 if name=='Ground_Mud':
  assert len(f)<400;print('mud faces',len(f),'around',sorted({(int(a+X0)//20*20,int(b+Y0)//20*20) for a,b in zip(ix,iy)}))
assert set(names)<={'Ground_Dirt','Ground_Sand','Ground_Mud'} and mask.min()==1,names
assert np.sum(mask==2)==doc['ground']['Redwater_ground']['Sand']
np.save('work/sand.npy',mask==2)
for name,line in zip(plan['names']+['Wash','Mine'],[*plan['roads'],plan['river'],plan['mine']]):
 x,y,z=np.array(line).T
 print(name,'sand samples',np.count_nonzero(mask[np.floor(y-Y0).astype(int),np.floor(x-X0).astype(int)]==2),'/',len(x))
print('Export checked',len(markers),'markers',len(doc['meshes']),'meshes',doc['ground'])
