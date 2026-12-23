"""Pictures of the pieces in the race, with buggies. python place.py work/race.blend, then python photo.py work/race.blend work [name ...]   PCT=50 SPP=16 for a quick look
Close-ups on a plain background: ../../map-dam/pieces/studio.py"""
import bpy,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));RACE=os.path.dirname(HERE);sys.dont_write_bytecode=True;sys.path.insert(0,os.path.join(RACE,'source'))
from route import *
from mathutils import Vector as V
file,out,*names=sys.argv[1:];out=os.path.abspath(out);bpy.ops.wm.open_mainfile(filepath=os.path.abspath(file));s=bpy.context.scene;r=s.render;r.resolution_x,r.resolution_y=1600,900;r.resolution_percentage=int(os.getenv('PCT','100'));s.cycles.samples=int(os.getenv('SPP','40'));s.cycles.device='CPU';r.image_settings.file_format='JPEG';r.image_settings.quality=90
J=jumps[3][0];P=lambda a,u=0,h=0:V([float(k) for k in cross(a,u)])+V((0,0,h));yaw=lambda a:float(line(a)[2]);LIP=float(cross(J,0)[2])
AIR=lambda l,u,h,n:(V((*P(J+l,u)[:2],LIP+h)),yaw(J+l),n)                 # a buggy in the air, h above the height of the lip
VIEW=dict(start=(P(-30,-7,6.5),P(40,-2.5,7.2),24,[(P(-3,-3.5),yaw(0),0),(P(-3,3.5),yaw(0),0),(P(-10,-3.5),yaw(0),0),(P(-10,3.5),yaw(0),0)]),
 jump=(V((*P(J-6,2)[:2],LIP+7)),V((*P(J+26,3.5)[:2],LIP-9)),20,[AIR(7,-2,.9,-.04)]),
 back=(P(J+58,-20,11),V((*P(J,15)[:2],LIP-3.5)),24,[AIR(20,2,.4,-.1),AIR(5,-6,1.3,.08)]),
 weir=(V((*P(J+27,20)[:2],LIP+2)),V((*P(J+12,80)[:2],LIP-9)),22,[]),
 finish=(P(L-34,-7,5),P(L+30,1,9.5),24,[(P(L-10,-2),yaw(L-10),0),(P(L-17,4),yaw(L-17),0)]))
with bpy.data.libraries.load(os.path.join(RACE,'../hero-buggy/buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
cam=bpy.data.objects.new('shot',bpy.data.cameras.new('shot'));s.collection.objects.link(cam);cam.data.clip_end=6000;s.camera=cam;cars=[]
for n in names or VIEW:
 p,t,lens,spots=VIEW[n]
 for o in cars:bpy.data.objects.remove(o)
 cars=[]
 for q,h,nose in spots:o=bpy.data.objects.new('Photo buggy',None);o.instance_type='COLLECTION';o.instance_collection=b.collections[0];s.collection.objects.link(o);o.location=q;o.rotation_mode='ZXY';o.rotation_euler=(-nose,0,h+pi/2);cars.append(o)
 cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;r.filepath=os.path.join(out,n+'.jpg');bpy.ops.render.render(write_still=True)
