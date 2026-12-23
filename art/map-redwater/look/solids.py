"""Write everything solid in look.blend for the test car: blender -b work/look.blend -P look/solids.py"""
import bpy,json,numpy as np
s=bpy.context.scene;plan=json.load(open('work/map.json'));X0,X1,Y0,Y1=plan['extent'];T=[];I=[];N=[]
for o in s.objects:
 if o.type!='MESH' or o.name[:4]=='Redw' and 'ground' in o.name or not(o.get('solid') or o.users_collection[0].name[:2]=='12'):continue
 me=o.data;me.calc_loop_triangles();co=np.array([v.co[:] for v in me.vertices]);t=np.array([q.vertices[:] for q in me.loop_triangles])
 if me.name.startswith('Joshua'):                                       # only its trunk stops a car
  h=np.array(json.load(open('work/hulls.json'))['hulls'][me.name[:-5]][0]);co=h;n=6;t=np.array([q for i in range(n) for q in ((i,(i+1)%n,n+(i+1)%n),(i,n+(i+1)%n,n+i))])
 M=np.array(o.matrix_world);T.append((co@M[:3,:3].T+M[:3,3])[t]);I.append(np.full(len(t),len(N)));N.append(me.name)
g=s.objects['Redwater • ground'].data;H=np.array([v.co.z for v in g.vertices]).reshape(Y1-Y0+1,X1-X0+1);old=np.load('work/collision-new.npz')
np.savez('work/collision-look.npz',tri=np.vstack(T).astype('f4'),id=np.concatenate(I),names=np.array(N),gx=old['gx'],gy=old['gy'],H=H,soft=old['soft'],water=-50.);print('SOLIDS',len(N),'triangles',sum(map(len,T)))
