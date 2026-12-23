# verify_surfers.py [surfer-dance|breaker-dance]: plays every clip in the .blend and in the GLB and compares hands, feet and head
import bpy,os,sys
N=sys.argv[-1] if sys.argv[-1].endswith('-dance') else 'surfer-super'
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B=('hand.L','hand.R','foot.L','foot.R','head');bad=[]
def run(glb):
 if glb:bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=R+'/%s.glb'%N)
 else:bpy.ops.wm.open_mainfile(filepath=R+'/%s.blend'%N,load_ui=False)
 s=bpy.context.scene;a=next(o for o in bpy.data.objects if o.type=='ARMATURE');n=bpy.data.objects.new('wake',None);s.collection.objects.link(n);d={};T=list(a.animation_data.nla_tracks);a.animation_data.action=None
 for t in T:
  for u in T:u.mute=u!=t
  a.animation_data.use_nla=False;a.animation_data.use_nla=True;o=t.strips[0].frame_start-1;e=int(round(t.strips[0].frame_end-o));P=[]
  for k in range(5):s.frame_set(int(round(1+o+k*(e-1)/4)));v=a.evaluated_get(bpy.context.evaluated_depsgraph_get());P.append([a.matrix_world@v.pose.bones[b].head for b in B])
  d[t.name]=P
 return d
x,y=run(False),run(True)
for c in x:
 mv=max((p-q).length for a in x[c] for p,q in zip(a,x[c][0]))
 if c not in y:bad.append('no '+c);continue
 df=max((p-q).length for a,b in zip(x[c],y[c]) for p,q in zip(a,b));print('OUT clip',c,'moves up to %.2f m, GLB differs by %.4f m'%(mv,df))
 if df>.01 or mv<.03:bad.append(c)
print('OUT PROBLEMS',bad)
