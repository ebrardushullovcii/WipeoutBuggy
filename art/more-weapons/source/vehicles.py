# Saw wheels, frost exhaust and laser headlights sit on parts every car has. This puts them on the buggy, the motorcycle and Cannonball and tests real
# triangles against the car, a seated driver and each other, with the front wheels steered and every wheel moved up and down. vehicles.py [measure]
import os,time;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
from mathutils.bvhtree import BVHTree
ART=os.path.dirname(ROOT);S=bpy.context.scene;D=bpy.data;T0=time.time()
Rz=lambda a,p:about(p,E3(0,0,a))
CARS={
 'buggy':dict(file='hero-buggy/buggy.blend',skip=('Shore',),wheels={'FL':((-1,-1.045,.493),'Wheel_FL'),'FR':((1,-1.045,.493),'Wheel_FR'),'RL':((-1,1.04,.569),'Wheel_RL'),'RR':((1,1.04,.569),'Wheel_RR')},steer=25,travel=(-.2,.2),lamps=(.493,.953),hub=(1.19,1.225),ants=((.493,-1.709,.953),1),driver=(0,0,0),pose='Seated',
  pipes=[((.56,1.835,.78),0),((-.56,1.835,.78),0)]),
 'motorcycle':dict(file='motorcycle/motorcycle.blend',skip=(),wheels={'FL':((-1,-.985,.41),'FrontWheel'),'FR':((1,-.985,.41),'FrontWheel'),'RL':((-1,.845,.495),'RearWheel'),'RR':((1,.845,.495),'RearWheel')},steer=0,travel=(0,0),lamps=None,hub=(.335,.42),fish=.70,snow=(.90,.05),ants=((.174,-1.045,1.093),.68),driver=(0,0,0),pose='Saddle',
  pipes=[((.467,1.284,.962),(18,0,-4.1)),((-.467,1.284,.962),(18,0,4.1))]),
 'cannonball':dict(file='monster-truck/monster-truck.blend',skip=(),wheels={'FL':((-1,-1.42,.93),'Wheel_FL'),'FR':((1,-1.42,.93),'Wheel_FR'),'RL':((-1,1.42,.93),'Wheel_RL'),'RR':((1,1.42,.93),'Wheel_RR')},steer=25,travel=(-.3,.3),lamps=(1.0,2.0),hub=(1.74,1.74),ants=((1.0,-2.685,2.0),1.25),driver=(0,.12,.90),pose='Seated',
  pipes=[((.56,2.60,1.41),0),((-.56,2.60,1.41),0)])}
def world(obs):
 dg=bpy.context.evaluated_depsgraph_get();v,f=[],[]
 for o in obs:
  if o.type!='MESH':continue
  e=o.evaluated_get(dg);m=e.to_mesh();k=len(v);v+=[e.matrix_world@p.co for p in m.vertices];f+=[[k+i for i in p.vertices] for p in m.polygons];e.to_mesh_clear()
 return v,f
def tree(vf,M=I4):return BVHTree.FromPolygons([M@p for p in vf[0]],vf[1]) if vf[1] else None
# the parts, swept through their clips, in their own space
PART={}
def sweep(file,root,step=4,skip=()):
 with D.libraries.load(ROOT+'/%s.blend'%file) as (a,b):b.objects=[n for n in a.objects]
 ob=[o for o in b.objects if o];[S.collection.objects.link(o) for o in ob];r=next(o for o in ob if o.name.split('.')[0]==root);bpy.context.view_layer.update();k_=[o for o in r.children_recursive if not any(q in o.name for q in skip)];V_,F_=[],[]
 for c in sorted({t.name for o in [r,*k_] if o.animation_data for t in o.animation_data.nla_tracks}) or ['']:
  play(c);n=max([int(t.strips[0].frame_end) for o in k_ if o.animation_data for t in o.animation_data.nla_tracks if t.name==c] or [1])
  for f in range(1,n+1,step):
   S.frame_set(f);bpy.context.view_layer.update();inv=r.matrix_world.inverted();v,g=world(k_);k=len(V_);V_+=[inv@p for p in v];F_+=[[k+i for i in x] for x in g]
 for o in ob:D.objects.remove(o)
 return V_,F_
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;D=bpy.data
if 'measure' not in ARGS:
 PART={'SawFish':sweep('saw-wheels','SawFish',3,('Stars',)),'Snowman':sweep('frost-exhaust','Snowman'),'Ant_L':sweep('laser-headlights','Ant_L'),'Ant_R':sweep('laser-headlights','Ant_R')}
 print('RESULT parts %.0f s'%(time.time()-T0))
for car,C in CARS.items():
 with D.libraries.load(ART+'/'+C['file']) as (a,b):b.objects=[n for n in a.objects]
 ob=[o for o in b.objects if o];[S.collection.objects.link(o) for o in ob];bpy.context.view_layer.update()
 me=[o for o in ob if o.type=='MESH' and not any(k in c.name for c in D.collections if o.name in c.objects for k in ('Shore','Studio')) and not o.name.startswith(('Backdrop','Beach','Islets','Palms','Sand','Sky','Tidal','Waves')) or o.name=='Beach pennant']
 whn={w for _,w in C['wheels'].values()};body={o.name:world([o]) for o in me if o.name not in whn};wh={o.name:world([o]) for o in me if o.name in whn};bt={n:tree(q) for n,q in body.items() if q[1]};allb=tree((sum((q[0] for q in body.values()),[]),[]))if 0 else None
 full=world(me);ft=tree(full);out={}
 # hubs: how far out is the face of the hub, and the widest thing next to it
 for k,((s,y,z),w) in C['wheels'].items():
  P=[]
  for dy,dz in((0,0),(.05,0),(-.05,0),(0,.05),(0,-.05),(.11,0),(-.11,0),(0,.11),(0,-.11)):h=ft.ray_cast(V((s*4,y+dy,z+dz)),V((-s,0,0)))[0];P.append(round(abs(h.x),3) if h else None)
  near=max(abs(p.x) for p in full[0] if p.x*s>0 and (p.yz-V((y,z))).length<.30);out[k]=(P,round(near,2))
 if 'measure' in ARGS:
  for k,q in out.items():print('RESULT',car,k,'hub face',q[0][0],'ring 5 cm',q[0][1:5],'ring 11 cm',q[0][5:],'widest within 30 cm',q[1])
  for o in ob:
   if o.type=='EMPTY' and ('amp' in o.name or 'xhaust' in o.name or 'Spot' in o.name):print('RESULT   empty',o.name,[round(x,3) for x in o.matrix_world.translation])
  mats={}
  for o in me:
   for p in o.data.polygons:
    m=o.data.materials[p.material_index].name if o.data.materials and p.material_index<len(o.data.materials) and o.data.materials[p.material_index] else '-'
    if any(k in m.lower() for k in('light','lamp','glow','daylight','lens')):q=o.matrix_world@p.center;mats.setdefault((o.name,m,q.x>0,q.y<0),[]).append(q)
  for k,q in mats.items():print('RESULT   lamp',car,k,len(q),[(round(min(p[i] for p in q),3),round(max(p[i] for p in q),3)) for i in range(3)])
  if C['lamps']:
   x,z=C['lamps']
   for s in(1,-1):print('RESULT   lamp face',car,s,[round(ft.ray_cast(V((s*x+dx,-6,z+dz)),V((0,1,0)))[0].y,3) for dx,dz in((0,0),(.15,0),(-.15,0),(0,.15),(0,.22),(0,-.15))])
  for (p,r) in C['pipes']:
   q=[v for v in full[0] if (v-V(p)).length<.30];print('RESULT   pipe',car,p,'points near',len(q),[(round(min(v[i] for v in q),2),round(max(v[i] for v in q),2)) for i in range(3)] if q else None)
 else:
  # a driver on the seat
  na=[]
  try:
   src=ART+('/motorcycle/riding-actions.blend' if car=='motorcycle' else '/drivers/nana-nitro/nana-nitro.blend')
   with D.libraries.load(ART+'/drivers/nana-nitro/nana-nitro.blend') as (a,b):b.objects=a.objects
   na=[o for o in b.objects if o];[S.collection.objects.link(o) for o in na]
   with D.libraries.load(src) as (a,b):b.actions=[n for n in a.actions if C['pose'] in n and 'Nana' in n or (n=='Seated')]
   r=next(o for o in na if o.type=='ARMATURE');ac=b.actions[0];r.animation_data.use_nla=False;r.animation_data.action=ac;r.animation_data.action_slot=ac.slots[0];S.frame_set(1);bpy.context.view_layer.update();w=world(na);dr=tree(w,Matrix.Translation(C['driver']))
  except Exception as e:dr=None;print('RESULT no driver on',car,e)
  # everything where it belongs
  AT={}
  for k,((s,y,z),w) in C['wheels'].items():AT['SawFish '+k]=('SawFish',T((s*C['hub'][k[0]=='R'],y,z),(0,0,0 if s>0 else 180),C.get('fish',1)),(s*0,y,z),w)
  for i,(p,r_) in enumerate(C['pipes']):AT['Snowman '+'LR'[i]]=('Snowman',T(p,r_ if isinstance(r_,tuple) else (0,0,r_))@T((0,C.get('snow',(1,0))[1],0),s=C.get('snow',(1,0))[0]),None,None)
  (x,y,z),k_=C['ants'];AT['Ant_L']=('Ant_L',T((x,y,z),s=k_),None,None);AT['Ant_R']=('Ant_R',T((-x,y,z),s=k_),None,None);bad=[];fix={}
  for n,(p,M,piv,w) in AT.items():
   poses=[I4]
   if piv and C['steer'] and n.split()[1][0]=='F':poses=[about(piv,E3(0,0,a),(0,0,h)) for a in(-C['steer'],0,C['steer']) for h in C['travel']]
   elif piv and C['travel'][1]:poses=[Matrix.Translation((0,0,h)) for h in(C['travel'][0],0,C['travel'][1])]
   hit_={}
   for Q in poses:
    t=tree(PART[p],Q@M)
    for q,b_ in bt.items():
     if q.startswith('Caliper') and w and w[-2:]==q[-2:]:continue
     c=len(t.overlap(b_));hit_[q]=max(hit_.get(q,0),c)
    for q,vf in wh.items():
     if q!=w:hit_[q]=max(hit_.get(q,0),len(t.overlap(tree(vf))))
    if dr:hit_['DRIVER']=max(hit_.get('DRIVER',0),len(t.overlap(dr)))
   fix[n]=[tree(PART[p],Q@M) for Q in poses];print('RESULT',car,n,{q:c for q,c in hit_.items() if c})
  N=list(fix);pr=[(a,b) for i,a in enumerate(N) for b in N[i+1:] if any(len(x.overlap(y)) for x in fix[a] for y in fix[b])];print('RESULT',car,'parts that touch each other',pr)
  if car=='cannonball':
   # and the other weapons on its own places, with the shapes places.py has saved
   import pickle,glob
   for e in [o for o in ob if o.type=='EMPTY' and o.name.startswith('Spot_') and o.name!='Spot_Driver']:
    n=e.name[5:];g=glob.glob(ROOT+'/work/sweeps/%s-*.pickle'%n.replace('_L','').replace('_R',''))
    if not g:continue
    vf=pickle.load(open(max(g,key=os.path.getmtime),'rb'));t=tree(([V(p) for p in vf[0]],vf[1]),e.matrix_world);h=[k for k in N if any(len(x.overlap(t)) for x in fix[k])];print('RESULT cannonball',n,'touches',h)
  for o in na:D.objects.remove(o)
 for o in ob:D.objects.remove(o)
print('RESULT done %.0f s'%(time.time()-T0))
