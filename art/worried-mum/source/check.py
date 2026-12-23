# check.py coast | desert | dam: loads the .glb again and compares it with the .blend, checks skeleton, loops, weights and pictures, and measures what goes into the ground or into her
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())
import numpy as np
from mathutils.bvhtree import BVHTree as BV
W=ARGS[0];N=FILES[W];bad=[];S=lambda:bpy.context.scene
def arm_():return next(o for o in D.objects if o.type=='ARMATURE')
def pts(o):e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);e.to_mesh_clear();M=np.array(o.matrix_world);return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def act(a,x,f):a.animation_data.use_nla=False;a.animation_data.action=x;a.animation_data.action_slot=x.slots[0];S().frame_set(int(f+x.frame_range[0]-1));bpy.context.view_layer.update()
bpy.ops.wm.open_mainfile(filepath=ART+'/'+CROWDS['coast'],load_ui=False);a=arm_();ref={b.name:(b.parent.name if b.parent else '',[round(x,4) for r in b.matrix_local for x in r]) for b in a.data.bones}
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%N,load_ui=False);A=arm_();mine={b.name:(b.parent.name if b.parent else '',[round(x,4) for r in b.matrix_local for x in r]) for b in A.data.bones}
if mine!=ref:bad.append('skeleton differs from the crowd')
CL={x.name:int(x.frame_range[1]) for x in D.actions};M={o.name:o for o in D.objects if o.type=='MESH'};T0={n:tris(o) for n,o in M.items()}
for o in M.values():
 o.hide_viewport=False;o.hide_set(False)
 if len(o.data.materials)!=1:bad.append(o.name+' materials')
 for v in o.data.vertices:
  if not 0<len(v.groups)<=4 or abs(sum(g.weight for g in v.groups)-1)>.002:bad.append(o.name+' weights');break
if len(D.materials)!=1:bad.append('more than one material')
for i in D.images:
 if i.source=='FILE' and not i.packed_file:bad.append('not packed '+i.name)
 if i.source=='FILE' and tuple(i.size)!=(2048,2048):bad.append('size '+i.name)
for d,most in enumerate((14000,5000,1700,670)):
 t=T0['surfer-mum_LOD%d'%d]+T0['mum-stuff_LOD%d'%d];print('RESULT LOD%d with the full bag'%d,t,'of',most)
 if t>most:bad.append('too many triangles at LOD%d: %d'%(d,t))
near=[n for n in M if n.endswith('LOD0')];o=M['surfer-mum_LOD0'];gn=[g.name for g in o.vertex_groups];main=np.array([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices]);bagv=main=='board';hatv=np.array([b=='head' and (v.co-HAT_).length>.36 and v.co.z>1.55 for b,v in zip(main,o.data.vertices)]) if 0 else np.zeros(len(main),bool);limb=~bagv
P={};jump=0
for c,n in CL.items():
 x=D.actions[c];last=None;lo=[9,9,0,0];st=(0,0)
 for f in range(1,n+1):
  act(A,x,f);p=pts(o)
  for k,m in enumerate((limb,bagv)):
   z=float(p[m,2].min())
   if z<lo[k]:lo[k]=z;lo[k+2]=f
  if last is not None:
   s=float(np.linalg.norm(p[limb]-last[limb],axis=1).max())
   if s>st[0]:st=(s,f)
  last=p
  if f in(1,n//2,n):P[c,f]={k:(q.min(0),q.max(0)) for k in near for q in [pts(M[k])]}
 a,b=P[c,1],P[c,n];g=max(float(abs(u-v).max()) for k in near for u,v in zip(a[k],b[k]));print('RESULT',c,n,'frames, first to last %.3f m, body lowest %.3f (frame %d), bag lowest %.3f (frame %d), fastest point %.2f m a frame (frame %d)'%(g,lo[0],lo[2],lo[1],lo[3],*st))
 if c=='Mum_Run' and g>.002:bad.append('the run does not close')
# where the gear is on the frame of the clap, and how the hand meets the bag
act(A,D.actions['Mum_Dress'],34);q=pts(M['mum-holds-pot_LOD0']);print('RESULT clap: middle of the pot',[round(float(x),2) for x in (q.min(0)+q.max(0))/2],'its rim %.2f m above the ground. Times 1.25 in the game'%q[:,2].min())
bones=sorted(mine);bpy.ops.wm.read_factory_settings(use_empty=True);S().render.fps=30;bpy.ops.import_scene.gltf(filepath=ROOT+'/%s.glb'%N);A=arm_();M={o.name:o for o in D.objects if o.type=='MESH'}
for n,t in T0.items():
 if n not in M:bad.append('missing '+n)
 elif abs(tris(M[n])-t)>4:bad.append('triangles %s %d %d'%(n,t,tris(M[n])))
if sorted(b.name for b in A.data.bones)!=bones:bad.append('bones differ')
worst=0;AC={x.name.split('.')[0].split('_surfer-crowd')[0]:x for x in D.actions}
for (c,f),w in P.items():
 if c not in AC:bad.append('clip lost '+c);continue
 act(A,AC[c],f)
 for k,(lo_,hi) in w.items():q=pts(M[k]);worst=max(worst,float(abs(q.min(0)-lo_).max()),float(abs(q.max(0)-hi).max()))
if worst>.02:bad.append('pose differs %.3f'%worst)
print('RESULT',N,len(T0),'meshes',len(bones),'bones, clips',CL,'worst difference %.4f m'%worst);print('RESULT PROBLEMS',bad)
