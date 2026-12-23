# Writes the finished files: build.py rubber | leader | chain | tough coast | tough desert   -> ../<name>.blend and .glb
import os,json;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());exec(open(SRC+'/people.py').read());exec(open(SRC+'/moves.py').read())
WHO=ARGS[0];WHERE=ARGS[1] if len(ARGS)>1 else 'coast';D=bpy.data;S=start(WHERE.capitalize(),'surfers/crowd/surfer-crowd.blend' if WHERE=='coast' else 'surfers/crowd-desert/surfer-desert.blend');NAME=WHO if WHO!='tough' else 'tough-'+WHERE
src=D.objects['surfer-luna_LOD3' if WHO=='rubber' else 'surfer-kip_LOD3'];FEET=src.copy();FEET.data=src.data.copy();S.collection.objects.link(FEET);bm=bmesh.new();bm.from_mesh(FEET.data);dl=bm.verts.layers.deform.active;gb=FEET.vertex_groups['board'].index;bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[dl].get(gb,0)>.5],context='VERTS');bm.to_mesh(FEET.data);bm.free()
new=[]
if WHO in('rubber','leader'):new=[(rubber if WHO=='rubber' else leader)(d) for d in range(4)]
if WHO=='tough':new=[tough(1,'',WHERE,d) for d in range(4)]+[tough(2,k,WHERE,d) for k in LOOKS for d in range(4)]+(loose() if WHERE=='coast' else [])
if WHO=='chain':new=[D.objects['surfer-kip_LOD0']]
if WHO in('rubber','leader','chain'):bake(ARM,dict(rubber=RUBBER,leader=LEADER,chain=CHAIN)[WHO])
own=set(dict(rubber=RUBBER,leader=LEADER,chain=CHAIN).get(WHO,{}))
for a in list(D.actions):
 if a.name not in own and WHO!='tough':D.actions.remove(a)
 elif WHO=='tough' and a.name!='Run':D.actions.remove(a)
for o in list(D.objects):
 if o is not ARM and o not in new:D.objects.remove(o)
for o in new:
 o.hide_viewport=False;o.hide_set(False);o.hide_render=False
 for c in list(o.users_collection):c.objects.unlink(o)
 S.collection.objects.link(o);w=[len([g for g in v.groups if g.weight>0]) for v in o.data.vertices];print('RESULT',o.name,tris(o),'most bones',max(w or [0]),'size',[round(x,2) for x in o.dimensions])
for c in list(D.collections):D.collections.remove(c)
ARM.name=ARM.data.name='surfer-crowd';ARM.animation_data.action=None
for t in list(ARM.animation_data.nla_tracks):ARM.animation_data.nla_tracks.remove(t)
for p in ARM.pose.bones:p.matrix_basis=I4.copy()
if WHO=='rubber':[ARM.__setitem__('note','Desert: swap NewEnemies_Coast for NewEnemies_Desert')]
S.frame_start=1;S.frame_end=60;S.frame_set(1);D.orphans_purge(do_recursive=True)
if WHO!='chain' and WHERE=='coast':
 i=D.images.load(SRC+'/maps/NewEnemies_Desert.png');i.use_fake_user=True;i.pack()
for i,o in enumerate(new):o.hide_render=not o.name.endswith('LOD0')
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%NAME,compress=True)
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in [ARM]+new];bpy.context.view_layer.objects.active=ARM
bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%NAME,use_selection=True,export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_anim_single_armature=True,export_influence_nb=4)
print('RESULT saved',NAME,sorted(a.name for a in D.actions))
