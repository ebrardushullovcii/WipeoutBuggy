# Do the clips of all weapons fit the new enemies? Plays every one of them on the rubber surfer, the leader and the gear, and compares them with the surfer they were made for
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());D=bpy.data;ART=os.path.dirname(ROOT);S=begin();bad=[];n=0
def bring(f,mesh):
 with D.libraries.load(f) as (a,b):b.objects=[q for q in a.objects if q in mesh or q=='surfer-crowd']
 o=[x for x in b.objects if x];[S.collection.objects.link(x) for x in o];return next(x for x in o if x.type=='ARMATURE'),[x for x in o if x.type=='MESH']
R=[bring(ART+'/surfers/crowd/surfer-crowd.blend',['surfer-luna_LOD3']),bring(ROOT+'/rubber.blend',['surfer-rubber_LOD3']),bring(ROOT+'/leader.blend',['surfer-leader_LOD3']),bring(ROOT+'/tough-coast.blend',['tough2-luna_LOD3'])]
for f in('more-weapons/surfer-actions','super-weapons/surfer-super','last-weapons/surfer-last'):
 with D.libraries.load(ART+'/'+f+'.blend') as (a,b):b.actions=[x for x in a.actions if x.startswith('Surfer_')]
 for a in b.actions:
  n+=1;used={c.data_path.split('"')[1] for c in curves(a) if '"' in c.data_path};e=int(a.frame_range[1]);miss=used-{b_.name for b_ in R[1][0].data.bones}
  if miss:bad.append((a.name,sorted(miss)))
  for q in(1,e//2,e):
   M=[]
   for arm,ms in R:
    if not arm.animation_data:arm.animation_data_create()
    for p in arm.pose.bones:p.matrix_basis=I4.copy()
    arm.animation_data.use_nla=False;arm.animation_data.action=a;arm.animation_data.action_slot=a.slots[0]
   S.frame_set(q);bpy.context.view_layer.update()
   for arm,ms in R:M.append([arm.pose.bones[k].matrix.translation.copy() for k in('head','hand.R','foot.L','chest')])
   w=max((x-y).length for m in M[1:] for x,y in zip(m,M[0]))
   if w>.001:bad.append((a.name,q,round(w,3)))
print('RESULT',n,'weapon clips played on',len(R)-1,'new figures');print('RESULT PROBLEMS',bad[:10])
