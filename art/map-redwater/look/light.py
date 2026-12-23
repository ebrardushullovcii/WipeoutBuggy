# Redwater's light: a low, golden sun from the south-south-west, a teal sky that turns peach at the horizon, cool shadows.
# Runs with s (the scene) and the names from brush.py.
for o in [o for o in s.objects if o.type=='LIGHT']:bpy.data.objects.remove(o)
_l=bpy.data.lights.new('Evening sun','SUN');_l.energy=5.2;_l.angle=.035;_l.color=(1,.79,.55)
_o=bpy.data.objects.new('Evening sun',_l);next(c for c in s.collection.children if c.name.startswith('10')).objects.link(_o);_o.location=(-60,-160,120)
SUN=V((-.50,-.72,.50)).normalized();_o.rotation_euler=SUN.to_track_quat('Z','Y').to_euler()
w=s.world=bpy.data.worlds.new('Redwater sky');w.use_nodes=True;E.nt=w.node_tree;_b=w.node_tree.nodes['Background']
_up=split(E(E.node('ShaderNodeTexCoord').outputs['Generated']))[2]
_sky=ramp(_up,[(0.,'ffd2a0'),(.07,'ffdfb4'),(.2,'a9d6cf'),(.42,'4fb0cb'),(1.,'1f79b4')])
_cam=E(E.node('ShaderNodeLightPath').outputs[0]);E.put(_b.inputs[0],lerp('a9c2ee',_sky,_cam));E.put(_b.inputs[1],.95+_cam*.25)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.06
