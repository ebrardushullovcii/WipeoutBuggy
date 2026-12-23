# draft.py <scene> [percent] [samples] [eevee]: one quick picture of a scene that `shot.py <scene> scene` has put together, into work/<scene>.png
import bpy,os,sys,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:];n=A[0];T0=time.time()
bpy.ops.wm.open_mainfile(filepath=R+'/work/scene_%s.blend'%n,load_ui=False);s=bpy.context.scene;T1=time.time()
s.render.resolution_percentage=int(A[1]) if len(A)>1 else 45;N=int(A[2]) if len(A)>2 else 4;s.render.filepath=R+'/work/%s.png'%n;s.render.image_settings.file_format='PNG'
if 'eevee' in A:s.render.engine=next(e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items if 'EEVEE' in e.identifier) if any('EEVEE' in e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items) else 'BLENDER_EEVEE';s.eevee.taa_render_samples=N
else:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX';p.get_devices()
 for v in p.devices:v.use=v.type==p.compute_device_type
 s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=N;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.cycles.texture_limit_render='1024'
bpy.ops.render.render(write_still=True);print('RESULT drawn',n,'load %.0f s, picture %.0f s'%(T1-T0,time.time()-T1))
