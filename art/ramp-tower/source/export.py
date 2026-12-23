"""Makes the GLB files from the finished .blend, nothing else needed. From art/ramp-tower:
blender -b ramp-tower.blend --factory-startup --python-exit-code 1 -P source/export.py            all four
blender -b ramp-tower.blend --factory-startup --python-exit-code 1 -P source/export.py -- lod1    only one of tower, lod1, lod2, collision"""
import bpy,os,sys,json
D=os.path.dirname(bpy.data.filepath);J=json.load(open(D+'/parts.json'));O=bpy.data.objects;arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
SETS=dict(tower=('ramp-tower.glb',list(J['parts'])),lod1=('ramp-tower-lod1.glb',[n+'_LOD1' for n in J['parts']]),lod2=('ramp-tower-lod2.glb',[n+'_LOD2' for n in J['parts']]),collision=('ramp-tower-collision.glb',list(J['collision'])))
for c in bpy.data.collections:c.hide_viewport=c.hide_render=False
def show(l):l.hide_viewport=l.exclude=False;[show(c) for c in l.children]
show(bpy.context.view_layer.layer_collection)
for o in O:o.hide_viewport=False;o.hide_set(False)
for k in arg or SETS:
 file,names=SETS[k];missing=[n for n in names if n not in O];assert not missing,missing
 bpy.ops.object.select_all(action='DESELECT');[O[n].select_set(True) for n in names];bpy.context.view_layer.objects.active=O[names[0]]
 bpy.ops.export_scene.gltf(filepath=D+'/'+file,use_selection=True,export_yup=True,export_animations=False,export_materials='NONE' if k=='collision' else 'EXPORT');print('OUT',file,len(names),'parts')
