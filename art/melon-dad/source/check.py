# check.py coast|desert|dam: opens the finished files of one map, measures them, loads the .glb files again and compares, and plays the clips of all weapons on him
import os,sys,glob;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py')).read());import numpy as np
where=next(a for a in sys.argv if a in('coast','desert','dam'));D=bpy.data;bad=[];ART_=os.path.dirname(ROOT);upd=lambda:bpy.context.view_layer.update()
def pts(o):e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();a=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',a);e.to_mesh_clear();M=np.array(o.matrix_world);return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def act(r,a,f):
 r.animation_data or r.animation_data_create();r.animation_data.use_nla=False;[setattr(p,'matrix_basis',I4.copy()) for p in r.pose.bones];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];bpy.context.scene.frame_set(int(f+a.frame_range[0]-1));upd()
def opened(n):
 bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%n,load_ui=False)
 for o in D.objects:o.hide_viewport=False;o.hide_set(False)
 return {o.name:o for o in D.objects}
def weights(O):
 for n,o in O.items():
  if o.type!='MESH' or not o.vertex_groups:continue
  for v in o.data.vertices:
   g=[x.weight for x in v.groups if x.weight>0]
   if not g or len(g)>4 or abs(sum(g)-1)>.002:bad.append((n,'weights',len(g),round(sum(g),3)));break
def side(x):return {k:(float(x[:,i].min()),float(x[:,i].max())) for i,k in enumerate('xyz')}
snap_={}
def remember(r,near,clips):
 for c in clips:
  n=int(D.actions[c].frame_range[1])
  for f in(1,n//2,n):act(r,D.actions[c],f);snap_[c,f]={o.name:pts(o) for o in near}
def again(name,r,near):
 # the .glb, loaded into an empty scene
 want={n:t for n,t in TR.items() if PAR[n]==r};B0=BONES[r];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=WORK+'/%s-%s.glb'%(name,r));R_=next(o for o in D.objects if o.type=='ARMATURE');w=0
 for n,t in want.items():
  if n not in D.objects or abs(tris(D.objects[n])-t)>t*.01:bad.append(('glb',n))
 if sorted(b.name for b in R_.data.bones)!=B0:bad.append(('glb bones',r))
 for (c,f),q in snap_.items():
  a=next((a for a in D.actions if a.name.split('.')[0].startswith(c)),None)
  if not a:bad.append(('glb clip',c));continue
  act(R_,a,f)
  for n,p in q.items():
   x,y=side(p),side(pts(D.objects[n]));w=max(w,max(abs(a_-b_) for k in 'xyz' for a_,b_ in zip(x[k],y[k])))
 print('RESULT .glb',name,r,'greatest difference %.4f m'%w)
 if w>.01:bad.append(('glb pose',w))
# ---- him
O=opened('melon-dad-'+where);A=O['surfer-crowd'];CL={a.name:int(a.frame_range[1]) for a in D.actions};print('RESULT clips',CL,len(A.data.bones),'bones');weights(O)
with D.libraries.load(ART_+'/surfers/crowd/surfer-crowd.blend') as (a,b):b.armatures=[a.armatures[0]]
crowd=b.armatures[0]
for x in crowd.bones:
 y=A.data.bones.get(x.name)
 if not y or (x.head_local-y.head_local).length>1e-4 or (x.tail_local-y.tail_local).length>1e-4:bad.append(('skeleton',x.name))
TR={n:tris(o) for n,o in O.items() if o.type=='MESH'};PAR={n:'surfer-crowd' for n in TR};BONES={'surfer-crowd':sorted(b.name for b in A.data.bones)}
for d,m in enumerate((14000,5000,1700,670)):
 t=[TR.get('%s_LOD%d'%(k,d),0) for k in('surfer-dad','basket','basket_melons','melon_hand','wink')];print('RESULT LOD%d'%d,t,'carried %d, with the closed eye %d of %d'%(sum(t[:4]),sum(t),m))
 if sum(t[:4])>m:bad.append(('triangles',d,sum(t)))
near=[O[n+'_LOD0'] for n in('surfer-dad','basket','basket_melons','melon_hand')];body=near[0];gn=[g.name for g in body.vertex_groups];dom=[gn[max(v.groups,key=lambda g:g.weight).group] for v in body.data.vertices];foot={s:np.array([x=='foot.'+s for x in dom]) for s in 'RL'}
P=lambda c,f:(act(A,D.actions[c],f),[pts(o) for o in near])[1]
for c in('Dad_Run','Dad_Aim'):
 g=max(float(abs(x-y).max()) for x,y in zip(P(c,1),P(c,CL[c])))
 if g>.001:bad.append((c,'jumps',g))
for a,b_ in((('Dad_Aim',1),('Dad_Throw',1)),(('Dad_Aim',1),('Dad_Throw',61)),(('Dad_Aim',1),('Dad_Take',25))):
 g=max(float(abs(x-y).max()) for x,y in zip(P(*a),P(*b_)));print('RESULT seam',a,b_,'%.1f mm'%(g*1000))
 if g>.004:bad.append((a,b_,g))
lo={};jump={}
for c,n in CL.items():
 old=None
 for f in range(1,n+1):
  p=P(c,f);z=min(float(p[0][:,2].min()),float(p[1][:,2].min()));lo[c]=min(lo.get(c,9),z)
  if old is not None and c!='Dad_Down':jump[c]=max(jump.get(c,0),float(np.linalg.norm(p[0]-old,axis=1).max()))
  old=p[0]
print('RESULT lowest point per clip',{k:round(v,3) for k,v in lo.items()});print('RESULT greatest step of a point between two frames',{k:round(v,2) for k,v in jump.items()});bad+=[(k,'under the ground',v) for k,v in lo.items() if v<-.012]
# feet that carry him must run backwards at exactly his speed
v=[];q=None
for f in range(1,26):
 p=P('Dad_Run',f)[0];s=min('RL',key=lambda s:p[foot[s]][:,2].min());y=float(p[foot[s]][:,1].mean());z=float(p[foot[s]][:,2].min())
 if q and q[0]==s and abs(z)<.004 and abs(q[2])<.004:v.append((y-q[1])*30*1.1)
 q=(s,y,z)
print('RESULT feet on the ground move at %.2f to %.2f m/s at 1.1 times the size'%(min(v),max(v)))
# all weapons
nw=0
for f in('more-weapons/surfer-actions','super-weapons/surfer-super','last-weapons/surfer-last'):
 with D.libraries.load(ART_+'/'+f+'.blend') as (a,b):b.actions=[x for x in a.actions if x.startswith('Surfer_')]
 for a in b.actions:
  nw+=1;miss={c.data_path.split('"')[1] for c in curves(a) if '"' in c.data_path}-set(BONES['surfer-crowd'])
  if miss:bad.append((a.name,sorted(miss)))
  for x in(1,a.frame_range[1]//2,a.frame_range[1]):
   act(A,a,x)
   k=pts(O['basket_chest_LOD0']);h=A.pose.bones['chest'].head
   if np.linalg.norm(k-np.array(h),axis=1).min()>.45*max(1,max(A.pose.bones['chest'].matrix.to_scale())):bad.append((a.name,'basket left behind'))
print('RESULT',nw,'weapon clips play on him, basket_chest stays on his back')
remember(A,near,CL);again('melon-dad-'+where,'surfer-crowd',near)
# ---- the melons
O=opened('melons-'+where);weights(O);snap_.clear();TR={n:tris(o) for n,o in O.items() if o.type=='MESH'};PAR={n:(o.parent.name if o.parent else '') for n,o in O.items() if o.type=='MESH'};BONES={n:sorted(b.name for b in o.data.bones) for n,o in O.items() if o.type=='ARMATURE'}
for r,c,m in(('MelonsFallRig','Melons_Fall','melons_fall_LOD0'),('MelonSplatRig','Splat','melon_splat_LOD0')):
 n=int(D.actions[c].frame_range[1]);z=9
 for f in range(1,n+1):act(O[r],D.actions[c],f);z=min(z,float(pts(O[m])[:,2].min()))
 print('RESULT',c,n,'frames, lowest point %.3f'%z)
 if z<-.065:bad.append((c,'under the ground',z))      # a stalk may dig into the sand for a moment
S_={}
for r,c,m in(('MelonsFallRig','Melons_Fall','melons_fall_LOD0'),('MelonSplatRig','Splat','melon_splat_LOD0')):remember(O[r],[O[m]],[c]);S_[r]=dict(snap_);snap_.clear()
for r in S_:snap_.clear();snap_.update(S_[r]);again('melons-'+where,r,None)
print('RESULT PROBLEMS',where,bad[:14])
