"""Run from race-coast after python source/route.py, Blender 5.3."""
import os,sys,bpy,random as ran
sys.path.insert(0,os.path.abspath('source'))
from route import *
from functools import lru_cache
from mathutils import Matrix,Vector as V,Euler
from pathlib import Path
coast=Path('../map-coast/second-version')
def read(script):return (coast/'source'/script).read_text(encoding='utf8')
def part(script,begin,end):return read(script).split(begin,1)[1].split(end,1)[0]
def run(script):exec(compile(Path('source/'+script+'.py').read_text(encoding='utf8'),script+'.py','exec'),globals())
# Reuse the approved kit's mesh, colour, batch and daylight helpers.
exec(part('make.py','from land import *','landC='))
exec('@lru_cache'+part('make.py','@lru_cache','def grid('))
exec('coral='+part('make.py','coral=','# basalt'))
exec(read('structures.py').split('# bridge kit')[0])
with data.libraries.load(str((coast/'kit.blend').resolve())) as (a,b):b.meshes=a.meshes
kit.update({m.name:m for m in b.meshes});original=set(kit)
# Append local meshes only. Preserve wind in Dye alpha and share a single material.
foliage=None
for family in ['Palm','Myrtle','Heliconia','Poppy','Oats','Dune','Agave','Saguaro']:
 with data.libraries.load(str((Path('../plants')/(family+'.blend')).resolve())) as (a,b):
  b.meshes=[n for n in a.meshes if n.endswith('_LOD0')]
 assert b.meshes,family
 for me in b.meshes:
  if foliage is None:foliage=me.materials[0]
  me.materials[0]=foliage
  kit[me.name]=me
  if family!='Saguaro':original.add(me.name)
print('Loaded plant families',flush=True)
land=coll('01   |   Land • tide flats to canyon')
road=coll('02   |   Drive • hot sand and trestles')
sea=coll('03   |   Water • dawn tide')
cliff=coll('04   |   Rock • sandstone & tuff')
green=coll('05   |   Canopy • cactus & palms')
low=coll('06   |   Understorey')
hardware=coll('07   |   Landmarks • pumping station 02')
mark=coll('08   |   Flags • route furniture')
falls=coll('09   |   Breakaways • intact at frame 1')
logic=coll('10   |   Gameplay • forward local Y')
actor=coll('11   |   Staging • hide for export')
sky=coll('12   |   Trade winds')
cams=coll('13   |   Lenses')
def at(p,u=0,h=0):return V(cross(float(p),float(u)))+Z*h
def yaw(p):return float(line(p)[2])-pi/2
def right(p):return polar(yaw(p))
def fwd(p):return polar(yaw(p)+pi/2)
def slope(p):
 for l,*_ in jumps:
  if abs(p-l)<.25:return atan((grade(l)-grade(l-.5))*2)
 return atan((grade(p+.2)-grade(p-.2))/.4)
def orient(ob,p,pitch=0,roll=0,turn=0):
 ob.rotation_euler=(Matrix.Rotation(yaw(p)+turn,3,'Z')@Matrix.Rotation(pitch,3,'X')@Matrix.Rotation(roll,3,'Y')).to_euler()
 return ob
def point(tag,pos,t,**kwargs):
 o=obj(tag,None,logic,pos,t);o.empty_display_type='ARROWS';o.empty_display_size=1.26
 for key,value in kwargs.items():o[key]=value
 return o
def marker(tag,p,u=0,h=.06,**kwargs):return point(tag,at(p,u,h),yaw(p),station_m=float(p),**kwargs)
def terrain(x0,y0):
 i=(x0-x[0,0])/1.5;j=(y0-y[0,0])/1.5
 a=int(i);b=int(j);r=i-a;q=j-b
 return (1-q)*(H[b,a]*(1-r)+H[b,a+1]*r)+q*(H[b+1,a]*(1-r)+H[b+1,a+1]*r)
def on(pos,z=0):
 p=V(pos);p.z=terrain(p.x,p.y)+z;return p
def beside(d,u,z=0):return on(at(d,u),z)
def place(name,d,u,c=mark,r=1,z=0,t=0):return put(name,c,beside(d,u,z),yaw(d)+t,r)
def assembly(name,b,mat=paint):b.save(name,mat);return name
def textplate(b,word,center,w,h,color,depth=.06):
 # Convert the bundled Bfont to local geometry.
 ca=data.curves.new(word,'FONT');ca.body=word;ca.align_x='CENTER';ca.align_y='CENTER'
 ca.extrude=.035;ca.bevel_depth=.012;ca.bevel_resolution=2;ca.resolution_u=6
 o=obj(word,ca,hardware);dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh()
 co=np.array([v.co[:] for v in me.vertices]);lo=co.min(axis=0);hi=co.max(axis=0)
 co=(co-(lo+hi)/2)/(hi-lo)
 b.add([V(center)+V((a*w,-c*depth,v*h)) for a,v,c in co],[tuple(f.vertices) for f in me.polygons],color)
 o.evaluated_get(dg).to_mesh_clear();data.objects.remove(o,do_unlink=True);data.curves.remove(ca)
def log(*args):print(*args,flush=True)
for script in ['surface','festival','crossings','country','actors','speed','photography']:log('Building',script);run(script)
s.camera=data.objects['start']
for screen in data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_end=3600;sp.clip_start=.1;sp.overlay.show_overlays=False
   sp.region_3d.view_distance=840;sp.region_3d.view_location=(573,75,0)
   sp.region_3d.view_rotation=Euler((.5,0,0)).to_quaternion()
   sp.shading.color_type='VERTEX';sp.shading.show_cavity=True
kc=data.collections.new('Salt Rush • pieces')
for i,n in enumerate(sorted(set(kit)-original)):
 o=obj(n,kit[n],kc,((i%6)*41,(i//6)*45,0));o.asset_mark()
ks=data.scenes.new('Salt Rush • model yard');ks.collection.children.link(kc)
data.libraries.write(os.path.abspath('work/pieces.blend'),{ks},compress=True)
data.scenes.remove(ks);data.collections.remove(kc)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
s.name='Salt Rush  |  Sunbreak to Redwater'
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('race-coast.blend'),compress=True)
run('audit')
# Restore a standalone UI for the asset yard, including vertex paint in Solid.
bpy.ops.wm.read_factory_settings(use_empty=True)
yard=bpy.context.scene
yard.name='Salt Rush • model yard'
with bpy.data.libraries.load(os.path.abspath('work/pieces.blend')) as (a,b):b.collections=['Salt Rush • pieces']
yard.collection.children.link(b.collections[0])
assert len(yard.objects)==18
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_end=1600;sp.overlay.show_overlays=False
   sp.region_3d.view_distance=219;sp.region_3d.view_location=(102,41,8)
   sp.region_3d.view_rotation=Euler((.88,0,.19)).to_quaternion()
   sp.shading.color_type='VERTEX';sp.shading.show_cavity=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('kit.blend'),compress=True)
