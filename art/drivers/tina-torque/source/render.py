import math
with bpy.data.libraries.load(os.path.abspath('../../hero-buggy/buggy.blend')) as (src,dst):dst.scenes=src.scenes[:1]
sc=dst.scenes[0];bpy.context.window.scene=sc
for ob in list(s.objects):sc.collection.objects.link(ob)
p=bpy.context.preferences.addons['cycles'].preferences
if os.getenv('DEV')=='GPU':p.compute_device_type='METAL';p.get_devices()
if os.getenv('DEV')=='GPU':
 for dev in p.devices:dev.use=dev.type=='METAL'
sc.cycles.device=os.getenv('DEV','CPU');sc.cycles.samples=int(os.getenv('SPP','5'));sc.cycles.use_denoising=True
sc.render.resolution_percentage=int(os.getenv('PCT','52'));sc.render.resolution_x=1600;sc.render.resolution_y=1000
if os.getenv('CHECK'):exec(open('source/check.py').read())
spray=None
for view in os.getenv('RENDER').split(','):
 if view=='check':continue
 drive=view in ['test','detail','chase','driving','fit','seat','wheel']
 rig.animation_data.action=looping if drive else stand
 sc.frame_set(int(os.getenv('FRAME','9')))
 rig.location=(-2.99,-2.62,0) if view=='hero' else (0,0,0)
 rig.rotation_euler.z= .073 if view=='hero' else 0
 bpy.data.objects['Palms'].scale.x=1.72 if view=='hero' else 1
 bpy.data.objects['Islets'].location.x=-8.54 if view=='hero' else -5.039
 bpy.data.objects['Islets'].scale.x=1.28 if view=='hero' else 1
 if spray:spray.hide_render=True
 show=view not in ('test','detail','face','model','back')
 bpy.data.collections['HERO BUGGY'].hide_render=not show
 for ob in bpy.data.collections['HERO BUGGY'].all_objects:
  if ob.type=='MESH':ob.hide_render=(view=='wheel' and ob.name!='Flight deck')
 loc,tgt,lens,dist={
 'test':((-1.86,-2.22,1.54),(-.34,0,1.19),46,2.68),
 'detail':((-2.6,.05,1.46),(-.32,0,1.18),42,2.24),
 'hero':((-3.65,-7.24,1.38),(-1.42,-.62,.776),45,4.94),
 'chase':((-1.53,6.52,3.46),(-.105,-.45,.96),40,6.7),
 'driving':((-1.28,-4.43,1.68),(-.51,-.14,1.43),61,4.43),
 'fit':((-2,-1.2,1.8),(-.36,0,1.36),55,2),
 'seat':((-.86,-2.1,1.61),(-.30,0,1.43),60,2),
 'wheel':((-.298,-.48,1.49),(-.30,-.105,1.21),23,.48),
 'face':((.33,-2.43,1.04),(-.081,-.04,.907),51,2.22),
 'model':((-.96,-3.5,1.16),(-.06,0,.55),50,3.6),
 'back':((1.24,3.9,1.4),(-.06,0,.66),57,4),
 }[view]
 cam=sc.camera;cam.location=loc;cam.data.lens=lens;cam.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler()
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=5;cam.data.dof.focus_distance=dist
 bpy.data.objects['Shoreline • turntable'].rotation_euler.z=atan2(loc[0],-loc[1])
 if view in ['driving','chase']:
  if not spray:exec(open('source/sand.py').read())
  spray.hide_render=False
  if view=='driving':cam.rotation_euler.rotate_axis('Z',radians(-6))
  sc.render.use_motion_blur=True
  sc.render.motion_blur_shutter=.44
  stage=bpy.data.objects['Shoreline • turntable']
  for dt in (-1,0,1):
   stage.location=V((-.54 if view=='driving' else -.16,.85,0))*dt
   stage.keyframe_insert('location',frame=sc.frame_current+dt)
   for wheel in [bpy.data.objects['Wheel_'+a] for a in ('FL','FR','RL','RR')]:
    if dt==-1:wheel['base']=wheel.rotation_euler[:]
    wheel.rotation_euler=Euler(wheel['base']);wheel.rotation_euler.rotate_axis('X',-.69*dt)
    wheel.keyframe_insert('rotation_euler',frame=sc.frame_current+dt)
  sc.frame_set(sc.frame_current)
 else:sc.render.use_motion_blur=False
 sc.render.filepath=os.path.abspath(os.getenv('OUT','work')+'/'+view+'.png')
 bpy.ops.render.render(write_still=True)
