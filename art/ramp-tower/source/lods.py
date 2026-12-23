"""Full, LOD1 and LOD2 side by side, close and at the distance they are for.   sh run.sh "kicker lods" lods.py"""
import bpy,os,sys
from math import *
from mathutils import Vector as V
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import tiers
bpy.ops.wm.open_mainfile(filepath=os.path.dirname(H)+'/ramp-tower.blend');s=bpy.context.scene
for c in bpy.data.collections:c.hide_render=c.name=='Collision'
for o in bpy.data.objects:o.hide_render=True
def put(ext,m,x):
 C={n:bpy.data.objects[n+ext].copy() for n in tiers.visible(*m)}
 for n,c in C.items():s.collection.objects.link(c);c.hide_render=c.hide_viewport=False;p=bpy.data.objects[n+ext].parent;c.parent=C[p.name[:len(p.name)-len(ext)] if ext else p.name] if p else None
 C['KK_Base'].location.x=x
x=-50
for m in((0,0),(6,2)):
 for e in('','_LOD1','_LOD2'):put(e,m,x);x+=20
s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX';p.get_devices()
for d in p.devices:d.use=d.type!='CPU'
s.cycles.device='GPU';s.cycles.samples=12;s.cycles.use_denoising=True;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;q=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground');q.inputs[0].default_value=(.6,.78,1,1);q.inputs[1].default_value=.8
l=bpy.data.lights.new('L','SUN');l.energy=3.6;o=bpy.data.objects.new('L',l);s.collection.objects.link(o);o.rotation_euler=(.77,0,-.56)
c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s.collection.objects.link(o);s.camera=o;c.lens=50;c.clip_end=900;o.location=(0,-165,16);o.rotation_euler=(V((0,0,12))-o.location).to_track_quat('-Z','Y').to_euler();s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_x=2000;s.render.resolution_y=520;s.render.filepath=H+'/work/lods.png';bpy.ops.render.render(write_still=True);print('OUT lods')
