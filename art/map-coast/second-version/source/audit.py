import bpy
d=bpy.data
s=bpy.context.scene
print('scene',s.name,len(s.objects),'collections',len(d.collections),'images',[(i.name, bool(i.packed_file)) for i in d.images if i.source=='FILE'])
def tri(me):return len(me.loops)-len(me.polygons)*2
for c in s.collection.children:
 print(c.name,len(c.objects),sum(tri(m) for m in set(o.data for o in c.objects if o.type=='MESH')), 'unique mesh triangles')
 if 'kit' in c.name:
  for o in c.objects:print(o.name,tri(o.data))
for o in s.objects:
 if o.name.startswith(('Sunbreak • ground','Switchback','Keepers')):print(o.name,tri(o.data),o.dimensions[:])
allmeshes=set(o.data for o in s.objects if o.type=='MESH')
print('scene direct unique',sum(tri(m) for m in allmeshes))
print('scene direct placed',sum(tri(o.data) for o in s.objects if o.type=='MESH'))
print('files packed',sum(bool(i.packed_file) for i in d.images if i.source=='FILE'),'of',sum(i.source=='FILE' for i in d.images))
assert all(i.packed_file for i in d.images if i.source=='FILE')
if '05 • bridge' in d.objects:
 car=d.objects['05 • bridge'].instance_collection
 print('car (one instance)',sum(tri(o.data) for o in car.all_objects if o.type=='MESH'))
 print('Nana',tri(d.objects['Nana Nitro • seated'].data))
 env=[o for c in s.collection.children if not c.name.startswith('08') for o in c.objects if o.type=='MESH']
 print('environment unique',sum(tri(m) for m in set(o.data for o in env)),'placed',sum(tri(o.data) for o in env))
