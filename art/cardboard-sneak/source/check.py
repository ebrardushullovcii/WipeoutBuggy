# check.py coast | desert | dam: loads the .glb again and compares it with the .blend, checks skeleton, loops, weights, pictures and triangles, and measures what goes into the ground or through the cardboard
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())
import numpy as np,card
W=ARGS[0];N=FILES[W];bad=[];S=lambda:bpy.context.scene
def arm_():return next(o for o in D.objects if o.type=='ARMATURE')
def pts(o):e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);e.to_mesh_clear();M=np.array(o.matrix_world);return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def act(a,x,f):a.animation_data.use_nla=False;a.animation_data.action=x;a.animation_data.action_slot=x.slots[0];S().frame_set(int(f+x.frame_range[0]-1));bpy.context.view_layer.update()
bones_=lambda a:{b.name:(b.parent.name if b.parent else '',[round(x,4) for r in b.matrix_local for x in r]) for b in a.data.bones}
bpy.ops.wm.open_mainfile(filepath=ART+'/'+CROWDS['coast'],load_ui=False);ref=bones_(arm_())
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%N,load_ui=False);A=arm_();mine=bones_(A)
if mine!=ref:bad.append('skeleton differs from the crowd')
CL={x.name:int(x.frame_range[1]) for x in D.actions};M={o.name:o for o in D.objects if o.type=='MESH'};T0={n:tris(o) for n,o in M.items()}
for o in M.values():
 o.hide_viewport=False;o.hide_set(False)
 if len(o.data.materials)!=1:bad.append(o.name+' materials')
 if o.name.startswith('cutout'):continue
 for v in o.data.vertices:
  if not 0<len(v.groups)<=4 or abs(sum(g.weight for g in v.groups)-1)>.002:bad.append(o.name+' weights');break
if len(D.materials)!=1:bad.append('more than one material')
for i in D.images:
 if i.source=='FILE' and not i.packed_file:bad.append('not packed '+i.name)
 if i.source=='FILE' and tuple(i.size)!=(2048,2048):bad.append('size '+i.name)
for d,most in enumerate((14000,5000,1700,670)):
 t=T0['surfer-sneak_LOD%d'%d]+T0['sneak-cutout_LOD%d'%d];print('RESULT LOD%d with his cardboard'%d,t,'of',most)
 if t>most:bad.append('too many triangles at LOD%d: %d'%(d,t))
him,cut=M['surfer-sneak_LOD0'],M['sneak-cutout_LOD0'];gn=[g.name for g in him.vertex_groups];main=np.array([gn[max(v.groups,key=lambda g:g.weight).group] for v in him.data.vertices]);arms=np.array([m.startswith(('hand','forearm')) for m in main]);BR=A.data.bones['board'].matrix_local.inverted();P={}
for c,n in CL.items():
 x=D.actions[c];last=None;lo=[9,0];cl=[9,0];st=(0,0);thru=(0,0)
 for f in range(1,n+1):
  act(A,x,f);p=pts(him);q=pts(cut);z=float(p[:,2].min())
  if z<lo[0]:lo=[z,f]
  z=float(q[:,2].min())
  if z<cl[0]:cl=[z,f]
  if last is not None:
   s=float(np.linalg.norm(p-last,axis=1).max())
   if s>st[0]:st=(s,f)
  last=p
  if c in('Sneak_Run','Sneak_Hit','Sneak_Freeze','Sneak_Shiver','Sneak_Attack') or (c=='Sneak_Caught' and f<=20):      # what of him, without hands and forearms, sticks through the cardboard to its front
   B_=np.array((A.pose.bones['board'].matrix@BR).inverted());r=p[~arms]@B_[:3,:3].T+B_[:3,3];w=(np.abs(r[:,0])<.45)&(r[:,2]>card.BOTTOM);g=float((card.PLANE+card.THICK/2-r[w][:,1]).max()) if w.any() else 0
   if g>thru[0]:thru=(g,f)
  if f in(1,n//2,n):P[c,f]={k:(v.min(0),v.max(0)) for k in('surfer-sneak_LOD0','sneak-cutout_LOD0') for v in [pts(M[k])]}
 a,b=P[c,1],P[c,n];g=max(float(abs(u-v).max()) for k in a for u,v in zip(a[k],b[k]));print('RESULT %-13s %d frames, first to last %.3f m, he is lowest %.3f (frame %d), the cardboard %.3f (frame %d), fastest %.2f m a frame (frame %d), through the back of the cardboard %.3f (frame %d)'%(c,n,g,*lo,*cl,*st,*thru))
 if c in('Sneak_Run','Sneak_Freeze','Sneak_Shiver','Sneak_Shame','Sneak_Hit') and g>.002:bad.append(c+' does not close')
# the loose cardboard has to lie exactly where the clip leaves the other one
act(A,D.actions['Sneak_Caught'],61);q=pts(cut);v=np.array([w.co for w in M['cutout-loose_LOD0'].data.vertices]);R_=np.array([[1,0,0],[0,0,-1],[0,1,0]]);g=float(np.abs(v@R_.T+np.array((0,-.579,.063))-q).max());print('RESULT loose cardboard against the clip %.4f m'%g)
if g>.004:bad.append('the loose cardboard does not fit')
bpy.ops.wm.read_factory_settings(use_empty=True);S().render.fps=30;bpy.ops.import_scene.gltf(filepath=ROOT+'/%s.glb'%N);A=arm_();M={o.name:o for o in D.objects if o.type=='MESH'}
for n,t in T0.items():
 if n not in M:bad.append('missing '+n)
 elif abs(tris(M[n])-t)>4:bad.append('triangles %s %d %d'%(n,t,tris(M[n])))
if sorted(b.name for b in A.data.bones)!=sorted(mine):bad.append('bones differ')
worst=0;AC={x.name.split('.')[0].split('_surfer-crowd')[0]:x for x in D.actions}
for (c,f),w in P.items():
 if c not in AC:bad.append('clip lost '+c);continue
 act(A,AC[c],f)
 for k,(lo_,hi) in w.items():q=pts(M[k]);worst=max(worst,float(abs(q.min(0)-lo_).max()),float(abs(q.max(0)-hi).max()))
if worst>.02:bad.append('pose differs %.3f'%worst)
print('RESULT',N,len(T0),'meshes',len(mine),'bones, clips',CL,'worst difference %.4f m'%worst);print('RESULT PROBLEMS',bad)
