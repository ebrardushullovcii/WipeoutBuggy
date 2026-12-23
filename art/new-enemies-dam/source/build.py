# Writes the finished files: build.py rubber | leader | tough   -> ../<name>-dam.blend and .glb
# Skeleton and clips are appended from ../../new-enemies, not made again, so rubber surfer and leader move exactly as on the other maps.
import os,sys;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py')).read())
WHO=[a for a in sys.argv if a in('rubber','leader','tough')][0];D=bpy.data;S=start('Dam','surfers/crowd/surfer-crowd.blend');NAME=WHO+'-dam'
if WHO=='tough':new=[tough_dam(1,'',d) for d in range(4)]+[tough_dam(2,k,d) for k in LOOKS for d in range(4)]+loose_dam();keep={'Run'}
else:
 new=[(rubber_dam if WHO=='rubber' else leader_dam)(d) for d in range(4)]
 with D.libraries.load(ART+'/new-enemies/%s.blend'%WHO) as (a,b):b.actions=list(a.actions)
 keep={a.name for a in b.actions}
 for a in b.actions:a.use_fake_user=True
for a in list(D.actions):
 if a.name not in keep:D.actions.remove(a)
for o in list(D.objects):
 if o is not ARM and o not in new:D.objects.remove(o)
for o in new:
 o.hide_viewport=False;o.hide_set(False);o.hide_render=False
 for c in list(o.users_collection):c.objects.unlink(o)
 S.collection.objects.link(o)
 for v in o.data.vertices:      # four bones at most, adding up to one
  g=sorted(((a.weight,a.group) for a in v.groups if a.weight>0),reverse=True);t=sum(w for w,_ in g[:4]) or 1
  if len(g)>4:
   for w,i in g[4:]:o.vertex_groups[i].remove([v.index])
   for w,i in g[:4]:o.vertex_groups[i].add([v.index],w/t,'REPLACE')
 print('RESULT',o.name,tris(o),'size',[round(x,2) for x in o.dimensions])
for c in list(D.collections):D.collections.remove(c)
ARM.name=ARM.data.name='surfer-crowd'
if ARM.animation_data:
 ARM.animation_data.action=None
 for t in list(ARM.animation_data.nla_tracks):ARM.animation_data.nla_tracks.remove(t)
for p in ARM.pose.bones:p.matrix_basis=I4.copy()
S.frame_start=1;S.frame_end=60;S.frame_set(1);D.orphans_purge(do_recursive=True);bpy.ops.file.pack_all()
for i in D.images:
 if i.packed_file:
  i.filepath_raw='//source/maps/'+i.name
  for q in i.packed_files:q.filepath=i.filepath_raw
for o in new:o.hide_render=not o.name.endswith('LOD0')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%NAME,compress=True)
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in [ARM]+new];bpy.context.view_layer.objects.active=ARM
bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%NAME,use_selection=True,export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_anim_single_armature=True,export_influence_nb=4)
print('RESULT saved',NAME,sorted(a.name for a in D.actions))
