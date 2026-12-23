# check.py rubber|leader|chain|tough-coast|tough-desert|leader-chest: loads the .glb again and compares it with the .blend. For the chain it also measures whether the hands meet
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());D=bpy.data;N=ARGS[0];bad=[]
def arm_():return next(o for o in D.objects if o.type=='ARMATURE')
def box(o):e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();P=[o.matrix_world@v.co for v in m.vertices];r=[f(p[i] for p in P) for i in range(3) for f in(min,max)];e.to_mesh_clear();return r
def act(a,name,f):
 a.animation_data.use_nla=False;x=next(q for q in D.actions if q.name.split('.')[0].split('_surfer-crowd')[0]==name);a.animation_data.action=x;a.animation_data.action_slot=x.slots[0];bpy.context.scene.frame_set(int(f+x.frame_range[0]-1));bpy.context.view_layer.update()
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%N,load_ui=False);A=arm_();bones=sorted(b.name for b in A.data.bones);CL={a.name:int(a.frame_range[1]) for a in D.actions};T0={o.name:tris(o) for o in D.objects if o.type=='MESH' and not o.name.startswith('LootBox')};W={}
own={c:n for c,n in CL.items() if not c.startswith('Loot_')}
if N!='leader-chest':
 for o in D.objects:o.hide_viewport=False;o.hide_set(False)
 near=[n for n in T0 if n.endswith('LOD0')][:3]
 for c,n in own.items():
  for f in(1,n//2,n):act(A,c,f);W[c,f]={k:box(D.objects[k]) for k in near}
  if any(q in c for q in('Run','Sway','Kick','Weak','Pump','March')) and c!='Run':
   g=max(abs(x-y) for k in near for x,y in zip(W[c,1][k],W[c,n][k]))
   if g>.003:bad.append('loop %s jumps %.3f'%(c,g))
if N=='chain':
 def fists(c,f):
  act(A,c,f);r={}
  for s in 'RL':p=A.pose.bones['hand.'+s];q=A.pose.bones['forearm.'+s];d=(q.tail-q.head).normalized();r[s]=p.head+d*.075
  return r
 for tight,h in((0,.80),(1,.62)):
  L=[c for c in own if c in(('Chain_Sway','Chain_Kick','Chain_Weak') if not tight else ('Chain_Sway_Tight','Chain_Weak_Tight'))]
  for n in(8,10,12):
   R=h/tan(pi/n);w=0
   for f in range(1,50,4):
    F={c:fists(c,f) for c in L}
    for a in L:
     for b in L:
      m=[Matrix.Rotation(t,4,'Z')@Matrix.Translation((0,R,0)) for t in(0,-tau/n)];w=max(w,(m[0]@F[a]['L']-m[1]@F[b]['R']).length)
   print('RESULT ring of',n,'tight' if tight else 'wide','radius %.2f'%R,'worst gap between hands %.1f cm'%(w*100))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=ROOT+'/%s.glb'%N);A=arm_();M={o.name:o for o in D.objects if o.type=='MESH'}
for n,t in T0.items():
 if n not in M:bad.append('missing '+n)
 elif abs(tris(M[n])-t)>4:bad.append('triangles %s %d %d'%(n,t,tris(M[n])))
if sorted(b.name for b in A.data.bones)!=bones:bad.append('bones differ')
have={a.name.split('.')[0].split('_surfer-crowd')[0] for a in D.actions}|{t.name for o in D.objects if o.animation_data for t in o.animation_data.nla_tracks}
for c in own:
 if c not in have:bad.append('clip lost '+c)
worst=0
for (c,f),w in W.items():
 if any(q.name.split('.')[0].split('_surfer-crowd')[0]==c for q in D.actions):
  act(A,c,f)
  for k,b in w.items():worst=max(worst,max(abs(x-y) for x,y in zip(b,box(M[k]))))
if worst>.02:bad.append('pose differs %.3f'%worst)
print('RESULT',N,len(T0),'meshes',len(bones),'bones, clips',CL,'worst difference %.4f m'%worst);print('RESULT PROBLEMS',bad)
