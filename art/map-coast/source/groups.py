"""Move the finished map from 35 separate squares to single squares and linked groups.

Runs on the saved map. Only ground, planting and markers inside the changed areas are touched."""
import bpy,os,sys,json,random as ran
from importlib import util
from mathutils import Vector as V,Matrix
from functools import lru_cache
sys.path.insert(0,os.path.abspath('source'))
os.environ['SUNBREAK_PADS']='original'
spec=util.spec_from_file_location('before',os.path.abspath('source/roundland.py'));before=util.module_from_spec(spec);spec.loader.exec_module(before)
os.environ['SUNBREAK_PADS']='groups'
from roundland import *
from layout import SPACING
s=bpy.context.scene;data=bpy.data;rand=ran.uniform;pick=ran.choice
def part(file,start,end):
 t=open('source/'+file+'.py').read();return t[t.index(start):t.index(end,t.index(start))]
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def polar(t):return V((cos(t),sin(t),0))
def here(a,b,h=0):return V((a,b,height(a,b)+h))
col={c.name[:2]:c for c in s.collection.children}
cliff,green,low,hardware,mark,game=[col[k] for k in ('03','04','05','06','07','11')]
paint=data.materials['Marine enamel'];light=data.materials['Signal'];kit={}
exec(part('make','@lru_cache','def shader'));exec(part('make','def obj','def grid'))
exec(part('make',"coral='ff4924'",'timbers='))
dyes=compile(part('make','grass=blend(',"terrain=grid("),'dyes','exec')
def colours(mod):
 ns={k:v for k,v in vars(mod).items() if not k.startswith('__')};ns.update(rgb=rgb,blend=blend);exec(dyes,ns);return ns['c']
# Ground, road skin and trail skin
def verts(o):
 co=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',co);return co.reshape(-1,3)
old,new=colours(before),colours(sys.modules['roundland']);shift=H-before.H
changed=(shift!=0)|(abs(old-new).max(axis=2)>1e-3)
print('ground changed',round(float(((abs(shift)>.01)*np.outer(np.gradient(gy),np.gradient(gx))).sum())),'m2, raised at most',round(float(shift.max()),2),'lowered',round(float(-shift.min()),2))
assert abs(shift[(D<5.5)]).max()<1e-6 and abs(shift[H<3]).max()<.02
for name,lift in [('Sunbreak • ground',0),('Switchback • ochre road',.012),('Keepers trail',.019)]:
 o=s.objects[name];co=verts(o);i=np.searchsorted(gx,co[:,0]-.01);j=np.searchsorted(gy,co[:,1]-.01)
 assert np.allclose(co[:,2],before.H[j,i]+lift,atol=2e-5),name+' is not the expected starting map'
 a=o.data.color_attributes['Dye'];dye0=np.empty(len(co)*4,'f');a.data.foreach_get('color',dye0);dye0=dye0.reshape(-1,4)
 print(name,'colour match before',round(float(abs(dye0[:,:3]-np.clip(old[j,i],0,1)).max()),4))
 k=changed[j,i];co[k,2]=H[j,i][k]+lift;dye0[k,:3]=new[j,i][k]
 o.data.vertices.foreach_set('co',co.ravel());a.data.foreach_set('color',dye0.ravel());o.data.update()
def normal(mod,a,b):return V((mod.height(a-.5,b)-mod.height(a+.5,b),mod.height(a,b-.5)-mod.height(a,b+.5),1)).normalized()
def solid(o):return o.name.startswith(('Coconut','Calamansi','Tuff','Course stake','Port flag','Sail','Bend','Drum','Parasol'))
def column(o):
 """Does this plant or prop reach into the air reserved over a square?"""
 if at(pad,*o.location.xy)>14:return False
 co=verts(o);m=np.array(o.matrix_world);u,v,z=(co@m[:3,:3].T+m[:3,3]).T
 for _,a,b,h,t,_ in sites:
  c0,s0=cos(t),sin(t)
  if hypot(o.location.x-a,o.location.y-b)<24 and np.any((abs((u-a)*c0+(v-b)*s0)<7.65)&(abs((v-b)*c0-(u-a)*s0)<7.65)&(z>h+.4)&(z<h+26)):return True
 for g,h in foundations:
  if np.any((g.outside(u,v)<.3)&(z>h+.3)&(z<h+26)):return True
 return False
for o in [o for o in hardware.objects if o.name.startswith('Berth')]:data.objects.remove(o,do_unlink=True)
bpy.context.view_layer.update()
moved=0;cleared={};homeless=[]
for c0 in (cliff,green,low,hardware,mark):
 for o in list(c0.objects):
  a,b,_=o.location
  if abs(a)<1e-6 and abs(b)<1e-6 or not(-271<a<271 and -125<b<325):continue
  dz=height(a,b)-before.height(a,b)
  if o.name.startswith(('Boathouse','Wind pump','Sunbreak Light','Net shed','Salvage','Cache')) and abs(dz)>.02:print('CHECK building on moved ground',o.name,round(dz,2))
  if abs(dz)>.002:
   o.location.z+=dz;moved+=1
   if o.name.startswith(('Sea oats','Island poppies','Dune carpet')):
    q=normal(before,a,b).rotation_difference(normal(sys.modules['roundland'],a,b));o.rotation_euler=(q.to_matrix()@o.rotation_euler.to_matrix()).to_euler()
bpy.context.view_layer.update()
for c0 in (cliff,green,low,hardware,mark):
 for o in list(c0.objects):
  a,b,_=o.location
  if not(-271<a<271 and -125<b<325):continue
  gone=at(pad,a,b)<.3 if c0==low else solid(o) and (at(pad,a,b)<1.2+.6*max(o.scale.xy) or column(o))
  if gone:
   n=o.name.split('.')[0];cleared[n]=cleared.get(n,0)+1
   if o.name.startswith(('Coconut','Calamansi')):homeless.append((o.data,o.scale.x,o.rotation_euler.z))
   data.objects.remove(o,do_unlink=True)
print('re-seated',moved,'cleared',cleared)
# Give the squares that went back to meadow the same cover as the grass round them.
ran.seed(3127)
def put0(name,c0,p,ang,r):return obj(name,data.meshes[name],c0,p,ang,r)
trees=[o.location.xy.copy() for o in green.objects];lanes=np.vstack([q[:,:2] for q in lines]);planted=0;again=0
freed=[(a,b) for _,a,b,_ in before.plots if at(pad,a,b)>2]
for a,b in freed:
 for k in range(34):
  u,v=a+rand(-5.4,5.4),b+rand(-5.4,5.4)
  if at(before.pad,u,v)>1.2 or at(pad,u,v)<1 or at(D,u,v)<6 or at(grad,u,v)>.62 or height(u,v)<2.4 or at(E,u,v)<2.6:continue
  n='Dune carpet %02d'%ran.randrange(14) if k%5 else pick(['Heliconia %d'%ran.randrange(6),'Wax myrtle %d'%ran.randrange(4),'Island poppies %d'%ran.randrange(7)])
  r=rand(.74,1.41) if k%5 else rand(.6,1.15);o=put0(n,low,here(u,v,-.02 if k%5 else -.12),0,r);planted+=1
  if n.startswith(('Dune','Island')):o.rotation_euler=normal(sys.modules['roundland'],u,v).to_track_quat('Z','Y').to_euler()
  o.rotation_euler.rotate_axis('Z',rand(0,tau))
ran.shuffle(freed)
def openground(u,v):
 return at(square,u,v)>9 and at(pad,u,v)>7 and at(D,u,v)>15 and at(E,u,v)>7 and at(F,u,v)>8 and keep_out[np.searchsorted(gy,v),np.searchsorted(gx,u)]==0 and at(apron0,u,v)>6 and all((V((u,v))-t).length>4.5 for t in trees) and all(hypot(u-p[1],v-p[2])>9 for p in before.huts)
apron0=np.minimum(circle-24,np.maximum(lane-6,abs(y-104)-57))
plan=json.load(open('work/layout.json'))
for me,r,ang in homeless:
 for a,b in freed*3:
  u,v=a+rand(-5,5),b+rand(-5,5)
  if openground(u,v) and all(hypot(u-p[1],v-p[2])>9 for p in plan['loot']):
   o=obj(me.name,me,green,here(u,v,-.17),ang,r);bpy.context.view_layer.update()
   if column(o):data.objects.remove(o,do_unlink=True);continue
   trees.append(V((u,v)));again+=1;break
print('new cover',planted,'trees cleared',len(homeless),'replanted on freed squares',again)
exec(open('source/linkkit.py').read())
def ground_marker(name,p,ang,size,shape,**props):
 o=data.objects.get(name) or obj(name,None,game);o.empty_display_type=shape;o.empty_display_size=size
 o.location=p;o.rotation_euler=(0,0,ang)
 for k in list(o.keys()):del o[k]
 for k,v in props.items():o[k]=v
 return o
for j,(r,a,b,h,t,i) in enumerate(sites,1):
 up=LIFT if i else 0
 obj('Berth • 8 m',data.meshes['Berth • 8 m'],hardware,(a,b,h+up),t)
 o=ground_marker('TowerSquare_%02d'%j,(a,b,h+up+.11),t,4,'CUBE',side_m=8.,route=r,group=i,group_name='TowerGroup_%02d'%i if i else '')
 o.scale.z=.024
rows=[]
for i,(g,h) in enumerate(foundations,1):
 ang=radians(g.deg);p=(g.x,g.y,h);mine=[j for j,q0 in enumerate(sites,1) if q0[5]==i]
 obj('Foundation • '+g.kind,kit['Foundation • '+g.kind],hardware,p,ang)
 obj('Link • chain '+g.kind,kit['Link • chain '+g.kind],hardware,p,ang)
 for a,b,t in bollards(g):
  for n in ('Link • bollard','Link • lamp'):obj(n,kit[n],hardware,(a,b,h+.03),t)
 q0=np.array(g.corners());lo,hi=q0.min(axis=0),q0.max(axis=0)
 inner=float(-g.outside(np.array(g.x),np.array(g.y)))
 roads=sorted(set(g.routes))
 ground_marker('TowerGroup_%02d'%i,(g.x,g.y,h+.16),ang,4,'ARROWS',display_name=g.name,kind=g.kind,square_count=g.n,squares=','.join('%02d'%j for j in mine),routes=','.join(map(str,roads)),spacing_m=SPACING,
  foundation_x_m=float(hi[0]-lo[0]),foundation_y_m=float(hi[1]-lo[1]),foundation_offset_x_m=float((hi[0]+lo[0])/2),foundation_offset_y_m=float((hi[1]+lo[1])/2),level_radius_m=inner)
 cu=data.curves.new('GroupOutline_%02d'%i,'CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(len(q0)-1);sp.use_cyclic_u=True
 sp.points.foreach_set('co',np.c_[q0,np.zeros(len(q0)),np.ones(len(q0))].astype('f').ravel())
 o=obj('GroupOutline_%02d'%i,cu,game,(g.x,g.y,h+.16),ang);o.show_in_front=True;o['group']=i
 rows.append(dict(name=g.name,kind=g.kind,x=g.x,y=g.y,deg=g.deg,level=h,squares=mine,routes=roads,outline=[g.world(*c0) for c0 in g.corners()]))
for o in game.objects:
 if o.name.startswith(('Loot_','Recovery_','Launch_','Spawn_','Attack_','Garage_','Player','Race','Tank')):
  dz=height(*o.location.xy)-before.height(*o.location.xy)
  if abs(dz)>.004:print('CHECK marker on moved ground',o.name,round(dz,3));o.location.z+=dz
exec(part('daylight','def view(','view('+"'tank'"))
cams=col['10']
for name in ('build-group','defense'):
 if name in data.objects:data.objects.remove(data.objects[name],do_unlink=True)
exec(part('daylight',"view('defense'",'\n'));exec(part('daylight',"view('build-group'",'\n'))
for j,p in enumerate(plan['loot'],1):p[3]=data.objects['Loot_%02d'%j].location.z-.82
plan.update(plots=[p[:4] for p in sites],sites=[list(map(float,p)) for p in sites],groups=rows)
json.dump(plan,open('work/layout.json','w'),default=float)
data.libraries.write(os.path.abspath('work/links.blend'),{o for o in hardware.objects if o.name in ('Foundation • pair','Foundation • trio','Foundation • quad','Link • chain pair','Link • chain trio','Link • chain quad','Link • bollard','Link • lamp')},compress=True)
s.camera=data.objects['overview']
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('SAVE_AS','map-coast.blend')),compress=True)
