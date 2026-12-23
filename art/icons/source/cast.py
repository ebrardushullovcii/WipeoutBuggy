# Stickers of everyone who already exists as a model: enemies, bosses, drivers, motorcycle. Reads their files, never writes to them.
# ONLY="kite-surfer" PX=320 SPP=8 blender -b -t 3 -P cast.py      TRY="name|az|el|action|frame|l,b,r,t ..." tries other views
import os,json
exec(open(os.path.dirname(os.path.abspath(__file__))+'/common.py').read())
F={'kite-surfer':'more-enemies/kite-surfer','car-hunter':'more-enemies/car-hunter','crowd-carrier':'more-enemies/crowd-carrier','small-surfer':'more-enemies/small-surfer','surf-van':'bosses/surf-van','board-giant':'bosses/board-giant','big-tuna':'drivers/big-tuna/big-tuna','dj-coconut':'drivers/dj-coconut/dj-coconut','motorcycle':'motorcycle/motorcycle',
 'surfer':'surfers/surfer','tower-breaker':'surfers/tower-breaker','nana-nitro':'drivers/nana-nitro/nana-nitro','captain-crumbs':'drivers/captain-crumbs/captain-crumbs',
 'pinchy':'drivers/pinchy/pinchy','professor-puddle':'drivers/professor-puddle/professor-puddle','tina-torque':'drivers/tina-torque/tina-torque','lucky-lou':'drivers/lucky-lou/lucky-lou','monster-truck':'monster-truck/monster-truck'}
# view: azimuth, elevation, clip, frame, part of the picture to keep
SHOT={'kite-surfer':(14,-55,'Fly',20,None),'car-hunter':(10,6,'Run',2,(.15,.17,.9,1)),'crowd-carrier':(10,4,'Shuffle',4,(0,.34,1,1)),'small-surfer':(24,2,'Run',2,(0,.3,1,1)),'surf-van':(16,2,'Drive',6,None),'board-giant':(0,2,'Block_Loop',10,(0,.42,1,1)),
 'big-tuna':(8,2,'Seated',1,(0,.585,1,1)),'dj-coconut':(-6,2,'Seated',1,(0,.59,1,1)),'motorcycle':(38,10,None,1,None),
 'surfer':(-6,3,None,1,(.17,.625,.86,1)),'tower-breaker':(6,2,None,1,(.22,.63,.78,1)),'nana-nitro':(-4,2,'Garage',1,(.42,.565,.90,1)),'captain-crumbs':(10,2,'Garage',1,(0,.5,1,1)),
 'pinchy':(8,4,'Garage',1,(0,.36,1,1)),'professor-puddle':(10,2,'Seated',1,(0,.6,1,1)),'tina-torque':(10,2,'Seated',1,(.14,.62,1,1)),'lucky-lou':(6,2,'Garage',1,(0,.585,.94,1)),'monster-truck':(34,8,None,1,None)}
exec(open(HERE+'/worried.py').read())
def mouth():
 # The surfer's painted teeth touch his nose, which reads as a white band over the mouth. In memory only: heal the skin, paint the mouth lower with a lip line and clear skin above it.
 import numpy as np
 im=next(i for i in bpy.data.images if i.name.startswith('face0'));w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)[::-1].copy();C=a[...,:3];Y_,X_=np.mgrid[:h,:w].astype(np.float32)
 def blur(q,r):
  k=np.exp(-.5*(np.arange(-3*r,3*r+1)/r)**2);k/=k.sum()
  for ax in(0,1):q=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),ax,q)
  return q
 y0,y1,x0,x1=440,960,700,1310;P=C[y0:y1,x0:x1].copy();x,y=X_[y0:y1,x0:x1],Y_[y0:y1,x0:x1]
 u=(x-1010)/222;old=(abs(u)<1)&(y>572+62*(1-u*u)-30*np.clip(u,0,1)**2)&(y<600+246*(1-np.clip(abs(u),0,1)**2.2));keep=(~old).astype(np.float32)
 r=58;B_=np.stack([blur(P[...,k]*keep,r) for k in range(3)],2)/np.maximum(blur(keep,r),1e-4)[...,None];G=C[y0:y1,60:60+x1-x0];G=G-np.stack([blur(G[...,k],10) for k in range(3)],2);m=np.clip(blur(old.astype(np.float32),3)*1.0,0,1)[...,None];P=P*(1-m)+(B_+G)*m
 u=(x-1006)/176;q=np.sqrt(np.clip(1-u*u,0,1));top=742-44*u*u-10*u;low=top+118*q**1.15
 cov=lambda d:np.clip(d+.5,0,1)[...,None];ins=abs(u)<1;mix=lambda P,c,k:P*(1-k)+np.array([int(c[i:i+2],16)/255 for i in(0,2,4)],np.float32)*k
 d=np.where(ins,np.minimum(y-top,low-y),-9);P=mix(P,'a8402a',cov(np.where(ins,np.minimum(y-top+7*q**.5,low+11*q**.5-y),-9)));P=mix(P,'431424',cov(d))
 P=mix(P,'ff6d72',cov(np.minimum(d-6,34-np.hypot((x-990)/2.1,(y-(742+122))/1.0))));P=mix(P,'fff8e4',cov(np.minimum(np.minimum(d-9,top+9+30*q-y),(.90-abs(u))*176)));P=mix(P,'5a1c22',cov(np.minimum(np.minimum(d-9,top+10+30*q-y),(y-top-14)*.30-abs(x-1016))))
 C[y0:y1,x0:x1]=np.clip(P,0,1);im.pixels.foreach_set(a[::-1].ravel());im.update()
def fetch(n):
 with bpy.data.libraries.load(ART+'/'+F[n]+'.blend') as (a,b):
  b.objects=[o for o in a.objects if not o.endswith(('_LOD1','_LOD2')) and not (o[:3] in('SV_','BG_') and o[3]=='S' and o[4].isdigit() and '0' not in o.split('_')[1]) and 'Dizzy' not in o];names=list(a.actions);b.actions=list(names)
 for o in b.objects:bpy.context.scene.collection.objects.link(o)
 for o in b.objects:o.hide_render=o.hide_render or o.name.startswith('Riptide')
 if n=='surfer':mouth()
 return b.objects,dict(zip(names,b.actions))
begin();stage();jobs=[]
if os.getenv('TRY'):
 for i,t in enumerate(os.getenv('TRY').split()):n,az,el,act,fr,cr=t.split('|');jobs.append((n,os.getenv('TAG','try')+'-%02d'%i,(float(az),float(el),act if act!='-' else None,int(fr),tuple(map(float,cr.split(','))) if cr!='-' else None)))
else:jobs=[(n,n,SHOT[n]) for n in (os.getenv('ONLY') or ' '.join(F)).split()]
# WORRIED=1: every driver's worried face too. WORRIED=only: just those
if os.getenv('WORRIED'):jobs=[j for n,out,c in jobs for j in (([(n,out,c)] if os.getenv('WORRIED')!='only' else [])+([(n,out+'-worried',c)] if n in FEAR else []))]
last=None
for n,out,(az,el,act,fr,crop) in jobs:
 if n!=last:
  if last:
   for o in obs:bpy.data.objects.remove(o,do_unlink=True)
  obs,A=fetch(n);last=n
 for o in obs:
  if o.type=='ARMATURE' and act:o.animation_data_create();o.animation_data.use_nla=False;x=A[act];o.animation_data.action=x;o.animation_data.action_slot=x.slots[0]
 bpy.context.scene.frame_set(fr);M=[o for o in obs if o.type=='MESH' and not o.hide_render];P=points(M);X=worry(n,M,view(az,el)) if out.endswith('-worried') else None;snap(out,view(az,el),P,1.03 if crop else 1.16,crop,X and X[0])
 if X:X[1]();last=None if n!=last else last
