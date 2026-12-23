# A quick film of every clip: film.py <name> [clip ...]. Films into work/film/<clip>.mp4 and a row of pictures into work/film/<clip>.png
import bpy,os,sys,subprocess,time;from math import *;from mathutils import Vector as V
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--'];SET=A[0];ONLY=A[1:];OUT=ROOT+'/work/film';os.makedirs(OUT,exist_ok=True);LOD=os.getenv('LOD','')
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%SET,load_ui=False);s=bpy.context.scene;O=bpy.data.objects
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=4;s.render.resolution_x=s.render.resolution_y=int(os.getenv('PX','200'));s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.exposure=.2
g=bpy.data.meshes.new('floor');k=80;g.from_pydata([(-k,-k,0),(k,-k,0),(k,k,0),(-k,k,0)],[],[(0,1,2,3)]);fl=O.new('floor',g);s.collection.objects.link(fl);m=bpy.data.materials.new('floor');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.35,.55,.25,1);g.materials.append(m)
cam=O.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.lens=50;cam.data.clip_end=600
JUMP={'Boing_Bounce':(20,5.5),'Boing_Flip':(20,6.5),'Bonk_Bounce':(20,3.),'BallKid_Bounce':(16,2.4)}   # how the game would move it, so the timing can be judged
t0=time.time()
def top(o):
 while o.parent:o=o.parent
 return o
for arm in [o for o in O if o.type=='ARMATURE']:
 root=top(arm);ms=[o for o in O if o.type=='MESH' and o.find_armature()==arm and (('_LOD'+LOD) in o.name if LOD else '_LOD' not in o.name) and not (o.name=='Extra_BeachBall' and False)]
 if not arm.animation_data:continue
 for t in arm.animation_data.nla_tracks:
  if ONLY and t.name not in ONLY:continue
  for u in arm.animation_data.nla_tracks:u.mute=u!=t
  if any(o.name.startswith('Extra') and o.find_armature()==arm for o in O):EX={'Surfer_Stuffed':'Extra_BeachBall','Surfer_Shampoo':'Extra_Shampoo'}.get(t.name);ALL=[o for o in O if o.type=='MESH' and o.find_armature()==arm and '_LOD' not in o.name];ms=[o for o in ALL if not o.name.startswith('Extra') or o.name==EX]
  for o in O:
   if o.type=='MESH':o.hide_render=o not in ms and o is not fl;o.hide_set(o.hide_render) if o.name in s.view_layers[0].objects else None
  n=int(t.strips[0].frame_end)-1;P=[];z0=root.location.copy();lift=V((0,0,0))
  if t.name.startswith(('Boing',)):lift=V((0,0,2))
  if t.name in('Surfer_SwingRide','Surfer_Shampoo'):lift=V((0,0,1.2))
  if t.name.startswith('Bonk'):lift=V((0,0,1.2))
  root.location=(0,0,0);fl.hide_render=t.name.startswith(('Machine','Flippers'))
  for f in(1,1+n//4,1+n//2,1+3*n//4):
   s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
   for o in ms:e=o.evaluated_get(dg);me=e.to_mesh();P+=[e.matrix_world@v.co for v in list(me.vertices)[::7]]
  J=JUMP.get(t.name,(0,0));lo=V([min(p[k] for p in P) for k in range(3)])+lift;hi=V([max(p[k] for p in P) for k in range(3)])+lift+V((0,0,J[1]));c=(lo+hi)/2;d=max((hi-lo).length*1.10,.5);cam.location=c+V((-.45,1,.45) if any(k in arm.name for k in('Washer','Machine','Tub','Rex','Sauce','Bottle')) else (.45,-1,.32)).normalized()*d;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
  loops=1;step=1 if n<=30 else 2;fs=list(range(1,n+1,step));D=OUT+'/'+t.name+LOD;os.makedirs(D,exist_ok=True)
  for f in os.listdir(D):os.remove(D+'/'+f)
  for i,f in enumerate(fs):
   u=(f-1)/n;root.location=lift+V((0,0,4*J[1]*u*(1-u) if J[0] else 0));s.frame_set(f);s.render.filepath=D+'/%03d.png'%i;bpy.ops.render.render(write_still=True)
  root.location=z0;R=30//step;pic=OUT+'/'+t.name+LOD;c_=min(12,len(fs));q='select=not(mod(n\\,%d)),'%max(1,ceil(len(fs)/12))
  subprocess.run(['ffmpeg','-y','-loglevel','error','-stream_loop','2','-framerate',str(R),'-i',D+'/%03d.png','-pix_fmt','yuv420p',pic+'.mp4']);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',D+'/%03d.png','-vf',q+'tile=6x2','-frames:v','1',pic+'.png'])
  print('OUT film',t.name,n,'frames','%.0f s'%(time.time()-t0),flush=True)
