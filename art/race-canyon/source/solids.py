"""Write what a racing car can touch, by the same rules as the game's race export, for the test car in map-coast/source/roam.py.
python source/solids.py"""
import bpy,re,json,os,numpy as np
if not bpy.data.filepath:bpy.ops.wm.open_mainfile(filepath=os.path.abspath('race-canyon.blend'))
s=bpy.context.scene;T=[];I=[];N=[];seen={}
def coords(me):co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);return co.reshape(-1,3)
def tris(me):me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t);return t.reshape(-1,3)
def add(n,t):T.append(t.astype('f4'));I.append(np.full(len(t),len(N),'i4'));N.append(n)
def tube(M,r,h,n=8):
 a=np.arange(n)*2*np.pi/n;p=np.c_[r*np.cos(a),r*np.sin(a),np.full(n,-1.)];q=p+[0,0,h+1.]
 return np.array([k for i in range(n) for j in [(i+1)%n] for k in ([p[i],p[j],q[j]],[p[i],q[j],q[i]],[q[i],q[j],[0,0,h]])])@M[:3,:3].T+M[:3,3]
for c in s.collection.children:
 k=c.name[:2]
 for o in c.all_objects:
  if o.type!='MESH' or k not in('02','04','05','07','09'):continue
  n=o.data.name;M=np.array(o.matrix_world)
  if k=='05':add('Tree',tube(M,.3,3.5));continue
  if k=='07' and not re.search('trestle|quay|boathouse|tank|light|ship|derby',n.lower()):continue
  if n not in seen:seen[n]=coords(o.data)[tris(o.data)]
  add(n,seen[n]@M[:3,:3].T+M[:3,3])
g=coords(s.objects['Headlands • ground'].data);gx,gy=np.unique(g[:,0].round(3)),np.unique(g[:,1].round(3));H=g[:,2].reshape(len(gy),len(gx))
marks={o.name:[list(map(float,o.matrix_world.translation)),float(o.matrix_world.to_euler().z)] for c in s.collection.children if c.name[:2]=='10' for o in c.objects}
json.dump(marks,open('work/marks.json','w'));np.savez('work/collision-race.npz',tri=np.vstack(T),id=np.concatenate(I),names=np.array(N),gx=gx,gy=gy,H=H,water=-50.);print('solids',len(N),'triangles',sum(map(len,T)),'grid',H.shape,sorted(set(N)))
