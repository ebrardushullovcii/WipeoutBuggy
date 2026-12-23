# The three weights of every piece next to each other, and how small they are when they are used: lods.py name [name ...] -> work/lods-<name>.png frames
import bpy,os,sys;from math import *;from mathutils import Vector as V
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--'];os.makedirs(ROOT+'/work/lods',exist_ok=True)
FR={'Boing':('Boing_Bounce',9),'Bonk':('Bonk_Bounce',2),'BallKid':('BallKid_Bounce',5),'PinballMachine':('Machine_Fire',13),'FloWave':('Flo_StadiumWave',11),'WaveKid':('WaveKid_Ride',11),'TsunamiFlippers':('Flippers_Wave',13),'Sharknado':('Sharknado_Loop',5),'SharkWasher':('SharkWasher_Spin',1),'BathDuck':('Duck_Fuse',16),'FoamDuck':('FoamDuck_Boom',12),'BathTub':('BathTub_Fire',9),'CocoMeteor':('Coco_Land',34),'RexMortar':('RexMortar_Fire',5),'FireTornado':('FireTornado_Loop',8),'SauceDancer':('SauceDancer_Dance',5),'KrakenArm':('Kraken_WalkTheDog',24),'KrakenKennel':('KrakenKennel_Read',10),'MegaBass':('Bass_Drop',46),'DiscoStar':('Star_Party',12),'DJBooth':('DJBooth_Groove',7)}
for SET in A:
 bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%SET,load_ui=False);s=bpy.context.scene;O=bpy.data.objects;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=8;s.render.resolution_x=s.render.resolution_y=300;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
 cam=O.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.lens=50;cam.data.clip_end=800
 for arm in sorted((o for o in O if o.type=='ARMATURE'),key=lambda o:o.name):
  n=arm.name.replace('_Rig','');ms=[o for o in O if o.type=='MESH' and o.find_armature()==arm];c,f=FR[n]
  for t in arm.animation_data.nla_tracks:t.mute=t.name!=c
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();P=[]
  for o in ms:
   if '_LOD' not in o.name:e=o.evaluated_get(dg);P+=[e.matrix_world@v.co for v in list(e.to_mesh().vertices)[::5]]
  lo=V([min(p[k] for p in P) for k in range(3)]);hi=V([max(p[k] for p in P) for k in range(3)]);m=(lo+hi)/2;d=(hi-lo).length*1.05;back=any(k in n for k in('Washer','Machine','Tub','Rex','Sauce'))
  cam.location=m+V((-.45,1,.4) if back else (.4,-1,.25)).normalized()*d;cam.rotation_euler=(m-cam.location).to_track_quat('-Z','Y').to_euler()
  for l in(0,1,2):
   for o in O:
    if o.type=='MESH':h=not(o in ms and (('_LOD%d'%l) in o.name if l else '_LOD' not in o.name));o.hide_render=h;o.hide_set(h)
   s.render.filepath=ROOT+'/work/lods/%s-%s-%d.png'%(SET,n,l);bpy.ops.render.render(write_still=True)
 print('OUT lods',SET,flush=True)
