"""Pictures of the submarine in the dune sea, and beside finished pieces of the harbour. Needs submarine-optimist.blend.

  blender -b --factory-startup --python-exit-code 1 -P photo.py          VIEWS (driver dunes beside), PCT, SPP and OUT are optional

It stands where the dunes are nearly flat anyway. The last bumps are smoothed here, only for the pictures."""
import bpy,os
from math import *
from mathutils import Matrix,Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));MAP=os.path.join(HERE,'../..');OUT=os.path.abspath(os.getenv('OUT',HERE));bpy.ops.wm.open_mainfile(filepath=os.path.join(MAP,'redwater-look.blend'));s=bpy.context.scene;db=bpy.data
want=os.getenv('VIEWS','driver beside').split();X0,Y0,TURN,PITCH,H=-300.,-115.,10.,2.8,-2.3
with db.libraries.load(os.path.join(HERE,'submarine-optimist.blend')) as (a,b):b.objects=list(a.objects)
with db.libraries.load(os.path.join(MAP,'../hero-buggy/buggy.blend')) as (a,b2):b2.collections=['HERO BUGGY']
sub=list(b.objects);M=Matrix.Translation((X0,Y0,H))@Matrix.Rotation(radians(TURN),4,'Z')@Matrix.Rotation(-radians(PITCH),4,'Y')
for o in sub:s.collection.objects.link(o)
def place(m):
 for o in sub:o.matrix_world=m
def level():
 """The sand meets the hull at its origin's height and goes back to the dunes within 9 m."""
 g=s.objects['Redwater • ground'].data;I=M.inverted()
 for v in g.vertices:
  if abs(v.co.x-X0)>32 or abs(v.co.y-Y0)>32:continue
  p=I@v.co;d=max(hypot(p.x/17,p.y/7)-1,0)*7/9
  if d<1:t=d*d*(3-2*d);v.co.z=v.co.z*t+(v.co.z-p.z)*(1-t)
 g.update()
car=db.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=b2.collections[0]
eye=db.objects.new('eye',db.cameras.new('eye'));s.collection.objects.link(eye);eye.data.clip_end=2600;s.camera=eye
def look(p,t,lens):eye.location=p;eye.data.lens=lens;eye.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
def ground(x,y):bpy.context.view_layer.update();return s.ray_cast(bpy.context.evaluated_depsgraph_get(),V((x,y,60)),V((0,0,-1)))[1].z
def drive(x,y,d):
 """The buggy on whatever is under its wheels, as in look/photo.py."""
 t=radians(d);car.location=(0,0,-500);h=[ground(x+cos(t)*i-sin(t)*j,y+sin(t)*i+cos(t)*j) for i in (1.05,-1.05) for j in (-1,1)];z=sum(h)/4;car.location=(x,y,z)
 car.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler();return z
r=s.render;r.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.getenv('SPP','32'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;r.use_persistent_data=True
r.resolution_x,r.resolution_y=1600,900;r.resolution_percentage=int(os.getenv('PCT','100'));r.image_settings.file_format='JPEG';r.image_settings.quality=88;r.image_settings.color_mode='RGB'
def shoot(n):r.filepath=os.path.join(OUT,n+'.jpg');bpy.ops.render.render(write_still=True)
at=lambda x,y,z=0.:M@V((x,y,z))
if {'driver','dunes'}&set(want):place(M);level()
if 'driver' in want:                                                   # up to the side of the hull, from behind the car
 p=at(12.5,-22);a=TURN+103;z=drive(p.x,p.y,a);t=radians(a);e=(p.x-6.6*cos(t),p.y-6.6*sin(t));look((*e,max(z+2.9,ground(*e)+1.5)),(p.x+9*cos(t),p.y+9*sin(t),z+3.4),22.2);shoot('driver')
if 'dunes' in want:p=at(7.6,-3.2);drive(p.x,p.y,TURN+105);look(at(21,-25,7.5),at(0,0,3.6),30);shoot('dunes')
if 'beside' in want:                                                   # on plain sand between finished pieces of the harbour
 n=120;me=db.meshes.new('floor');me.from_pydata([(x*2-120,y*2-90,.05*sin(x*.6)*sin(y*.5)) for y in range(n+1) for x in range(n+1)],[],[(j*(n+1)+i,j*(n+1)+i+1,j*(n+1)+n+2+i,j*(n+1)+n+1+i) for j in range(n) for i in range(n)])
 me.polygons.foreach_set('use_smooth',[True]*n*n);q=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');q.data.foreach_set('color',[1.,.79,.33,1.]*len(me.vertices));me.materials.append(db.materials['Redwater • dunes and rock'])
 keep=[o for o in s.objects if o.type in ('LIGHT','CAMERA')]+sub+[car]
 for o in s.objects:o.hide_render=o not in keep
 def put(m,x,y,t=0.,z=0.,k=1.):o=db.objects.new(m,me if m=='floor' else db.meshes[m]);s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler.z=radians(t);o.scale=(k,)*3
 sun=next(o for o in s.objects if o.type=='LIGHT');sun.rotation_euler=V((-.55,-.62,.56)).to_track_quat('Z','Y').to_euler();place(Matrix.Rotation(radians(-6),4,'Z'))
 for q in (('floor',0,0),('The Drip',26,17),('The Drip • drop',26,2,0,6.6,1.2),('Fishing boat Hope',21,-9,200,.2),('Lifeguard chair',-21,-8,-15),('Mining house 0',-29,15,0,5.6)):put(*q)
 car.location=(-7,-14,0);car.rotation_euler=(0,0,radians(35));look((3,-46,9.5),(1,0,5.),23.5);shoot('beside')
