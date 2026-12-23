# Small check pictures from the saved .blend files: SET=pinball|tsunami look.py piece:clip:frame:azimuth:height ... -> work/<TAG>_NN.png
import bpy,os,sys;from math import *;from mathutils import Vector as V
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:];A=[a for a in A if a.count(':')==4]
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%os.getenv('SET','pinball'),load_ui=False);s=bpy.context.scene;O=bpy.data.objects
def lite(r,e,c,a=.3):l=bpy.data.lights.new('L','SUN');l.energy=e;l.color=c;l.angle=a;o=O.new('L',l);s.collection.objects.link(o);o.rotation_euler=[radians(x) for x in r]
for n in('Key','Rim'):O[n].hide_render=True
lite((46,0,-34),4,(1,.94,.84));lite((58,0,55),1.3,(.75,.88,1));lite((-62,0,20),2.6,(.8,.95,1));w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.6,.78,1,1);w.inputs[1].default_value=.7
s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX';p.get_devices()
for d in p.devices:d.use=d.type!='CPU'
s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','12'));s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.render.resolution_x=s.render.resolution_y=int(os.getenv('PX','420'));cam=O.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.lens=60;cam.data.clip_end=500
import time
def render():
 # other agents share the graphics card, so a full card is worth another try
 for _ in range(4):
  try:return bpy.ops.render.render(write_still=True)
  except RuntimeError as e:print('WARN',str(e)[:50],flush=True);time.sleep(6)
 raise SystemExit('no graphics memory')
R={'boing':('Boing',(0,0,.3),14),'boingbig':('Boing',(0,0,.75),13),'bonk':('Bonk',(0,.15,0),10),'bonkface':('Bonk',(0,-.05,0),6.5),'kid':('BallKid',(0,0,.95),4.6),'kidface':('BallKid',(0,-.1,1.62),1.9),'machine':('PinballMachine',(0,.05,.45),3.6),'reels':('PinballMachine',(0,.5,.66),2.2),
 'flo':('FloWave',(0,-1,3.6),38),'floface':('FloWave',(0,-3,4.2),20),'ride':('WaveKid',(0,0,1.1),6),'rideface':('WaveKid',(0,-.1,1.7),2.2),'duck':('BathDuck',(0,0,1.6),10),'foam':('FoamDuck',(0,0,3),30),'tub':('BathTub',(0,-.1,.55),3.2),'coco':('CocoMeteor',(0,0,2.6),20),'rex':('RexMortar',(0,0,.55),3.6),'fire':('FireTornado',(0,0,7),36),'fireface':('FireTornado',(0,0,8.8),18),'sauce':('SauceDancer',(0,0,.55),3.0),'nado':('Sharknado',(0,0,6.6),30),'nadoface':('Sharknado',(0,0,7),16),'washer':('SharkWasher',(0,.1,.55),3.4),'flip':('TsunamiFlippers',(0,0,1.4),11)}
for k,job in enumerate(A):
 n,c,f,az,el=job.split(':');nm,t,d=R[n]
 for o in O:
  if o.type=='MESH':q=o;o.hide_render=(nm not in [(q:=q.parent).name for _ in range(5) if q and q.parent]) or (('_LOD'+os.getenv('LOD','')) not in o.name if os.getenv('LOD') else '_LOD' in o.name)
 rig=O[nm+'_Rig']
 for tr in rig.animation_data.nla_tracks:tr.mute=tr.name!=c
 s.frame_set(int(f));a,e=radians(float(az)),radians(float(el));v=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));cam.location=O[nm].matrix_world.translation+V(t)+v*d;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();s.render.filepath=ROOT+'/work/%s_%02d.png'%(os.getenv('TAG','look'),k);render()
