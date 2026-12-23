# Writes the finished files: build.py coast | desert | dam   -> ../worried-mum[-desert|-dam].blend and .glb
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read());exec(open(SRC+'/mum.py').read());exec(open(SRC+'/moves.py').read())
W=ARGS[0];NAME=FILES[W];S=start(W);moves_ready();new=[]
for d in range(4):new+=[mum(d,W),stuff(d,W),holds('wings',d,W),holds('pot',d,W),wears(d,W),gear('wings',d,W),gear('pot',d,W)]
bake(ARM,MOVES)
for a in list(D.actions):
 if a.name not in MOVES:D.actions.remove(a)
for o in list(D.objects):
 if o is not ARM and o not in new:D.objects.remove(o)
for o in new:
 o.hide_viewport=False;o.hide_set(False)
 for c in list(o.users_collection):c.objects.unlink(o)
 S.collection.objects.link(o)
 for v in o.data.vertices:      # four bones at most, together exactly one
  q=sorted(((g.weight,g.group) for g in v.groups),reverse=True);t=sum(w for w,_ in q[:4]) or 1
  for w,i in q[4:]:o.vertex_groups[i].remove([v.index])
  for w,i in q[:4]:o.vertex_groups[i].add([v.index],w/t,'REPLACE')
 print('RESULT',o.name,tris(o),[round(x,2) for x in o.dimensions])
for c in list(D.collections):D.collections.remove(c)
ARM.name=ARM.data.name='surfer-crowd';ARM.animation_data.action=None
for t in list(ARM.animation_data.nla_tracks):ARM.animation_data.nla_tracks.remove(t)
for p in ARM.pose.bones:p.matrix_basis=I4.copy()
ARM['appear']='Mum_Dress: show mum-holds-wings or mum-holds-pot from frame %d to %d. Mum_Down: from frame %d hide mum-stuff, show mum-wears'%(DRESS['appear']+1,DRESS['clap'],DOWN['swap'])
S.frame_start=1;S.frame_end=77;S.frame_set(1);D.orphans_purge(do_recursive=True)
ARM.animation_data.use_nla=False;ARM.animation_data.action=D.actions['Mum_Run'];ARM.animation_data.action_slot=D.actions['Mum_Run'].slots[0];S.frame_set(1)
for o in new:h=o.name not in('surfer-mum_LOD0','mum-stuff_LOD0');o.hide_render=h;o.hide_set(h)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%NAME,compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in [ARM]+new:o.hide_set(False);o.hide_render=False;o.select_set(True)
bpy.context.view_layer.objects.active=ARM
bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%NAME,use_selection=True,export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_anim_single_armature=True,export_influence_nb=4)
print('RESULT saved',NAME,sorted(a.name for a in D.actions))
