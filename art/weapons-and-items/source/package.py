# Builds one deliverable: SET=weapons|items blender -b -P package.py -> <set>.blend + <set>.glb
import os,json;D=os.path.dirname(os.path.abspath(__file__));exec(open(D+'/items.py').read());exec(open(D+'/effects.py').read())
SET=os.getenv('SET','weapons');begin()
if SET=='weapons':
 build_weapons();collection('CAR SPOTS (car space, move to the buggy)');r=empty('CarSpots',None,(0,4.5,0))
 for n,p in CAR_SPOTS.items():empty('Spot_'+n,r,p,size=.15,kind='SPHERE')
else:build_items();build_effects()
s=bpy.context.scene;s.frame_start=1;s.frame_end=49;s.frame_set(1)
# a small studio so the file opens looking right; it is not exported
collection('Studio (not exported)')
def lite(n,r,e,c):l=bpy.data.lights.new(n,'SUN');l.energy=e;l.color=c;l.angle=.2;o=bpy.data.objects.new(n,l);COL.objects.link(o);o.rotation_euler=[radians(a) for a in r]
lite('Key',(46,0,-34),3.6,(1,.94,.84));lite('Rim',(-60,0,20),2,(.8,.95,1));s.world.use_nodes=True;w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.6,.78,1,1);w.inputs[1].default_value=.6
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for o in list(bpy.data.objects):
 if o.type=='MESH' and o.users_collection and o.users_collection[0].name.startswith(('14 ','Studio')):o['icon_only']=1
rep={};os.makedirs(ROOT+'/work',exist_ok=True)
for c in bpy.data.collections:
 for o in c.objects:
  if o.type=='MESH':rep.setdefault(c.name,{})[o.name]=tris(o)
json.dump(rep,open(ROOT+'/work/tris_%s.json'%SET,'w'),indent=1)
for a in bpy.data.actions:a.use_fake_user=True
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%SET,compress=True)
bpy.ops.object.select_all(action='DESELECT')
for c in bpy.data.collections:
 if c.name.startswith(('14 ','Studio')):continue
 for o in c.objects:o.select_set(True)
# every track on, so each clip is written
for o in list(bpy.data.objects)+list(bpy.data.shape_keys):
 if o.animation_data:
  for t in o.animation_data.nla_tracks:t.mute=False
bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%SET,export_format='GLB',use_selection=True,export_yup=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_morph=True,export_morph_normal=False,export_apply=False,export_extras=True,export_image_format='AUTO')
