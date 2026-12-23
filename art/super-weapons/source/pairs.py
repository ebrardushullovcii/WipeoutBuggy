# Do the car parts of two super weapons get in each other's way? Every pair, every clip, every third frame
import os,sys;D_=os.path.dirname(os.path.abspath(__file__));exec(open(D_+'/kit.py').read())
from mathutils.bvhtree import BVHTree
P={'PinballMachine':('pinball',(0,.30,2.18),0),'TsunamiFlippers':('tsunami',(0,0,0),0),'SharkWasher':('sharknado',(0,.28,2.18),0),'SharkWasher at the back':('sharknado',(-.20,2.40,.47),0),'BathTub':('nuclear-ducks',(-1.04,1.06,1.31),180),'RexMortar':('meteor-shower',(1.02,1.04,1.31),0),'SauceDancer':('fire-tornado',(-.56,1.835,.78),0)};TR={}
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.fps=30
for n,(f,p,z) in P.items():
 with bpy.data.libraries.load(ROOT+'/%s.blend'%f) as (x,y):y.objects=x.objects
 O={o.name.split('.')[0]:o for o in y.objects if o};k=n.split(' ')[0];r=O[k];keep=[r]+list(r.children_recursive);[S.collection.objects.link(o) for o in keep];r.parent=None;r.matrix_world=T(p,(0,0,z));rig=next(o for o in keep if o.type=='ARMATURE');TR[n]=[]
 for t in rig.animation_data.nla_tracks:
  for u in rig.animation_data.nla_tracks:u.mute=u!=t
  for fr in range(1,int(t.strips[0].frame_end)+1,3):
   S.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
   for o in keep:
    if o.type=='MESH' and '_LOD' not in o.name and ('HitchArms' not in o.name or 'back' in n):e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();TR[n].append(BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[q.vertices[:] for q in m.loop_triangles]))
 for o in keep:bpy.data.objects.remove(o,do_unlink=True)
N=list(P)
for i,a in enumerate(N):
 for b in N[i+1:]:
  if a.split()[0]==b.split()[0]:continue
  h=sum(1 for x in TR[a] for y in TR[b] if x.overlap(y))
  if h:print('OUT',a,'+',b,'touch in %d%% of the moments'%max(1,100*h/len(TR[a])/len(TR[b])),flush=True)
print('OUT pairs done',{n:len(t) for n,t in TR.items()})
