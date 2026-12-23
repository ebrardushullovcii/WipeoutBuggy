"""Opens the lifeguard GLBs again and checks skeleton, weights and every move.   sh run.sh "verify guards" verify_guards.py Lifeguard|Muscle|Hunk"""
import bpy,sys,os,json,numpy as np
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PRE=sys.argv[-1];F=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/work/lifeguards.json'))[PRE];bad=0
def check(ok,t):
 global bad;bad+=not ok;print('OUT','ok  ' if ok else 'FAIL',PRE,t)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.fps=30;bpy.ops.import_scene.gltf(filepath=D+'/'+dict(Lifeguard='lifeguard',Muscle='lifeguard-muscle',Hunk='lifeguard-hunk')[PRE]+'.glb')
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');M={o.name:o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(PRE)};k=F['size']
check(set(M)=={PRE+'_'+n for n in F['triangles']},'%d meshes'%len(M));check(len(arm.data.bones)==F['bones'],'%d bones'%len(arm.data.bones))
check(all(len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.01 for o in M.values() for v in o.data.vertices),'at most four bones per point, adding up to one')
check(len([i for i in bpy.data.images if i.size[0]])==2,'two maps')
A={a.name.split('_'+PRE)[0].split('.')[0]:a for a in bpy.data.actions};check(set(A)==set(F['moves']),'moves: '+' '.join(sorted(A)))
o=M[PRE+'_Body_LOD0'];feet={o.vertex_groups['foot.L'].index,o.vertex_groups['foot.R'].index};n=len(o.data.vertices)
def pts():
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;a=np.empty(n*3,'f');e.vertices.foreach_get('co',a);return a.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T
arm.animation_data.use_nla=False
for c,m in F['moves'].items():
 a=A[c];arm.animation_data.action=a;arm.animation_data.action_slot=a.slots[0];f0=a.frame_range[0];N=m['frames'];L=[]
 for t in range(0,N+1,max(1,N//12)):s.frame_set(int(round(f0+t)));L.append(pts())
 s.frame_set(int(round(f0+N)));end=pts();lo=min(p[:,2].min() for p in L)/k;hi=max(np.abs(p).max() for p in L)/k;ok=abs(a.frame_range[1]-a.frame_range[0]-N)<1.1 and hi<4.5 and (lo>-.16 or c=='Hold')
 if m['loop']:gap=float(np.abs(end-L[0]).max())/k;ok&=gap<.01
 check(ok,'%s: %d frames, lowest point %.2f m%s'%(c,N,lo*k,', loops cleanly' if m['loop'] else ''))
print('OUT',PRE,'ALL GOOD' if not bad else '%d PROBLEMS'%bad);sys.exit(bad>0)
