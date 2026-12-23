"""The picture on the losing postcard: King Kelvin photographs himself. python king.py [percent] [samples]      GPU=1 uses the graphics chip. TRY=clip:frame tries another pose.

His wave has come over the dam, the tank floats past, and his thumb covers half the lens. Reads the map, the king, the tank and the surfers, writes work/king.png."""
import bpy,os,sys
import numpy as np
from math import *
from random import Random
from mathutils import Matrix,Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));MAP=os.path.join(HERE,'../..');ART=os.path.join(MAP,'..');pct,spp=[int(a) for a in (sys.argv[1:]+['40','12'][len(sys.argv)-1:])[:2]];rgb=lambda h:[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]
bpy.ops.wm.open_mainfile(filepath=MAP+'/map-dam.blend');s=bpy.context.scene;new=s.collection
def link(path,pick,actions=()):
 with bpy.data.libraries.load(path) as (a,b):b.objects=[n for n in a.objects if pick(n)];b.actions=[n for n in a.actions if n in actions]
 for o in b.objects:new.objects.link(o)
 return b.objects,b.actions
for o in s.objects:
 n=o.name
 if o.type=='MESH' and (n.startswith(('Ultimate wave','Lake •','King stand-in','Garage','Tank ','Hoop','Cache')) and n!='Ultimate wave 5' or n.endswith(' Solid')):o.hide_render=True
w=s.objects['Ultimate wave 5'];w.hide_render=False;w.location.y+=float(os.getenv('WAVE','110'));LEVEL=27.
def water(name,size,z,a,b,cut=None):
 me=bpy.data.meshes.new(name);n=120;q=[(-size+2*size*i/n,-size+2*size*j/n,z+.5*sin(i*.9+j*.4)*cos(j*.7)) for j in range(n+1) for i in range(n+1)];me.from_pydata(q,[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new(name,me);new.objects.link(o)
 m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.2;x=t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=.10;x.inputs['Distortion'].default_value=1.4;c=t.nodes.new('ShaderNodeTexCoord');r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';e=r.color_ramp.elements;e[0].color=(*rgb(a),1);e[1].position=.5;e[1].color=(*rgb(b),1);f=e.new(.62);f.color=(*rgb('effcff'),1);f=e.new(.65);f.color=(*rgb(b),1)
 t.links.new(c.outputs['Object'],x.inputs[0]);t.links.new(x.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],p.inputs['Base Color']);me.materials.append(m)
water('Flood',700,LEVEL,'0f8c86','27b5a0')
clip,frame=(os.getenv('TRY','Ride:12')).split(':');K=V((60,150,LEVEL-.6))
obs,acts=link(ART+'/bosses/surfer-king/surfer-king.blend',lambda n:n=='KK_Rig' or n.startswith('KK_S') and '0' in n.split('_')[1] and not n.endswith(('Dizzy','Plug')),(clip,))
rig=next(o for o in obs if o.type=='ARMATURE');rig.animation_data_create();rig.animation_data.action=acts[0]
for t in rig.animation_data.nla_tracks:t.mute=True
rig.animation_data.action_slot=acts[0].slots[0];rig.location=K;rig.rotation_euler=(0,0,radians(float(os.getenv('TURN','0'))));s.frame_set(int(frame));bpy.context.view_layer.update()
head=rig.matrix_world@rig.pose.bones['head'].matrix;H=head.translation;print('OUT head',H-K)
eye=K+V([float(q) for q in os.getenv('EYE','3.4,-12.5,15.2').split(',')]);aim=K+V([float(q) for q in os.getenv('AIM','4.6,0,13.75').split(',')])
# ---- the tank, or what is left of it, drifts by
tank,_=link(ART+'/water-tank/water-tank.blend',lambda n:n.startswith('HT_') and '3' in n.split('_')[1] and 'Blink' not in n and 'UCX' not in n);root=bpy.data.objects.new('tank',None);new.objects.link(root)
for o in tank:
 if o.parent is None:o.parent=root
root.location=K+V([float(q) for q in os.getenv('TANK','34,36,1.5').split(',')]);root.rotation_euler=(radians(-10),radians(16),radians(float(os.getenv('FACE','15'))))
# ---- his thumb
def thumb():
 """A thumb with its nail, as close to the lens as it gets. Along +Z, the nail looks along -Y."""
 n,m=48,90;P=[];C=[];skin,pink,nail=rgb('b8703c'),rgb('d08a5c'),rgb('d98f78')
 for j in range(m+1):
  t=j/m;z=t*2.5;w=(.50+.07*sin(t*5.2+.3))*(1 if t<.72 else sqrt(max(0,1-((t-.72)/.28)**2)));d=w*.80
  for i in range(n):a=tau*i/n;P.append((w*cos(a),d*sin(a),z));g=max(exp(-((t-q-.012*cos(a*2))/.008)**2) for q in (.42,.455,.49));C.append([c*(1-.38*g) for c in (pink if t>.86 else skin)])
 F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)];k=len(P)                # and the nail on top
 for j in range(33):
  for i in range(33):
   u,v=i/16-1,j/32;x=u*.27*(sqrt(1-((.34-v)/.345)**2) if v<.34 else 1 if v<.62 else sqrt(max(0,1-((v-.62)/.40)**2)));z=1.70+v*.68;t=z/2.5;w=(.50+.07*sin(t*5.2+.3))*(1 if t<.72 else sqrt(max(0,1-((t-.72)/.28)**2)));P.append((x,-.80*sqrt(max(0,w*w-x*x))-.035,z));C.append(rgb('f3d9c4') if v>.80 else nail)
 F+=[(k+j*33+i,k+j*33+i+1,k+(j+1)*33+i+1,k+(j+1)*33+i) for j in range(32) for i in range(32)];me=bpy.data.meshes.new('thumb');me.from_pydata(P,[],F);me.polygons.foreach_set('use_smooth',[True]*len(F));a=me.color_attributes.new('Dye','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[np.array(C),np.ones(len(C))].ravel())
 m_=bpy.data.materials.new('thumb');m_.use_nodes=True;p=m_.node_tree.nodes['Principled BSDF'];v=m_.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name='Dye';m_.node_tree.links.new(v.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.42;p.inputs['Subsurface Weight'].default_value=.15;p.inputs['Emission Strength'].default_value=.10;m_.node_tree.links.new(v.outputs[0],p.inputs['Emission Color']);me.materials.append(m_);o=bpy.data.objects.new('thumb',me);new.objects.link(o);return o
c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));new.objects.link(c);c.location=eye;c.rotation_euler=((aim-eye).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(float(os.getenv('ROLL','7'))),3,'Z')).to_euler();c.data.lens=float(os.getenv('LENS','20'));c.data.clip_start=.05;c.data.clip_end=5000;s.camera=c;bpy.context.view_layer.update()
if not os.getenv('BARE'):
 t=thumb();q=[float(v) for v in os.getenv('THUMB','1.30,-1.80,-1.5,27').split(',')];t.matrix_world=c.matrix_world@Matrix.Translation(q[:3])@Matrix.Rotation(radians(q[3]),4,'Z')@Matrix.Rotation(radians(-90),4,'X')@Matrix.Rotation(radians(float(os.getenv('SPIN','18'))),4,'Z')
 c.data.dof.use_dof=True;c.data.dof.focus_distance=(H-eye).length;c.data.dof.aperture_fstop=float(os.getenv('STOP','.6'))
s.view_settings.exposure+=float(os.getenv('EXP','.4'));r=s.render;r.engine='CYCLES';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,pct
if os.getenv('GPU'):
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
 for d in p.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU'
r.filepath=os.path.abspath(os.path.join(HERE,'../work',os.getenv('NAME','king')+'.png'));bpy.ops.render.render(write_still=True)
