# package.py <weapon>: builds the weapon, adds two lighter versions, saves <file>.blend and exports <file>.glb, -lod1.glb and -lod2.glb next to it
import os,json;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
exec(open(SRC+'/%s.py'%ARGS[0]).read());exec(open(SRC+'/lighter.py').read());s=begin();R_=build()
for n,p in INSPECT.items():bpy.data.objects[n].location=p
keep=[o for c in bpy.data.collections for o in c.objects];full=[o for o in keep if o.type=='MESH'];low={1:[],2:[]};LODS=globals().get('LODS',{});exec(open(SRC+'/place_list.py').read());SPOTS={n:P['spots'] for n,P in MINE.items() if P['file']==ARGS[0]}
for o in full:
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free()
s.frame_set(1)
for o in full:
 for n in(1,2):
  l=lighter(o,n,LODS.get(o.name,(.34,.10))[n-1] if tris(o)>150 else .999);low[n].append(l)
  if o.animation_data:   # moved as a whole: same clips
   for t in o.animation_data.nla_tracks:l.animation_data_create();q=l.animation_data.nla_tracks.new();q.name=t.name;z=q.strips.new(t.name,1,t.strips[0].action);q.mute=t.mute
print('RESULT triangles',{o.name:(tris(o),tris(low[1][i]),tris(low[2][i])) for i,o in enumerate(full)})
if SPOTS:
 collection('CAR SPOTS (buggy space)');h=empty('CarSpots',None,(0,5,0));keep.append(h)
 for n,q in SPOTS.items():
  for i,(p,a,w) in enumerate(q):e=empty('Spot_%d_%s'%(i+1,n),h,p,(0,0,a) if not isinstance(a,tuple) else a,.2,'ARROWS');e['place']=w;keep.append(e)
studio();s.frame_start=1;s.frame_end=48;s.frame_set(1)
for a in bpy.data.actions:a.use_fake_user=True
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%FILE,compress=True)
def export(skip,path):
 bpy.ops.object.select_all(action='DESELECT')
 for o in keep+low[1]+low[2]:
  if o not in skip:o.hide_set(False);o.hide_viewport=False;o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_apply=False,export_optimize_animation_size=False,export_optimize_animation_keep_anim_object=True,export_optimize_animation_keep_anim_armature=True,export_extras=True,export_image_format='AUTO')
for o in list(bpy.data.objects):
 if o.animation_data:
  for t in o.animation_data.nla_tracks:t.mute=False
# the last clip of every piece is its idle, so the GLB nodes rest in that pose
s.frame_set(1);bpy.context.view_layer.update();A_=set(full);B_,C_=set(low[1]),set(low[2])
export(B_|C_,ROOT+'/%s.glb'%FILE);export(A_|C_,ROOT+'/%s-lod1.glb'%FILE);export(A_|B_,ROOT+'/%s-lod2.glb'%FILE);print('RESULT saved',FILE)
