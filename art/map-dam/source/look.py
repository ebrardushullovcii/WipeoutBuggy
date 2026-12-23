"""The finished look of the whole map, on a golden autumn morning.
blender -b work/base.blend --python-exit-code 1 -P source/look.py   writes map-dam.blend. Needs work/paint.npz from paint.py.
New pieces are only to look at. The solid shapes underneath stay as they are, so the car drives as tested."""
import bpy,json,os,sys,random as ran
import numpy as np
from math import *
from functools import lru_cache
from pathlib import Path
from mathutils import Vector as V,Matrix
s=bpy.context.scene;data=bpy.data;Z_=V((0,0,1));X=V((1,0,0));Y=V((0,1,0));kit={}
def part(start,end):t=Path('../map-coast/source/make.py').read_text(encoding='utf8');i=t.index(start);return t[i:t.index(end,i)]
Z=Z_;exec(part('@lru_cache','soil=shader'));exec(part('def obj','def blend('))          # the coast's enamel, batches and materials, so the import treats both maps alike
Plain=Batch
class Batch(Plain):
 """Unreal draws only the front of a face. Closed shapes are turned right side out, thin sheets get a back of their own."""
 def __init__(q,sheet='both'):Plain.__init__(q);q.sheet=sheet
 def add(q,v,f,c,sm=False):
  v=[V(p) for p in v];f=[tuple(k) for k in f];e={}
  for k in f:
   for a,b in zip(k,k[1:]+k[:1]):e[(a,b)]=e.get((a,b),0)+1
  if len(f)>3 and all(e.get((b,a))==n==1 for (a,b),n in e.items()):
   vol=sum(v[k[0]].dot(v[k[i]].cross(v[k[i+1]])) for k in f for i in range(1,len(k)-1));f=[k[::-1] for k in f] if vol<0 else f
  elif q.sheet=='both':
   n=len(v);c=[dye(x) for x in c] if isinstance(c,list) else [dye(c)]*n;v=v+v;c=c+c;f=f+[tuple(i+n for i in k[::-1]) for k in f]
  elif q.sheet=='up':
   f=[k if (v[k[1]]-v[k[0]]).cross(v[k[2]]-v[k[0]]).z>=0 else k[::-1] for k in f]
  Plain.add(q,v,f,c,sm)
plan=json.loads(Path('work/map.json').read_text());X0,X1,Y0,Y1=plan['extent'];H=np.load('work/map.npz')['z'];rng=ran.Random(8)
def ht(x,y):
 u=min(max(x-X0,0),X1-X0-1e-6);v=min(max(y-Y0,0),Y1-Y0-1e-6);i=int(u);j=int(v);a=u-i;b=v-j;return float((1-a)*((1-b)*H[j,i]+b*H[j+1,i])+a*((1-b)*H[j,i+1]+b*H[j+1,i+1]))
col={c.name[:2]:c for c in s.collection.children};wood_=col['06'];deco=col['07'];far=col['09'];cams=col['10']
concrete=shader('Concrete • wet',.35,.62,0,.03);enamel=shader('Dam enamel',.8,.36,0,.014);rusty=shader('Rusty steel',1.3,.58,0,.03);cloth=shader('Autumn leaves',0,.6,.10);planks=shader('Soaked timber',1.4,.55,0,.03);lamp=shader('Signal lamp',0,.3,3.);glossy=shader('Puddle ripples',.3,.06,0,.02)
def look(name,b,mat,c=wood_,pos=(0,0,0),ang=0):
 if not b.f:return None
 o=b.save(name,mat,c);o.location=pos;o.rotation_euler.z=ang;o['solid']=0;return o
hexmix=lambda a,b,t:rgb(a)*(1-t)+rgb(b)*t
# ================================================================ ground and light
g=data.objects['Dam • ground'].data;C=np.load('work/paint.npz')['rgb'].reshape(-1,3);a=np.ones((len(C),4),'f');a[:,:3]=C**2.2;g.color_attributes['Dye'].data.foreach_set('color',a.ravel());g.materials.clear();g.materials.append(shader('Autumn ground',.55,.72,0,.045))
for o in list(data.objects):
 n=o.name
 if n.startswith(('Rim','Far land','Duck •','Wheel of','Sandcastle')) and n.startswith(('Rim','Far land')):data.objects.remove(o)
# ================================================================ the dam: O is the middle of its circle, deg 0 is south, s is metres past the crest line, h above the ground
OX,OY,RAD=0.,260.,460.
def dam(v,s_,h=0.,deg=0.):
 """v metres along the dam from an angle, s across it. Height from the real ground."""
 t=radians(deg)+v/RAD;x=OX+(RAD+s_)*sin(t);y=OY-(RAD+s_)*cos(t);return V((x,y,ht(x,y)+h))
def wall_z(s_):return 44-.5*max(0,-s_-12)-.53*max(0,s_-12)
class N:                                                                # smooth random numbers along the wall, for streaks and stains
 def __init__(q,seed,step):r=np.random.default_rng(seed);q.v=r.uniform(0,1,4096);q.k=step
 def __call__(q,x):u=x/q.k;i=int(floor(u));f=u-i;f=f*f*(3-2*f);return q.v[i%4096]*(1-f)+q.v[(i+1)%4096]*f
streak,stain,tone=N(1,.55),N(2,3.1),N(3,8.)
def concrete_colour(v,s_,joint,z):
 """Blue-grey, a tint for every panel, dark water streaks under each joint, rust, and moss that climbs from the foot."""
 down=abs(s_);k=tone(floor(v/8)*13.7+floor((down)/6)*5.3);c=hexmix('9db1bb','c3d0d2',k);run=(down%6)/6
 w=max(0,streak(v+31*floor(down/6))-.52)*2.;c=c*(1-.62*w*(1-.55*run))+rgb('4e656f')*(.62*w*(1-.55*run))
 r=max(0,streak(v*.7+77)-.83)*4.5;c=c*(1-min(.75,r)*(1-run*.6))+rgb('bf6a35')*min(.75,r)*(1-run*.6)
 m=min(1,max(0,(34-z)/9+stain(v+3*down)*1.1-.75));c=c*(1-.8*m)+hexmix('4f9a3f','86b84a',stain(v*2+9))*.8*m
 if joint:c=c*.5+rgb('3f7a4a')*.12
 if s_<0:
  t=max(0,min(1,(24.6-z)/1.2));c=c*(1-.55*t)+rgb('2f8a80')*.55*t                                                       # it was wet up to here
 return c
def panels(name,d0,d1,s0,s1,skip=lambda v,s_:False):
 """Concrete slabs, 8 x 6 m, laid 9 cm over the ground with sunk joints between them."""
 R=RAD;v0,v1=radians(d0)*R,radians(d1)*R;us=[];ss=[]
 a=ceil(v0/8)*8
 while a+8<=v1:us+=[a+q for q in (0,.1,.24,1.3,2.4,3.5,4.6,5.7,6.8,7.76,7.9)];a+=8
 us.append(a);sg=1 if s1>0 else -1;q=abs(s0)
 while q+6<=abs(s1)+.01:ss+=[sg*(q+k) for k in (0,.1,.24,1.4,2.6,3.8,5.,5.76,5.9)];q+=6
 ss.append(sg*q);b=Batch('up');n=len(us);idx=[[None]*n for _ in ss]
 for j,s_ in enumerate(ss):
  for i,v in enumerate(us):
   jo=i%11 in (0,) or j%9 in (0,);ed=i%11 in (1,10) or j%9 in (1,8);p=dam(v,s_,0);p.z+=(.03 if jo else .09 if ed else .125)*max(.12,min(1,(wall_z(s_)+1.5-p.z)/.9)) if not opening(v,s_) else (.03 if jo else .09 if ed else .125);idx[j][i]=len(b.v);b.v.append(p);b.c.append(concrete_colour(v,s_,jo,p.z))
 for j in range(len(ss)-1):
  for i in range(n-1):
   if skip((us[i]+us[i+1])/2,(ss[j]+ss[j+1])/2):continue
   f=(idx[j][i],idx[j][i+1],idx[j+1][i+1],idx[j+1][i]);b.f.append(f if sg>0 else f[::-1]);b.sm.append(False)
 # keep what lies on the wall, drop what the hills cover
 bad={}
 for j in range(len(ss)):
  for i in range(n):q=b.v[idx[j][i]];k=(i//11,j//9);a0,a1=bad.get(k,(0,0));bad[k]=(a0+(q.z>wall_z(ss[j])+1.9 and not opening(us[i],ss[j])),a1+1)
 slab={idx[j][i]:(i//11,j//9) for j in range(len(ss)) for i in range(n)}
 b.f=[f for f in b.f if bad[slab[min(f)]][0]<.3*bad[slab[min(f)]][1]];b.sm=[False]*len(b.f);return look(name,b,concrete)
GATES=[-44,-20,20,44]
def opening(v,s_):return any(abs(v-radians(g)*RAD)<30.6-.0*abs(s_) for g in GATES)
D0,D1=-56,56
for g0 in GATES:
  for q0,q1 in ((14.2,44.3),(-14.2,-44.3)):panels('Dam opening %d • %s'%(g0,'back' if q0>0 else 'lake side'),g0-4.4,g0+4.4,q0,q1,lambda v,s_:not opening(v,s_))
panels('Dam skin • lake side',D0,D1,-14,-62,opening);panels('Dam skin • back',D0,D1,14,68,opening)
# ---- the road on the crest: big worn slabs, a dashed line, orange and white edges
b=Batch('up');v=radians(D0)*RAD
hump=lambda v:min(abs(v-radians(a)*RAD) for a in (-53,-34.5,-28.5,-11.5,11.5,28.5,34.5,53))<11
while v<radians(D1)*RAD:
 if not opening(v+1,0):
  k=int(floor(v/2))
  for j in range(6):
   a0,a1=-12+4*j,-8+4*j;c=hexmix('b4c0c2','d2d8d4',tone(k//4*9.1+j*3.3))*(1-.22*max(0,streak(v*1.3+j*40)-.4))
   if hump(v+1):c=rgb('f4b833') if (k+j//3)%2 else rgb('34414f')
   q=[dam(v+u,w,.10) for u,w in ((.05,a0+.04),(1.97,a0+.04),(1.97,a1-.04),(.05,a1-.04))];b.add(q,[(0,1,2,3)],c)
  for e in (-1,1):q=[dam(v+u,w,.13) for u,w in ((0,e*12-.45),(2,e*12-.45),(2,e*12+.45),(0,e*12+.45))];b.add(q,[(0,1,2,3)],'ff7a2f' if k%2 else 'f7f1e2')
  if k%4<2 and not hump(v+1):q=[dam(v+u,w,.14) for u,w in ((0,-.22),(2,-.22),(2,.22),(0,.22))];b.add(q,[(0,1,2,3)],'fff3d6')
 v+=2
look('Dam road • paint',b,concrete)
# ================================================================ letters, drawn by hand as strokes on a 4 x 6 grid
A={'0':['1 0 0 1 0 5 1 6 3 6 4 5 4 1 3 0 1 0','1 1.4 3 4.6'],'4':['3 0 3 6 0 2 4 2'],'5':['4 6 0 6 0 3.4 3 3.4 4 2.6 4 1 3 0 1 0 0 1'],'6':['4 5 3 6 1 6 0 5 0 1 1 0 3 0 4 1 4 2.4 3 3.2 0 3.2'],'7':['0 6 4 6 1.4 0'],'8':['1 3.1 0 4 0 5 1 6 3 6 4 5 4 4 3 3.1 1 3.1 0 2.2 0 1 1 0 3 0 4 1 4 2.2 3 3.1'],'9':['0 1 1 0 3 0 4 1 4 5 3 6 1 6 0 5 0 3.6 1 2.8 4 2.8'],'J':['3 6 3 1 2 0 1 0 0 1'],'Q':['1 0 0 1 0 5 1 6 3 6 4 5 4 1 3 0 1 0','2.4 1.6 4 -.4'],'X':['0 0 4 6','0 6 4 0'],'-':['.6 3 3.4 3'],'A':['0 0 0 4 1.4 6 2.6 6 4 4 4 0','0 2.4 4 2.4'],'B':['0 0 0 6 3 6 4 5 4 4 3 3.2 0 3.2','3 3.2 4 2.3 4 1 3 0 0 0'],'C':['4 5 3 6 1 6 0 5 0 1 1 0 3 0 4 1'],'D':['0 0 0 6 2.6 6 4 4.6 4 1.4 2.6 0 0 0'],'E':['4 0 0 0 0 6 4 6','0 3.1 3 3.1'],'F':['0 0 0 6 4 6','0 3.1 3 3.1'],'G':['4 5 3 6 1 6 0 5 0 1 1 0 3 0 4 1 4 2.8 2.4 2.8'],'H':['0 0 0 6','4 0 4 6','0 3 4 3'],'I':['2 0 2 6'],'K':['0 0 0 6','4 6 0 2.6','1.4 3.8 4 0'],'L':['0 6 0 0 4 0'],'M':['0 0 0 6 2 3 4 6 4 0'],'N':['0 0 0 6 4 0 4 6'],'O':['1 0 0 1 0 5 1 6 3 6 4 5 4 1 3 0 1 0'],'P':['0 0 0 6 3 6 4 5 4 3.8 3 2.8 0 2.8'],'R':['0 0 0 6 3 6 4 5 4 3.8 3 2.9 0 2.9','2 2.9 4 0'],'S':['4 5 3 6 1 6 0 5 0 4 1 3.2 3 2.8 4 2 4 1 3 0 1 0 0 1'],'T':['0 6 4 6','2 6 2 0'],'U':['0 6 0 1 1 0 3 0 4 1 4 6'],'V':['0 6 2 0 4 6'],'W':['0 6 .8 0 2 3.6 3.2 0 4 6'],'Y':['0 6 2 3 4 6','2 3 2 0'],'Z':['0 6 4 6 0 0 4 0'],':':['2 4.2 2 3.8','2 1.2 2 .8'],'1':['.8 4.8 2 6 2 0'],'2':['0 5 1 6 3 6 4 5 4 3.9 0 0 4 0'],'3':['0 5 1 6 3 6 4 5 4 4 3 3.1 1.6 3.1','3 3.1 4 2 4 1 3 0 1 0 0 1'],'!':['2 6 2 2','2 .5 2 0'],'.':['1.9 .5 1.9 0'],',':['2 .6 1.5 -.8'],'\'':['2 6 2 4.8'],'?':['0 5 1 6 3 6 4 5 4 4 2 2.8 2 1.8','2 .5 2 0']}
def words(b,text,place,size,c,thick=.95,centre=True,worn=0):
 """place(u, w) puts a point u to the right and w up, in metres. size is the height of a letter."""
 old=b.sheet;b.sheet='keep';k=size/6;x=-(len(text)*5.4-1.4)*k/2 if centre else 0
 for ch in text:
  assert ch==' ' or ch in A,'no letter for '+repr(ch)+' in '+text
  for line in A.get(ch,[]):
   q=list(map(float,line.split()));p=[(x+q[i]*k,q[i+1]*k) for i in range(0,len(q),2)]
   for (x0,y0),(x1,y1) in zip(p,p[1:]):
    l=hypot(x1-x0,y1-y0);dx,dy=(x1-x0)/l,(y1-y0)/l;t=thick*k/2;x0-=dx*t;y0-=dy*t;x1+=dx*t;y1+=dy*t;l+=2*t;n=max(1,ceil(l/max(.35*size/3,.9)))
    for i in range(n):
     f0,f1=i/n,(i+1)/n;u=[(x0+(x1-x0)*f-dy*t*e,y0+(y1-y0)*f+dx*t*e) for f,e in ((f0,-1),(f1,-1),(f1,1),(f0,1))]
     b.add([V(place(*z)) for z in u],[(0,1,2,3)],dye(c)*(1-worn*max(0,streak(u[0][0]*1.7+u[0][1])-.45)) if worn else c)
  x+=5.4*k
 b.sheet=old
b=Batch('keep')
# from the lake you read it from left to right, so u runs against the angle
def face_place(deg,s0,h=.2):return lambda u,w:dam(u,s0+w,h,deg)
def lakeside(deg,s0,h):return lambda u,w:dam(-u,s0+w,h,deg)
words(b,'NO SURFING',lakeside(-8.2,-32.5,.24),14.5,'fffaf0',1.35,worn=.12);words(b,'THIS MEANS YOU, KELVIN',lakeside(-8.2,-41.5,.24),6,'ff7a2f',1.25,worn=.1)
for deg,big,small in ((-32,'MIND THE FISH','THEY BITE BACK'),(9.6,'NO DIVING','NOT EVEN A LITTLE'),(32,'DAM NICE VIEW','PLEASE LOOK LEFT')):words(b,big,lakeside(deg,-32.5,.24),12,'fffaf0',1.3,worn=.12);words(b,small,lakeside(deg,-41.5,.24),6,'ff7a2f',1.25,worn=.1)
behind=lambda deg,s0,h=.24:(lambda u,w:dam(u,s0-w,h,deg))                  # the back of the dam, read from the valley
words(b,'WELCOME TO THE DAM',behind(-1,38),11,'fffaf0',1.3,worn=.12);words(b,'SURFERS: PLEASE LEAVE',behind(-1,47),6,'ff7a2f',1.25,worn=.1);words(b,'BEWARE OF FALLING CARS',behind(32,37),7.5,'fffaf0',1.3,worn=.12)
look('Dam letters • paint',b,concrete)
# ================================================================ sluice gate 2: a raised orange gate over the bridge
def steel(v,c='ff8430'):r=max(0,streak(v)-.7)*1.6;return rgb(c)*(1-r)+rgb('8f4527')*r
def sluice(deg,number,back_text):
 t=radians(deg);er=V((sin(t),-cos(t),0));et=V((cos(t),sin(t),0));o=V((OX,OY,0))+er*RAD;P=lambda v,s_,z:o+et*v+er*s_+V((0,0,z));M=Matrix((et,-er,V((0,0,1)))).transposed();b=Batch();r=Batch();c=Batch()   # v right when seen from behind; the front looks at the lake
 bow=lambda v,z:-15.6-1.5*(1-((z-61.5)/9)**2)
 vs=np.linspace(-23,23,47);zs=np.linspace(53,70,18)
 for back in (0,1):
  rows=[[P(v,bow(v,z)+(.55 if back else 0),z) for v in vs] for z in zs];cs=[steel(v*1.7+z*.05+7*back)*(.93+.14*tone(v*2+z)) if not (z<54.6) else (rgb('22303d') if int((v+z*1.2+60)//2.2)%2 else rgb('ffc93a')) for z in zs for v in vs];n=len(vs);f=[(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(len(zs)-1) for i in range(n-1)];b.add([p for w in rows for p in w],f if back else [q[::-1] for q in f],list(cs),True)
 for z in (53,57.2,61.5,65.8,70):b.box(P(0,bow(0,z)-.25,z),(47,1.1,.75),'f06a1c',M,.12)
 for v in range(-23,24,5):
  for z in (55.1,59.3,63.6,67.9):b.box(P(v+.4,bow(v,z)-.3,z),(.6,.8,3.6),'fb7a26',M,.1)
 for v in range(-22,23,2):
  for z in (57.2,61.5,65.8):b.ball(P(v,bow(v,z)-.85,z),.17,'ffb27a',6,3)
 for k in (-1,1):                                                       # posts, bolted to the deck, with braces
  b.box(P(k*13,-14.1,58),(1.5,1.5,30),'31566b',M,.2);b.box(P(k*13,-14.1,43.6),(3.2,2.6,2.2),'24404f',M,.2)
  for z0,z1,v0,v1 in ((46,53,13,20),(74,71,13,21)):b.pole(P(k*v0,-14.1,z0),P(k*v1,-14.8,z1),.42,'31566b')
  for z in (48,51):b.ball(P(k*13,-14.95,z),.22,'9fb7c0',6,3)
 b.box(P(0,-14.1,73.6),(50,3.2,2.6),'31566b',M,.3)
 for k in range(-24,25,4):b.box(P(k,-15.8,73.6),(.5,.3,2.6),'48788f',M,.08)
 for k in (-1,1):                                                       # winches, cables, beacons
  b.pole(P(k*17-2.4,-14.1,76.6),P(k*17+2.4,-14.1,76.6),1.5,'ffc93a',n=16);b.pole(P(k*17-2.7,-14.1,76.6),P(k*17-2.4,-14.1,76.6),2.,'24404f',n=16);b.pole(P(k*17+2.4,-14.1,76.6),P(k*17+2.7,-14.1,76.6),2.,'24404f',n=16)
  for e in (-1,1):b.pole(P(k*17+e*1.2,-15.4,76.4),P(k*17+e*1.2,-15.4,70),.13,'24303a',n=6)
  b.pole(P(k*24.4,-14.1,74.9),P(k*24.4,-14.1,76.2),.35,'24404f');c.ball(P(k*24.4,-14.1,76.6),.62,'ff4a2a',10,6)
 words(b,number,lambda u,w:P(-u,bow(0,58+w)-.75,57+w),9,'fff6e0',1.2)
 for z in (53.6,61.5,69.4):b.box(P(0,-14.75,z),(46.4,.5,.6),'f06a1c',M,.1)
 for v in range(-23,24,23):b.box(P(v*.985,-14.75,61.5),(.7,.5,16),'f06a1c',M,.1)
 for t_,z_ in zip(back_text,(65.1,59.7,54.3)):words(b,t_,lambda u,w:P(u,-14.36,z_+w),4.1,'fff6e0',1.2)
 for v in range(-26,27,4):r.box(P(v,0,43.1-.0009*v*v),(.7,25.4,.9),steel(v*3,'9c5a36'),M,.1)                             # rusty ribs under the deck
 for q in range(-24,25,3):                                             # striped edges of the deck
  for e in (-1,1):b.box(P(q,e*13.02,43.75+1.1*(1-(q/36)**2)),(2.96,.24,1.),'ff7a2f' if (q//3)%2 else 'f7f1e2',M,.04)
 look('Sluice gate %s • steel'%number,b,enamel);look('Sluice gate %s • ribs'%number,r,rusty);look('Sluice gate %s • beacons'%number,c,lamp);return P,M
for g_,n_,t_ in ((-44,'1',('PLEASE','KNOCK','FIRST')),(20,'3',('BACK','IN 5','YEARS')),(44,'4',('PULL','TO','OPEN'))):sluice(g_,n_,t_)
P,M=sluice(-20,'2',('SORRY,',"WE'RE",'OPEN'))
arch=lambda v:44+1.45*(1-(v/36.5)**2)-.35                              # the deck of the bridge, painted like the road
b=Batch('up')
for g_ in (-44,20,44,-20):
 t=radians(g_);er=V((sin(t),-cos(t),0));et=V((cos(t),sin(t),0));P=(lambda er,et:lambda v,q,z:V((OX,OY,0))+er*(RAD+q)+et*v+V((0,0,z)))(er,et)
 for i in range(-15,15):
  v=i*2.
  for j in range(6):b.add([P(v+u,w,arch(v+u)+.03) for u,w in ((.05,-11.9+4*j),(1.97,-11.9+4*j),(1.97,-8.1+4*j),(.05,-8.1+4*j))],[(0,1,2,3)],hexmix('b4c0c2','d2d8d4',tone(i//4*9.1+j*3.3))*(1-.25*max(0,streak(v*1.3+j*40)-.4)))
  if i%4<2:b.add([P(v+u,w,arch(v+u)+.06) for u,w in ((0,-.22),(2,-.22),(2,.22),(0,.22))],[(0,1,2,3)],'fff3d6')
look('Bridge road • paint',b,concrete);_P=P;P=lambda v,q,z:_P(v+15.5,q,z)
# ================================================================ the guard house, on brackets over the passage. Its guard has been asleep since 1974
b=Batch();c=Batch();h=Batch()
for i in range(10):b.box(P(-3.15+i*.7,16.6,46.4),(.69,5.2,4.4),'ff7a2f' if i%2 else 'fff1d8',M,.05)
b.box(P(0,16.6,44.),(8.6,6.8,.5),'31566b',M,.12)
for k in (-1,1):
 for v in (-3,3):b.pole(P(v,13.3,40.8),P(v,19,43.8),.28,'31566b')
b.rows([[P(v,q,z) for v,q in ((-4.4,13.2),(4.4,13.2),(4.4,20.),(-4.4,20.))] for z in (48.6,49.)],'1c8f88',False,True,True)
b.rows([[P(v*f,16.6+(q-16.6)*f,z) for v,q in ((-4.4,13.2),(4.4,13.2),(4.4,20.),(-4.4,20.))] for z,f in ((49.,1),(50.9,.18))],'23a79c',False,True,True)
for i in range(7):b.box(P(-3.6+i*1.2,13.05,49.05),(.62,.12,.5),'5fa044',M,.05)
b.pole(P(2.4,17.6,49.4),P(2.4,17.6,52.),.3,'8f4527');b.box(P(2.4,17.6,52.2),(1.,1.,.25),'8f4527',M,.04)
for e,q in ((-1,13.9),(1,19.3)):b.box(P(-.9,q,46.6),(3.4,.16,2.1),'fff6e0',M,.04);h.box(P(-.9,q+e*.08,46.6),(3.,.14,1.7),'2c5468',M,.03);b.box(P(-.9,q+e*.16,46.6),(.14,.1,1.7),'fff6e0',M,.02)
b.box(P(2.4,13.9,45.9),(1.5,.2,3.2),'1c8f88',M,.05);b.ball(P(1.95,13.72,45.9),.12,'ffc93a',6,4)
b.box(P(0,12.95,48.),(5.4,.16,1.1),'24404f',M,.05);words(b,'GUARD: ASLEEP',lambda u,w:P(-u,12.84,47.78+w),.44,'ffd35a',1.2);b.box(P(0,20.3,48.),(5.4,.16,1.1),'24404f',M,.05);words(b,'GUARD: ASLEEP',lambda u,w:P(u,20.41,47.78+w),.44,'ffd35a',1.2)
b.pole(P(-5.6,13.4,43.9),P(-5.6,13.4,46.2),.22,'24404f')
for i in range(8):b.pole(P(-5.6-i*.12,13.4+.0,46.2+i*.95),P(-5.6-(i+1)*.12,13.4,46.2+(i+1)*.95),.17,'ff4a3a' if i%2 else 'fff6e0')       # barrier, always up
b.pole(P(3.9,19.4,49.),P(3.9,19.4,54.),.09,'24404f');h.rows([[P(3.9+u,19.4+.25*sin(u*2.2),53.9-w) for u in np.linspace(0,2.8,8)] for w in (0,1.5)],['3ec6b4']*8+['ff7a2f']*8,True)
for f_ in (-1,1):b.box(P(f_*3.56,16.6,46.7),(.14,2.6,1.9),'fff6e0',M,.04);h.box(P(f_*3.64,16.6,46.7),(.1,2.2,1.5),'2c5468',M,.03);b.box(P(f_*3.7,16.6,45.6),(.6,2.8,.3),'1c8f88',M,.05)
for i in range(9):b.ball(P(rng.choice((-1,1))*3.8,16.6+(i-4)*.3,45.95),.24,rng.choice(['ff5a8a','ffcf2e','ff7a4a']),7,4)
words(b,'ZZZ',lambda u,w:P(5.3+u,19.4+.25*sin(u*2.2),52.75+w),.7,'24404f',1.2);words(b,'ZZZ',lambda u,w:P(5.3-u,19.43+.25*sin(u*2.2),52.75+w),.7,'24404f',1.2)
P=_P
look('Guard house',b,enamel);look('Guard house • flag',h,enamel)
exec(Path('source/look_town.py').read_text(encoding='utf8'))
exec(Path('source/look_shore.py').read_text(encoding='utf8'))
exec(Path('source/look_lake.py').read_text(encoding='utf8'))
exec(Path('source/look_air.py').read_text(encoding='utf8'))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.getenv('SAVE','map-dam.blend')).resolve()),compress=True)
print('MAP saved,',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH' and not o.hide_render),'faces')
