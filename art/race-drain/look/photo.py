"""Pictures of the dressed race. python look/photo.py [view ...]     PCT=60 SPP=24 OUT=look/work/shots PLAIN=1 for the gray race
A view is a name below, or drive-<station>[@side], cut0-<metres> or cut1-<metres> for what the player sees there, or name=x,y,z,to x,y,z,lens."""
import bpy,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));RACE=os.path.dirname(HERE);sys.path[:0]=[HERE,os.path.join(RACE,'source')]
from route import *
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath=os.path.join(RACE,'race-drain.blend'));s=bpy.context.scene;plain=os.getenv('PLAIN')
if not plain:
 import place,preview;place.place()
 preview.water(3.)
 sea=bpy.data.meshes.new('sea');sea.from_pydata([(-3000,-6000,0),(9000,-6000,0),(9000,6000,0),(-3000,6000,0)],[],[(0,1,2,3)]);o=bpy.data.objects.new('sea',sea);s.collection.objects.link(o);m=bpy.data.materials.new('sea');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.012,.16,.30,1);b.inputs['Roughness'].default_value=.18
 n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.12;n.inputs['Detail'].default_value=5;g=m.node_tree.nodes.new('ShaderNodeNewGeometry');m.node_tree.links.new(g.outputs['Position'],n.inputs['Vector']);k=m.node_tree.nodes.new('ShaderNodeBump');k.inputs['Strength'].default_value=.7;k.inputs['Distance'].default_value=2.;m.node_tree.links.new(n.outputs[0],k.inputs['Height']);m.node_tree.links.new(k.outputs[0],b.inputs['Normal']);sea.materials.append(m)
s.render.resolution_x,s.render.resolution_y=1600,900;s.render.resolution_percentage=int(os.getenv('PCT','60'));s.cycles.samples=int(os.getenv('SPP','16'));s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy';s.view_settings.exposure=.5;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
w=s.world.node_tree;w.nodes.clear();t=w.nodes.new('ShaderNodeTexCoord');x=w.nodes.new('ShaderNodeSeparateXYZ');r=w.nodes.new('ShaderNodeValToRGB');b=w.nodes.new('ShaderNodeBackground');o=w.nodes.new('ShaderNodeOutputWorld');w.links.new(t.outputs['Generated'],x.inputs[0]);w.links.new(x.outputs[2],r.inputs[0]);w.links.new(r.outputs[0],b.inputs[0]);w.links.new(b.outputs[0],o.inputs[0]);b.inputs[1].default_value=1.
import json;K=json.load(open(os.path.join(RACE,'../../Game/Tools/races/DownTheDrain.json'),encoding='utf8'))['look'];e=r.color_ramp.elements;e[0].position=0;e[0].color=(*K['sky_horizon'],1);e[1].position=1;e[1].color=(*K['sky_top'],1);q=e.new(K['sky_middle_at']**(1/K['sky_power']));q.color=(*K['sky_middle'],1)      # the game's own sky
for l in bpy.data.lights:l.energy=4.6;l.color=(1,.88,.70)
out=os.path.abspath(os.getenv('OUT',os.path.join(HERE,'work/shots')));os.makedirs(out,exist_ok=True)
P=lambda a,u=0,h=0:V([float(k) for k in cross(a,u)])+V((0,0,h));Q=lambda i,l,u=0,h=0:V([float(k) for k in short(i,l,u)])+V((0,0,h));yaw=lambda a:float(line(a)[2])
HOP=lambda k,l,u,h,n:(V((*P(J[k]+l,u)[:2],float(ramp_z(k,J[k],u))+h)),yaw(J[k]+l),n)
VIEW=dict(
 start=(P(-36,-9,8),P(60,-4,3),26,[(P(-3,-3.5),yaw(0),0),(P(-3,3.5),yaw(0),0),(P(-10,-3.5),yaw(0),0),(P(-10,3.5),yaw(0),0)]),
 weir=(P(J[0]+40,-34,14),P(J[0]+8,4,2),26,[HOP(0,10,3,1.2,.02),HOP(0,-6,-4,-1.5,.15)]),
 carpool=(Q(0,30,-20,16),Q(0,104,3,2),24,[(Q(0,96,2),yaw(cuts[0][0]),0),(Q(0,66,-2),yaw(cuts[0][0]),.1)]),
 waterfall=(P(J[1]+62,-44,15),P(J[1]+12,4,4),25,[HOP(1,20,3,.6,-.12),HOP(1,7,-4,1.4,.08)]),
 floating=(P(MOOR-66,-13,10),P(MOOR+30,2,4),26,[(P(MOOR-30,-2),yaw(MOOR-30),0),(P(MOOR-46,4),yaw(MOOR-46),0)]),
 railing=(P(over-ARCH-6,-4,6.5),P(over-10,3,0),22,[(P(over-ARCH+12,3),yaw(over-ARCH+12),0),(P(over-ARCH+30,-3),yaw(over-ARCH+30),0)]),
 drain=(P(over-6,-52,44),V((DRAIN[0],DRAIN[1],24)),24,[(P(at(11)+60,1),yaw(at(11)+60),0),(P(at(11)+150,-3),yaw(at(11)+150),0),(P(at(12)-10,2),yaw(at(12)-10),0)]),
 plug=(V((839.5,216.3,60.8)),V((811.8,250,29)),24.6,[]),                    # look-the-drain.jpg, at PCT=50
 under=(P(under-46,-8,6),P(under+20,3,5),24,[(P(under-24,1),yaw(under-24),0),(P(over+2,3),yaw(over),0)]),
 express=(Q(1,26,17,15),Q(1,100,-2,1),24,[(Q(1,82,2,.6),yaw(cuts[1][0]),0),(Q(1,58,-2),yaw(cuts[1][0]),.1)]),
 aboard=(P(J[3]-52,-26,16),P(J[3]+80,4,6),25,[HOP(3,8,2,1.2,.02),HOP(3,-8,-3,-1.8,.15)]),
 ship=(P(J[3]+60,-150,60),P(J[3]+70,0,6),26,[HOP(3,8,2,1.2,.02)]),
 jump=(P(J[1]+4,-2,9),P(J[1]+40,2,-1),20,[HOP(1,14,1,.2,-.1)]),
 finish=(P(L-62,-12,8),P(L+36,2,9),26,[(P(L-14,-2),yaw(L-14),0),(P(L-26,3),yaw(L-26),0)]))
with bpy.data.libraries.load(os.path.join(RACE,'../hero-buggy/buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
buggy=b.collections[0]
def cars(spots):
 for o in [o for o in s.objects if o.name.startswith('Photo buggy')]:bpy.data.objects.remove(o)
 for p,t,n in spots:o=bpy.data.objects.new('Photo buggy',None);o.instance_type='COLLECTION';o.instance_collection=buggy;s.collection.objects.link(o);o.location=p;o.rotation_mode='ZXY';o.rotation_euler=(-n,0,t+pi/2)
cam=bpy.data.objects.new('shot',bpy.data.cameras.new('shot'));s.collection.objects.link(cam);cam.data.clip_end=9000;s.camera=cam
def nose(a,u):return float(atan((grade(a+1.5)-grade(a-1.5))/3))
for name in sys.argv[1:] or list(VIEW):
 if name in VIEW:p,t,lens,spots=VIEW[name]
 elif name.startswith('drive-'):a,_,u=name[6:].partition('@');a,u=float(a),float(u or 0);p,t,lens,spots=P(a-8.,u,4.2),P(a+22,u*.8,1.2),22,[(P(a,u),yaw(a),nose(a,u))]
 elif name.startswith('cut'):i,l=int(name[3]),float(name[5:]);p,t,lens,spots=Q(i,l-8,0,4.2),Q(i,l+22,0,1.2),22,[(Q(i,l),yaw(cuts[i][0]),0)]
 elif '=' in name:name,k=name.split('=');k=[float(q) for q in k.split(',')];p,t,lens,spots=V(k[:3]),V(k[3:6]),k[6],[]
 cars(spots);cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.render.filepath=os.path.join(out,name+'.jpg');bpy.ops.render.render(write_still=True)
