"""Add the foundations, chains and bollards to the kit."""
import bpy,os
s=bpy.context.scene;kc=next(c for c in s.collection.children if 'kit' in c.name)
for o in [o for o in kc.objects if o.name.startswith(('Foundation','Link'))]:bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
with bpy.data.libraries.load(os.path.abspath('work/links.blend')) as (a,b):b.meshes=sorted(a.meshes)
for i,me in enumerate(b.meshes):
 for k,m in enumerate(me.materials):   # share the kit's own materials
  own=bpy.data.materials.get(m.name.rsplit('.',1)[0])
  if own:me.materials[k]=own
 o=bpy.data.objects.new(me.name,me);kc.objects.link(o);o.location=((i%4)*48,-45-(i//4)*48,0);o.asset_mark()
bpy.ops.outliner.orphans_purge(do_recursive=True)
print('kit objects',len(kc.objects),'assets',sum(o.asset_data is not None for o in kc.objects),[m.name for m in bpy.data.materials])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('kit.blend'),compress=True)
