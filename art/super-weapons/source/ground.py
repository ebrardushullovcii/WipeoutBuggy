# How deep do pieces dip below their own ground in each clip? ground.py name mesh clip [clip ...]
import bpy,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--'];bpy.ops.wm.open_mainfile(filepath=R+'/%s.blend'%A[0],load_ui=False);s=bpy.context.scene;o=bpy.data.objects[A[1]];r=o.find_armature()
bpy.context.collection.objects.link(bpy.data.objects.new('wake',None))
for c in A[2:]:
 for t in r.animation_data.nla_tracks:t.mute=t.name!=c
 e=int(next(t for t in r.animation_data.nla_tracks if t.name==c).strips[0].frame_end);z=[]
 for f in range(1,e+1,2):s.frame_set(f);x=o.evaluated_get(bpy.context.evaluated_depsgraph_get());z.append((min((x.matrix_world@v.co).z for v in x.to_mesh().vertices),f))
 print('OUT',c,'lowest point %.2f m at frame %d'%min(z),flush=True)
