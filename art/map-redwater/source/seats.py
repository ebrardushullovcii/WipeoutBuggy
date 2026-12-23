# Driver's-seat cameras: the game's chase camera, 6.6 m behind and 2.9 m above the car. (name, car x, y, heading, look up by)
seats=[('01-garage',-6,-62,84,2.),('02-dunes',-160,-190,130,1.),('03-roofs',-96,-104,-1,1.6),('04-town',-68,-119,0,1.6),('05-river',46,160,180,2.),('06-arch',-262,-206,20,3.),('07-mine',-206,66,1,2.2),('08-mesa',98,56,186,.2),('09-crest',-262,-150,205,1.),('10-cannon',-196,8,33,3.)]
views=[(n,(a-6.6*cos(radians(q)),b-6.6*sin(radians(q)),max(ht(a,b)+2.9,ht(a-6.6*cos(radians(q)),b-6.6*sin(radians(q)))+1.6)),(a+9*cos(radians(q)),b+9*sin(radians(q)),ht(a,b)+up)) for n,a,b,q,up in seats]
views+=[('overview',(30,-560,430),(0,-10,0)),('plan',(0,12,680),(0,12,0))]
for n,eye0,p in views:
 cam=db.cameras.new(n);cam.lens=22.2 if n[0].isdigit() else 42;cam.clip_end=2400;eye=obj(n,cam,10,eye0)
 eye.rotation_euler=(V(p)-eye.location).to_track_quat('-Z','Y').to_euler()
 if n=='plan':cam.type='ORTHO';cam.ortho_scale=760;eye.rotation_euler=(0,0,0)
s['seats']=json.dumps(seats)
s.camera=db.objects['01-garage']
light=db.lights.new('Late afternoon','SUN');light.energy=4.2;light.angle=.05;light.color=(1,.84,.66)
obj('Sun',light,10,(-100,-100,150)).rotation_euler=(.95,-.35,-.75)          # low sun, so every dune has a lit and a shaded side
s.world=db.worlds.new('Desert sky');s.world.use_nodes=True
nodes=s.world.node_tree.nodes;links=s.world.node_tree.links
bg=nodes['Background'];bg.inputs[0].default_value=(.53,.69,1,1);bg.inputs[1].default_value=.55
coord=nodes.new('ShaderNodeTexCoord');split=nodes.new('ShaderNodeSeparateXYZ');grad=nodes.new('ShaderNodeValToRGB')
grad.color_ramp.elements[0].color=(.96,.78,.56,1);grad.color_ramp.elements[1].position=.42;grad.color_ramp.elements[1].color=(.16,.46,.86,1)
links.new(coord.outputs['Normal'],split.inputs[0]);neg=nodes.new('ShaderNodeMath');neg.operation='MULTIPLY'
links.new(split.outputs['Z'],neg.inputs[0]);neg.inputs[1].default_value=-1;links.new(neg.outputs[0],grad.inputs[0]);links.new(grad.outputs[0],bg.inputs[0])
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2
s.render.resolution_x=1600;s.render.resolution_y=900;s.render.resolution_percentage=100
s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for screen in db.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.clip_end=2400;space.overlay.show_overlays=False
   space.shading.color_type='VERTEX';space.region_3d.view_distance=520;space.region_3d.view_location=(0,13,0)
