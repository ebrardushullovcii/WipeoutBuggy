# check.py lullaby-coast | lullaby-desert | lullaby-dam | sleep: loads the .glb again and compares it with the .blend. Also checks that the loops close
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());D=bpy.data;N=ARGS[0];bad=[];SLEEP_=N=='sleep'
def rigs():return {o.name.split('.')[0]:o for o in D.objects if o.type=='ARMATURE'}
def whose(c):return 'surfer-crowd' if not SLEEP_ else 'nightcap' if c.startswith('Cap') else 'zzz'
def box(o):e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();P=[o.matrix_world@v.co for v in m.vertices];r=[f(p[i] for p in P) for i in range(3) for f in(min,max)];e.to_mesh_clear();return r
base=lambda a:a.name.split('.')[0].replace('_surfer-crowd','').replace('_nightcap','').replace('_zzz','')
def act(c,f):
 a=RG[whose(c)];a.animation_data_create();a.animation_data.use_nla=False
 for t in a.animation_data.nla_tracks:t.mute=True
 x=next(q for q in D.actions if base(q)==c);a.animation_data.action=x;a.animation_data.action_slot=x.slots[0];bpy.context.scene.frame_set(int(f+x.frame_range[0]-1));bpy.context.view_layer.update()
def pose(c):return {p.name:p.matrix.copy() for p in RG[whose(c)].pose.bones}
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%N,load_ui=False);RG=rigs();B0={k:sorted(b.name for b in a.data.bones) for k,a in RG.items()};CL={a.name:int(a.frame_range[1]) for a in D.actions};T0={o.name:tris(o) for o in D.objects if o.type=='MESH'};W={}
for o in D.objects:o.hide_viewport=False;o.hide_set(False)
near=lambda c:[n for n in T0 if n.endswith('LOD0') and (not SLEEP_ or n.startswith(whose(c)))]
for c,n in CL.items():
 for f in sorted({1,n//4,n//2,3*n//4,n}):act(c,f);W[c,f]={k:box(D.objects[k]) for k in near(c)}
 if c in('Sing_Run','Sing_Song','Cap_Sleep','Zzz_Loop'):
  act(c,1);a=pose(c);act(c,n);b=pose(c);g=max(max((a[k].translation-b[k].translation).length,max(abs(x-y) for r,s in zip(a[k],b[k]) for x,y in zip(r,s))) for k in a);print('RESULT loop',c,'gap %.5f'%g)
  if g>.001:bad.append(('loop',c,g))
def chained(a,fa,b,fb):
 act(a,fa);x=pose(a);act(b,fb);y=pose(b);return max((x[k].translation-y[k].translation).length for k in x)
J=[('Cap_On',46,'Cap_Sleep',1),('Cap_Sleep',1,'Cap_Off',1),('Zzz_Loop',1,'Zzz_End',1)] if SLEEP_ else [(c,f,'Sing_Song',1) for c in('Sing_High','Sing_Bow','Sing_Attack','Sing_Hit') for f in(1,CL[c])]
for j in J:
 g=chained(*j)
 if g>.02:bad.append(('jump',*j,round(g,3)))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=ROOT+'/%s.glb'%N);RG=rigs();M={o.name:o for o in D.objects if o.type=='MESH'}
for n,t in T0.items():
 if n not in M:bad.append('missing '+n)
 elif abs(tris(M[n])-t)>4:bad.append('triangles %s %d %d'%(n,t,tris(M[n])))
for k,b in B0.items():
 if sorted(x.name for x in RG[k].data.bones)!=b:bad.append('bones differ '+k)
have={base(a) for a in D.actions};worst=0
for c in CL:
 if c not in have:bad.append('clip lost '+c)
for (c,f),w in W.items():
 if c in have:
  act(c,f)
  for k,b in w.items():
   e=max(abs(x-y) for x,y in zip(b,box(M[k])))
   if e>worst:worst=e;where=(c,f,k)
if worst>.02:bad.append('pose differs %.3f %s'%(worst,where))
print('RESULT',N,len(T0),'meshes',{k:len(b) for k,b in B0.items()},'bones',CL,'worst difference %.6f m'%worst);print('RESULT PROBLEMS',bad)
