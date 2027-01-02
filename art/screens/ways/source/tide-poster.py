# The postcard of Tower Defense on the page "Where to?": an island from above, surfers on its winding road, towers beside it, and the tank at the end who has seen them.
# Reads the art folders, writes only to OUT. PCT=40 SPP=24 OUT=/tmp/tide.png python3 art/screens/ways/source/tide-poster.py   (or blender -b -P). About five minutes on four cores at PCT=100.
import bpy,os,random
import numpy as np
from math import *
from mathutils import Vector as V,Matrix,Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
ROOT=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../weapons-and-items');I4=Matrix.Identity(4);Z=V((0,0,1))
def T(p=(0,0,0),r=(0,0,0),s=1):return Matrix.Translation(V(p))@Euler([radians(a) for a in r]).to_matrix().to_4x4()@Matrix.Scale(s,4)
class B:pass
w=open(ROOT+'/source/stage.py').read();exec(w[:w.index('def setup')]);exec(w[w.index('def world_turn'):w.index('# ---- render-only')])
mp=load(ART+'/map-coast/map-coast.blend',materials=lambda n:n in('Pigment • trail dust','Lagoon • ripples'),worlds=lambda n:n=='Trades',objects=lambda n:n=='Sea breeze')
SOIL,WET=[next(m for m in mp.materials if k in m.name) for k in('trail','Lagoon')];S.world=mp.worlds[0]
for o in mp.objects:S.collection.objects.link(o)
KIT={o.name.split('.')[0]:o.data for o in load(ART+'/map-coast/kit.blend',objects=lambda n:True).objects}
# ---- the road, smoothed through its corners. The tank stands at its end
PTS=[(-46,-15),(-22,-15.5),(-4,-15),(9,-15),(14.5,-11),(14,-5.4),(7,-3.6),(-5,-3.9),(-12.5,-1.6),(-14,4.6),(-9,8.4),(0,9.6),(3,13)]
def smooth(P,k=9):
 o=[]
 for i in range(len(P)-1):
  a,b,c,d=[V(P[max(0,min(len(P)-1,i+j))]) for j in(-1,0,1,2)]
  for j in range(k):t=j/k;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return o+[V(P[-1])]
WAY=smooth(PTS);LEN=[0]
for a,b in zip(WAY,WAY[1:]):LEN.append(LEN[-1]+(b-a).length)
def along(s):
 i=max(0,min(len(WAY)-2,int(np.searchsorted(LEN,s))-1));t=(s-LEN[i])/(LEN[i+1]-LEN[i]);d=(WAY[i+1]-WAY[i]).normalized();return WAY[i].lerp(WAY[i+1],t),d
def road(x,y):
 x,y=np.asarray(x,float),np.asarray(y,float);o=np.full(x.shape,1e9)
 for a,b in zip(WAY,WAY[1:]):
  d=b-a;t=np.clip(((x-a.x)*d.x+(y-a.y)*d.y)/d.length_squared,0,1);o=np.minimum(o,np.hypot(x-a.x-t*d.x,y-a.y-t*d.y))
 return o
W=2.9;TANK=(4.5,18);TOWERS=[('lighthouse-tower',-6.5,-9.4,.62,20),('whirlpool-tower',4.5,-9.3,.66,-15),('shirt-tower',-18,-8.6,.6,25),('lightning-tower',-3.6,2.9,.62,10),('hermit-crab-tower',20,-7.5,.6,-30),('lifeguard-tower',18.5,3.5,.6,-30),('signpost-tower',-20,5.5,.6,35)]
spots=[(x,y,2.6) for _,x,y,_,_ in TOWERS]+[(*TANK,8)]
def near(x,y):
 o=np.full(np.shape(x),1e9)
 for a,b,r in spots:o=np.minimum(o,np.hypot(x-a,y-b)-r)
 return o
def shore(x,y):return np.hypot(x*.80,(y-1)*1.0)+2.4*nz(x,y,.018,4)+1.0*nz(x,y,.05,7)
def hgt(x,y):
 x,y=np.asarray(x,float),np.asarray(y,float);k=sst(W+.8,W+5,road(x,y))*sst(0,4,near(x,y))
 return k*(1.5+1.5*nz(x,y,.03,3)+.5*nz(x,y,.08,9))+.05*nz(x,y,.3,1)-9*sst(25.5,32,np.where(x<-20,np.minimum(shore(x,y),20+.4*abs(y+15)+np.maximum(0,abs(y+15)-7)*2),shore(x,y)))
def Hh(x,y):return float(hgt(np.array([x]),np.array([y]))[0])
n=int(os.getenv('GRID','420'));g=np.linspace(-62,62,n);x,y=np.meshgrid(g,g);h=hgt(x,y);M_,N_,Q=nz(x,y,.03,1),nz(x,y,.13,5),nz(x,y,.45,8);mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]
gr=mix(hexc('58a938'),hexc('bcd844'),sst(-.6,.8,M_+.4*N_+.2*Q));gr=mix(gr,hexc('2b8c5a'),.6*sst(.2,.9,nz(x,y,.05,33)));tr=mix(hexc('dc9350'),hexc('ffcf86'),sst(-.7,.6,M_+.6*N_))
d=np.minimum(road(x,y)-W,np.hypot(x-TANK[0],y-TANK[1])-7.4)+.35*N_+.22*Q;C=mix(gr,tr,sst(.5,-.3,d));C=mix(C,hexc('9a6632'),.45*sst(.7,.1,abs(d-.15)));ru=abs(abs(road(x,y)+.1*N_)-.95);C=mix(C,hexc('a8683c'),.35*sst(.3,.06,ru));C=mix(C,hexc('ffe3a0'),sst(-.5,-1.8,h))
me=bpy.data.meshes.new('Island');i=np.arange(n*n).reshape(n,n)[:-1,:-1];me.from_pydata(np.stack([x,y,h],2).reshape(-1,3).tolist(),[],np.stack([i,i+1,i+n+1,i+n],2).reshape(-1,4).tolist());me.materials.append(SOIL)
a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');q=np.ones((n*n,4),np.float32);q[:,:3]=C.reshape(-1,3);a.data.foreach_set('color',q.ravel());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));S.collection.objects.link(bpy.data.objects.new('Island',me))
me=bpy.data.meshes.new('Sea');k=900;me.from_pydata([(-k,-k,-3.2),(k,-k,-3.2),(k,k,-3.2),(-k,k,-3.2)],[],[(0,1,2,3)]);me.materials.append(WET);a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT')
for z in a.data:z.color=(*hexc('0a8fc4'),1)
S.collection.objects.link(bpy.data.objects.new('Sea',me))
def put(n,x,y,s=1,z=0,rot=None):
 o=bpy.data.objects.new(n,KIT[n]);S.collection.objects.link(o);o.location=(x,y,Hh(x,y)+z);o.scale=(s,)*3;o.rotation_euler.z=U_(0,tau) if rot is None else rot;return o
# ---- the tank and the towers
def whole(path,names,M):
 with bpy.data.libraries.load(path) as (a,b):b.collections=[c for c in a.collections if names(c)]
 for c in b.collections:
  for o in list(c.all_objects):
   if '_LOD' in o.name or '_FX_' in o.name or o.name.startswith(('X_','UCX')):c.objects.unlink(o) if o.name in c.objects else None
  e=bpy.data.objects.new(c.name,None);S.collection.objects.link(e);e.instance_type='COLLECTION';e.instance_collection=c;e.matrix_world=M
whole(ART+'/water-tank/water-tank.blend',lambda c:c[:4] in('HT 0','HT 1','HT 2','HT 3'),T((*TANK,Hh(*TANK)),(0,0,-8),float(os.getenv('TANK','.5'))))
base=load(ART+'/tower-bases/tower-bases.blend',objects=lambda n:n=='Tower Base Coast').objects[0].data
for name,a,b,s,r in TOWERS:
 whole(ART+'/%s/%s.blend'%(name,name),lambda c:c=='Base tower',T((a,b,Hh(a,b)+.35),(0,0,r),s));inst(base,T((a,b,Hh(a,b)),(0,0,r),s),'Base')
# ---- the crowd: one after the other, two or three beside each other, closer together towards the front
fetch_surfers((1,5,9,13,17),(1,8,15,22));end=LEN[-1]-5
s=15;k=0
while s<end:
 p,d=along(s);side=V((-d.y,d.x));m=ran.choice((1,2,2,3));big=k%9==5
 for j in range(1 if big else m):
  c=p+side*((j-(m-1)/2)*1.55+U_(-.25,.25) if not big else 0)+d*U_(-.3,.3);actor(c.x,c.y,degrees(atan2(d.x,-d.y))+U_(-16,16),big,0,U_(1.4,1.55) if not big else 1.3)
 s+=U_(1.9,2.7)*(1.5 if big else 1);k+=1
# a few that the towers got already, with their boards
for p,r,sc in[((-.9,-13.5,4.4),(20,-35,10),1.9),((11.2,-9.5,7.2),(-25,50,-30),1.8),((-12.4,-12.5,6.0),(35,40,25),1.8)]:
 inst(RIDERS[4],T(p,r,sc));inst(DECK,T((p[0]+1.5,p[1]+.6,p[2]+.9),(r[1],r[2],r[0]),1.5*sc/1.4))
# ---- plants, out of the way of everything
q=0
for i in range(900):
 a,b=U_(-38,38),U_(-26,30);e=road(np.array([a]),np.array([b]))[0];f=near(np.array([a]),np.array([b]))[0];z=Hh(a,b)
 if z<-.6:continue
 if e>W+2.6 and f>1.6 and q<46 and not(abs(a-TANK[0])<9 and b<TANK[1]) and (b>4 or abs(a)>17) and i%3==0:put('Coconut • wind %d'%ran.randrange(5),a,b,U_(.55,.8),-.2);q+=1
 elif e>W+1.5 and f>.9 and i%4==1:put('Tuff %02d'%ran.randrange(8),a,b,U_(.5,1.1),-.3)
 elif e>W+.8 and f>.3 and i%4==2:put(ran.choice(['Heliconia %d'%ran.randrange(6),'Wax myrtle %d'%ran.randrange(4)]),a,b,U_(.7,1.1),-.1)
 elif e>W+.35 and f>-.2:put(ran.choice(['Sea oats %d'%ran.randrange(4),'Island poppies %d'%ran.randrange(7),'Island poppies %d'%ran.randrange(7)]),a,b,U_(.9,1.6),-.04)
# ---- light and camera
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.transparent_max_bounces=8;S.cycles.samples=int(os.getenv('SPP','24'))
S.render.resolution_x=1600;S.render.resolution_y=1000;S.render.resolution_percentage=int(os.getenv('PCT','40'));S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(os.getenv('EXP','-.1'))
c=bpy.data.cameras.new('Above');o=bpy.data.objects.new('Above',c);S.collection.objects.link(o);S.camera=o;c.lens=float(os.getenv('LENS','42'));c.clip_end=4000
P=V((float(os.getenv('CX','0')),float(os.getenv('CY','-50')),float(os.getenv('CZ','44'))));A=V((0,float(os.getenv('AY','4.6')),1));o.location=P;o.rotation_euler=(A-P).to_track_quat('-Z','Y').to_euler()
S.render.threads_mode='FIXED';S.render.threads=int(os.getenv('THREADS','4'));S.render.image_settings.file_format='PNG';S.render.filepath=os.getenv('OUT','/tmp/tide.png');bpy.ops.render.render(write_still=True)
