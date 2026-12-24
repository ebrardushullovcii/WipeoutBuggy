# Shared stage for every icon: the kit, light and framing of weapons-and-items, so old and new icons match.
import os
HERE=os.path.dirname(os.path.abspath(__file__));ART=os.path.dirname(os.path.dirname(HERE));_f=__file__;__file__=ART+'/weapons-and-items/source/items.py'
exec(open(__file__).read());__file__=_f;OUT=os.path.dirname(HERE)+'/work/raw';os.makedirs(OUT,exist_ok=True)
def tint(name,col,rough=.5):
 # extra paint: the cream swatch keeps the soft bottom-to-top gradient, multiplied by a colour. Use with region 'cream'
 m=bpy.data.materials.new('M_'+name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeTexImage');a.image=MAT['paint'].node_tree.nodes['Image Texture'].image
 x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;x.inputs['B'].default_value=(*[(int(col[i:i+2],16)/255)**2.2 for i in(0,2,4)],1)
 t.links.new(a.outputs[0],x.inputs['A']);t.links.new(x.outputs['Result'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;MATS.append(name);MAT[name]=m
def view(az,el):a,e=radians(az),radians(el);return V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
def stage():
 s=bpy.context.scene;s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences
 s.render.threads_mode='FIXED';s.render.threads=3;s.render.use_persistent_data=False
 if sys.platform=='darwin' and os.getenv('DEV')!='CPU':
  p.compute_device_type='METAL';p.get_devices()
  for d in p.devices:d.use=d.type=='METAL'
  s.cycles.device='GPU'
 elif os.getenv('DEV')=='OPTIX':
  p.compute_device_type='OPTIX';p.get_devices()
  for d in p.devices:d.use=d.type=='OPTIX'
  s.cycles.device='GPU'
 s.cycles.samples=int(os.getenv('SPP','32'));s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.render.film_transparent=True;s.render.resolution_x=s.render.resolution_y=int(os.getenv('PX','640'));s.render.image_settings.color_mode='RGBA'
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.12
 if not s.world:s.world=bpy.data.worlds.new('World')
 s.world.use_nodes=True;q=s.world.node_tree.nodes.get('Background') or s.world.node_tree.nodes.new('ShaderNodeBackground');q.inputs[0].default_value=(.72,.85,1,1);q.inputs[1].default_value=.75
 def sun(r,e,c,a):l=bpy.data.lights.new('L','SUN');l.energy=e;l.color=c;l.angle=a;o=bpy.data.objects.new('L',l);s.collection.objects.link(o);o.rotation_euler=[radians(x) for x in r]
 sun((46,0,-34),4.0,(1,.94,.84),.25);sun((58,0,55),1.3,(.75,.88,1),.6);sun((-62,0,20),3.2,(.8,.95,1),.3)
 c=bpy.data.cameras.new('icon');o=bpy.data.objects.new('icon',c);s.collection.objects.link(o);s.camera=o;c.lens=85;c.clip_end=2000;return o
def snap(name,v,P,pad=1.16,crop=None,pre=None):
 # fit the points P in a square seen from direction v. crop=(left,bottom,right,top) keeps only that part of the fitted box
 s=bpy.context.scene;cam=s.camera;c=cam.data;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();R3=cam.rotation_euler.to_matrix().transposed();L=[R3@p for p in P]
 if crop:
  q=[(min(a[k] for a in L),max(a[k] for a in L)) for k in(0,1)];f=lambda k,t:q[k][0]+(q[k][1]-q[k][0])*t;zz=max(a.z for a in L);L=[V((f(0,crop[0]),f(1,crop[1]),zz)),V((f(0,crop[2]),f(1,crop[3]),zz))]
 mid=V([(min(a[k] for a in L)+max(a[k] for a in L))/2 for k in range(3)]);h=max(max(a[k] for a in L)-min(a[k] for a in L) for k in(0,1))
 if crop:pad=1;mid.y=L[0].y+h/2 # the kept part stands on the lower edge of the picture
 cam.location=R3.transposed()@mid+v*(h/2/(18/85)*pad+(max(a.z for a in L)-mid.z));bpy.context.view_layer.update()
 if pre:pre(cam)
 s.render.filepath=OUT+'/'+name+'.png';bpy.ops.render.render(write_still=True)
def points(obs,step=3):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();P=[]
 for o in obs:
  e=o.evaluated_get(dg);me=e.to_mesh();P+=[e.matrix_world@me.vertices[i].co for i in range(0,len(me.vertices),step)];e.to_mesh_clear()
 return P
