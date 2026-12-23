"""Portable Blender 5.3 export. Read the finished .blends, including any hand edits."""
import sys
from pathlib import Path
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parent

def args():
    return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []

def signature(o):
    m=o.data
    bounds=np.array(o.bound_box)
    colors=m.color_attributes
    values=None
    if colors:
        a=colors[0]
        rgba=np.empty(len(a.data)*4,np.float32)
        a.data.foreach_get('color',rgba)
        values=rgba.reshape(-1,4)
        indices=np.empty(len(m.loops),np.int32)
        m.loops.foreach_get('vertex_index',indices)
        xyz=np.empty(len(m.vertices)*3,np.float32)
        m.vertices.foreach_get('co',xyz)
        if a.domain=='POINT':
            values=values[indices]
        values=np.unique(np.column_stack((xyz.reshape(-1,3)[indices],values)),axis=0)
    return len(m.loop_triangles),bounds,values

def pack(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    ctx=bpy.context
    for c in bpy.data.collections:
        c.hide_viewport=c.hide_render=False
    ctx.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    # ACTIVE exports RGBA when the paint is forced on a plain material. Wiring
    # just Color into Base Color can discard alpha in the glTF exporter.
    for m in bpy.data.materials:
        if m.name=='Sunbreak_Foliage':
            nt=m.node_tree
            socket=nt.nodes['Principled BSDF'].inputs['Base Color']
            for link in list(socket.links):
                nt.links.remove(link)
            socket.default_value=(1,1,1,1)
    files={}
    for o in list(ctx.scene.objects):
        if o.type!='MESH': continue
        o.location=(0,0,0)
        ctx.view_layer.update()
        o.select_set(True)
        ctx.view_layer.objects.active=o
        file=path.with_name(o.name+'.glb')
        files[file]=signature(o)
        bpy.ops.export_scene.gltf(filepath=str(file),use_selection=True,
            export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',
            export_all_vertex_colors=False,export_animations=False,export_extras=True)
        o.select_set(False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for file,(tris,bounds,colors) in files.items():
        bpy.ops.import_scene.gltf(filepath=str(file))
        o,=ctx.selected_objects
        actual,box,rgba=signature(o)
        assert actual==tris and np.allclose(box,bounds,atol=.0001),file
        assert np.allclose(o.matrix_world,np.eye(4),atol=.0001),file
        if colors is not None:
            assert len(o.material_slots)==1 and rgba is not None,file
            # Match every colour to its position. Import converts linear floats
            # to byte sRGB plus linear alpha, and may split shared vertices.
            lookup={}
            for sample in rgba:
                lookup.setdefault(tuple(sample[:3]),[]).append(sample[3:])
            for sample in colors:
                candidates=lookup.get(tuple(sample[:3]),())
                assert any(max(abs(c-sample[3:]))<.006 for c in candidates),(file,sample)
            assert np.ptp(rgba[:,-1])>.01,file
        print('Verified',file.stem,tris,flush=True)
    print('Round trip OK',path.stem,len(files),flush=True)

if __name__=='__main__':
    for file in ([ROOT/(n+'.blend') for n in args()] or sorted(ROOT.glob('*.blend'))):
        pack(file)
