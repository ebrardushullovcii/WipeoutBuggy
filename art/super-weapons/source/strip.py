# One quick picture with several moments of a clip next to each other: strip.py set mesh[+mesh] clip azimuth height frame frame ... -> work/strip-<clip>.png
import bpy,os,sys;from math import *;from mathutils import Vector as V,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--'];SET,MS,C=A[0],A[1].split('+'),A[2];az,el=radians(float(A[3])),radians(float(A[4]));F=[int(a) for a in A[5:]]
bpy.ops.wm.open_mainfile(filepath=R+'/%s.blend'%SET,load_ui=False);s=bpy.context.scene;O=bpy.data.objects;rig=O[MS[0]].find_armature();v=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el)));q=(-v).to_track_quat('-Z','Y').to_matrix();rt,up=q@V((1,0,0)),q@V((0,1,0));GR=os.getenv('GROUND','1')=='1'
cam=O.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam     # a new object also makes Blender notice clips that were muted
if rig:
 rig.animation_data.use_nla=False;rig.animation_data.use_nla=True
 for t in rig.animation_data.nla_tracks:t.mute=t.name!=C
S=[]
for f in F:
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();P=[]
 for m in MS:o=O[m];r=o;P.append((bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg),o))
 rt_=rig or O[MS[0]]
 while rt_.parent:rt_=rt_.parent
 for me,o in P:me.transform(rt_.matrix_world.inverted()@o.matrix_world)
 S.append([me for me,_ in P])
for o in O:
 if o.type in('MESH','EMPTY','ARMATURE'):o.hide_render=True
 if o.type=='LIGHT':o.hide_render=False
al=[p.co for q_ in S for m in q_ for p in list(m.vertices)[::9]];W=max(p.dot(rt) for p in al)-min(p.dot(rt) for p in al);cy=(max(p.dot(up) for p in al)+min(p.dot(up) for p in al))/2;cx=(max(p.dot(rt) for p in al)+min(p.dot(rt) for p in al))/2;H=max(p.dot(up) for p in al)-min(p.dot(up) for p in al);co=int(os.getenv('COLS',str(min(4,len(F)))));ro=ceil(len(F)/co);g=float(os.getenv('GAP','1.04'))
for i,ms in enumerate(S):
 d=rt*((i%co-(co-1)/2)*W*g-cx)+up*(((ro-1)/2-i//co)*H*g-cy)
 for m in ms:o=O.new('s',m);s.collection.objects.link(o);o.location=d
cam.data.type='ORTHO';cam.data.ortho_scale=max(co*W*g,ro*H*g*1.0*16/16);cam.location=v*200;cam.rotation_euler=q.to_euler();cam.data.clip_end=600
a=co*W/(ro*H);px=int(os.getenv('PX','1200'));s.render.resolution_x=px if a>=1 else int(px*a);s.render.resolution_y=int(px/a) if a>=1 else px;cam.data.ortho_scale=max(co*W*g,ro*H*g);s.render.resolution_percentage=100;s.render.engine='CYCLES' if os.getenv('CPU') else 'BLENDER_EEVEE';s.eevee.taa_render_samples=int(os.getenv('SPP','8'));s.cycles.device='CPU';s.cycles.samples=int(os.getenv('SPP','8'));s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.render.image_settings.file_format='PNG';s.view_settings.exposure=.15;s.render.filepath=R+'/work/strip-%s.png'%C;bpy.ops.render.render(write_still=True);print('OUT strip',C)
