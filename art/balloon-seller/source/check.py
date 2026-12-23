# check.py coast | desert | dam: loads the .glb again and compares it with the .blend, checks skeleton, loops, weights and pictures, that the clips fit together, and that he holds on to his strings
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())
import numpy as np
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
 for v in o.data.vertices if 'pop' not in o.name else ():
  if not 0<len(v.groups)<=4 or abs(sum(g.weight for g in v.groups)-1)>.002:bad.append(o.name+' weights');break
if len(D.materials)!=1:bad.append('more than one material')
for i in D.images:
 if i.source=='FILE' and not i.packed_file:bad.append('not packed '+i.name)
 if i.source=='FILE' and tuple(i.size)!=(2048,2048):bad.append('size '+i.name)
for d,most in enumerate((14000,5000,1700,670)):
 q=[T0[n+'_LOD%d'%d] for n in ['surfer-seller','seller-hat','seller-sign']+['balloon_%d'%i for i in range(1,9)]];t=sum(q);print('RESULT LOD%d with all eight balloons'%d,t,'of',most,'(him %d, hat %d, sign %d, balloons %d)'%(*q[:3],sum(q[3:])))
 if t>most:bad.append('too many triangles at LOD%d: %d'%(d,t))
near=[n for n in M if n.endswith('LOD0') and 'pop' not in n];o=M['surfer-seller_LOD0'];gn=[g.name for g in o.vertex_groups];main=np.array([gn[max(v.groups,key=lambda g:g.weight).group] for v in o.data.vertices])
G={'R':V((-.505,-.300,1.0)),'L':V((.415,-.300,1.0))};HELD={'Float_Fly':'RL','Float_Run':'RL','Float_Pop':'RL','Float_Last':'R','Float_One':'R','Float_Kick':'RL'}
def hold(s):
 b=A.pose.bones['board'];h=A.pose.bones['hand.'+s];return (b.matrix@b.bone.matrix_local.inverted()@G[s]-(h.head+h.tail)/2).length
P={}
for c,n in CL.items():
 x=D.actions[c];last=None;lo=(9,0);st=(0,0);far=0
 for f in range(1,n+1):
  act(A,x,f);p=pts(o);z=float(p[:,2].min());lo=min(lo,(z,f));far=max([far]+[hold(s) for s in HELD.get(c,'')])
  if last is not None:st=max(st,(float(np.linalg.norm(p-last,axis=1).max()),f))
  last=p
  if f in(1,n//2,n):P[c,f]={k:(q.min(0),q.max(0)) for k in near for q in [pts(M[k])]}
 g=max(float(abs(u-v).max()) for k in near for u,v in zip(P[c,1][k],P[c,n][k]));print('RESULT',c,n,'frames, first to last %.3f m, body lowest %.3f (frame %d), fastest point %.2f m a frame (frame %d), strings at most %.3f m from the middle of the hand'%(g,*lo,*st,far))
 if c in('Float_Fly','Float_Run','Float_One','Float_Fall') and g>.002:bad.append(c+' does not close')
 if far>.09:bad.append(c+' lets go of the strings')
for a_,b_ in((('Float_Fly',1),('Float_Pop',1)),(('Float_Pop',25),('Float_Fly',1)),(('Float_Fly',1),('Float_Last',1)),(('Float_Last',31),('Float_One',1)),(('Float_Fly',1),('Float_Kick',1)),(('Float_Kick',41),('Float_Fly',1))):
 g=max(float(abs(u-v).max()) for k in near if 'loose' not in k for u,v in zip(P[a_][k],P[b_][k]))
 if g>.01:bad.append('%s to %s jumps %.3f'%(a_,b_,g))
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
