"""Write the map's solid triangles, by the game's own import rules, for roam.py, traps.py and newcar.py.

  sh source/run.sh map-coast.blend source/solids.py new         what should be solid, as the README lists it
  sh source/run.sh map-coast.blend source/solids.py new-asis    what export_art.py makes solid today"""
import bpy,sys,re,numpy as np
tag=sys.argv[sys.argv.index('--')+1];loose='asis' not in tag
NOT_SOLID=re.compile(r'pennant|sail |stake|bend|knots|berth|cache|glint|salvage|float|parasol|wayfinder|foam|falls|spring|star|crab|spray|flag',re.I)
def coords(me):
 co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);return co.reshape(-1,3)
def tris(me):
 me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t);return t.reshape(-1,3)
def trunk(me):                                                     # as in export_art.py
 co=coords(me);pts=[]
 for h in np.linspace(0,(.42 if me.name.startswith(('Coconut','Palm')) else .2)*co[:,2].max(),5):
  near=co[abs(co[:,2]-h)<.35];near=near[np.hypot(*(near[:,:2]-np.median(near[:,:2],0)).T)<.6] if len(near) else near
  if len(near):pts.append([*near[:,:2].mean(0),h])
 return np.array(pts[0]),np.array(pts[-1])
def tube(a,b,r,n=8):
 d=(b-a)/np.linalg.norm(b-a);u=np.cross(d,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(d,u);t=np.arange(n)*2*np.pi/n;R=r*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*v);p,q=a+R,b+R
 return np.array([k for i in range(n) for j in [(i+1)%n] for k in ([p[i],p[j],q[j]],[p[i],q[j],q[i]],[q[i],q[j],b])])
T=[];I=[];names=[];seen={}
for coll in bpy.context.scene.collection.children:
 k=coll.name[:2]
 if k not in('03','04','06','07','12'):continue
 for o in coll.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  me=o.data;n=me.name
  if k=='12' and not re.search('base|garage|door|frame|pipe|column',n.lower()):continue
  if k in('06','07') and (NOT_SOLID.search(n) or n.lower().startswith('drum')):continue
  if loose and k in('06','07') and not o.get('solid',1):continue
  M=np.array(o.matrix_world)
  if k=='04':
   if n not in seen:seen[n]=trunk(me)
   a,b=seen[n];t=tube(M[:3,:3]@a+M[:3,3],M[:3,:3]@b+M[:3,3],.24*np.linalg.norm(M[:3,2]))
  else:
   if n not in seen:seen[n]=coords(me)[tris(me)]
   t=seen[n]@M[:3,:3].T+M[:3,3]
  T.append(t.astype('f4'));I.append(np.full(len(t),len(names),'i4'));names.append(n)
co=coords(bpy.data.objects['Sunbreak • ground'].data);gx,gy=np.unique(co[:,0]),np.unique(co[:,1]);H=co[:,2].reshape(len(gy),len(gx))
np.savez('work/collision-%s.npz'%tag,tri=np.vstack(T),id=np.concatenate(I),names=np.array(names),gx=gx,gy=gy,H=H);print('solids',len(names),'triangles',sum(map(len,T)))
