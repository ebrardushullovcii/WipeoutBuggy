# Quick looks at the finished files: look.py out.png <width> <turn> <height> <middle z> item ...    item = rubber|leader|<look>[+1|+2]:clip:frame[:distance]     Faces seen from behind are pink, because the game doesn't draw them
import bpy,os,sys
from math import *
from mathutils import Vector as V,Matrix
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);ART=os.path.dirname(ROOT);A=sys.argv[1:];A=A[A.index('--')+1:] if '--' in A else A;OUT,WIDE,AZ,EL,MID=A[0],*map(float,A[1:5]);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;D=bpy.data
exec(open(os.path.join(HERE,'cast.py')).read())
L=A[5:];n=len(L);step=WIDE/n
for i,q in enumerate(L):
 k,c,f=q.split(':')[:3];d=int(q.split(':')[3]) if q.count(':')>2 else 0
 for m in figure(k,c,int(f),d):o=D.objects.new('v',m);S.collection.objects.link(o);o.matrix_world=Matrix.Translation(((i-(n-1)/2)*step,0,0))@Matrix.Rotation(-radians(AZ),4,'Z')
if 'pink' in os.environ.get('SHOW','pink'):
 for m in {m for o in S.objects if o.type=='MESH' and not o.hide_render for m in o.data.materials}:
  nt=m.node_tree;o=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL');s=o.inputs[0].links[0].from_socket;x=nt.nodes.new('ShaderNodeMixShader');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,0,1,1);nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'],x.inputs[0]);nt.links.new(s,x.inputs[1]);nt.links.new(e.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0])
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=10;S.cycles.max_bounces=2;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.view_settings.view_transform='Standard'
w=S.world=D.worlds.new('W');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8;l=D.lights.new('s','SUN');l.energy=3.2;l.angle=.1;s=D.objects.new('s',l);S.collection.objects.link(s);s.rotation_euler=(.75,.1,-.5)
c=D.cameras.new('c');o=D.objects.new('c',c);S.collection.objects.link(o);S.camera=o;c.lens=85;h=radians(EL);v=V((0,-cos(h),sin(h)));o.location=V((0,0,MID))+v*WIDE/(36/85)*1.05;o.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();S.render.resolution_x=1500;S.render.resolution_y=int(1500*min(1,3.6/WIDE));S.render.filepath=OUT;bpy.ops.render.render(write_still=True)
