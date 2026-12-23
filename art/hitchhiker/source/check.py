# check.py Coast|Desert|Dam: loads the .glb again and compares it with the .blend, checks loops, feet and the skeleton, and plays the clips of all weapons on him
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());import numpy as np
D=bpy.data;MAP=ARGS[0];N='hitchhiker-'+MAP.lower();bad=[];A2=os.path.dirname(ROOT)
def arm_():return next(o for o in D.objects if o.type=='ARMATURE')
def pts(o):e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a);e.to_mesh_clear();M=np.array(o.matrix_world);return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def box(o):p=pts(o);return np.concatenate((p.min(0),p.max(0)))
def act(a,name,f):
 if not a.animation_data:a.animation_data_create()
 a.animation_data.use_nla=False;x=next(q for q in D.actions if q.name.split('.')[0].split('_surfer-crowd')[0]==name)
 for p in a.pose.bones:p.matrix_basis=I4.copy()
 a.animation_data.action=x;a.animation_data.action_slot=x.slots[0];bpy.context.scene.frame_set(int(f+x.frame_range[0]-1));bpy.context.view_layer.update()
bpy.ops.wm.open_mainfile(filepath=A2+'/surfers/crowd/surfer-crowd.blend',load_ui=False);REST={b.name:(b.matrix_local.copy(),b.parent and b.parent.name) for b in arm_().data.bones}
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%N,load_ui=False);A=arm_();own={b.name:(b.matrix_local.copy(),b.parent and b.parent.name) for b in A.data.bones}
if set(own)!=set(REST) or any(own[k][1]!=REST[k][1] or max(abs(x-y) for p,q in zip(own[k][0],REST[k][0]) for x,y in zip(p,q))>1e-4 for k in REST):bad.append('skeleton is not the one of the crowd')
CL={a.name:int(a.frame_range[1]) for a in D.actions if a.name!='Tent_Open'};T0={o.name:tris(o) for o in D.objects if o.type=='MESH'}
for o in D.objects:o.hide_viewport=False;o.hide_set(False)
for o,t in T0.items():
 lim={'0':14000,'1':5000,'2':1700,'3':670}[o[-1]]
 if o.startswith('surfer') and t>lim:bad.append('%s has %d triangles'%(o,t))
W={};O=D.objects['surfer-hitchhiker_LOD0'];feet=[]
for c,n in CL.items():
 for f in sorted({1,n//3,2*n//3,n}):act(A,c,f);W[c,f]=box(O)
 if c in('Hitch_Run','Hitch_Wave','Hitch_Ride_A','Hitch_Ride_B','Hitch_Idle'):
  act(A,c,1);a=pts(O);act(A,c,n);g=float(np.abs(a-pts(O)).max())
  if g>.003:bad.append('loop %s jumps %.3f'%(c,g))
 if c in('Hitch_Run','Hitch_Wave','Hitch_Idle','Hitch_Cheer','Hitch_Attack','Hitch_Thanks'):
  z=[]
  for f in range(1,n+1,3):act(A,c,f);z.append(float(pts(O)[:,2].min()))
  feet.append('%s %.2f..%.2f'%(c[6:],min(z),max(z)))
for a,b,k in(('Hitch_Jump_A','Hitch_Ride_A',33),('Hitch_Jump_B','Hitch_Ride_B',31),('Hitch_Ride_A','Hitch_Thanks',61)):
 act(A,a,k);p=pts(O);act(A,b,1);g=float(np.abs(p-pts(O)).max())
 if g>.02:bad.append('%s does not end where %s begins: %.3f'%(a,b,g))
print('RESULT lowest point',', '.join(feet))
act(A,'Hitch_Ride_B',1);cup=[]
g=O.vertex_groups['hand.L'].index;idx=[v.index for v in O.data.vertices if any(x.group==g and x.weight>.9 for x in v.groups)]
for f in range(1,26,3):act(A,'Hitch_Ride_B',f);p=pts(O)[idx];cup.append(float(np.linalg.norm(p,axis=1).min()))
print('RESULT cup of the plunger stays within %.3f m of the root'%max(cup))
# weapon clips
n=0;act(A,'Hitch_Run',1);rows=[]
for f in('more-weapons/surfer-actions','super-weapons/surfer-super','last-weapons/surfer-last'):
 with D.libraries.load(A2+'/'+f+'.blend') as (a,b):b.actions=[x for x in a.actions if x.startswith('Surfer_')]
 for a in b.actions:
  n+=1;used={fc.data_path.split('"')[1] for fc in curves(a) if '"' in fc.data_path};m=used-set(REST)
  if m:bad.append((a.name,sorted(m)))
print('RESULT',n,'weapon clips only use bones that he has')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=WORK+'/%s.glb'%N);A=arm_();M={o.name:o for o in D.objects if o.type=='MESH'}
for k,t in T0.items():
 if k not in M:bad.append('missing '+k)
 elif abs(tris(M[k])-t)>4:bad.append('triangles %s %d %d'%(k,t,tris(M[k])))
have={a.name.split('.')[0].split('_surfer-crowd')[0] for a in D.actions};bad+=['clip lost '+c for c in CL if c not in have];worst=0
for (c,f),w in W.items():
 if c in have:act(A,c,f);worst=max(worst,float(np.abs(w-box(M['surfer-hitchhiker_LOD0'])).max()))
if worst>.02:bad.append('pose differs %.3f'%worst)
print('RESULT',N,T0,CL,'worst difference after loading again %.4f m'%worst);print('RESULT PROBLEMS',bad)
