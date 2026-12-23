# Fixed cameras for comparing later revisions without moving the driver's eye.
views=[
 ('01-garage',(-4,-61),(0,0,18)),
 ('02-mill',(-67,-113),(-34,-113,10.1)),
 ('03-mine',(-202,65),(-122,67,10.5)),
 ('04-bed',(-51,155),(-5,156,6)),
 ('05-cannon',(-183,7),(-158,29,11)),
 ('06-rim',(111,54),(7,2,10))]
for n,(u,v),p in views+[('plan',(0,13),(0,13,0))]:
 cam=db.cameras.new(n);cam.lens=23;cam.clip_end=1450
 eye=obj(n,cam,10,here(u,v,3) if n!='plan' else (0,13,680))
 eye.rotation_euler=(V(p)-eye.location).to_track_quat('-Z','Y').to_euler()
 if n=='plan':cam.type='ORTHO';cam.ortho_scale=574;eye.rotation_euler=(0,0,0)
s.camera=db.objects['01-garage']
light=db.lights.new('Late morning','SUN');light.energy=3.4;light.angle=.15;light.color=(1,.86,.71)
obj('Sun',light,10,(-100,-100,150)).rotation_euler=(.49,-.51,-.4)
s.world=db.worlds.new('Desert sky');s.world.use_nodes=True
nodes=s.world.node_tree.nodes;links=s.world.node_tree.links
bg=nodes['Background'];bg.inputs[0].default_value=(.53,.69,1,1);bg.inputs[1].default_value=.63
coord=nodes.new('ShaderNodeTexCoord');split=nodes.new('ShaderNodeSeparateXYZ')
grad=nodes.new('ShaderNodeValToRGB')
grad.color_ramp.elements[0].color=(.96,.83,.64,1);grad.color_ramp.elements[1].position=.42
grad.color_ramp.elements[1].color=(.18,.52,.9,1)
links.new(coord.outputs['Normal'],split.inputs[0]);neg=nodes.new('ShaderNodeMath');neg.operation='MULTIPLY'
links.new(split.outputs['Z'],neg.inputs[0]);neg.inputs[1].default_value=-1
links.new(neg.outputs[0],grad.inputs[0]);links.new(grad.outputs[0],bg.inputs[0])
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=5;s.cycles.use_denoising=True
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=2
s.render.threads_mode='FIXED';s.render.threads=3
s.render.resolution_x=1080;s.render.resolution_y=608;s.render.resolution_percentage=100
s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for screen in db.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.clip_end=2000;space.overlay.show_overlays=False
   space.shading.color_type='VERTEX';space.region_3d.view_distance=410;space.region_3d.view_location=(0,13,0)
