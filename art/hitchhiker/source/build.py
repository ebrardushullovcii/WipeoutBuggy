# Writes the finished file for one map: build.py Coast|Desert|Dam -> ../hitchhiker-<map>.blend, and a .glb in ../work that check.py loads again
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());exec(open(SRC+'/people_hitch.py').read())
MAP=ARGS[0];D=bpy.data;S=start(MAP);FEET=light();exec(open(SRC+'/moves.py').read());exec(open(SRC+'/tent.py').read());NAME='hitchhiker-'+MAP.lower()
new=[hitchhiker(d) for d in range(4)];tents=[tent(d) for d in range(3)];bake(ARM,HITCH)
for a in list(D.actions):
 if a.name not in HITCH:D.actions.remove(a)
for o in list(D.objects):
 if o is not ARM and o not in new+tents:D.objects.remove(o)
for o in new+tents:
 o.hide_viewport=False;o.hide_set(False);o.hide_render=False
 for c in list(o.users_collection):c.objects.unlink(o)
 S.collection.objects.link(o)
for o in new:
 # the game bakes three bones per corner
 for v in o.data.vertices:
  g=sorted(((x.weight,x.group) for x in v.groups if x.weight>0),reverse=True);[o.vertex_groups[i].remove([v.index]) for w,i in g[3:]];s=sum(w for w,_ in g[:3]);[o.vertex_groups[i].add([v.index],w/s,'REPLACE') for w,i in g[:3]]
 w=[len([g for g in v.groups if g.weight>0]) for v in o.data.vertices];print('RESULT',o.name,tris(o),'most bones',max(w),'fewest',min(w),'size',[round(x,2) for x in o.dimensions])
# the tent stands on its own middle, so that it can open by growing. at says where, seen from his root
AT=V((0,-.67,0));a=D.actions.new('Tent_Open');a.use_fake_user=True
for o in tents:
 o.data.transform(Matrix.Translation(-AT));o.location=AT;o['at']=tuple(AT);print('RESULT',o.name,tris(o),[round(x,2) for x in o.dimensions])
o=tents[0];o.animation_data_create();o.animation_data.action=a
for f,x,z in((1,.05,.02),(3,.45,.30),(5,1.06,1.18),(7,1.0,.94),(9,1.0,1.03),(11,1.0,1.0)):o.scale=(x,x,z);o.keyframe_insert('scale',frame=f)
o.animation_data.action=None;o.scale=(1,1,1);t=o.animation_data.nla_tracks.new();t.name='Tent_Open';t.strips.new('Tent_Open',1,a);t.mute=True
for c in list(D.collections):D.collections.remove(c)
ARM.name=ARM.data.name='surfer-crowd';ARM.animation_data.action=None
for t in list(ARM.animation_data.nla_tracks):ARM.animation_data.nla_tracks.remove(t)
for p in ARM.pose.bones:p.matrix_basis=I4.copy()
S.frame_start=1;S.frame_end=71;S.frame_set(1);D.orphans_purge(do_recursive=True)
for o in new+tents:o.hide_render=o is not new[0]
bpy.ops.file.pack_all();
for i in D.images:
 if i.packed_files:
  # no folders of this computer in the file
  i.filepath_raw='//source/maps/'+os.path.basename(i.filepath_raw)
  for p in i.packed_files:p.filepath=i.filepath_raw
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%NAME,compress=True,relative_remap=False)
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in [ARM]+new+tents];bpy.context.view_layer.objects.active=ARM
bpy.ops.export_scene.gltf(filepath=WORK+'/%s.glb'%NAME,use_selection=True,export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_anim_single_armature=True,export_influence_nb=4)
print('RESULT saved',NAME,len(D.actions),'clips, blend %.1f MB'%(os.path.getsize(ROOT+'/%s.blend'%NAME)/1e6))
