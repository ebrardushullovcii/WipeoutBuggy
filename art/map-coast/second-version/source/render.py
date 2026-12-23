import bpy,os
s=bpy.context.scene
prefs=bpy.context.preferences.addons["cycles"].preferences;prefs.compute_device_type="METAL";prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=="METAL"
s.cycles.device=os.getenv("DEV","CPU")
s.cycles.samples=int(os.getenv('SPP','3'));s.render.resolution_percentage=int(os.getenv('PCT','44'))
s.cycles.use_adaptive_sampling=False
for name in os.getenv('VIEWS','overview drive-road drive-open drive-jump build beach').split():
 s.camera=bpy.data.objects[name]
 for o,shot in zip(['05 • bridge','05 • meadow','05 • flight'],['drive-road','drive-open','drive-jump']):
  bpy.data.objects[o].hide_render=shot!=name
 s.world.mist_settings.start=165 if name=='overview' else 50 if name=="build" else 12
 s.world.mist_settings.depth=1350 if name=='overview' else 260
 s.render.filepath=os.path.abspath(os.getenv('OUT','work')+'/'+name+'.png')
 bpy.ops.render.render(write_still=True)
