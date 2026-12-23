"""Put the plain shapes into Blender (work/base.blend; look.py turns them into map-dam.blend), with the same 12 collections and 121 gameplay markers as the coast, plus the dam's own."""
import bpy,json,sys
import numpy as np
from math import *
from mathutils import Vector as V,Matrix
from pathlib import Path
sys.path.insert(0,str(Path('source').resolve()))
import parts
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='The giant dam • first drive';s.unit_settings.system='METRIC';db=bpy.data
plan=json.loads(Path('work/map.json').read_text(encoding='utf8'));X0,X1,Y0,Y1=plan['extent'];Z,C=(np.load('work/map.npz')[k] for k in ('z','rgb'))
def ht(x,y):
 u=min(max(x-X0,0),X1-X0-1e-6);v=min(max(y-Y0,0),Y1-Y0-1e-6);i=int(u);j=int(v);a=u-i;b=v-j
 return float((1-a)*((1-b)*Z[j,i]+b*Z[j+1,i])+a*((1-b)*Z[j,i+1]+b*Z[j+1,i+1]))
def here(x,y,h=0):return (x,y,ht(x,y)+h)
with db.libraries.load(str(Path('../map-coast/map-coast.blend').resolve())) as (a,b):
 names=sorted(n for n in a.collections if len(n)>5 and n[:2].isdigit() and n[2:5]==' | ');b.collections=[n for n in names if n.startswith('11 ')]
game=b.collections[0];assert len(names)==12,names
cols={}
for n in names:c=game if n==game.name else db.collections.new(n);s.collection.children.link(c);cols[int(n[:2])]=c
original=set(game.objects.keys());seen=set()
def marker(n,p,theta=pi/2,**fields):
 """An existing marker, or a new one the coast didn't have."""
 o=game.objects.get(n)
 if o is None:o=db.objects.new(n,None);o.empty_display_size=3;game.objects.link(o)
 seen.add(n);o.location=p;o.rotation_euler=(0,0,theta-pi/2)
 for k,v in fields.items():o[k]=v
 return o
def trace(n,q,**fields):
 if n not in game.objects:cu=db.curves.new(n,'CURVE');cu.dimensions='3D';game.objects.link(db.objects.new(n,cu))
 o=marker(n,(0,0,0),**fields);o.data.splines.clear();sp=o.data.splines.new('POLY');sp.points.add(len(q)-1);sp.points.foreach_set('co',np.c_[q,np.ones(len(q))].astype('f').ravel());return o
SOLID=('Lake house','Roof','Buoy kicker','Stranded barge','Dam bridge','Town fountain','Giant plug','Guard house','Gate leg','LOCK','Race post','Arch • gate')
def obj(n,me,c,p,ang=0):
 o=db.objects.new(n,me);cols[c].objects.link(o);o.location=p;o.rotation_euler.z=ang
 if c in (3,4,6,7) and me:o['solid']=int(n.startswith(SOLID))
 return o
def material(n,alpha=1,rough=.85):
 m=db.materials.new(n);m.use_nodes=True;nt=m.node_tree;v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Dye';b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Alpha'].default_value=alpha;nt.links.new(v.outputs[0],b.inputs['Base Color']);return m
mat=material('Dam • study');water=material('Lake • preview',.8,.08)
def mesh(n,p,f,color,c=6,pos=(0,0,0),angle=0,mt=None,smooth=False):
 m=db.meshes.new(n)
 if isinstance(f,np.ndarray):
  k=f.shape[1];m.vertices.add(len(p));m.vertices.foreach_set('co',np.asarray(p,'f').ravel());m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.astype('i').ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i'));m.polygons.foreach_set('use_smooth',np.full(len(f),smooth));m.update()
 else:m.from_pydata([tuple(map(float,q)) for q in p],[],f);m.update()
 m.materials.append(mt or mat);a=m.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');tint=np.ones((len(p),4),'f')
 tint[:,:3]=(np.array(list(bytes.fromhex(color)))/255 if isinstance(color,str) else np.asarray(color))**2.2;a.data.foreach_set('color',tint.ravel());return obj(n,m,c,pos,angle)
rgb=lambda c:np.array([list(bytes.fromhex(k)) for k in c])/255
def box(n,p,d,col,c=6,t=0):
 b=parts.Shape();b.box((0,0,0),d,col);v,f,k=b.data();return mesh(n,v,f,col,c,p,t)
def drum(n,p,r,h,col,c=6,m=12,taper=1):
 pts=[(cos(tau*i/m)*r*f,sin(tau*i/m)*r*f,k*h) for k,f in ((0,1),(1,taper)) for i in range(m)]
 return mesh(n,pts,[tuple(reversed(range(m))),tuple(range(m,2*m))]+[(k,(k+1)%m,(k+1)%m+m,k+m) for k in range(m)],col,c,p)
def ring(n,p,r,w,col,ang=0,tilt=0,c=7,m=20):
 pts=[];f=[]
 for i in range(m):
  for a,b in ((r-w,-w),(r+w,-w),(r+w,w),(r-w,w)):pts.append((a*cos(tau*i/m),b,a*sin(tau*i/m)))
  for k in range(4):f.append((4*i+k,4*i+(k+1)%4,4*((i+1)%m)+(k+1)%4,4*((i+1)%m)+k))
 o=mesh(n,pts,f,col,c,p);o.rotation_euler=(tilt,0,ang);return o
orange,gold,navy,mint,teal,cream,red='ef8a3c','ffbc31','17314a','32d4be','138995','ffe6c0','d9503a'
Y,X=np.mgrid[Y0:Y1+1,X0:X1+1];nx=Z.shape[1];idx=np.arange(Z.size).reshape(Z.shape)[:-1,:-1].ravel()
mesh('Dam • ground',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([idx,idx+1,idx+nx+1,idx+nx],1),C.reshape(-1,3),1,smooth=True)
for tag,x,y,w,d,t,h in plan['barriers']:
 base=31.4 if tag.startswith('LOCK') else 0;o=box(tag,(x,y,(base+h)/2),(w,d,h-base),{'Garage wall':navy,'Race post':teal,'LOCK • rising barrier':gold}[tag],12 if tag.startswith('Garage') else 6,radians(t))
 if tag.startswith('LOCK'):lock=o
x,y=plan['gate'];box('Arch • gate',(x,y,34.7),(3,27,1.4),teal)
shapes,put=parts.lay(plan);made={}
for n,x,y,z,t,up in put:
 if n not in made:p,f,c=shapes[n];o=mesh(n,p,f,rgb(c));made[n]=o.data
 else:o=obj(n,made[n],6,(0,0,0))
 o.location=(x,y,z);o.rotation_euler=Matrix(parts.matrix(t,up).tolist()).to_euler()
for x,y,g in parts.gate_legs(plan):                                    # posts of the raised sluice gates; the gate itself hangs above every car
 v,f,c=parts.foot(x,y,42.8,72);mesh('Gate leg',v,f,orange)
for n,v,f,c in parts.solids(plan):
 if n=='Guard house':mesh(n,v,f,cream)
box('Garage frame',(0,0,36),(21,28,2),navy,12);drum('Tank base',(0,0,37),11.8,18,teal,12,16);drum('Tank crown',(0,0,55),12,3,orange,12,16,.74)
for z in (38,52):drum('Tank band',(0,0,z),12,1.2,cream,12,16)
# ---- The coast's markers, moved to the dam
marker('Tank',(0,0,26))
for kind,y in zip(('Entry','Repair','Exit'),(-16,0,16)):marker('Garage_'+kind,here(0,y,.09))
trace('GarageLine',[here(0,v,.09) for v in range(-54,58)]);marker('PlayerStart',here(0,-44,.09))
x,y=plan['gate'];marker('RaceGate',here(x,y,.08),0,barrier=lock.name,level='race-redwater',arrival=1);marker('RaceTransfer',here(x-34,y,.08),0,arrival=1)
for i,q in enumerate(plan['roads'],1):
 q=np.array(q);d=q[4]-q[0];a,b,_=q[-1];marker('Spawn_%02d'%i,q[0],atan2(d[1],d[0]),from_wave=plan['from_wave'][i-1]);marker('Attack_%02d'%i,q[-1],atan2(-b,-a))
 trace('SurferPath_%02d'%i,q,display_name=plan['names'][i-1],length_m=float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum()));drum('Wayfinder • landing',q[0],7,.15,navy,7)
for j,(r,x,y,t,i) in enumerate(plan['sites'],1):
 h=ht(x,y);marker('TowerSquare_%02d'%j,(x,y,h+.15),t+pi/2,group=i,group_name='TowerGroup_%02d'%i if i else '',route=r,dry_from_wave=next(w for w,L in zip(plan['from_wave'],plan['levels']) if h>L))
 game.objects['TowerSquare_%02d'%j]['side_m']=8.
 box('Berth',(x,y,h+.086),(8,8,.14),mint if i else gold,6,t);box('Berth inset',(x,y,h+.16),(6.8,6.8,.016),teal if i else 'b86722',6,t)
for i,g in enumerate(plan['groups'],1):
 x,y,h=g['x'],g['y'],g['h'];t=radians(g['deg']);o=marker('TowerGroup_%02d'%i,(x,y,h+.16),t+pi/2,display_name=g['name']);assert o['squares']==','.join('%02d'%j for j,q in enumerate(plan['sites'],1) if q[-1]==i),(i,o['squares'])
 o['routes']=','.join(str(q[0]) for q in plan['sites'] if q[-1]==i)
 marker('GroupOutline_%02d'%i,o.location,t+pi/2);pts=[(a,b,0) for a,b in g['corners']];mesh('Foundation',pts,[tuple(range(len(pts)))],navy,6,(x,y,h+.045),t)
for i,(label,x,y,h) in enumerate(plan['loot'],1):marker('Loot_%02d'%i,(x,y,h),display_name=label);drum('Cache • loot',(x,y,h-.63),1.21,1.4,gold,7,6,.1);drum('Cache • base',(x,y,h-.78),1.8,.15,navy,7,12)
for tag,(x,y,q) in zip(('PearlKey','GullKey','NetLoft','SunLoft'),plan['lips']):marker('Launch_'+tag,here(x,y),radians(q))
for i,(x,y,t) in enumerate(plan['resets'],1):h=ht(x,y);marker('Recovery_%02d'%i,(x,y,h+.25),radians(t),dry_from_wave=next(w for w,L in zip(plan['from_wave'],plan['levels']) if h>L))
x,y,r,h,f=plan['plug'];tx,ty=plan['catch'];T=plan['flight_seconds']
o=drum('Blowhole • spring',(x,y,f+.1),4,.4,navy,7,16);o['trigger_radius_m']=4.;o['flight_seconds']=T;o['velocity_mps']=[(tx-x)/T,(ty-y)/T,(ht(tx,ty)-f)/T+9.81*T/2];drum('Spring • landing',here(tx,ty,.03),6,.12,mint,7)
assert original<=seen,original-seen
# ---- New: shrines, the secret, the lake and the finale
x,y=plan['duck'];marker('Shrine_GoldenDuck',here(x,y));drum('Duck • float',here(x,y),1.6,1.6,gold,7,12,.8);drum('Duck • float',here(x+1,y,1.6),.9,1.3,gold,7,10,.7)
x,y=plan['pond'];marker('Shrine_DuckPond',here(x,y),radius_m=9.);z=ht(x,y)-.5;m=db.materials.new('Pond ripples');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.05,.5,.6,1);mesh('Duck pond • float',[(10.8*cos(tau*i/28),10.8*sin(tau*i/28),0) for i in range(28)],[tuple(range(28))],teal,2,(x,y,z+.5),mt=m)
x,y=plan['wheel'];marker('Shrine_Wheel',here(x,y),radius_m=8.);f=[];pts=[(0,0,0)]+[(8*cos(tau*i/32),8*sin(tau*i/32),0) for i in range(32)]
for i in range(8):
 q=[0]+[1+(4*i+k)%32 for k in range(5)];mesh('Wheel of Misfortune • flag',[pts[k] for k in q],[tuple(range(6))],[orange,cream,teal,gold][i%4],7,here(x,y,.12))
x,y,r=plan['castle'];marker('Shrine_Sandcastle',here(x,y),radius_m=float(r))
for i in range(6):a=tau*i/6;drum('Sandcastle • flag',here(x+(r-1)*cos(a),y+(r-1)*sin(a)),1.1,2.4,'ffe0a0',7,10,.8)
x,y,g=plan['leap'];marker('Shrine_LeapOfShame',here(x,y),radians(g-90))
for i,(x,y,z,l) in enumerate(plan['hoops'],1):marker('Hoop_%02d'%i,(x,y,z),radians(g-90),radius_m=4.);ring('Hoop • flag',(x,y,z),4.,.3,'ff4fa0' if i%2 else cream,radians(g),radians(12*i-4))
x,y=plan['cartwheel'];marker('CartWheel_03',here(x,y,.6));ring('Cart wheel • flag',here(x,y,.9),.6,.12,navy)
for i,(w,L,h) in enumerate(zip(plan['from_wave'],plan['levels'],plan['wave_height']),1):marker('LakeStage_%02d'%i,(0,Y1,L),wave=w,water_level_m=L,king_wave_height_m=h)
q=plan['king'];trace('KingPath',q);x,y,r,f=plan['kingpool'];marker('KingEntrance',(x,y,5.),-pi/2,radius_m=float(r));trace('VictoryRide',plan['ride'])
def big_wave(stage):
 """The king's wave. Its face curves like a quarter pipe and curls over at the top. Its two arms reach round the lake."""
 H=plan['wave_height'][stage-1];top=max(plan['wave_height']);L=max(plan['levels'][stage-1],0.);n=260
 prof=[(-1.2,0),(-1.,.012),(-.8,.05),(-.6,.12),(-.42,.22),(-.28,.34),(-.17,.47),(-.1,.6),(-.08,.72),(-.12,.83),(-.2,.91),(-.31,.95),(-.41,.93),(-.47,.86),(-.44,.95),(-.34,1.03),(-.18,1.06),(0,1.03),(.25,.9),(.7,.5),(1.3,0)];pts=[];col=[]
 hue=lambda h:np.array(list(bytes.fromhex(h)))/255
 for i in range(n+1):
  x=-1000+2000*i/n;bend=(x/1000)**2*330;k=(1+.05*sin(x*.021)+.035*sin(x*.047+1))*(1-.45*(abs(x)/1000)**2)
  for j,(a,b) in enumerate(prof):
   pts.append((x,Y1+12+1.2*top+a*H-bend,b*H*k));t=min(1,b);c=hue('0b5f9e')*(1-t)+hue('35d0d8')*t
   if 1<j<11:c=c+(hue('9beee8')-c)*.35*max(0,sin(x*.16+b*5))**3                         # light streaks up the face
   col.append(hue('ffffff') if 11<=j<=17 or (j==10 and sin(x*.13)>.1) else hue('e8fbff') if j<2 else c)
 m=len(prof);f=np.array([(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n) for j in range(m-1)]);o=mesh('Ultimate wave',np.array(pts),f,np.array(col),9,(0,0,L-1),smooth=True);o.name='Ultimate wave %d'%stage;o['stage']=stage;return o
for k in range(1,6):big_wave(k).hide_render=k>1                       # the export takes the first one; the game stretches it
q=plan['king'][28];stand=[drum('King',(q[0],q[1],q[2]+2),4.6,10,'c8213f',10,14,.62),drum('King',(q[0],q[1],q[2]+11.5),3.1,3.4,'f0b48a',10,12,.9),drum('King',(q[0],q[1],q[2]+14.6),3.2,3.,gold,10,9,1.3),box('King',(q[0],q[1]-1,q[2]+1.2),(5,17,.8),gold,10)]
for i,o in enumerate(stand):o.name='King stand-in %d'%i;o['stage']=5         # 17 m wide and 18 m tall like the real one, only for pictures
stand[3].rotation_euler.x=radians(38)
for k,L in enumerate(plan['levels'][:4],1):
 o=mesh('Lake preview',[(-1100,Y0-300,0),(1100,Y0-300,0),(1100,1100,0),(-1100,1100,0)],[(0,1,2,3)],'2fb6cf',10,(0,0,L),mt=water);o.name='Lake preview %d'%k;o.hide_render=k>1
gx=np.r_[np.linspace(X0-900,X0,16),np.linspace(X0,X1,40)[1:-1],np.linspace(X1,X1+900,16)];gy=np.r_[np.linspace(Y0-900,Y0,16),np.linspace(Y0,Y1,40)[1:-1],np.linspace(Y1,Y1+500,12)];pts=[];col=[]
for y in gy:                                                           # land goes on past the edge of the map, only to look at
 for x in gx:
  out=max(X0-x,x-X1,Y0-y,y-Y1,0);e=ht(x,y);far=2. if y>Y1-30 and abs(x)<330 else 17.;t=min(1,out/160);pts.append((x,y,(e-.4)*(1-t)+(far+4*sin(x*.013)*sin(y*.017))*t if out else -30));col.append(np.array([.18,.56,.5]) if far<9 else np.array([.45,.70,.33]))
w=len(gx);f=np.array([(j*w+i,j*w+i+1,j*w+w+i+1,j*w+w+i) for j in range(len(gy)-1) for i in range(w-1) if not(X0-1e-6<=gx[i] and gx[i+1]<=X1+1e-6 and Y0-1e-6<=gy[j] and gy[j+1]<=Y1+1e-6)]);mesh('Far land',np.array(pts),f,np.array(col),9,smooth=True)
for j in range(46):                                                    # far hills left, right and behind the dam
 a=pi*1.02+j*pi*.96/45;x=cos(a)*(600+60*sin(j*2.1));y=60+sin(a)*(560+40*sin(j*3.3));drum('Rim',(x,y,-6),70+14*cos(3*j),58+24*sin(j*4),'4f9a4a' if j%2 else '6fb04f',9,9,.55)
Path('launch.json').write_text(json.dumps(dict(geyser_launch_mps=[round(float(v),4) for v in db.objects['Blowhole • spring']['velocity_mps']],water_level_m=plan['levels'][0],water_levels_m=plan['levels'],water_level_from_wave=plan['from_wave'],king_wave_height_m=plan['wave_height']),indent=1)+'\n')
exec(Path('source/seats.py').read_text(encoding='utf8'))
print('Markers',len(original),'from the coast,',len(seen-original),'new');bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path('work/base.blend').resolve()),compress=True)
