# daylight
s.world=data.worlds.new('Trades');s.world.use_nodes=True
nt=s.world.node_tree;new=nt.nodes.new;link=nt.links.new
bg=nt.nodes['Background'];bg.inputs[1].default_value=1.08
tc=new('ShaderNodeTexCoord');sep=new('ShaderNodeSeparateXYZ');link(tc.outputs['Normal'],sep.inputs[0])
mathnode=new('ShaderNodeMath');mathnode.operation='MULTIPLY';mathnode.inputs[1].default_value=-3.48;link(sep.outputs[2],mathnode.inputs[0])
ramp=new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.61,1.09,1.62,1);ramp.color_ramp.elements[1].color=(.04,.43,1.38,1);link(mathnode.outputs[0],ramp.inputs[0])
lp=new('ShaderNodeLightPath');mx=new('ShaderNodeMixRGB');link(lp.outputs[0],mx.inputs[0]);mx.inputs[1].default_value=(.52,.78,1.08,1);link(ramp.outputs[0],mx.inputs[2]);link(mx.outputs[0],bg.inputs[0])
sun=data.lights.new('Afternoon','SUN');sun.energy=5.95;sun.angle=.116;sun.color=(1,.844,.654)
sol=obj('Sea breeze',sun,sky);sol.rotation_euler=V((.62,.36,-.93)).to_track_quat('-Z','Y').to_euler()
ran.seed(652)
for j in range(34):
 t=tau*j/34;p=polar(t)*rand(270,365)+Z*rand(21,92)
 b=Batch()
 for k in range(12):
  q=p+polar(t+pi/2)*rand(-28,28)+Z*rand(-3,4)
  r=rand(5,15);b.ball(q,(1.65*r,1.22*r,r*rand(.34,.89)),'f6ffff',10,6)
 b.save('Cumulus',flat,sky).visible_shadow=False
# distance haze
s.view_layers[0].use_pass_mist=True
s.world.mist_settings.falloff='LINEAR';s.world.mist_settings.start=12;s.world.mist_settings.depth=265
ct=data.node_groups.new('Reef haze','CompositorNodeTree');s.compositing_node_group=ct
ct.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=ct.nodes.new('CompositorNodeRLayers');out=ct.nodes.new('NodeGroupOutput')
mx=ct.nodes.new('ShaderNodeMix');mx.data_type='RGBA';factor=ct.nodes.new('ShaderNodeMath');factor.operation='MULTIPLY';factor.inputs[1].default_value=.32
ct.links.new(rl.outputs['Mist'],factor.inputs[0]);ct.links.new(factor.outputs[0],mx.inputs[0])
ct.links.new(rl.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.52,.91,1.26,1);ct.links.new(mx.outputs[2],out.inputs[0])
rl.location=(-560,0);factor.location=(-320,200);mx.location=(-50,0);out.location=(250,0)
# reference imports
def loadasset(path):
 with bpy.data.libraries.load(os.path.abspath('../'+path+'.blend')) as (a,b):b.objects=a.objects
 for o in b.objects:actor.objects.link(o)
 return b.objects
for o in loadasset('water-cannon/water-cannon'):
 if not o.parent:o.location=(30,-3,11.33);o.rotation_euler.z=-.86
with bpy.data.libraries.load(os.path.abspath('../hero-buggy/buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
car=b.collections[0]
# Add a single evaluated Seated pose to the local vehicle collection.
with bpy.data.libraries.load(os.path.abspath('../drivers/nana-nitro/nana-nitro.blend')) as (a,b):
 b.objects=a.objects;b.actions=[n for n in a.actions if 'Seated' in n]
for o in b.objects:actor.objects.link(o)
rig=next(o for o in b.objects if o.type=='ARMATURE')
rig.animation_data.use_nla=False;rig.animation_data.action=b.actions[0];rig.animation_data.action_slot=b.actions[0].slots[0]
s.frame_set(1)
for o in b.objects:
 if o.type=='MESH':
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  me=data.meshes.new_from_object(ev);me.transform(ev.matrix_world)
  obj('Nana Nitro • seated',me,car)
for o in b.objects:data.objects.remove(o,do_unlink=True)
def chase(a,b,ang,tag,air=None):
 f=polar(ang);side=polar(ang+pi/2)
 def sample(t,w):return height(a+f.x*t+side.x*w,b+f.y*t+side.y*w)
 def grade(d):return (sample(1.045,d)-sample(-1.045,d))/2.09
 pitch=atan((grade(-1)+grade(1))/2)
 roll=atan((sample(1,1)+sample(-1,1)-sample(1,-1)-sample(-1,-1))/4)
 p=V((a,b,sum(sample(t,w) for t in [-1.045,1.045] for w in [-1,1])/4+(.016 if tag.endswith("bridge") else -.005)))
 if air:p.z,pitch,roll=air
 c=obj(tag,None,actor,p);c.instance_type='COLLECTION';c.instance_collection=car
 c.rotation_euler=(Matrix.Rotation(ang+pi/2,3,'Z')@Matrix.Rotation(-pitch,3,'X')@Matrix.Rotation(-roll,3,'Y')).to_euler()
 return c
car1=chase(-21.8,-26.4,.57,'05 • bridge')
car2=chase(-40,22,-1.1,'05 • meadow')
lipZ=height(-9,-44);slope=(lipZ-height(-11,-44))*.5
dist=16.5
car3=chase(-9+dist,-44,0,'05 • flight',(lipZ+slope*dist-4.905*dist**2*(1+slope**2)/20**2,.207,-.118))
car4=chase(-31,-23,pi/2,'05 • rollers')
car5=chase(2,-5.5,pi-.22,'05 • ford')
exec(open('source/wake.py').read())
# Sky bounce on the shade side of the airborne car.
fill=data.lights.new('Lagoon bounce','AREA');fill.energy=1240;fill.shape='DISK';fill.size=7.6;fill.color=(.93,.96,1)
beam=obj('Lagoon bounce',fill,sky,car3.location+V((3,-5.7,3.8)))
beam.hide_render=True;beam.rotation_euler=(car3.location-beam.location).to_track_quat('-Z','Y').to_euler()
if os.path.exists('source/crowd.py'):exec(open('source/crowd.py').read())
def view(name,p,t,lens):
 ca=data.cameras.new(name);ca.lens=lens;ca.clip_end=1600;ca.clip_start=.12
 o=obj(name,ca,cams,p);o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
 return o
view('drive-road',car1.location-polar(.56)*8.68+Z*2.38,car1.location+polar(.52)*6+Z*1.85,24)
view('drive-open',car2.location-polar(-.79)*9.2+Z*4.41,car2.location+polar(-.89)*7+Z*1.66,24)
view('jump-big',(13.4,-61,16.35),(8.3,-44,14.95),14.9)
view('jump-bumps',(-34.6,-34,17.15),(-29,2,3.21),25)
view('jetty',(1.3,-24.6,2.1),(5.5,-6,2.91),23)
view('east-slope',(0,-34,2.6),(16,-31,2.63),21)
view('beach-escape',(1,-51,2.5),(1,-64,1.47),20)
view('gorge',(10,-8.77,3.23),(-8,-.61,2.2),22.4)
view('overview',(45,-290,193),(0,-6,5),48.6)
view('build',(6,-45,69),(30,0,11.25),39)
view('beach',(-36,-44.5,8.36),(-43,-64,5.09),29)
view('detail',(-22.95,-76.65,height(-22.95,-76.65)+1.08),(-25.62,-75.59,height(-25.5,-75.48)+.52),34)
s.camera=data.objects["overview"]
s.world.mist_settings.start=165;s.world.mist_settings.depth=1350
for screen in data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_end=1800;sp.clip_start=.1;sp.overlay.show_overlays=False
   sp.region_3d.view_distance=212;sp.region_3d.view_location=(0,0,12)
   sp.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
   sp.shading.color_type="VERTEX";sp.shading.show_cavity=True

d=data.objects["detail"].data.dof;d.use_dof=True;d.focus_distance=2.76;d.aperture_fstop=2.3
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL';p.get_devices()
for dev in p.devices:dev.use=dev.type=='METAL'
s.cycles.device='CPU'
if os.getenv('SAVE'):
 kc=data.collections.new('Sunbreak • kit')
 for i,(name,me) in enumerate(kit.items()):obj(name,me,kc,((i%8)*16,(i//8)*16,0))
 ks=data.scenes.new('Sunbreak • nursery');ks.collection.children.link(kc)
 data.libraries.write(os.path.abspath('kit.blend'),{ks},compress=True)
 data.scenes.remove(ks);data.collections.remove(kc)
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 bpy.ops.file.pack_all()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('map-coast.blend'),compress=True)
exec(open('source/render.py').read())
