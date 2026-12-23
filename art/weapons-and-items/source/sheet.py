# quick studio look at one or more roots: SHEET=weapons|items blender -b -P sheet.py
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
def studio(w=1200,h=800,samples=24,bg=(.52,.62,.55)):
 s=bpy.context.scene;s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
 for d in p.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.render.resolution_x=w;s.render.resolution_y=h
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.15
 n=s.world;n.use_nodes=True;q=n.node_tree.nodes['Background'];q.inputs[0].default_value=(.55,.75,1,1);q.inputs[1].default_value=.55
 def sun(r,e,c,a=.12):l=bpy.data.lights.new('L','SUN');l.energy=e;l.color=c;l.angle=a;o=bpy.data.objects.new('L',l);s.collection.objects.link(o);o.rotation_euler=[radians(x) for x in r]
 sun((48,0,-38),3.6,(1,.93,.82));sun((62,0,140),1.6,(.6,.85,1),.6)
 me=bpy.data.meshes.new('floor');me.from_pydata([(-200,-200,-.01),(200,-200,-.01),(200,200,-.01),(-200,200,-.01)],[],[(0,1,2,3)]);m=bpy.data.materials.new('floor');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*bg,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;me.materials.append(m);s.collection.objects.link(bpy.data.objects.new('floor',me))
def cam(p,t,lens=50):
 s=bpy.context.scene;c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s.collection.objects.link(o);s.camera=o;o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();c.lens=lens
def shot(n):
 s=bpy.context.scene;s.render.filepath=ROOT+'/work/'+n+'.png';bpy.ops.render.render(write_still=True)
