# Writes the finished files: build.py builder|hotel coast|desert|dam   -> ../<name>-<place>.blend and .glb (the .glb is only for check.py)
import os;exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py'),encoding='utf8').read(),'base','exec'))
WHAT,WHERE=ARGS;NAME=WHAT+'-'+WHERE;D=bpy.data;GLB=ARGS[2] if len(ARGS)>2 else ROOT+'/work';os.makedirs(GLB,exist_ok=True)
def flag_up(t):return ease([(38,0),(44,1),(48,.55),(52,1.12),(56,1)],t)   # the same as in moves.py
if WHAT=='builder':
 exec(open(SRC+'/builder.py',encoding='utf8').read());S=start(WHERE.capitalize());exec(compile(open(SRC+'/moves.py',encoding='utf8').read(),'moves','exec'));setup_moves()
 new=[builder(WHERE,d) for d in range(4)];bake(ARM,BUILD);own=set(BUILD);rig=ARM
else:
 S=begin();S.render.fps=30;globals()['COL']=S.collection;MAT.clear();[D.materials.remove(m) for m in list(D.materials)];materials(WHERE.capitalize());exec(open(SRC+'/hotel.py',encoding='utf8').read());rig=hotel_rig()
 new=[STAGES[s](WHERE,d,rig) for s in STAGES for d in range(3)];own=set(HOTEL);rig.animation_data_create()
 for n,(k,fn) in HOTEL.items():
  a=D.actions.new(n);a.use_fake_user=True;rig.animation_data.action=a;last={}
  for f in range(1,k+1):
   place(rig,fn(1 if n=='Hotel_Open' and f==k else f))
   for p in rig.pose.bones:
    q=p.rotation_quaternion.copy()
    if p.name in last and last[p.name].dot(q)<0:p.rotation_quaternion=q=-q
    last[p.name]=q
    for c in('location','rotation_quaternion','scale'):p.keyframe_insert(c,frame=f,group=p.name)
for a in list(D.actions):
 if a.name not in own:D.actions.remove(a)
for o in list(D.objects):
 if o is not rig and o not in new:D.objects.remove(o)
for o in new:
 for c in list(o.users_collection):c.objects.unlink(o)
 S.collection.objects.link(o);w=[len([g for g in v.groups if g.weight>0]) for v in o.data.vertices];print('RESULT',NAME,o.name,tris(o),'most bones',max(w or [0]),'size',[round(x,2) for x in o.dimensions])
for c in list(D.collections):D.collections.remove(c)
rig.name=rig.data.name='surfer-crowd' if WHAT=='builder' else 'hotel';rig.animation_data.action=None
for t in list(rig.animation_data.nla_tracks):rig.animation_data.nla_tracks.remove(t)
for p in rig.pose.bones:p.matrix_basis=I4.copy()
S.frame_start=1;S.frame_end=61;S.frame_set(1);D.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in [rig]+new];bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=GLB+'/%s.glb'%NAME,use_selection=True,export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_anim_single_armature=True,export_influence_nb=4)
# open the file and see something good: only the near version, and of the hotel only the open one
for o in new:h=o.name not in('builder_LOD0','hotel_open_LOD0');o.hide_render=h;o.hide_set(h)
bpy.ops.object.select_all(action='DESELECT');bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%NAME,compress=True)
print('RESULT saved',NAME,sorted(a.name for a in D.actions),round(os.path.getsize(ROOT+'/%s.blend'%NAME)/1e6,1),'MB')
