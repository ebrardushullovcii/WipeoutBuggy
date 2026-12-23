"""A sheet of moves out of the finished skeleton file: one row per move, eight moments.   sh run.sh "sheet" film.py Lifeguard Run,Arrive,... [turn] [LOD]"""
import bpy,sys,os
from math import *
from mathutils import Vector as V,Matrix
H=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index('--')+1:];PRE,CL=A[0],A[1].split(',');TURN=float(A[2]) if len(A)>2 else 40;LOD=A[3] if len(A)>3 else '0'
bpy.ops.wm.open_mainfile(filepath=os.path.dirname(H)+'/lifeguards.blend');s=bpy.context.scene;rig=bpy.data.objects[PRE];rig.location=(0,0,0);k={'Lifeguard':1.,'Muscle':1.24,'Hunk':3.05}[PRE];W=(2.5 if PRE=='Lifeguard' else 3.1)*k;Ht=2.75*k;N=8
src=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==rig and o.name.endswith('LOD'+LOD) and 'Cap' not in o.name]
for o in bpy.data.objects:
 if o.type=='MESH' and o not in src:o.hide_viewport=o.hide_render=True
for o in src:o.hide_viewport=False
for r,c in enumerate(CL):
 a=bpy.data.actions[PRE+'_'+c];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];L=a.frame_range[1]-1
 for i in range(N):
  s.frame_set(1+round(L*i/N));dg=bpy.context.evaluated_depsgraph_get()
  for o in src:me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));q=bpy.data.objects.new('p',me);s.collection.objects.link(q);q.matrix_world=Matrix.Translation(((i-(N-1)/2)*W,r*.001,(len(CL)-1-r)*Ht))@Matrix.Rotation(radians(TURN),4,'Z')
 b=bpy.data.meshes.new('f');z=(len(CL)-1-r)*Ht;w=W*N/2;b.from_pydata([(-w,-1.1*k,z),(w,-1.1*k,z),(w,1.1*k,z),(-w,1.1*k,z)],[],[(0,1,2,3)]);q=bpy.data.objects.new('f',b);s.collection.objects.link(q);m=bpy.data.materials.new('f');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.72,.56,.36,1);b.materials.append(m)
for o in src:o.hide_render=True
s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX';p.get_devices()
for d in p.devices:d.use=d.type!='CPU'
s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','8'));s.cycles.use_denoising=True;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;q=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground');q.inputs[0].default_value=(.6,.78,1,1);q.inputs[1].default_value=.8
l=bpy.data.lights.new('L','SUN');l.energy=3.4;o=bpy.data.objects.new('L',l);s.collection.objects.link(o);o.rotation_euler=(.77,0,-.56)
c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s.collection.objects.link(o);s.camera=o;c.type='ORTHO';c.ortho_scale=max(W*N,Ht*len(CL));zc=Ht*len(CL)/2-.12*k;o.location=(0,-60,zc+7);o.rotation_euler=(V((0,0,zc))-o.location).to_track_quat('-Z','Y').to_euler();c.clip_end=300
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';px=int(os.getenv('PX','1500'));s.render.resolution_x=px;s.render.resolution_y=int(px*Ht*len(CL)/(W*N));s.render.resolution_percentage=100
s.render.filepath=H+'/work/sheet-'+PRE+'-'+CL[0]+'.png';bpy.ops.render.render(write_still=True);print('OUT sheet',CL)
