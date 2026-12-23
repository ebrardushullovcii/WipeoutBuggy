"""Pictures of the Regatta on the racetrack south of the town: blender -b --factory-startup --python-exit-code 1 -P photo.py

VIEWS, PCT, SPP and OUT are optional. The buggy from art/hero-buggy is there for scale. The track is a hollow with steep banks here, so a
shelf for the grandstand is levelled, only for the pictures. The map file itself stays as it is."""
import bpy,os
from math import *
from mathutils import Matrix,Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));MAP=os.path.join(HERE,'..','..');OUT=os.path.abspath(os.getenv('OUT',HERE));db=bpy.data
bpy.ops.wm.open_mainfile(filepath=os.path.join(MAP,'redwater-look.blend'));s=bpy.context.scene
with db.libraries.load(os.path.join(HERE,'regatta.blend')) as (a,b):b.objects=list(a.objects)
with db.libraries.load(os.path.join(MAP,'..','hero-buggy','buggy.blend')) as (a,c):c.collections=['HERO BUGGY']
O={o.name.split('.')[0]:o for o in b.objects};PLACE={n:(o.location.copy(),o.rotation_euler.z) for n,o in O.items()}
for o in O.values():s.collection.objects.link(o)
START=(-131.,-142.);TURN=-31.;R=Matrix.Rotation(radians(TURN),4,'Z');STAND=PLACE['Regatta stand'][0][:2];SHELF=3.5        # the middle of the start, the way the track runs, where the stand goes, how high above the track
g=s.objects['Redwater • ground'].data
def world(x,y):q=R@V((x,y,0));return START[0]+q.x,START[1]+q.y
def ht(x,y,top=60):
 r=s.ray_cast(bpy.context.evaluated_depsgraph_get(),V((x,y,top)),V((0,0,-1)));return r[1].z
for o in O.values():o.location.z=-500
bpy.context.view_layer.update();BASE=ht(*START);I=R.inverted()
for v in g.vertices:                                                   # the shelf
 q=I@V((v.co.x-START[0],v.co.y-START[1],0));d=hypot(max(abs(q.x-STAND[0])-10.5,0),max(abs(q.y-STAND[1])-4.6,0))/5
 if d<1:t=d*d*(3-2*d);v.co.z=(BASE+SHELF)*(1-t)+v.co.z*t
g.update();bpy.context.view_layer.update()
def sit(o,x,y,deg,lean=True,a=1.45,b_=.95):
 """Sets something with wheels down on the ground, nose towards deg."""
 t=radians(deg);r=lambda i,j:ht(x+cos(t)*i-sin(t)*j,y+sin(t)*i+cos(t)*j);h=[r(i,j) for i in (a,-a) for j in (-b_,b_)]
 return sum(h)/4,(Matrix.Rotation(t,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/(4*a)),3,'Y')@Matrix.Rotation(atan((h[1]+h[3]-h[0]-h[2])/(4*b_)),3,'X'))
places=[]
for n,(p,t) in PLACE.items():
 if 'boat' in n:x,y=world(p.x,p.y);z,m=sit(None,x,y,degrees(t)+TURN);places.append((O[n],(x,y,z),m.to_euler()))
 elif 'stand' in n:x,y=world(*STAND);places.append((O[n],(x,y,BASE+SHELF),(0,0,radians(TURN))))
 else:places.append((O[n],(*START,BASE),(0,0,radians(TURN))))
for o,p,e in places:o.location=p;o.rotation_euler=e
near=[world(x,y) for x,y in ((STAND[0]+q,STAND[1]+w) for q in range(-12,13,3) for w in range(-9,10,3))]+[(o.location.x,o.location.y) for o in O.values() if 'boat' in o.name]
for o in s.objects:                                                    # no plants under the stand and the boats
 if '_LOD' in o.name and any(hypot(o.location.x-x,o.location.y-y)<3 for x,y in near):o.hide_render=True
car=db.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=db.collections['HERO BUGGY']
eye=db.objects.new('eye',db.cameras.new('eye'));s.collection.objects.link(eye);eye.data.clip_end=2600;s.camera=eye
r=s.render;r.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP','40'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;r.use_persistent_data=True
r.resolution_x,r.resolution_y=1600,900;r.resolution_percentage=int(os.getenv('PCT','100'));r.image_settings.file_format='JPEG';r.image_settings.quality=88;r.image_settings.color_mode='RGB'
def park(x,y,deg):
 car.location.z=-500;bpy.context.view_layer.update();x,y=world(x,y);z,m=sit(car,x,y,deg+TURN,a=1.05,b_=1.);car.location=(x,y,z);car.rotation_euler=(m@Matrix.Rotation(pi/2,3,'Z')).to_euler();return z
def shoot(n,p,q,lens):
 """p, q: camera and aim, seen from the start: along the track, to its left, up."""
 P,Q=(V((*world(*k[:2]),BASE+k[2])) for k in (p,q));P.z=max(P.z,ht(P.x,P.y)+.8);eye.location=P;eye.rotation_euler=(Q-P).to_track_quat('-Z','Y').to_euler();eye.data.lens=lens;r.filepath=os.path.join(OUT,n+'.jpg');bpy.ops.render.render(write_still=True)
want=os.getenv('VIEWS','driver track').split()
if 'driver' in want:x,y=-24.,-2.;z=park(x,y,5)-BASE;shoot('driver',(x-6.6,y-.46,z+2.9),(x+9,y+1.4,z+3.1),22.2)     # the camera behind the car, as in look/photo.py
if 'track' in want:park(-9,-3.5,10);shoot('track',(-28,-9.8,7.),(0,5.6,4.),23)
if 'stand' in want:park(12.5,3,170);shoot('stand',(15,-8.5,5.2),(7.6,20,6.9),29)
if 'grid' in want:car.location.z=-500;shoot('grid',(-34,-3.5,5.4),(-14,-13.2,3.),30)
if 'far' in want:park(-48,0,0);shoot('far',(-66,2,5),(0,2,5),30)
