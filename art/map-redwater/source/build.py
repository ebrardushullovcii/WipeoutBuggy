"""Build the first-drive layout and preserve Sunbreak's gameplay schema verbatim."""
import bpy, numpy as np, os,json
from math import *
from mathutils import Vector as V
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Redwater • first drive'
s.unit_settings.system='METRIC'
db=bpy.data
plan=json.loads(Path('work/map.json').read_text())
Z,C=(np.load('work/map.npz')[k] for k in ('z','rgb'))
def ht(x,y):
 u=x+282;v=y+198;i=int(u);j=int(v);a=u-i;b=v-j
 return float((1-a)*((1-b)*Z[j,i]+b*Z[j+1,i])+a*((1-b)*Z[j,i+1]+b*Z[j+1,i+1]))
def here(x,y,h=0):return (x,y,ht(x,y)+h)
# Bring in only the unrendered marker collection. Every location and path is replaced below.
with db.libraries.load(str(Path('../map-coast/map-coast.blend').resolve())) as (a,b):
 names=sorted(n for n in a.collections if len(n)>5 and n[:2].isdigit() and n[2:5]==' | ')
 b.collections=[n for n in names if n.startswith('11 ')]
game=b.collections[0]
assert len(names)==12,names
cols={}
for n in names:
 c=game if n==game.name else db.collections.new(n)
 s.collection.children.link(c);cols[int(n[:2])]=c
seen=set()
def marker(n,p,theta=pi/2,**fields):
 o=game.objects[n];seen.add(n)
 o.location=p;o.rotation_euler=(0,0,theta-pi/2)
 for k,v in fields.items():o[k]=v
 return o
def trace(n,q,**fields):
 o=marker(n,(0,0,0),**fields)
 o.data.splines.clear();sp=o.data.splines.new('POLY');sp.points.add(len(q)-1)
 sp.points.foreach_set('co',np.c_[q,np.ones(len(q))].astype('f').ravel())
 return o
def obj(n,me,c,p,ang=0):
 o=db.objects.new(n,me);cols[c].objects.link(o);o.location=p;o.rotation_euler.z=ang
 if c in (3,4,6,7):o['solid']=int(c==3 or n.startswith(('Mill','LOCK','Race post','Arch','Mine deck')))
 return o
mat=db.materials.new('Redwater • study');mat.use_nodes=True
nt=mat.node_tree;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Dye'
bs=nt.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=.87
nt.links.new(v.outputs[0],bs.inputs['Base Color'])
def mesh(n,p,f,color,c=6,pos=(0,0,0),angle=0):
 m=db.meshes.new(n)
 if isinstance(p,np.ndarray):
  m.vertices.add(len(p));m.vertices.foreach_set('co',p.astype('f').ravel())
  m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.astype('i').ravel())
  m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
  m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.update()
 else:m.from_pydata(p,[],f);m.update()
 m.materials.append(mat)
 attr=m.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT')
 tint=np.ones((len(p),4),'f')
 values=np.array(list(bytes.fromhex(color)))/255 if isinstance(color,str) else color
 tint[:,:3]=values**2.2;attr.data.foreach_set('color',tint.ravel())
 return obj(n,m,c,pos,angle)
def box(n,p,d,col,c=6,t=0):
 pts=[(i*d[0]/2,j*d[1]/2,k*d[2]/2) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return mesh(n,pts,[(3,2,1,0),(4,5,6,7)]+[(k,(k+1)%4,(k+1)%4+4,k+4) for k in range(4)],col,c,p,t)
def drum(n,p,r,h,col,c=6,m=12,taper=1):
 pts=[(cos(tau*i/m)*r*f,sin(tau*i/m)*r*f,k*h) for k,f in [(0,1),(1,taper)] for i in range(m)]
 return mesh(n,pts,[tuple(reversed(range(m))),tuple(range(m,2*m))]+[(k,(k+1)%m,(k+1)%m+m,k+m) for k in range(m)],col,c,p)
orange='e86636';rust='ac422c';gold='ffbc31';navy='17314a';mint='32d4be';teal='138995';cream='ffe1a2'
Y,X=np.mgrid[-198:225,-282:283]
idx=np.arange(Z.size).reshape(Z.shape)[:-1,:-1].ravel();nx=Z.shape[1]
mesh('Redwater • ground',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([idx,idx+1,idx+nx+1,idx+nx],1),C.reshape(-1,3),1)
# Broad shapes only. Collision follows these literal volumes.
for tag,x,y,w,d,t,h in plan['barriers']:
 base=4 if tag.startswith('LOCK') else 0
 color={'Mill roof':'b75735','Garage wall':navy,'Race post':teal,'LOCK • rising barrier':gold}.get(tag,rust)
 ob=box(tag,(x,y,(base+h)/2),(w,d,h-base),color,12 if tag.startswith('Garage') else 6,radians(t))
 if tag.startswith('LOCK'):lock=ob
 if tag.startswith('Mill'):
  box('Foundation • roof',(x,y,h+.018),(w,d,.035),cream)
for i,(x,y,l,w,t,h) in enumerate(plan['spans']):
 # A few angular cuts show the arch and the flat-topped mine above its portal.
 def profile(n,outline,c):
  pts=[(u,v,z) for u in (-l/2-.085,l/2+.085) for v,z in outline];k=len(outline)
  faces=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
  mesh(n,pts,faces,c,6,(x,y,0),radians(t))
 a=w/2
 if i:
  profile('Arch crown',[(-a-4,h),(-a,h-3),(-a+4,h+.1),(-a+9,h+2),(a-8,h+2.4),(a-4,h+.6),(a,h-2),(a+4,h),(a+3,h+5),(a-5,h+6),(-a+3,h+6),(-a-4,h+4)],orange)
 else:
  box('Mine deck',(x,y,h+.65),(l,w+8,1.3),'96432f')
  profile('Mine deck • mesa',[(-a-4,h+1), (a+4,h+1),(a+3,h+5),(a-2,h+11),(-a+3,h+11),(-a-3,h+6)],rust)
  box('Mine deck • rim',(x,y,h+11),(l-3,w-1,2),orange)
 # A few stepped blocks give the two natural openings their silhouette.
 if i:
  box('Arch cap',(x,y,h+6.2),(l-2,w*.83,1.7),'e67839',6,radians(t))
 else:
  for a in (-1,1):
   box('Mine deck frame',(x+a*33,y,h+1),(2.32,w+6,2),gold)
   for j in [-1,1]:box('Mine deck jamb',(x+a*33,y+j*(w/2+1.9),h/2),(2.32,3.8,h),gold)
# Healthy tank proxy. Match the garage's north-facing clear bore.
box('Garage frame',(0,0,18),(21,28,2),navy,12)
drum('Tank base',(0,0,19),11.8,18,teal,12,16)
drum('Tank crown',(0,0,37),12,3,orange,12,16,.74)
for z in [20,34]:drum('Tank band',(0,0,z),12,1.2,cream,12,16)
marker('Tank',(0,0,8))
for kind,y in zip(('Entry','Repair','Exit'),[-16,0,16]):marker('Garage_'+kind,here(0,y,.09))
trace('GarageLine',[here(0,v,.09) for v in range(-54,58)])
marker('PlayerStart',here(0,-44,.09))
x,y=plan['gate']
marker('RaceGate',here(x,y,.08),0,barrier=lock.name,level='race-redwater')
marker('RaceTransfer',here(x+34,y,.08),0)
box('Arch • gate',(x,y,15.7),(3,27,1.4),teal)
for i,q in enumerate(plan['roads'],1):
 xyz=np.array(q);dx,dy,dz=xyz[1]-xyz[0]
 a,b,_=q[-1]
 marker('Spawn_%02d'%i,q[0],atan2(dy,dx))
 marker('Attack_%02d'%i,q[-1],atan2(-b,-a))
 trace('SurferPath_%02d'%i,q,display_name=plan['names'][i-1],length_m=float(np.linalg.norm(np.diff(xyz,axis=0),axis=1).sum()))
 drum('Wayfinder • landing',q[0],7,.15,navy,7)
for j,(r,x,y,t,i) in enumerate(plan['sites'],1):
 h=ht(x,y)
 marker('TowerSquare_%02d'%j,(x,y,h+.15),t+pi/2,group=i,group_name='TowerGroup_%02d'%i if i else '',route=r)
 box('Berth',(x,y,h+.086),(8,8,.14),mint if i else gold,6,t)
 box('Berth inset',(x,y,h+.16),(6.8,6.8,.016),teal if i else 'b86722',6,t)
for i,g in enumerate(plan['groups'],1):
 x,y,h=g['x'],g['y'],g['h'];t=radians(g['deg'])
 group=marker('TowerGroup_%02d'%i,(x,y,h+.16),t+pi/2,display_name=g['name'])
 assert group['squares']==','.join('%02d'%j for j,q in enumerate(plan['sites'],1) if q[-1]==i)
 outline=marker('GroupOutline_%02d'%i,group.location,t+pi/2)
 pts=[(a,b,0) for a,b in g['corners']]
 mesh('Foundation',pts,[tuple(range(len(pts)))],navy,6,(x,y,h+.045),t)
for i,(label,x,y,h) in enumerate(plan['loot'],1):
 marker('Loot_%02d'%i,(x,y,h),display_name=label)
 drum('Cache • loot',(x,y,h-.63),1.21,1.4,gold,7,6,.1)
 drum('Cache • base',(x,y,h-.78),1.8,.15,navy,7,12)
for tag,index in zip(['PearlKey','GullKey','NetLoft','SunLoft'],[2,3,0,1]):
 x,y,_=plan['lips'][index]
 marker('Launch_'+tag,here(x,y),0)
 for side in [-1,1]:box('Flag • lip',here(x,y+side*7,1.5),(.5,.5,3),gold,7)
for i,(x,y,t) in enumerate(plan['resets'],1):marker('Recovery_%02d'%i,here(x,y,.25),radians(t))
x,y=plan['cannon'];tx,ty=plan['catch'];h=ht(x,y)+1.3
can=drum('Blowhole • spring',(x,y,h),2.5,7,navy,7,12,1.3)
can.rotation_euler.y=radians(55);can['trigger_radius_m']=4.
can['flight_seconds']=6.;can['velocity_mps']=[(tx-x)/6,0.,(ht(tx,ty)-ht(x,y))/6+9.81*3]
drum('Spring • base',here(x,y,-2.4),4,3.6,orange,7)
for k,col in [(7.,orange),(7.22,navy)]:
 end=V((x,y,h))+V((sin(radians(55)),0,cos(radians(55))))*k
 drum('Spring • muzzle',end,3.6 if k==7 else 2.54,.23,col,7).rotation_euler.y=radians(55)
drum('Spring • landing',here(tx,ty,.03),6,.12,mint,7)
assert set(game.objects.keys())==seen,set(game.objects.keys())-seen
print('Compatible',len(seen),'markers',flush=True)
# Distant massing marks the outer canyon. Nothing from 09 in the drivable rectangle.
for j in range(44):
 a=j*tau/44
 x=cos(a)*355;y=sin(a)*296
 r=29+9*cos(3*j)
 if abs(x)<282+r and -198-r<y<224+r:continue
 drum('Rim',(x,y,-6),r,32+16*sin(j*4)+8*cos(j*3),'cb6040',9,8,.74)
exec(Path('source/seats.py').read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('map-redwater.blend').resolve()),compress=True)
