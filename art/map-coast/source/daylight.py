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
 t=tau*j/34;p=polar(t)*rand(510,650)+Z*rand(38,115)
 b=Batch()
 for k in range(12):
  q=p+polar(t+pi/2)*rand(-28,28)+Z*rand(-3,4)
  r=rand(9,24);b.ball(q,(1.65*r,1.22*r,r*rand(.34,.89)),'f6ffff',10,6)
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
def view(name,p,t,lens):
 ca=data.cameras.new(name);ca.lens=lens;ca.clip_end=1600;ca.clip_start=.12
 o=obj(name,ca,cams,p);o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
 return o
view('tank',(30,51,height(30,51)+3.65),(32,102,24.2),21.5)
view('defense',(66,-2,47),(61,80,16),25)
view('build-group',(-36,119,67),(-91.5,133,17),36.5)
view('gate',(165,142,6.27),(198,146,7.45),29)
view('loot',(132.4,-10.6,12.25),(131,-52,1.5),23)
view('overview',(38,-515,580),(0,87,3),48)
plan=view('plan',(0,100,640),(0,100,0),35);plan.data.type='ORTHO';plan.data.ortho_scale=684
view('jump-big',(13.4,-61,16.35),(8.3,-44,14.95),14.9)
view('gorge',(10,-8.77,3.23),(-8,-.61,2.2),22.4)
view('jump-bumps',(-34.6,-34,17.15),(-29,2,3.21),25)
view('driver',(32,60,height(32,60)+1.54),(32,104,22.7),25)
s.camera=data.objects["overview"]
s.world.mist_settings.start=200;s.world.mist_settings.depth=2500
for screen in data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_end=2400;sp.clip_start=.1;sp.overlay.show_overlays=False
   sp.region_3d.view_distance=445;sp.region_3d.view_location=(0,100,12)
   sp.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
   sp.shading.color_type="VERTEX";sp.shading.show_cavity=True
s.cycles.device='CPU'
kc=data.collections.new('Sunbreak • kit')
for i,(name,me) in enumerate(kit.items()):obj(name,me,kc,((i%9)*24,(i//9)*25,0))
ks=data.scenes.new('Sunbreak • nursery');ks.collection.children.link(kc)
data.libraries.write(os.path.abspath('kit.blend'),{ks},compress=True)
data.scenes.remove(ks);data.collections.remove(kc)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
s.name='Sunbreak Cay'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('map-coast.blend'),compress=True)
