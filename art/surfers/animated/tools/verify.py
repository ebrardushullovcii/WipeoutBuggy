"""Round-trip the GLB and inspect actual skin deformation at every sample."""
from pathlib import Path
import bpy, sys, json, struct, numpy as np
folder=Path(__file__).resolve().parents[1]
name=sys.argv[-1]
big=name=='tower-breaker'
work=folder/'work'
file=folder/(name+'.glb')
raw=file.read_bytes()
g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
assert len(g['materials'])==1 and len(g['images'])==2 and all('bufferView' in im for im in g['images'])
assert len(g['skins'])==1 and len(g['skins'][0]['joints'])==(20 if big else 21)
expected={'Run':20 if big else 18,'Idle':66,'Attack':54 if big else 45,'Hit':10 if big else 9,'Slide':24,'GetUp':18,'Cheer':36,'Wipeout_A':36,'Wipeout_B':39}
if not big:expected.update(Ride=42,Wipeout_C=42)
print('Animations',[(a['name'],len(a['channels'])) for a in g['animations']])
assert {a['name'] for a in g['animations']}==set(expected)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(file))
sc=bpy.context.scene
print('Reimport',[(o.name,o.type) for o in bpy.data.objects])
arm=next(o for o in sc.objects if o.type=='ARMATURE')
meshes=sorted([o for o in sc.objects if o.type=='MESH' and o.name.startswith(name+'_LOD')],key=lambda o:o.name)
print('Meshes',[(o.name,len(o.data.loop_triangles)) for o in meshes])
assert len(meshes)==4
def array(seq,field,size,dtype=np.float32):
    a=np.empty(len(seq)*size,dtype=dtype)
    seq.foreach_get(field,a)
    return a.reshape(-1,size)
def verts(o):
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=np.array(ob.matrix_world,dtype=np.float32)
    return array(ob.data.vertices,'co',3)@m[:3,:3].T+m[:3,3]
for i,o in enumerate(meshes):
    m=o.data
    weights=[sum(w.weight for w in v.groups) for v in m.vertices]
    print(o.name,len(m.loop_triangles),'weight range',min(weights),max(weights),'max influences',max(len(v.groups) for v in m.vertices))
    assert min(weights)>.9999 and max(weights)<1.0001
    assert all(len(v.groups)<=4 for v in m.vertices)
    assert len(m.materials)==1 and m.materials[0]==meshes[0].data.materials[0]
    assert o.find_armature()==arm
    assert len(m.loop_triangles)==(23356 if big else 11860) if i==0 else abs(len(m.loop_triangles)-[0,4000,1200,350][i])<90
    np.savez(work/(name+str(i)+'.npz'),faces=array(m.loops,'vertex_index',1,np.int32).reshape(-1,3),uv=array(m.uv_layers.active.data,'uv',2))
o=meshes[0]
def indices(group):return np.array([v.index for v in o.data.vertices if any(o.vertex_groups[w.group].name==group and w.weight>.999 for w in v.groups)])
feet=[indices('foot.L'),indices('foot.R')]
if not big:deck=indices('board')
arm.animation_data.use_nla=False
print('Actions',[a.name for a in bpy.data.actions])
ends={}
for clip,duration in expected.items():
    act=next(a for a in bpy.data.actions if a.name.split('_'+name)[0]==clip or a.name.startswith(clip))
    arm.animation_data.action=act
    arm.animation_data.action_slot=act.slots[0]
    first,last=map(round,act.frame_range)
    assert last-first==duration,(clip,first,last)
    data=[]
    for t in range(duration+1):
        sc.frame_set(first+t)
        v=verts(o)
        data.append(v)
        assert np.isfinite(v).all() and np.abs(v).max()<6
        assert all(max(abs(s-1) for s in p.scale)<1e-4 for p in arm.pose.bones)
        assert (arm.matrix_world@arm.pose.bones['root'].head).length<.0001
        if not big:
            assert abs(np.linalg.norm(v[deck[0]]-v[deck[len(deck)//2]])-np.linalg.norm(data[0][deck[0]]-data[0][deck[len(deck)//2]]))<.0001
        if t in (0,duration//2,duration) or (clip=='Attack' and t==(24 if big else 20)):
            for mesh in meshes[1:]:
                sample=verts(mesh)
                assert np.isfinite(sample).all() and np.abs(sample).max()<6
                assert (np.abs(sample.mean(axis=0)-v.mean(axis=0))<1.4).all()
        if clip=='Run':
            for i,mesh in enumerate(meshes):
                np.save(work/(name+'_lod'+str(i)+'_'+str(t)+'.npy'),verts(mesh))
    d=np.stack(data)
    ends[clip]=(d[0],d[-1])
    np.save(work/(name+'_'+clip+'.npy'),d)
    print(clip,duration,'z',np.round([d[:,:,2].min(),d[:,:,2].max()],4),'closure',round(float(np.abs(d[-1]-d[0]).max()),6),flush=True)
    if clip in ('Run','Idle','Cheer','Ride','Slide','Attack'):assert np.abs(d[-1]-d[0]).max()<.0001
    if clip=='Run':
        assert (2.5 if big else 1.75)<d[:,:,2].max()<(3.3 if big else 2.4)
        n=6 if big else 5
        for start,ix in zip([0,duration//2],feet):
            contact=d[start:start+n+1,ix].copy()
            contact[:,:,1]-=np.arange(n+1)[:,None]*((3.4 if big else 4)/30)
            assert abs(contact[:,:,2].min(axis=1)).max()<.0001
            assert np.ptp(contact,axis=0).max()<.0001
            print('stance floor',contact[:,:,2].min(axis=1),'residual mm',np.ptp(contact,axis=0).max()*1000)
    if clip=='Attack':
        hit=24 if big else 20
        tip=d[:,np.concatenate([indices('hand.L'),indices('hand.R')]) if big else deck,1].min(axis=1)
        assert -tip[hit]>1.6 and tip[hit]-tip.min()<.01
        print('reach',np.round(-tip,2),'hit reach',-tip[hit])
assert np.abs(ends['Slide'][0]-ends['GetUp'][0]).max()<.0001
assert np.abs(ends['Run'][0]-ends['Hit'][0]).max()<.0001
print('Slide / GetUp',np.abs(ends['Slide'][0]-ends['GetUp'][0]).max())
print('Verified',name)
