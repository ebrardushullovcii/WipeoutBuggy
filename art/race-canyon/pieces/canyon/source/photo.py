"""Pictures of the finished pieces on the race track.  python source/photo.py [view ...]     PCT=50 SPP=16 OUT=folder

It puts the pieces into a copy of race-canyon.blend in memory. The race file itself stays as it is."""
import bpy,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));PIECES=os.path.dirname(HERE);RACE=os.path.normpath(os.path.join(PIECES,'..','..'));ART=os.path.dirname(RACE);sys.path[:0]=[HERE,os.path.join(RACE,'source')]
import numpy as np,route as R
from math import *
from mathutils import Vector as V,Matrix
from place import place
bpy.ops.wm.open_mainfile(filepath=os.path.join(RACE,'race-canyon.blend'));place();s=bpy.context.scene;db=bpy.data
with db.libraries.load(os.path.join(ART,'hero-buggy','buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
buggy=b.collections[0]
P=lambda a,u=0,h=0:V([float(k) for k in R.cross(a,u)])+V((0,0,h));Q=lambda l,u=0,h=0:V([float(k) for k in R.short(1,l,u)])+V((0,0,h));yaw=lambda a:float(R.line(a)[2]);cut=yaw(R.cuts[1][0])
A=lambda a,u,z:V((*P(a,u)[:2],z));Q0=lambda l,u=0,h=0:V([float(k) for k in R.short(0,l,u)])+V((0,0,h));J1,J2=R.J[:2];G2=float(R.grade(J2+R.jumps[1][4]));cut0=yaw(R.cuts[0][0]);D1,D2,D3=R.bridges;J=R.J[2];G=float(R.grade(J));U,O=R.under,R.over;C0=R.cuts[1][0]
def by(st,x,y,z):t=yaw(st);q=P(st);return V((q.x+x*sin(t)+y*cos(t),q.y-x*cos(t)+y*sin(t),q.z+z))      # beside a DROP sign: right, ahead, up
VIEW=dict(                                                              # camera, target, lens, buggies as (where, heading, nose up)
 drop=(by(D1,2,-31,4.3),by(D1,-1,0,8.2),25,[(P(D1-23,1.5),yaw(D1-23),0),(P(D1-13,-5),yaw(D1-13),0)]),
 face=(by(D1,1.2,-12.5,7.4),by(D1,.15,0,9.7),34,[]),
 plumber=(by(D1,-13,-12,12.6),by(D1,-9.9,0,11.5),34,[]),
 fallen=(by(D1,5,-19,3.6),by(D1,-1.2,0,3.4),26,[(P(D1+1,11.5),yaw(D1),0)]),
 entrance=(P(C0-18,2,4.4),Q(64,0,6),27,[(P(C0-5,1),cut,0)]),
 mouth=(Q(41,-3,5.8),Q(70,0,6.4),25,[(Q(57,1.5),cut,0)]),
 inside=(Q(72,-1.5,4.6),Q(112,0,2.6),21,[(Q(86,2.2),cut,0)]),
 leak=(V((*P(J-38,-4)[:2],G+5.2)),V((*P(J+6,-22)[:2],G+3.4)),25,[(V((*P(J+4,2)[:2],G+1.9)),yaw(J),.12)]),
 spit=(V((*P(J+1,-9)[:2],G+5.6)),V((*P(J+9,-29)[:2],G+5.2)),27,[]),
 arch=(P(960,-34,24),P(O-4,0,2),24,[(P(O-6,-1),yaw(O-6),0),(P(U-16,2),yaw(U-16),0)]),
 under=(P(U-58,-3,4),V((*P(U)[:2],float(R.grade(U))+10.2)),29,[(P(U-34,2),yaw(U-34),0)]),
 gates=(P(158,1,4.2),P(196,-1,6),23,[(P(173,3),yaw(173),0)]),
 cliffs=(P(J2+36,-5,6.2),P(U-14,-1,6.5),22,[(P(J2+48,3),yaw(J2+48),0)]),
 canyon=(P(J1+32,-3,4.4),P(D1-6,-2,6),22,[(P(J1+42,2),yaw(J1+42),0)]),
 ramp=(P(J1-31,-2,4.4),P(J1+20,0,3.4),23,[(P(J1-20.5,2.5),yaw(J1-20),0)]),
 gap=(A(J2+R.jumps[1][4]-19,-6,G2+1.4),A(J2+R.jumps[1][4],2,G2-2.2),24,[]),
 roofs=(Q0(68,-4,6.8),Q0(106,0,-.4),25,[(Q0(81,2.8),cut0,.02)]),
 deck=(Q0(150,-23,2.6),Q0(182,0,-.6),24,[(Q0(170,-1),cut0,-.05)]),
 compare=(by(D1,3,-40,5.4),by(D1,-4,0,7.4),23,[(P(D1-27,3),yaw(D1-27),0)]))
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.getenv('SPP','40'));s.cycles.use_denoising=True;s.render.resolution_x,s.render.resolution_y=1600,900;s.render.resolution_percentage=int(os.getenv('PCT','100'));s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=int(os.getenv('Q','84'))
out=os.path.abspath(os.getenv('OUT',os.path.join(PIECES,'renders')));cam=db.objects.new('shot',db.cameras.new('shot'));s.collection.objects.link(cam);cam.data.clip_end=6000;s.camera=cam;extra=[]
if 'compare' in sys.argv:                                              # finished things from Redwater, in the same light
 with db.libraries.load(os.path.join(ART,'map-redwater','redwater-look.blend')) as (a,b):b.meshes=['The Drip','The Drip • drop','Fishing boat Hope','Bathtub','Drum bucket 0','Drum bucket 2']
 land=db.objects['Headlands • ground'];low=lambda x,y:land.ray_cast(V((x,y,300)),V((0,0,-1)))[1].z
 for m,u,l,z,t in zip(b.meshes,(-25,-25,-19,14.8,-15.6,-17.4),(-7,-7,-19,-14,-24,-25.5),(0,0,.1,0,0,0),(-70,-70,200,30,0,0)):q=by(D1,u,l,0);o=db.objects.new(m.name,m);s.collection.objects.link(o);w=radians(t);o.location=(q.x,q.y,low(q.x,q.y)+z);o.rotation_euler.z=yaw(D1)-pi/2+w
for n in sys.argv[1:] or [k for k in VIEW if k!='compare']:
 p,t,lens,cars=VIEW[n]
 for o in extra:db.objects.remove(o)
 extra=[]
 for q,h,up in cars:o=db.objects.new('car',None);o.instance_type='COLLECTION';o.instance_collection=buggy;s.collection.objects.link(o);o.location=q;o.rotation_mode='ZXY';o.rotation_euler=(-up,0,h+pi/2);extra.append(o)
 d=db.objects['DROP 1 • cargo span'];d.location=P(D1,0,7.5-(7.35 if n=='fallen' else 0))
 cam.location=p;cam.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.render.filepath=os.path.join(out,n+'.jpg');bpy.ops.render.render(write_still=True)
