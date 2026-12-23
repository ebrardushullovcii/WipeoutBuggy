# Plays every surfer reaction on all six looks of the mixed crowd: same bones and rest pose, same movement, feet on the ground. `crowd_try.py picture` also draws one picture of all
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
ART=os.path.dirname(ROOT);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;D=bpy.data;S.world=D.worlds.new('w')
def bring(path,keep):
 with D.libraries.load(path) as (a,b):b.objects=[n for n in a.objects if keep(n)];b.actions=[n for n in a.actions if n.startswith('Surfer_')]
 [S.collection.objects.link(o) for o in b.objects];return b.objects,b.actions
A,acts=bring(ROOT+'/surfer-actions.blend',lambda n:n.startswith(('Kip','surfer')));B_,_=bring(ART+'/surfers/crowd/surfer-crowd.blend',lambda n:'LOD' not in n or n.endswith('_LOD0'))
ra=next(o for o in A if o.type=='ARMATURE');rb=next(o for o in B_ if o.type=='ARMATURE');bad=[]
for b in ra.data.bones:
 q=rb.data.bones.get(b.name);d=max(abs(b.matrix_local[i][j]-q.matrix_local[i][j]) for i in range(4) for j in range(4)) if q else 9
 if d>1e-3:bad.append('rest pose of %s %.3f'%(b.name,d))
if ra.animation_data:
 for t in ra.animation_data.nla_tracks:t.mute=True
for r in(ra,rb):r.animation_data or r.animation_data_create()
ms=sorted([o for o in B_ if o.type=='MESH'],key=lambda o:o.name);worst=0;low={}
for j,a in enumerate(sorted(acts,key=lambda a:a.name)):
 for r in(ra,rb):r.animation_data.action=a;r.animation_data.action_slot=a.slots[0]
 e=int(a.frame_range[1])
 for f in range(1,e+1,3):
  S.frame_set(f);bpy.context.view_layer.update();worst=max(worst,max((ra.pose.bones[b.name].matrix.translation-rb.pose.bones[b.name].matrix.translation).length for b in ra.data.bones))
 S.frame_set(e//3+1);rb.pose.bones['board'].scale=(.0001,)*3;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for i,o in enumerate(ms):
  m=D.meshes.new_from_object(o.evaluated_get(dg));g={b.name:b.index for b in o.vertex_groups};q=D.objects.new('try',m);S.collection.objects.link(q);z=min((v.co.z for v in m.vertices if v.co.length>.02),default=0);low.setdefault(a.name,[]).append(round(z,2));q.location=(i*1.9+(j//6)*12.4,0,-(j%6)*2.35+(1.0 if a.name.split('_')[1] in('Spun','Bubble','Dropped','Blasted') else 0));q.rotation_euler.z=radians(18)
for o in list(A)+list(B_):o.hide_render=True
print('RESULT lowest points',low);print('RESULT worst bone difference %.4f'%worst,'PROBLEMS',bad)
if 'picture' in ARGS:studio();snapshot('crowd_try',0,6,(10.9,0,-5.0),14.6,(1700,1000),8)
