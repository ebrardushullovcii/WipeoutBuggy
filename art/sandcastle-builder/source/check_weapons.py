# Do the clips of the crowd and of all weapons fit him? Plays every one on the builder and on the surfer they were made for, compares the joints, and measures how far the bucket moves against his head
import os;exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py'),encoding='utf8').read(),'base','exec'));D=bpy.data;S=begin();bad=[];n=0;far=(0,)
def bring(f,mesh):
 with D.libraries.load(f) as (a,b):b.objects=[q for q in a.objects if q in mesh or q=='surfer-crowd']
 o=[x for x in b.objects if x];[S.collection.objects.link(x) for x in o];return next(x for x in o if x.type=='ARMATURE')
R=[bring(ART+'/surfers/crowd/surfer-crowd.blend',[]),bring(ROOT+'/builder-coast.blend',[])];top=V((0,-.05,1.95))
for f in('surfers/crowd/surfer-crowd','more-weapons/surfer-actions','super-weapons/surfer-super','last-weapons/surfer-last'):
 with D.libraries.load(ART+'/'+f+'.blend') as (a,b):b.actions=list(a.actions)
 for a in [x for x in b.actions if x]:
  used={c.data_path.split('"')[1] for l in a.layers for s in l.strips for g in s.channelbags for c in g.fcurves if '"' in c.data_path}
  if 'head' not in used and 'chest' not in used:continue
  n+=1;e=int(a.frame_range[1])
  for arm in R:
   if not arm.animation_data:arm.animation_data_create()
   for p in arm.pose.bones:p.matrix_basis=I4.copy()
   arm.animation_data.use_nla=False;arm.animation_data.action=a;arm.animation_data.action_slot=a.slots[0]
  for q in sorted({1,e//4,e//2,3*e//4,e}):
   S.frame_set(q);bpy.context.view_layer.update();P=[{p.name:p.matrix.copy() for p in arm.pose.bones} for arm in R];w=max((P[0][k].translation-P[1][k].translation).length for k in P[0])
   if w>.001:bad.append((a.name,q,round(w,3)))
   m={k:P[1][k]@R[1].data.bones[k].matrix_local.inverted() for k in('head','neck')};s=(m['head'].inverted()@((m['head']@top)*.9+(m['neck']@top)*.1)-top).length;far=max(far,(round(s,3),a.name,q))
print('RESULT',n,'clips of the crowd and the weapons played on the builder. Bucket moves at most',far);print('RESULT PROBLEMS',bad[:12])
