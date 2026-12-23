"""Pictures on the three real maps, with a finished tower on top: python photo.py coast-steep [more shots]      PCT, SPP and OUT are optional

The ground isn't changed for the pictures. Only plants and small loose things under the base are hidden.
The base goes where the game should put it: its top LIFT above the highest ground under the 8 x 8 m,
or under the 30 x 12 m of the wide ones, which carry a merged tower."""
import bpy,os,sys
from math import *
from mathutils import Matrix,Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));ART=os.path.join(HERE,'..');LIFT=.12
MAPS=dict(coast=('map-coast/map-coast.blend','Sunbreak • ground','Tower Base Coast','water-cannon/water-cannon.blend'),
 redwater=('map-redwater/redwater-look.blend','Redwater • ground','Tower Base Redwater','lighthouse-tower/lighthouse-tower.blend'),
 dam=('map-dam/map-dam.blend','Dam • ground','Tower Base Dam','freezer/freezer.blend'))
MERGED=dict(coast=('slushie-machine','Slushie Machine',2.7),redwater=('speed-trap','Speed Trap',0),dam=('frankenfridge','Frankenfridge',0)) # the last one: how far it stands from the middle of the base, because a sign sticks out
# shot: map, middle of the base, its turn, from which side the camera looks (degrees on the map), how far away, how high above the top, lens, tower or not (2 is a merged one, 3 only the wide base)
SHOTS={'coast-steep':('coast',-55,-7,-82,-205,33,3,27,1),'coast-base':('coast',-55,-7,-82,-208,15,1.5,27,0),'coast-half':('coast',-34,59,216,100,17,3,27,0),'coast-flat':('coast',55,165,0,-60,17,4,27,0),
 'redwater-steep':('redwater',-79,20,98,-26,33,3,27,1),'redwater-base':('redwater',-79,20,98,-22,15,1.5,27,0),'redwater-half':('redwater',2,-52,180,64,17,3,27,0),'redwater-flat':('redwater',2,-28,0,150,17,4,27,0),
 'dam-steep':('dam',-75,-15,100,-24,33,3,27,1),'dam-base':('dam',-75,-15,100,-24,15,1.5,27,0),'dam-half':('dam',45,-80,-54,-112,17,3,27,0),'dam-flat':('dam',0,-40,0,160,17,4,27,0),
 'coast-wide':('coast',40,-40,30,-84,58,6,24,2),'redwater-wide':('redwater',0,40,240,172,58,6,24,2),'dam-wide':('dam',70,10,0,-114,58,6,24,2),
 'coast-wide-base':('coast',40,-40,30,-80,27,4,24,3),'redwater-wide-base':('redwater',0,40,240,130,27,4,24,3),'dam-wide-base':('dam',70,10,0,-112,27,4,24,3)}
def tower(file,at_,turn):
 with bpy.data.libraries.load(os.path.join(ART,file)) as (a,b):b.objects=list(a.objects)
 root=bpy.data.objects.new('tower here',None);s.collection.objects.link(root)
 keep={'freezer':('Core','Cap','Bill')}.get(file.split('/')[0])                # the freezer's file has all its upgrades switched on
 for o in b.objects:
  if keep and o is not None and not o.name.startswith(keep):continue
  if o is None or o.type in ('CAMERA','LIGHT'):continue
  if o.type=='MESH' and ('UCX' in o.name or 'LOD' in o.name and 'LOD0' not in o.name or o.hide_render):continue
  s.collection.objects.link(o)
  if o.parent is None:o.parent=root
 root.location=at_;root.rotation_euler.z=radians(turn);return root
def merged(m,at_,turn):
 file,name,off=MERGED[m]
 with bpy.data.libraries.load(os.path.join(ART,'merged-towers',file,file+'.blend')) as (a,b):b.collections=[name]
 root=bpy.data.objects.new('tower here',None);s.collection.objects.link(root);root.instance_type='COLLECTION';root.instance_collection=b.collections[0];root.location=V(at_)+V((cos(radians(turn)),sin(radians(turn)),0))*off;root.rotation_euler.z=radians(turn)
def shoot(name):
 global s
 m,x,y,turn,look,far,up,lens,top=SHOTS[name];file,ground,base,tow=MAPS[m];bpy.ops.wm.open_mainfile(filepath=os.path.join(ART,file));s=bpy.context.scene;g=s.objects[ground]
 wide=top>1;X,Y=(15,6) if wide else (4,4);I=g.matrix_world.inverted();ht=lambda a,b:g.ray_cast(I@V((a,b,200)),V((0,0,-1)))[1].z+g.matrix_world.translation.z
 c,q=cos(radians(turn)),sin(radians(turn));under=[ht(x+i/2*c-j/2*q,y+i/2*q+j/2*c) for i in range(-2*X,2*X+1) for j in range(-2*Y,2*Y+1)];z=max(under)+LIFT;print(name,'top',round(z,2),'highest and lowest ground',round(max(under),2),round(min(under),2),'drop',round(max(under)-min(under),2))
 for o in s.objects:
  if o.type=='MESH' and o!=g and max(o.dimensions)<12 and (abs((o.location.x-x)*c+(o.location.y-y)*q)<X+1.5 and abs((o.location.y-y)*c-(o.location.x-x)*q)<Y+1.5 if wide else hypot(o.location.x-x,o.location.y-y)<6.4) and o.location.length>1:o.hide_render=True
 with bpy.data.libraries.load(os.path.join(HERE,'wide-bases.blend' if wide else 'tower-bases.blend')) as (a,b):b.objects=[base+' Wide' if wide else base]
 o=b.objects[0];s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler.z=radians(turn)
 if top==1:tower(tow,(x,y,z),turn)
 if top==2:merged(m,(x,y,z),turn)
 t=radians(look);e=V((x+cos(t)*far,y+sin(t)*far,z+up));floor=ht(e.x,e.y)+1.5;e.z=max(e.z,floor);aim=V((x,y,z+(0,5.6,11.5,0)[top]-1.3*(top in (0,3))))
 with bpy.data.libraries.load(os.path.join(ART,'hero-buggy/buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
 car=bpy.data.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=b.collections[0]
 a=t+radians(34);X,Y_=x+cos(a)*(16 if wide else 10.5),y+sin(a)*(16 if wide else 10.5);d=t+radians(120);h=[ht(X+cos(d)*i-sin(d)*j,Y_+sin(d)*i+cos(d)*j) for i in (1.05,-1.05) for j in (-1,1)];car.location=(X,Y_,sum(h)/4)
 car.rotation_euler=(Matrix.Rotation(d+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler()
 eye=bpy.data.objects.new('eye',bpy.data.cameras.new('eye'));s.collection.objects.link(eye);eye.data.clip_end=4000;eye.data.lens=lens;eye.location=e;eye.rotation_euler=(aim-e).to_track_quat('-Z','Y').to_euler();s.camera=eye
 r=s.render;r.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.getenv('SPP','32'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2
 r.resolution_x,r.resolution_y=1600,900;r.resolution_percentage=int(os.getenv('PCT','100'));r.image_settings.file_format='JPEG';r.image_settings.quality=86;r.image_settings.color_mode='RGB'
 r.filepath=os.path.join(os.path.abspath(os.getenv('OUT',os.path.join(HERE,'renders'))),name+'.jpg');bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 for name in sys.argv[1:] or SHOTS:shoot(name)
