"""The space all 41 weapon parts need while they move, for places.py. part_space.py <share> <of>: does its share of the list, so several can run side by side. -> ../work/space/<part>.npz
A little coarser than car-places/source/shapes.py: every 6th frame and one triangle per 3 cm, because he keeps 2 cm away from everything."""
import bpy,os,sys,time
import numpy as np
SRC=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(SRC);ART=os.path.dirname(ROOT);sys.dont_write_bytecode=True;A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:];W=ROOT+'/work/space/';os.makedirs(W,exist_ok=True)
P={};exec(open(ART+'/more-weapons/source/place_list.py').read(),P);sys.path.insert(0,ART+'/car-places/source');from parts import PARTS,NEW
FILE={n:f for f,l in P['FILES'].items() for n in l};FILE.update({n:f+'.blend' for n,f in NEW.items()});LAST={'Coffin':'sunscreen-slick','Cat':'lightning-link','IroningBoard':'ghost-cars','BabySeat':'roof-tower'}
FILE.update({n:'last-weapons/%s.blend'%f for n,f in LAST.items()})
def thin(P_,F):
 t=P_[F];c=np.round(t.mean(1)/.03).astype(int);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);a=np.linalg.norm(n,axis=1);k=np.column_stack((c,np.abs(n).argmax(1),a>.0015));_,i=np.unique(k,axis=0,return_index=True);F=F[np.sort(i)];u,inv=np.unique(F,return_inverse=True);return P_[u].astype(np.float32),inv.reshape(-1,3).astype(np.int32)
for i,n in enumerate(PARTS):
 if len(A)>1 and i%int(A[1])!=int(A[0]) or os.path.exists(W+n+'.npz'):continue
 t0=time.time();q=P['PARTS'].get(n,{});bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
 with bpy.data.libraries.load(ART+'/'+FILE[n]) as (a,b):b.objects=a.objects
 for o in b.objects:
  if o:S.collection.objects.link(o)
 bpy.context.view_layer.update();V_,F_,k=[],[],0
 for root,shift in((q.get('root',n),(0,0,0)),(q.get('root2'),q.get('shift2'))):
  if not root:continue
  r=bpy.data.objects[root];every=[r,*r.children_recursive];obs=[o for o in every if o.type=='MESH' and not any(x in o.name for x in('_LOD','HitchArms','BumperArms','RoofArms','Beam','PROJ'))];rigs=[o for o in every if o.animation_data]
  for o in obs:o.hide_viewport=False;o.hide_set(False)
  clips=sorted({t.name for o in rigs for t in o.animation_data.nla_tracks}-set(q.get('skip',())));inv=r.matrix_world.inverted()
  for c in clips or [None]:
   end=1
   for o in rigs:
    for t in o.animation_data.nla_tracks:
     t.mute=t.name!=c
     if t.name==c:end=max(end,int(t.strips[0].frame_end))
   for fr in range(1,end+1,6 if end>12 else 3):
    S.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
    for o in obs:
     e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();p=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',p);f=np.empty(len(m.loop_triangles)*3,np.int64);m.loop_triangles.foreach_get('vertices',f);M=np.array(r.matrix_world.inverted()@e.matrix_world);V_.append(p.reshape(-1,3)@M[:3,:3].T+M[:3,3]+np.array(shift));F_.append(f.reshape(-1,3)+k);k+=len(V_[-1]);e.to_mesh_clear()
   x,y=thin(np.concatenate(V_),np.concatenate(F_));V_,F_,k=[x],[y],len(x)
 np.savez_compressed(W+n+'.npz',v=V_[0],f=F_[0]);print('RESULT',n,FILE[n],'clips',len(clips),' '.join('%s %.2f..%.2f'%(c,V_[0][:,j].min(),V_[0][:,j].max()) for j,c in enumerate('xyz')),len(F_[0]),'%.0f s'%(time.time()-t0),flush=True)
