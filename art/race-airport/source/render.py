"""Pictures of the track. python source/render.py [view ...]   PCT=50 SPP=16 OUT=work/shots
A view is a name below, or drive-<station>[@side] for what the player sees there, or cut0-<metres> / cut1-<metres> on a shortcut, or map (last)."""
import bpy,os,sys
sys.path[:0]=[os.path.abspath('source')]
from route import *
from mathutils import Vector as V
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('race-airport.blend'));s=bpy.context.scene;s.render.resolution_percentage=int(os.getenv('PCT','100'));s.cycles.samples=int(os.getenv('SPP','32'));s.cycles.device='CPU'
s.render.image_settings.file_format='PNG';out=Path(os.getenv('OUT','work/shots')).resolve();out.mkdir(parents=True,exist_ok=True)
P=lambda a,u=0,h=0:V([float(k) for k in cross(a,u)])+V((0,0,h));Q=lambda i,l,u=0,h=0:V([float(k) for k in short(i,l,u)])+V((0,0,h))
def yaw(a):return float(line(a)[2])
def HOP(k,l,u,h,n):return V((*P(J[k]+l,u)[:2],float(ramp_z(k,J[k],u))+h)),yaw(J[k]+l),n
def tail(p):
 """Move the plane so that its tail stands at this station."""
 for o in s.objects:
  if o.name.startswith('Flight 10'):o.location=P(p)
# name: camera, target, lens in mm, the buggies as (where, heading, nose up)
VIEW=dict(
 start=(P(-34,-9,8),P(60,-4,3),26,[(P(-3,-3.5),yaw(0),0),(P(-3,3.5),yaw(0),0),(P(-10,-3.5),yaw(0),0),(P(-10,3.5),yaw(0),0)]),
 shop=(Q(0,38,-2,6.5),Q(0,100,0,1),22,[(Q(0,62,-2),yaw(cuts[0][0]),.1),(Q(0,82,2,.7),yaw(cuts[0][0]),-.1)]),
 sorter=(P(at(8)-10,-9,9),P(at(8)+70,1,0),26,[(P(at(8)+18,5,.6),yaw(at(8)+18),0),(P(at(8)+39,-5,.6),yaw(at(8)+39),0)]),
 step=(P(J[1]+52,-40,12),P(J[1]+15,3,5),25,[HOP(1,22,3,.8,-.12),HOP(1,7,-4,1.6,.08)]),
 carousel=(P(at(9)-52,-20,34),P(at(9)+72,-26,-4),28,[(P(at(9)+20,5),yaw(at(9)+20),0),(P(at(9)+34,-5),yaw(at(9)+34),0)]),
 bridge=(Q(1,62,0,3.6),Q(1,112,0,1.5),20,[(Q(1,80,-3.2),yaw(cuts[1][0]),0)]),
 ditch=(P(J[2]-6,-32,9),P(J[2]+14,2,1),22,[HOP(2,9,2,1.7,.05)]),
 last=(P(J[3]-14,-13,10),P(J[3]+120,2,-6),26,[HOP(3,9,-3,.2,.02),HOP(3,-6,3,-1.45,.15)]),
 chase=(P(PLANE+20,-8,5.5),P(PLANE+70,2,5),24,[(P(PLANE+30,-3),yaw(PLANE),0),(P(PLANE+38,3),yaw(PLANE),0)]),
 aboard=(P(PLANE+42,0,4.6),P(PLANE+90,0,6),20,[(P(PLANE+57,1,1.75),yaw(PLANE),.14)]),
 finish=(P(L-40,-9,7),P(L+36,2,8),26,[(P(L-14,-2),yaw(L-14),0)]))
PARK_=L+4.
buggy=None
def place(spots):
 global buggy
 if spots and buggy is None:
  with bpy.data.libraries.load(os.path.abspath('../hero-buggy/buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
  buggy=b.collections[0]
 for o in [o for o in s.objects if o.name.startswith('Photo buggy')]:bpy.data.objects.remove(o)
 for p,t,n in spots:o=bpy.data.objects.new('Photo buggy',None);o.instance_type='COLLECTION';o.instance_collection=buggy;s.collection.objects.link(o);o.location=p;o.rotation_mode='ZXY';o.rotation_euler=(-n,0,t+pi/2)
cam=bpy.data.objects.new('shot',bpy.data.cameras.new('shot'));s.collection.objects.link(cam);cam.data.clip_end=6000;s.camera=cam
for name in sys.argv[1:] or list(VIEW):
 if name=='map':spots=[]
 elif name in VIEW:p,t,lens,spots=VIEW[name]
 elif name.startswith('drive-'):a,_,u=name[6:].partition('@');a,u=float(a),float(u or 0);p,t,lens,spots=P(a-8.,u,4.2),P(a+22,u*.8,1.2),22,[(P(a,u),yaw(a),0)]
 elif name.startswith('cut'):i,l=int(name[3]),float(name[5:]);p,t,lens,spots=Q(i,l-8,0,4.2),Q(i,l+22,0,1.2),22,[(Q(i,l),yaw(cuts[i][0]),0)]
 else:b=[float(k) for k in name.split(',')];p,t,lens,spots=V(b[:3]),V(b[3:6]),b[6],[]
 if name=='map':                                                        # straight down, 2 pixels a metre at 100 %
  cam.location=(965,-10,900);cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=2170;s.render.resolution_x,s.render.resolution_y=3200,900;s.render.filepath=str(out/'map.png');bpy.ops.render.render(write_still=True);continue
 tail(PLANE+50 if name in('chase','aboard') else PARK_);place(spots);cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
