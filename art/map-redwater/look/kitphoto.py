"""The kit laid out on sand, with the buggy for scale: blender -b look.blend -P look/kitphoto.py"""
import bpy,os,sys
sys.path[:0]=['look'];from brush import *
old=bpy.context.scene;s=bpy.data.scenes.new('Kit');bpy.context.window.scene=s;c=s.collection;db=bpy.data
s.world=old.world;s.view_settings.view_transform='AgX';s.view_settings.look=old.view_settings.look;s.view_settings.exposure=old.view_settings.exposure
sun=next(o for o in old.objects if o.type=='LIGHT').copy();c.objects.link(sun);sun.rotation_euler=V((-.55,-.62,.56)).to_track_quat('Z','Y').to_euler()
me=db.meshes.new('floor');n=120;me.from_pydata([(x*2-120,y*2-90,.05*sin(x*.6)*sin(y*.5)) for y in range(n+1) for x in range(n+1)],[],[(j*(n+1)+i,j*(n+1)+i+1,j*(n+1)+n+2+i,j*(n+1)+n+1+i) for j in range(n) for i in range(n)]);me.polygons.foreach_set('use_smooth',[True]*n*n)
a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');q=np.ones((len(me.vertices),4),'f');q[:,:3]=rgb('ffe69b')**2.2;a.data.foreach_set('color',q.ravel());me.materials.append(db.materials['Redwater • dunes and rock']);c.objects.link(db.objects.new('floor',me))
def put(n,x,y,t=0,z=0.,k=1.):o=db.objects.new(n,db.meshes[n]);c.objects.link(o);o.location=(x,y,z);o.rotation_euler.z=radians(t);o.scale=(k,)*3;return o
# back to front: horizon rock, town, harbour, rocks, plants
put('Red butte 1',-52,78,20,0,.3);put('Red butte 0',-14,84,60,0,.3);put('Red butte 2',18,80,10,0,.3)
put('The Drip',33,40,0,0,.92);put('The Drip • drop',33,26.2,0,6.6,1.15);put('Bathtub',33,26.2,20)
for i in range(4):put('Drum bucket %d'%i,29+i*2.7,22.6+(i%2),i*40)
for i in range(3):put('Mining house %d'%i,-44+i*15,36,0,5.6)
put('Roof wedge',-10,16.5,0,.6,.62);put('Harbour gate',12,40,-62,0,.9);put('Harbour pier',-55,17,0,4.2,.8);put('Pier posts',-55,17,0,4.2,.8);put('Fishing boat Hope',50,22,205,.2)
for i in range(3):put('Rowing boat %d'%i,8+i*3.4,17+i*.6,70)
for i in range(3):put('Red rock • balanced %d'%i,-52+i*8,3+i%2)
for i in range(3):put('Red rock • boulders %d'%i,-27+i*7.2,3.5)
for i in range(2):put('Red rock • ledge %d'%i,-3+i*10.5,4.5)
put('Lifeguard chair',21,6,-15);put('Deck chairs',27,5,10);put('Rain barrels',33,6,0);put('Sign • no diving',38,6.5,-8);put('Sign • tide',43,7,0);put('Sign • next drop',49.5,7.5,-15)
x=-41
for n,w in (('Joshua_00',5.),('Joshua_01',4.8),('Ocotillo_00',3.8),('Ocotillo_01',4.),('Paddle_00',4.),('Paddle_01',4.),('Paddle_02',3.7),('Barrel_00',3.5),('Barrel_01',3.),('Barrel_02',3.4),('Marigold_00',3.),('Marigold_01',3.2),('Marigold_02',3.),('Goldgrass_00',3.),('Goldgrass_01',3.2),('Goldgrass_02',3.),('Tumbleweed_00',3.)):x+=w*.5;put(n+'_LOD0',x*1.02+0.,-8,30,.85 if n[0]=='T' else 0);x+=w*.5
with db.libraries.load(os.path.abspath('../hero-buggy/buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
car=db.objects.new('car',None);c.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=b.collections[0];car.location=(38,-10,0);car.rotation_euler.z=radians(35)
e=db.objects.new('eye',db.cameras.new('eye'));c.objects.link(e);e.location=(-3,-76,31);e.data.lens=29;e.data.clip_end=2000;e.rotation_euler=(V((-3,14,1.5))-e.location).to_track_quat('-Z','Y').to_euler();s.camera=e
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP','16'));s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.render.resolution_x,s.render.resolution_y=2200,1100;s.render.resolution_percentage=int(os.getenv('PCT','60'));s.render.image_settings.color_mode='RGB'
if os.getenv('GPU'):
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 s.cycles.device='GPU'
s.render.filepath=os.path.abspath(os.path.join(os.getenv('OUT','renders'),'look-kit.png'));bpy.ops.render.render(write_still=True)
