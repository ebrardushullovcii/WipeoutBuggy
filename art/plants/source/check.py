"""Check replacement sizes, GLB sections and costs against the two placed maps."""
import bpy
import csv
import json
import struct
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
kit=json.loads((ROOT/'source/kit.json').read_text('utf8'))
with (ROOT/'race-agave.csv').open() as stream:
    dry={r['object']:r for r in csv.DictReader(stream)}
cost={}
for file in ROOT.glob('*_LOD*.glb'):
    with file.open('rb') as stream:
        stream.seek(12)
        length,kind=struct.unpack('<II',stream.read(8))
        doc=json.loads(stream.read(length))
    mesh,=doc['meshes']
    prim,=mesh['primitives']
    mat,=doc['materials']
    assert mat['doubleSided'] and mat.get('alphaMode','OPAQUE')=='OPAQUE'
    assert mat['name']=='Sunbreak_Foliage'
    attrs=prim['attributes']
    assert doc['accessors'][attrs['COLOR_0']]['type']=='VEC4'
    pos=doc['accessors'][attrs['POSITION']]
    base,level=file.stem.split('_LOD')
    old=doc['nodes'][0]['extras']['source_mesh']
    if old=='Loose':continue
    tr=doc['accessors'][prim['indices']]['count']//3
    diff=[b-a for a,b in zip(pos['min'],pos['max'])]
    _,sx,sy,sz,z0,z1=kit[old]
    assert max(abs(a-b) for a,b in zip(diff+[pos['min'][1],pos['max'][1]],[sx,sz,sy,z0,z1]))<.0002,file
    cost.setdefault(base,[0]*4)[int(level)]=tr
assert len(cost)==52 and all(a>b>c>d>0 for a,b,c,d in cost.values())
names={'Coconut • wind':'Palm','Heliconia':'Heliconia','Wax myrtle':'Myrtle',
       'Sea oats':'Oats','Dune carpet':'Dune','Island poppies':'Poppy','Prickly pear':'Saguaro'}
for scene in ['map-coast','race-coast']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(ROOT.parent/scene/(scene+'.blend')),link=True) as (a,b):
        ids=('04','05') if scene=='map-coast' else ('05','06')
        b.collections=[n for n in a.collections if n.startswith(ids)]
    totals=Counter()
    batches=set()
    found=set()
    counts=Counter()
    for obj in bpy.data.objects:
        if obj.type!='MESH' or obj.data.name not in kit:continue
        name=obj.data.name
        if name=='Calamansi':
            base='Citrus_%02d'%(counts[name]%3)
        elif scene=='race-coast' and obj.name in dry:
            item=dry[obj.name]
            base=item['mesh']
            assert max(abs(float(item[k])-obj.location[i]) for i,k in enumerate(('x_m','y_m')))<.006
            found.add(obj.name)
        else:
            family,number=name.rsplit(' ',1)
            base='%s_%02d'%(names[family],int(number))
        counts[name]+=1
        batches.add(base)
        totals['original']+=len(obj.data.loop_triangles)
        for i,count in enumerate(cost[base]):
            totals['LOD%d'%i]+=count
    assert counts
    if scene=='race-coast':assert found==set(dry)
    print(scene,sum(counts.values()),len(counts),'old meshes',len(batches),'new meshes',dict(totals))
