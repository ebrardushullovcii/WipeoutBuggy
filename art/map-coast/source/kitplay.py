"""Bring the playground's pieces into the kit and take out the ones the map no longer uses."""
import bpy,os
s=bpy.context.scene;kc=next(c for c in s.collection.children if 'kit' in c.name);d=bpy.data
with d.libraries.load(os.path.abspath('work/play-kit.blend')) as (a,b):b.meshes=sorted(a.meshes)
new={m.name.rsplit('.',1)[0] if m.name[-4:-3]=='.' else m.name for m in b.meshes}
for o in list(kc.objects):
 if o.name.rsplit('.',1)[0] in new or o.name.startswith(('Boathouse','Net shed','Piles • fish','Bridge • capstan','Ironwood')):d.objects.remove(o,do_unlink=True)
for m in list(d.meshes):                          # drop the old versions, keep the ones just loaded
 if m.users==0 and m not in b.meshes[:]:d.meshes.remove(m)
for i,me in enumerate(sorted(b.meshes,key=lambda m:m.name)):
 for k,m in enumerate(me.materials):
  own=d.materials.get(m.name.rsplit('.',1)[0])
  if own:me.materials[k]=own
 if me.name[-4:-3]=='.':me.name=me.name[:-4]
 o=d.objects.new(me.name,me);kc.objects.link(o);o.location=((i%5)*52,-150-(i//5)*60,0);o.asset_mark()
bpy.ops.outliner.orphans_purge(do_recursive=True);print('kit objects',len(kc.objects))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('kit.blend'),compress=True)
