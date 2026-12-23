# check.py builder|hotel coast|desert|dam: budgets, bones per point, closed loops, and the exported .glb against the .blend
import os;exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py'),encoding='utf8').read(),'base','exec'))
WHAT,WHERE=ARGS;N=WHAT+'-'+WHERE;D=bpy.data;bad=[];MAX=(14000,5000,1700,670) if WHAT=='builder' else (3500,1200,400);LOOPS=('Build_Run','Build_Dig','Hotel_Open')
def arm_():return next(o for o in D.objects if o.type=='ARMATURE')
def pts(o):e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();r=[o.matrix_world@v.co for v in m.vertices];e.to_mesh_clear();return r
def box(P):return [f(p[i] for p in P) for i in range(3) for f in(min,max)]
def clean(n):return n.split('.')[0].split('_surfer-crowd')[0].removesuffix('_hotel')
def act(a,name,f):
 a.animation_data_create();a.animation_data.use_nla=False;x=next(q for q in D.actions if clean(q.name)==name);a.animation_data.action=x;a.animation_data.action_slot=x.slots[0];bpy.context.scene.frame_set(int(f+x.frame_range[0]-1));bpy.context.view_layer.update()
def rest(a):return {b.name:b.matrix_local.copy() for b in a.data.bones}
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%N,load_ui=False);A=arm_();R0=rest(A);par={b.name:b.parent and b.parent.name for b in A.data.bones};CL={a.name:int(a.frame_range[1]) for a in D.actions};T0={o.name:tris(o) for o in D.objects if o.type=='MESH'};W={};low=0
if bpy.context.scene.render.fps!=30:bad.append('fps')
for o in D.objects:o.hide_viewport=False;o.hide_set(False)
for n,t in T0.items():
 if t>MAX[int(n[-1])]:bad.append('too many triangles %s %d'%(n,t))
 o=D.objects[n];w=[[g.weight for g in v.groups if g.weight>0] for v in o.data.vertices]
 if max(map(len,w))>3 or max(abs(sum(q)-1) for q in w)>.001:bad.append('weights %s'%n)
 if [m.name for m in o.data.materials]!=['M_SandcastleBuilder']:bad.append('material '+n)
near=[n for n in T0 if n.endswith('LOD0')]
for c,n in CL.items():
 for f in sorted({1,2,n//4,n//2,3*n//4,n}):act(A,c,f);P={k:pts(D.objects[k]) for k in near};W[c,f]={k:box(p) for k,p in P.items()};low=min(low,min(p.z for k in near if 'heap' not in k and 'half' not in k for p in P[k]));P1=P if f==1 else P1
 if c in LOOPS:
  g=max((x-y).length for k in near for x,y in zip(P1[k],P[k]))
  if g>.002:bad.append('loop %s jumps %.3f'%(c,g))
if WHAT=='builder':
 bpy.ops.wm.open_mainfile(filepath=ART+'/surfers/crowd/surfer-crowd.blend',load_ui=False);C=arm_();RC=rest(C)
 if set(RC)!=set(R0) or max(abs(x-y) for b in RC for p,q in zip(RC[b],R0[b]) for x,y in zip(p,q))>1e-4:bad.append('not the skeleton of the crowd')
 if {b.name:b.parent and b.parent.name for b in C.data.bones}!=par:bad.append('parents differ')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=ROOT+'/work/%s.glb'%N);A=arm_();M={o.name:o for o in D.objects if o.type=='MESH'}
for n,t in T0.items():
 if n not in M:bad.append('missing '+n)
 elif abs(tris(M[n])-t)>4:bad.append('triangles %s %d %d'%(n,t,tris(M[n])))
if {b.name for b in A.data.bones}!=set(R0):bad.append('bones differ')
have={clean(a.name) for a in D.actions};[bad.append('clip lost '+c) for c in CL if c not in have];worst=(0,)
for (c,f),w in W.items():
 if c in have:
  act(A,c,f)
  for k,b in w.items():worst=max(worst,(max(abs(x-y) for x,y in zip(b,box(pts(M[k])))),c,f,k))
if worst[0]>.02:bad.append('pose differs %s'%(worst,))
print('RESULT',N,T0,len(R0),'bones, clips',CL,'worst difference',worst,'lowest point %.2f'%low);print('RESULT PROBLEMS',N,bad)
