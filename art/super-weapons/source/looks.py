# Do the surfer clips fit the other looks? Compares every skeleton in the sibling folders with the surfer's, then plays my clips on the animated surfer.
import bpy,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=os.path.dirname(R);bpy.ops.wm.read_factory_settings(use_empty=True)
def rigs(f):
 with bpy.data.libraries.load(f) as (x,y):y.objects=x.objects
 return [o for o in y.objects if o and o.type=='ARMATURE'],y.objects
base=rigs(R+'/surfer-super.blend')[0][0];B={b.name:(b.head_local.copy(),b.matrix_local.copy(),b.parent.name if b.parent else None) for b in base.data.bones}
for f in ['surfers/animated/surfer.blend']+['more-enemies/'+n for n in sorted(os.listdir(A+'/more-enemies')) if n.endswith('.blend')]+['surfers/crowd/'+n for n in sorted(os.listdir(A+'/surfers/crowd')) if n.endswith('.blend')]:
 try:rs,_=rigs(A+'/'+f)
 except Exception as e:print('OUT',f,'cannot open');continue
 for r in rs:
  Q=r.data.bones;miss=[n for n in B if n not in Q];same=[n for n in B if n in Q];tilt=max([max(abs(a-b) for x,y in zip(B[n][1].to_3x3(),Q[n].matrix_local.to_3x3()) for a,b in zip(x,y)) for n in same] or [9]);move=max([(B[n][0]-Q[n].head_local).length for n in same] or [9])
  print('OUT',f,r.name,len(Q),'bones, missing',miss if len(miss)<6 else len(miss),'| largest difference: axes %.3f, joints %.3f m'%(tilt,move))
