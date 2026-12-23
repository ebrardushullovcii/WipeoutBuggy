"""Run with freezer.blend open in background. Compare against a fresh GLB import."""
import bpy,json,struct,os
from mathutils import Vector
path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','freezer.glb')
with open(path,'rb') as f:
 assert f.read(4)==b'glTF';f.seek(12);n,t=struct.unpack("<II",f.read(8));j=json.loads(f.read(n))
assert len(j['images'])==2 and all('bufferView' in img for img in j['images'])
assert sorted(m['name'] for m in j['materials'])==['Brain Freeze • enamel, powder & frost','Brain Freeze • glow']
for i in bpy.data.images:
 if i.type=='IMAGE':assert i.packed_file
def snapshot():
 s=bpy.context.scene;vl=bpy.context.view_layer;vl.update()
 out={}
 for ob in s.objects:
  assert ob.type=='MESH'
  assert ob.data.uv_layers.active
  assert ob.name.split('_')[0]==ob['Module']
  vs=[ob.matrix_world@v.co for v in ob.data.vertices]
  pts=[fn(p[i] for p in vs) for i in range(3) for fn in (min,max)]
  out[ob.name]=(len(ob.data.loop_triangles),ob.parent.name if ob.parent else '',pts,list(ob.matrix_world.translation),ob['Module'])
 return out
vis={ob.name for ob in bpy.context.visible_objects}
bl=snapshot()
assert vis=={k for k,v in bl.items() if v[-1] in ['Core','Cap','Bill']}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
gl=snapshot()
assert set(gl)==set(bl)
for name,(tri,parent,pts,origin,key) in gl.items():
 a,b,c,d,k=bl[name]
 assert (tri,parent,key)==(a,b,k),(name,tri,a)
 assert max(abs(x-y) for x,y in zip(pts+origin,c+d))<.0001
print(len(bl),'objects all match')
# Read the GLB part IDs, compose all 33 allowed pairs and assert each parent is also active.
heavy=[]
for b in range(7):
 for e in range(7):
  if min(b,e)>2:continue
  def keep(m):
   if m=='Core':return True
   if m in ['Load','B3']:return 3<=b<6
   if m=='E3':return 3<=e<6
   if m=='Gust':return 1<=b<5
   if m=='Cap':return b<6
   if m=='Bill':return e<3
   return int(m[1])<=(b if m[0]=='B' else e)
  act={name:o for name,o in gl.items() if keep(o[-1])}
  tri=sum(o[0] for o in act.values())
  assert all((not o[1] or o[1] in act) for o in act.values())
  assert tri<= (50000 if b==e==0 else 90000)
  assert min(o[2][-2] for o in act.values())==0
  for o in act.values():
   if o[2][-2]<.03:assert max(abs(q) for q in o[2][:4])<=4
  heavy.append((tri,b,e))
  print('Pair',b,e,tri,round(max(o[2][-1] for o in act.values()),3))
assert len(heavy)==33
print('Heaviest',max(heavy));print('PASS')
