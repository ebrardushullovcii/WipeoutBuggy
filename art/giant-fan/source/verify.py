"""Reopen the delivered files and compare. blender -b --factory-startup -P verify.py"""
import bpy,os,json
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=json.load(open(D+'/parts.json'))
def world(o):
    m=o.matrix_parent_inverse@o.matrix_basis
    return world(o.parent)@m if o.parent else m
def info():                      # hidden parts have stale matrix_world, so walk the parents
    bpy.context.view_layer.update();return {o.name:(tuple(round(v,3) for v in world(o).translation),len(o.data.polygons) and sum(len(p.vertices)-2 for p in o.data.polygons),o.parent.name if o.parent else None) for o in bpy.data.objects if o.type=='MESH'}
bpy.ops.wm.open_mainfile(filepath=D+'/giant-fan.blend');a=info()
print('VERIFY blend',len(a),'parts, images',[(i.name,tuple(i.size),'packed' if i.packed_file else 'NOT PACKED') for i in bpy.data.images if i.type=='IMAGE'],'visible',sorted(o.name for o in bpy.data.objects if not o.hide_render)==sorted(J['core']))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=D+'/giant-fan.glb');b=info()
print('VERIFY glb',len(b),'parts, images',[(i.name,tuple(i.size)) for i in bpy.data.images if i.type=='IMAGE'],'materials',[m.name for m in bpy.data.materials])
bad=[n for n in a if n not in b or max(abs(x-y) for x,y in zip(a[n][0],b[n][0]))>.01 or a[n][1]!=b[n][1] or a[n][2]!=b[n][2]]
print('VERIFY mismatches between blend and glb',[(n,a[n],b.get(n)) for n in bad][:6],len(bad))
for n in('GF_Base','GF_Yaw','GF_Tilt'):print('VERIFY pivot',n,a[n][0])
for h in range(7):
    for t in range(7):
        if min(h,t)<=2:
            on=set(J['core'])
            for k in[f'H{i+1}' for i in range(h)]+[f'T{i+1}' for i in range(t)]:on|=set(J['tiers'][k]['show']);on-=set(J['tiers'][k]['hide'])
            print(f'COMBO H{h}T{t}',sum(a[n][1] for n in on))
