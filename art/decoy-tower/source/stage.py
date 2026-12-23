"""Shared stage for all pictures: builds the tower in memory, copies it at any pair of tiers, light, sand, buggy, camera."""
import sys,os,bpy
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
ART=os.path.dirname(os.path.dirname(HERE))
def model():
 'build.py run in here, its names are returned'
 few=len(bpy.data.objects)<4
 for o in list(bpy.data.objects):
  if few and o.name in('Cube','Light','Camera'):bpy.data.objects.remove(o,do_unlink=True)
 g={'__name__':'model','__file__':os.path.join(HERE,'build.py')};sys.argv.append('keep')
 exec(compile(open(g['__file__']).read(),'build.py','exec'),g)
 for o in g['P'].values():o.hide_render=True;o.hide_viewport=True
 return g
from mathutils import Vector as V,Matrix
from math import *
def tower(g,a,s,loc=(0,0,0),yaw=0,pose=None,show=(),hide=(),scale=1):
 'pose: {part: local matrix}. Returns the copies'
 P=g['P'];names=[n for n in g['visible'](a,s) if n not in hide]+list(show);out={}
 need=list(dict.fromkeys(names));sc=bpy.context.scene
 for n in need:
  q=P[n].parent
  while q and q.name.split('.')[0] not in need:need.append(q.name.split('.')[0]);q=q.parent
 for n in need:
  o=bpy.data.objects.new('T '+n,P[n].data if n in names else None);sc.collection.objects.link(o);out[n]=o
 for n,o in out.items():
  if P[n].parent:o.parent=out[P[n].parent.name.split('.')[0]]
  o.matrix_basis=(pose or {}).get(n,P[n].matrix_basis)
 r=out['BP_Ground'];r.matrix_basis=Matrix.Translation(loc)@Matrix.Rotation(radians(yaw),4,'Z')@Matrix.Scale(scale,4);return out
def gpu(sc,spp):
 sc.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;c=sc.cycles;c.samples=spp;c.use_denoising=True;c.max_bounces=5;c.transparent_max_bounces=16;c.device='CPU';c.sample_clamp_indirect=4
 for kind in('METAL','OPTIX'):
  try:p.compute_device_type=kind
  except TypeError:continue
  p.get_devices()
  if any(d.type==kind for d in p.devices):
   for d in p.devices:d.use=d.type==kind
   c.device='GPU';break
def simple(sc,sun=(.86,0,-.62),sky=(.36,.62,.95),far=260):
 w=bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];n=w.node_tree.nodes;l=w.node_tree.links
 tc=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB');l.new(tc.outputs['Generated'],s.inputs[0]);l.new(s.outputs['Z'],r.inputs[0]);l.new(r.outputs[0],b.inputs[0])
 r.color_ramp.elements[0].position=.0;r.color_ramp.elements[0].color=(.72,.86,.95,1);r.color_ramp.elements[1].position=.45;r.color_ramp.elements[1].color=(*sky,1);b.inputs[1].default_value=.8
 q=bpy.data.lights.new('sun','SUN');q.energy=4.;q.angle=.05;q.color=(1,.91,.78);o=bpy.data.objects.new('sun',q);sc.collection.objects.link(o);o.rotation_euler=sun
 me=bpy.data.meshes.new('floor');me.from_pydata([(-far,-far,0),(far,-far,0),(far,far,0),(-far,far,0)],[],[(0,1,2,3)]);f=bpy.data.objects.new('floor',me);sc.collection.objects.link(f)
 m=bpy.data.materials.new('sand');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.62,.44,.26,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95;me.materials.append(m)
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.05
def buggy(loc,yaw,sc=None):
 sc=sc or bpy.context.scene;c=bpy.data.collections.get('HERO BUGGY')
 if not c:
  with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as(a,b):b.collections=['HERO BUGGY']
  c=b.collections[0]
 e=bpy.data.objects.new('Car',None);sc.collection.objects.link(e);e.instance_type='COLLECTION';e.instance_collection=c;e.location=loc;e.rotation_euler.z=radians(yaw);return e
def shoot(path,loc,tgt,lens,size,sc=None,shift=(0,0)):
 sc=sc or bpy.context.scene;c=bpy.data.objects.get('Cam') or bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam'))
 if c.name not in sc.collection.objects:sc.collection.objects.link(c)
 loc,tgt=V(loc),V(tgt);c.location=loc;c.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.clip_end=2000;c.data.shift_x,c.data.shift_y=shift;sc.camera=c
 sc.render.resolution_x,sc.render.resolution_y=size;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.use_persistent_data=False;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.filepath=os.path.abspath(path);bpy.ops.render.render(write_still=True);print('SHOT',path,flush=True)
