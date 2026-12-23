"""Checks names, sizes, origins, trunks and budgets, first in the blends and then in the exported GLBs.
Run it after export.py. python or blender -b -P source/check.py"""
import json, os, struct, bpy
import numpy as np
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; D=bpy.data
kit=json.loads((ROOT/'source/kit.json').read_text('utf8'))
TREES=('MapleRed','MapleGold','Birch','Fir'); cost={}; hulls=Counter()
def points(m): v=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',v); return v.reshape(-1,3)
for f in sorted(ROOT.glob('*.blend')):
    bpy.ops.wm.open_mainfile(filepath=str(f))
    for m in D.meshes:
        v=points(m); m.calc_loop_triangles()
        if m.name.startswith('UCX_'):
            base=m.name[4:].rsplit('_',1)[0]; hulls[base]+=1; assert base.startswith(TREES)
            if m.name.endswith('_00'):                                        # the piece a car hits
                low=v[v[:,2]<v[:,2].min()+.01]; r=np.ptp(low[:,:2],0).mean()/2; assert .38<r<.46 and abs(low[:,:2].mean(0)).max()<.03 and low[0,2]<-.35,(m.name,r)
            continue
        base,lod=m.name.rsplit('_LOD',1); _,sx,sy,sz,z0,z1=kit[base]
        assert np.allclose(np.ptp(v,0),(sx,sy,sz),atol=2e-3) and abs(v[:,2].min()-z0)<2e-3 and abs(v[:,2].max()-z1)<2e-3,m.name
        a=np.empty(len(v)*4,'f'); m.color_attributes['Dye'].data.foreach_get('color',a); a=a.reshape(-1,4)
        assert len(m.materials)==1 and a.min()>=0 and a.max()<=1 and a[v[:,2]<.0,3].max()<.35 and a[:,3].max()>(.1 if base.startswith('Moss') else .2),m.name
        if base.startswith(TREES): assert a[v[:,2]<.3,3].max()<.02,m.name    # the foot of a tree never moves
        assert np.isfinite(v).all() and min(p.area for p in m.polygons)>1e-7,m.name
        cost.setdefault(base,[0]*4)[int(lod)]=len(m.loop_triangles)
assert set(cost)==set(kit) and all(a>b>c>d>0 for a,b,c,d in cost.values())
assert set(hulls)=={b for b in kit if b.startswith(TREES)}
files=list(ROOT.glob('*_LOD*.glb')); assert len(files)==len(kit)*4
for f in files:
    with f.open('rb') as h: h.seek(12); n,_=struct.unpack('<II',h.read(8)); doc=json.loads(h.read(n))
    p,=doc['meshes'][0]['primitives']; mat,=doc['materials']; pos=doc['accessors'][p['attributes']['POSITION']]
    assert mat['doubleSided'] and mat.get('alphaMode','OPAQUE')=='OPAQUE' and doc['accessors'][p['attributes']['COLOR_0']]['type']=='VEC4'
    assert doc['accessors'][p['indices']]['count']//3==cost[f.stem[:-5]][int(f.stem[-1])]
    _,sx,sy,sz,z0,z1=kit[f.stem[:-5]]; assert abs(pos['min'][1]-z0)<2e-3 and abs(pos['max'][1]-z1)<2e-3,f
for b,c in cost.items(): print('%-14s'%b,*c)
# The map: every plant it places has to be here.
bpy.ops.wm.open_mainfile(filepath=os.getenv('DAM',str(ROOT.parent/'map-dam/map-dam.blend')))
used=Counter(o.data.name.split('.')[0][:-5] for o in D.objects if o.type=='MESH' and '_LOD0' in o.data.name and o.data.name[0]!='U')
assert set(used)<=set(cost),set(used)-set(cost)
if used: print('MAP',sum(used.values()),'plants of',len(used),'kinds, versions',[sum(n*cost[b][k] for b,n in used.items()) for k in range(4)])
else: print('MAP has no plants yet')
print('ALL GOOD',len(cost),'plants',sum(hulls.values()),'trunk pieces')
