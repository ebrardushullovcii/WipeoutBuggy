unique={};expanded=0
def tri(me):return len(me.loops)-2*len(me.polygons)
for col in s.collection.children:
 if col==actor:continue
 total=0
 for ob in col.objects:
  if ob.type!='MESH':continue
  if ob.data not in unique:unique[ob.data]=tri(ob.data)
  total+=unique[ob.data]
 log(col.name,total)
 expanded+=total
log('Environment',sum(unique.values()),expanded)
log('Kit',len(set(kit)-original),sum(tri(kit[n]) for n in set(kit)-original))
log('External',[(i.name,i.filepath) for i in data.images if i.source=='FILE' and not i.packed_file])
log('Size',os.path.getsize('race-coast.blend'))

points=[];indices=[];names=[]
for c0 in (cliff,green,hardware,mark):
 for o in c0.objects:
  if o.type!='MESH' or o.location.length<1 or o.data.name.startswith(('Wax myrtle','Bend','Course stake','Line','Box','Parasol')):continue
  vs=o.data.vertices;v=np.empty(len(vs)*3,'f');vs.foreach_get('co',v)
  T=np.array(o.matrix_world,dtype='f')
  points.append(v.reshape(-1,3)@T[:3,:3].T+T[:3,3])
  indices.append(np.full(len(vs),len(names),dtype='i'));names.append(o.name)
np.savez('work/props.npz',points=np.concatenate(points),indices=np.concatenate(indices),names=names)
