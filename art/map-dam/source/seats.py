# Driver's-seat cameras: the game's chase camera, 6.6 m behind and 2.9 m above the car. (name, car x, y, heading, look up by, lake stage)
seats=[('01-garage',-10,-50,82,3.,1),('02-first-roof',-52,52,90,1.6,1),('03-crest',*[round(float(v),1) for v in plan['crest'][1130][:2]],20,1.4,1),('04-under-the-bridge',-172,-222,72,5.,1),('05-plughole',214,246,197,-1.5,3),('06-lake-floor',20,196,60,3.,4),('07-town-streets',-66,110,0,2.2,3),('08-island',-236,222,-20,-1.,2),('09-over-the-dam',6,-125,-90,4.,1),('10-the-king-comes',62,205,88,4.5,5)]
def eye_at(a,b,q,up):
 q=radians(q);x,y=a-6.6*cos(q),b-6.6*sin(q);return (x,y,max(ht(a,b)+2.9,ht(x,y)+1.6)),(a+9*cos(q),b+9*sin(q),ht(a,b)+up)
views=[(n,*eye_at(a,b,q,up)) for n,a,b,q,up,_ in seats]+[('overview',(-330,-640,330),(0,-20,0)),('finale',(150,-60,75),(10,300,34))]
stage={n:k for n,*_,k in seats};stage.update(overview=1,finale=5);s['seats']=json.dumps(seats);s['stage']=json.dumps(stage)
for n,e,p in views:
 cam=db.cameras.new(n);cam.lens=22.2 if n[0].isdigit() else 30;cam.clip_end=4000;o=obj(n,cam,10,e);o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
s.camera=db.objects['01-garage']
light=db.lights.new('Morning','SUN');light.energy=4.4;light.angle=.04;light.color=(1,.93,.8);obj('Sun',light,10,(-100,-100,150)).rotation_euler=(.82,-.42,-.6)
s.world=db.worlds.new('Dam sky');s.world.use_nodes=True;nodes=s.world.node_tree.nodes;links=s.world.node_tree.links;bg=nodes['Background'];bg.inputs[1].default_value=.6
coord=nodes.new('ShaderNodeTexCoord');split=nodes.new('ShaderNodeSeparateXYZ');grad=nodes.new('ShaderNodeValToRGB');grad.color_ramp.elements[0].color=(.78,.92,1,1);grad.color_ramp.elements[1].position=.5;grad.color_ramp.elements[1].color=(.1,.42,.9,1)
links.new(coord.outputs['Generated'],split.inputs[0]);links.new(split.outputs['Z'],grad.inputs[0]);links.new(grad.outputs[0],bg.inputs[0])
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.transparent_max_bounces=6
s.render.resolution_x=1600;s.render.resolution_y=900;s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
