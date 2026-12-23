"""Turn the finished tower map into the playground.

Runs on the map groups.py saves (the map as committed in 05ff058). Ground, water, markers and dressing keep
their names, so the game's import finds them. The plan is in playplan.py, the ground in playland.py,
the new pieces in shapes.py and the placing in setpieces.py."""
import bpy,os,sys,json,time,random as ran
from mathutils import Vector as V,Matrix
from functools import lru_cache
sys.path.insert(0,os.path.abspath('source'));os.environ.pop('SUNBREAK_PADS',None);t0=time.time()
from roundland import *
import roundland as R,playplan as pp,setpieces as sp
s=bpy.context.scene;data=bpy.data;rand=ran.uniform;pick=ran.choice
def part(file,start,end):
 t=open('source/'+file+'.py',encoding='utf8').read();return t[t.index(start):t.index(end,t.index(start))]
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def polar(t):return V((cos(t),sin(t),0))
def here(a,b,h=0):return V((a,b,height(a,b)+h))
col={c.name[:2]:c for c in s.collection.children}
sea,cliff,green,low,hardware,mark,game,cams,sky=[col[k] for k in ('02','03','04','05','06','07','11','10','09')]
paint=data.materials['Marine enamel'];wood=data.materials['Salted cedar'];wet_=data.materials['Lagoon • ripples'];spray=data.materials['Ice • backlit'];kit={}
exec(part('make','@lru_cache','def shader'));exec(part('make','def obj','terrain=grid('))        # helpers, and c: the painted ground
exec(part('make',"coral='ff4924'",'# basalt'));exec(part('structures','def rope','# bridge kit'))
def verts(o):
 co=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',co);return co.reshape(-1,3)
# ---- Colours on top of the first painting
floor_=blend(rgb('f2cf8b'),rgb('ffe9b4'),smooth(-.6,.6,M+.4*N+.3*Q));floor_=blend(floor_,rgb('b9a878'),smooth(-1.5,-5,H))
c=blend(c,floor_,smooth(.02,-.16,H)*np.where(abs(x-1.5)<12,np.where((y>-70)&(y<14),.55,1),1))
for x0,x1,y0,y1 in pp.hollows:
 w=box(x0,x1,y0,y1)-1.5;c=blend(c,trail,.88*smooth(3.4,-.6,w+1.7*N+1.2*M)*smooth(1.7,.5,H-pp.STREET))
 for a in np.arange(y0+6.5,y1,24):c=blend(c,mud,.3*smooth(.6,.1,abs(abs(y-a+.3*S(x*.2))-1.1)+.2*N)*(w<0))
for a,b in pp.kickers:
 r=np.hypot(x-a,y-b);c=blend(c,trail,.75*smooth(16.5,12.5,r+.9*N+.8*M)*smooth(4.9,6.4,D))
for x0,x1,y0,y1,side,z,_far in pp.banks:
 run={'N':y-y1,'S':y0-y,'E':x-x1,'W':x0-x}[side];lat=np.maximum(0,np.maximum(x0-x,x-x1) if side in 'NS' else np.maximum(y0-y,y-y1))
 mid=abs((x-(x0+x1)/2) if side in 'NS' else (y-(y0+y1)/2));lane_=np.minimum(abs(mid-0),99);wide=5. if side=='E' else 7.
 c=blend(c,trail,.92*smooth(wide+1.2,wide-1.4,lane_+.8*N+.6*M)*smooth(-2,0,run)*smooth(24,15,run)*smooth(4.9,6.4,D))       # a worn track says: drive up here
 c=blend(c,mud,.45*smooth(.6,.1,abs(abs(lane_-wide*.45)-1.05)+.2*N)*smooth(-2,0,run)*smooth(21,13,run)*smooth(4.9,6.4,D))
# Golden beaches: light dry sand, a warm beige strip where it is wet. The game makes colours stronger and more orange, so they are pale here.
shore_=smooth(4.4,2.7,H+.5*M+.25*N)*smooth(.75,.5,grad)*(1-smooth(20,16,abs(x-1.5))*smooth(-56,-50,y)*(y<20))*(H>-9)
golden=blend(rgb('f1ddae'),rgb('fbecc6'),smooth(-.6,.6,M+.4*N+.3*Q));wetsand=blend(rgb('d8c39a'),rgb('e2cfa8'),smooth(-.5,.5,N+Q))
golden=blend(golden,wetsand,smooth(.62,.3,H+.08*N)*smooth(-.9,-.25,H));golden=blend(golden,rgb('c9c3a0'),smooth(-1.5,-6,H))
c=blend(c,golden,shore_*(1-.9*smooth(8.5,5.5,D+.5*N)*(H>.35)))
c=np.clip(c,0,1)
# ---- Ground, on the wider grid, and the two road skins
ground=s.objects['Sunbreak • ground'];old=verts(ground);tx,ty,tH=R.tower_ground
assert len(old)==tH.size and np.allclose(old[:,2],tH.ravel(),atol=2e-5),'Run this on the map that groups.py saved'
soil=ground.data.materials[0];new=grid(c,soil,'ground',col['01'],H);dead=ground.data;ground.data=new.data;data.objects.remove(new);data.meshes.remove(dead);ground.data.name='Sunbreak • ground'
def paint_dye(o,rgb3):
 a=o.data.color_attributes['Dye'];v=np.ones((len(rgb3),4),'f');v[:,:3]=rgb3;a.data.foreach_set('color',v.ravel())
for name,lift in [('Switchback • ochre road',.012),('Keepers trail',.019)]:
 o=s.objects[name];co=verts(o);i=np.searchsorted(gx,co[:,0]-.01);j=np.searchsorted(gy,co[:,1]-.01);co[:,2]=H[j,i]+lift
 use=np.empty(len(o.data.loops),'i');o.data.loops.foreach_get('vertex_index',use);rim_=np.bincount(use,minlength=len(co))<4;co[rim_,2]=H[j,i][rim_]-.03      # tuck the rim in, so no edge shows on the grass
 o.data.vertices.foreach_set('co',co.ravel());paint_dye(o,c[j,i]);o.data.update()
print('ground',H.shape,'range',H.min().round(2),H.max().round(2),'changed m2',round(float(((abs(H-before)>.05)&(before>0)).ravel()@np.outer(np.gradient(gy),np.gradient(gx)).ravel())),round(time.time()-t0),'s',flush=True)
# ---- Water: the same sheet over the new depths
fizz=smooth(-.11,-.01,H+.04*Q+.02*N);ocean=blend(rgb('0377b8'),rgb('0ee4d1'),smooth(-3.6,-.5,H+.3*N));ocean=blend(ocean,rgb('aaffed'),.6*smooth(-.7,-.08,H+Q*.1));ocean=blend(ocean,rgb('f4ffff'),fizz*.9);ocean=blend(ocean,rgb('067ab4'),smooth(-4.5,-7.2,H))
o=s.objects['Reef • tide'];n=grid(ocean,wet_,'tide',sea,.03*N+.012*Q,H<.6);dead=o.data;o.data=n.data;data.objects.remove(n);data.meshes.remove(dead);o.data.name='Reef • tide'
# ---- What stays, what goes, and everything left stands on the new ground
def normal(f,a,b):return V((at(f,a-.5,b)-at(f,a+.5,b),at(f,a,b-.5)-at(f,a,b+.5),1)).normalized()
gone={};moved=0;out=[]
for c0 in (cliff,green,low,hardware,mark):
 for o in list(c0.objects):
  if o.type!='MESH':continue
  n=o.data.name;a,b,z=o.location
  if c0 in (hardware,mark) and abs(a)<1e-6 and abs(b)<1e-6 and sp.keep(n,1e3,1e3):continue
  if not sp.keep(n,a,b,o.scale.x):gone[n.split(' ')[0]]=gone.get(n.split(' ')[0],0)+1;out.append(o);continue
  if n.startswith(('Salvage','Cache','Salt Rush','LOCK','Derby','Foundation','Link','Berth')):continue
  dz=height(a,b)-at(before,a,b)
  if abs(dz)>.002:
   o.location.z+=dz;moved+=1
   if n.startswith(('Sea oats','Island poppies','Dune carpet')):
    q=normal(before,a,b).rotation_difference(normal(H,a,b));o.rotation_euler=(q.to_matrix()@o.rotation_euler.to_matrix()).to_euler()
data.batch_remove(out);[data.meshes.remove(m) for m in list(data.meshes) if m.users==0 and m.name.startswith(('The stitch','Regatta','Reef runner','Salt Rush • departure'))]      # frees the old names for the new pieces
for o in list(sea.objects):
 if o.name.startswith('Channel float') and not sp.keep('Channel float',*o.location.xy):data.objects.remove(o,do_unlink=True)
for o in hardware.objects:                                       # the lighthouse and the ring round its loot move with the hill
 if o.name.startswith('Sunbreak Light') and hypot(o.location.x-77,o.location.y+55)<3:o.location=V((pp.LIGHT[0]+2,pp.LIGHT[1]-1,13.89))
 if o.data and o.data.name=='Cache':o.location=V((0,-17,0))
print('removed',gone,'re-seated',moved,round(time.time()-t0),'s',flush=True)
# ---- New pieces
ran.seed(41);DECK=pp.DECK;exec(compile(open('source/shapes.py',encoding='utf8').read(),'shapes.py','exec'),dict(globals()));added={}
for n,c0,a,b,z,t,k,up in sp.new():
 me=kit.get(n) or data.meshes[n];o=obj(n,me,col[c0],(a,b,z),t,k);added[n.split(' ')[0]]=added.get(n.split(' ')[0],0)+1
 if up is not None:
  w=V(up);x0=Y.cross(w).normalized();o.rotation_euler=(Matrix((x0,w.cross(x0),w)).transposed()@Matrix.Rotation(t,3,'Z')).to_euler()
print('added',added,flush=True)
# ---- The new plants, one shared mesh each, with the map's own leaf material
import glob
have=set();leaf=data.materials['Canopy • wrapped light']
for f in glob.glob('../plants/*.blend'):
 with data.libraries.load(os.path.abspath(f)) as (a,b):b.meshes=[n for n in a.meshes if n.endswith('_LOD0') and n not in data.meshes]
 for me in b.meshes:
  have.add(me.name);assert 'Dye' in me.color_attributes,me.name
  me.materials.clear();me.materials.append(leaf)
count={};k=0
for c0 in (green,low):
 for o in c0.objects:
  n=sp.plant(o.data.name,k,'Agave_00_LOD0' in have and height(*o.location.xy)<3.2);k+=1
  if n:o.data=data.meshes[n];o.name=n[:-5];count[n.split('_')[0]]=count.get(n.split('_')[0],0)+1
print('plants',count,'triangles',sum(len(o.data.loops)-2*len(o.data.polygons) for c0 in (green,low) for o in c0.objects),flush=True)
# ---- Foam along the new waterline
ran.seed(913);b=Batch();land_=H>.0;edge=land_&~(np.roll(land_,1,0)&np.roll(land_,-1,0)&np.roll(land_,1,1)&np.roll(land_,-1,1));n=0
for j,i in zip(*np.where(edge)):
 if ran.random()<.3 or (abs(x[j,i]-1.5)<14 and y[j,i]>-64):continue
 for k in range(2):r=rand(.1,.36);b.ball((x[j,i]+rand(-.7,.7),y[j,i]+rand(-.7,.7),.045),(r*1.6,r,.27*r),pick(['e3ffff','aaffff','eeffff']),5,2)
for j in range(4200):
 a,v=rand(-362,372),rand(-154,434)
 if height(a,v)>-.35:continue
 l,w=rand(.6,7.4),rand(.03,.19);b.rows([[(a+l*t,v+.12*sin(6*t+j)+u*w*sin(pi*t),.059+.013*cos(5*t+j)) for u in (-1,1)] for t in np.linspace(0,1,6)],pick(['aeffff','80f3fd','ffffff','5cf8f8']))
b.save('foam',spray)
for name in ('Atoll • whitecaps','Reef breaks'):
 o=s.objects[name]
 if name.startswith('Atoll'):dead=o.data;o.data=kit.pop('foam');data.meshes.remove(dead);o.data.name=name
 else:                                                          # lines of foam that now lie on sand go
  import bmesh
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if height(*v.co.xy)>-.06],context='VERTS');bm.to_mesh(o.data);bm.free()
for o in sky.objects:                                           # one sea stack stood where a sandbank is now
 if hypot(o.location.x-296,o.location.y-24)<26:o.location.x+=22;o.location.y+=78
# ---- Markers
for o in s.objects:
 if o.name.startswith('Blowhole'):o.location.y=pp.GEYSER_Y
for n,(a,b,z) in pp.moved_loot.items():
 m0=s.objects[n];was=m0.location.copy()
 for o in list(hardware.objects)+list(mark.objects):
  if o.name.startswith(('Salvage','Cache')) and hypot(o.location.x-was.x,o.location.y-was.y)<.3:o.location=V((a,b,z+o.location.z-was.z+.82))
 m0.location=(a,b,z+.82);print('loot',m0['display_name'],tuple(round(q,1) for q in was),'->',(a,b,round(z+.82,1)))
moves=[]
def shift(o,dz=0,dy=0):
 if abs(dz)>.02 or dy:moves.append((o.name,round(dy,2),round(dz,2)))
 o.location.z+=dz;o.location.y+=dy
for o in game.objects:
 a,b,z=o.location
 if o.name in pp.moved_loot or o.name=='Loot_10':continue
 if not o.name.startswith(('Loot_','Recovery_','Launch_','Spawn_','Attack_','Garage_','Player','Tower')):continue
 g0=at(before,a,b);dz=height(a,b)-g0
 if o.name.startswith(('Loot_','Tower')) and abs(z-g0)>1.2:dz=0                     # up on a roof or in the air
 if abs(dz)>.004:
  shift(o,dz)
  if o.name.startswith('Loot_'):
   for q in list(hardware.objects)+list(mark.objects):
    if q.name.startswith(('Salvage','Cache')) and hypot(q.location.x-a,q.location.y-b)<.3:q.location.z+=dz
for i,(q,p) in enumerate(zip(lines,old_lines),1):
 o=s.objects['SurferPath_%02d'%i];o.data.splines[0].points.foreach_set('co',np.c_[q,np.ones(len(q))].astype('f').ravel());o['length_m']=float(distance(q));print('path',i,'length',round(distance(q),2),'largest change',round(float(abs(q-p).max()),2))
def recovery(a,b,ang):
 k=1+max(int(o.name[-2:]) for o in game.objects if o.name.startswith('Recovery_'));o=obj('Recovery_%02d'%k,None,game,here(a,b,.25),radians(ang)-pi/2);o.empty_display_type='ARROWS';o.empty_display_size=1.4
for (sx,sy,ang,dx,dy),q in zip(ships,lines):recovery(q[0,0]+dx*pp.BANK_AT,q[0,1]+dy*pp.BANK_AT,degrees(atan2(-dy,-dx)))
recovery(147,179,180);recovery(-90,78,180)
print('markers moved (name, north, up)',moves)
# ---- What is solid, written on every piece as well as in the README
for c0 in (cliff,green,hardware,mark):
 for o in c0.objects:
  n=o.data.name if o.type=='MESH' else '';o['solid']=int(n.startswith(('Tuff','Palm','Citrus','Town house','Roof','Beach-ball','Reef runner • landing','The stitch','Salt Rush','LOCK','Derby','Sunbreak Light','Wind pump')))
layout=json.load(open('work/layout.json')) if os.path.exists('work/layout.json') else {}
layout.update(lines=[q.tolist() for q in lines],plots=[list(map(float,p[:4])) for p in sites],sites=[list(map(float,p)) for p in sites],gate=[198,146,3.03],loot=[[o['display_name'],o.location.x,o.location.y,o.location.z-.82] for o in sorted((o for o in game.objects if o.name.startswith('Loot_')),key=lambda o:o.name)],
 groups=[dict(name=g.name,kind=g.kind,x=g.x,y=g.y,deg=g.deg,level=h,squares=[j for j,q in enumerate(sites,1) if q[5]==i],outline=[g.world(*k) for k in g.corners()]) for i,(g,h) in enumerate(foundations,1)],kickers=pp.kickers,ships=[list(q) for q in ships],houses=pp.houses)
json.dump(layout,open('work/layout.json','w'),default=float)
# ---- Cameras: the driver's seat, the same spots on the old and the new map
exec(part('daylight','def view(','view('+"'tank'"))
import seats
for n,p,t,lens in seats.views(height):
 if n in data.objects:data.objects.remove(data.objects[n],do_unlink=True)
 view(n,p,t,lens)
bad=[o.name for c0 in (cliff,green,low,hardware,mark,sea) for o in c0.objects if o.type=='MESH' and o.data.name[-4:-3]=='.' and o.data.name[-3:].isdigit() and not o.data.name.startswith('Skerry')];assert not bad,bad
s.camera=data.objects['overview'];bpy.ops.outliner.orphans_purge(do_recursive=True)
data.libraries.write(os.path.abspath('work/play-kit.blend'),{o for o in data.objects if o.data and o.type=='MESH' and o.data.name in ('Town house 0','Town house 1','Town house 2','Roof bridge','Roof wedge 18','Roof wedge 18 low','Roof wedge 8','Beach-ball kicker','Reef runner • landing ship','Reef runner • sail and pennants','The stitch • causeway','Regatta pennants','Salt Rush • departure pier')},compress=True)
# The arrows of this sign were mirrored once and look backwards, so the game would only show a black board
for m in bpy.data.meshes:
 if m.name.split('.')[0]=='Bend 0':
  for f in m.polygons:
   if f.center.y<-.13 and f.normal.y>.5:f.flip()
  m.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('SAVE_AS','map-coast.blend')),compress=True)
print('objects',{c.name:len(c.objects) for c in s.collection.children},'seconds',round(time.time()-t0))
