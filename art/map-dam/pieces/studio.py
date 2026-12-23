"""Clear pictures of a piece on its own, on a plain background, in the dam's light.

  python studio.py lake-gauge/lake-gauge.blend work/duck.jpg "Lake Gauge Duck" az=20 el=8 size=3 at=0,0,.8 px=1600 spp=48

az: degrees around the piece, 0 looks at its front. size: metres across the picture. at: middle of the picture.
Several objects are separated by commas, `name@x,y,z,turn` moves one. BATCH=file runs one line of arguments after the other."""
import bpy,os,sys,shlex
from math import *
from mathutils import Matrix,Vector as V
def shoot(argv):
 file,out,names=argv[:3];o=dict(a.split('=') for a in argv[3:]);num=lambda k,d:float(o.get(k,d));bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;pts=[]
 for part in names.split(';'):
  name,_,pos=part.partition('@');src=file
  if '|' in name:src,name=name.split('|')
  with bpy.data.libraries.load(os.path.abspath(src)) as (a,b):b.objects=[name]
  ob=b.objects[0];s.collection.objects.link(ob);ob.hide_render=False
  if pos:p=[float(q) for q in pos.split(',')];ob.location=p[:3];ob.rotation_euler.z=radians(p[3] if len(p)>3 else 0)
  bpy.context.view_layer.update();pts+=[ob.matrix_world@v.co for v in ob.data.vertices]
 az,el=radians(num('az',20)),radians(num('el',8));d=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el)));q=(-d).to_track_quat('-Z','Y');R,U=q@V((1,0,0)),q@V((0,1,0));asp=num('asp',1.)
 lo=V([min(p[i] for p in pts) for i in range(3)]);hi=V([max(p[i] for p in pts) for i in range(3)]);t=V([float(c) for c in o['at'].split(',')]) if 'at' in o else (lo+hi)/2
 w=num('size',0) or max(max(abs((p-t).dot(R)) for p in pts),max(abs((p-t).dot(U)) for p in pts)*asp)*2.12
 floor=num('floor',max(lo.z,-.02) if o.get('sink') else lo.z);me=bpy.data.meshes.new('f');n=20;K=max(w,hi.z-floor)*1.;prof=[(-K*14,0)]+[(K*3+K*2*sin(pi/2*k/n),K*2-K*2*cos(pi/2*k/n)) for k in range(n+1)]+[(K*5,K*16)]
 me.from_pydata([(x,y,z) for y,z in prof for x in (-K*30,K*30)],[],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(len(prof)-1)]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));f=bpy.data.objects.new('f',me);f.location=(t.x,t.y,floor);f.rotation_euler.z=az;s.collection.objects.link(f)
 m=bpy.data.materials.new('f');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=(.36,.47,.55,1);p.inputs['Roughness'].default_value=.95;me.materials.append(m)
 r=s.render;r.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(num('spp',16));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5
 s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;b=s.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.72,.85,1,1);b.inputs[1].default_value=.7
 for a,e,energy,col,ang in ((-40,42,3.6,(1,.9,.74),.09),(70,20,.9,(.7,.85,1),.5),(170,40,1.6,(1,.95,.88),.2)):
  l=bpy.data.lights.new('l','SUN');l.energy=energy;l.color=col;l.angle=ang;a_=az+radians(a);e_=radians(e);v=V((sin(a_)*cos(e_),-cos(a_)*cos(e_),sin(e_)));lo_=bpy.data.objects.new('l',l);lo_.rotation_euler=v.to_track_quat('Z','Y').to_euler();s.collection.objects.link(lo_)
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy';s.view_settings.exposure=num('exp',.55);c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.lens=70;c.data.sensor_width=36;c.data.sensor_fit='HORIZONTAL';c.data.clip_end=5000;c.location=t+d*w*70/36;c.rotation_euler=q.to_euler()
 r.resolution_x=int(num('px',700));r.resolution_y=int(r.resolution_x/asp);r.image_settings.file_format='JPEG';r.image_settings.quality=int(num('q',90));r.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 if os.getenv('BATCH'):
  for line in open(os.environ['BATCH']):
   if line.strip():shoot(shlex.split(line))
 else:shoot(sys.argv[1:])
