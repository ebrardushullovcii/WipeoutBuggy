"""Pictures of the track. python source/render.py [view ...]   PCT=50 SPP=16 OUT=work/shots
A view is a name below, or drive-<station>[@side] for what the player sees there, or cut0-<metres> / cut1-<metres> on a shortcut, or map (last)."""
import bpy,os,sys
sys.path[:0]=[os.path.abspath('source')]
from route import *
from mathutils import Vector as V
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('race-canyon.blend'));s=bpy.context.scene;s.render.resolution_percentage=int(os.getenv('PCT','100'));s.cycles.samples=int(os.getenv('SPP','32'));s.cycles.device='CPU'
s.render.image_settings.file_format='PNG';out=Path(os.getenv('OUT','work/shots')).resolve();out.mkdir(parents=True,exist_ok=True)
P=lambda a,u=0,h=0:V([float(k) for k in cross(a,u)])+V((0,0,h));Q=lambda i,l,u=0,h=0:V([float(k) for k in short(i,l,u)])+V((0,0,h))
# name: camera, target, lens in mm, the buggies as (where, heading, nose up)
def yaw(a):return float(line(a)[2])
HOP=lambda k,l,u,h,n:(P(J[k]+l,u,0)*0+V((*P(J[k]+l,u)[:2],float(ramp_z(k,J[k],u))+h)),yaw(J[k]+l),n)
VIEW=dict(
 start=(P(-34,-9,8),P(60,-4,3),26,[(P(-3,-3.5),yaw(0),0),(P(-3,3.5),yaw(0),0),(P(-10,-3.5),yaw(0),0),(P(-10,3.5),yaw(0),0)]),
 roofs=(Q(0,56,-21,17),Q(0,112,2,3),24,[(Q(0,104,2,.9),yaw(cuts[0][0]),-.12),(Q(0,70,-2),yaw(cuts[0][0]),.1)]),
 step=(P(J[1]+42,-37,13),P(J[1]+15,3,6),27,[HOP(1,22,3,.8,-.12),HOP(1,7,-4,1.6,.08)]),
 arch=(P(960,-34,24),P(over-4,0,2),24,[(P(over-6,-1),yaw(over-6),0),(P(under-16,2),yaw(under-16),0)]),
 pipe=(Q(1,62,0,3.6),Q(1,112,0,1.5),20,[(Q(1,80,-3.2),yaw(cuts[1][0]),0)]),
 burst=(P(J[2]+44,24,8),P(J[2]+2,-10,4),24,[HOP(2,9,2,1.7,.05)]),
 spillway=(P(J[3]-13,-15,11),P(J[3]+90,3,-4),24,[HOP(3,9,-3,.2,.02),HOP(3,-6,3,-1.45,.15)]),
 last=(P(J[3]+52,-32,15),P(J[3]+14,8,6),25,[HOP(3,18,1,.9,-.06),HOP(3,5,-4,1.4,.1)]),
 under=(P(under-40,-8,6),P(under+20,3,5),24,[(P(under-24,1),yaw(under-24),0),(P(over+2,3),yaw(over),0)]),
 loop=(P(under-70,38,62),P(under+44,-26,-4),28,[]),
 finish=(P(L-62,-12,8),P(L+36,2,9),26,[(P(L-14,-2),yaw(L-14),0),(P(L-26,3),yaw(L-26),0)]))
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
  cam.location=(700,-160,900);cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=1700;s.render.resolution_x,s.render.resolution_y=3400,1400;s.render.filepath=str(out/'map.png');bpy.ops.render.render(write_still=True);continue
 place(spots);cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
