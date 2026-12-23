# Do the clips of all weapons fit him? Plays every one on the crowd's surfer and on his skeleton and compares the bones. Also says whether the collarbones ever move, because his rod and moon hang on them
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());D=bpy.data;ART=os.path.dirname(ROOT);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;bad=[];n=0;far=0
def bring(f):
 with D.libraries.load(f) as (a,b):b.objects=['surfer-crowd']
 o=b.objects[0];S.collection.objects.link(o);return o
R=[bring(ART+'/surfers/crowd/surfer-crowd.blend')]+[bring(ROOT+'/lullaby-%s.blend'%l) for l in('coast','desert','dam')]
for f in('surfers/crowd/surfer-crowd','more-weapons/surfer-actions','super-weapons/surfer-super','last-weapons/surfer-last'):
 with D.libraries.load(ART+'/'+f+'.blend') as (a,b):b.actions=list(a.actions)
 for a in b.actions:
  n+=1;e=int(a.frame_range[1])
  for q in sorted({1,e//3,2*e//3,e}):
   M=[]
   for arm in R:
    arm.animation_data_create()
    for t in arm.animation_data.nla_tracks:t.mute=True
    for p in arm.pose.bones:p.matrix_basis=I4.copy()
    arm.animation_data.use_nla=False;arm.animation_data.action=a;arm.animation_data.action_slot=a.slots[0]
   S.frame_set(q);bpy.context.view_layer.update()
   for arm in R:M.append({p.name:p.matrix.copy() for p in arm.pose.bones})
   w=max((x[k].translation-M[0][k].translation).length for x in M[1:] for k in M[0])
   if w>.001:bad.append((a.name,q,round(w,3)))
   for s in 'LR':
    c=M[1]['chest'].inverted()@M[1]['clavicle.'+s];r=R[1].data.bones['chest'].matrix_local.inverted()@R[1].data.bones['clavicle.'+s].matrix_local;far=max(far,(c.translation-r.translation).length,(c.to_quaternion().rotation_difference(r.to_quaternion())).angle)
print('RESULT',n,'clips on 3 looks, collarbones move at most %.4f'%far);print('RESULT PROBLEMS',bad[:12])
