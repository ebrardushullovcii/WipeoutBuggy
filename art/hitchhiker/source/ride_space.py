# The space he needs while he rides, through every frame of both clips. ride_space.py go -> ../work/space/ride_A.npz and ride_B.npz, in his own metres, not yet 1.1 times as big
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());import numpy as np
MAP='Coast';exec(open(SRC+'/people_hitch.py').read());S=start(MAP);FEET=light();exec(open(SRC+'/moves.py').read());os.makedirs(WORK+'/space',exist_ok=True)
L=[]
for m in('Coast','Desert','Dam'):MAP=m;L.append(hitchhiker(1))
for k in 'AB':
 V_,F_,n=[],[],0
 for f in range(1,HITCH['Hitch_Ride_'+k][0],3):
  ARM.animation_data.use_nla=False;ARM.animation_data.action=None;[setattr(p,'matrix_basis',I4.copy()) for p in ARM.pose.bones];HITCH['Hitch_Ride_'+k][1](ARM,f);upd()
  for o in L:
   e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();p=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',p);q=np.empty(len(m.loop_triangles)*3,np.int64);m.loop_triangles.foreach_get('vertices',q);V_.append(p.reshape(-1,3));F_.append(q.reshape(-1,3)+n);n+=len(V_[-1]);e.to_mesh_clear()
 v,f=np.concatenate(V_),np.concatenate(F_);t=v[f];c=np.round(t.mean(1)/.045).astype(int);nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);_,i=np.unique(np.column_stack((c,np.abs(nn).argmax(1),np.linalg.norm(nn,axis=1)>.002)),axis=0,return_index=True);u,inv=np.unique(f[np.sort(i)],return_inverse=True);np.savez_compressed(WORK+'/space/ride_%s.npz'%k,v=v[u].astype('f4'),f=inv.reshape(-1,3));print('RESULT',k,len(i),v.min(0).round(2),v.max(0).round(2))
