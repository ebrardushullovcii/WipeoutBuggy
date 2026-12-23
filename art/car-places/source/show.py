# One car with six parts in the places the game would choose: show.py <car> <az> <el> <distance> part part ... -> ../work/scene_<car>.blend, then draft.py <car>
import os,json;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());import spots;from parts import NEW
from math import *
ART=os.path.dirname(ROOT);D=bpy.data;car=ARGS[0];az,el,dist=map(float,ARGS[1:4]);L=ARGS[4:];Q=spots.CARS[car];S=begin();P=json.load(open(ART+'/'+{'hero-buggy':'more-weapons/places.json','shopping-cart':'finds/cart-places.json'}.get(car,car+'/places.json')))['parts'];out=[]
_p={};exec(open(ART+'/more-weapons/source/place_list.py').read(),_p);FILE={n:f[:-6] for f,q in _p['FILES'].items() for n in q};FILE.update(NEW);FILE.update({'Coffin':'last-weapons/sunscreen-slick','Cat':'last-weapons/lightning-link','IroningBoard':'last-weapons/ghost-cars','BabySeat':'last-weapons/roof-tower'})
def solve(L,got=()):
 k=len(got)
 if k==len(L):return got
 for i,p in enumerate(P[L[k]]['places']):
  if not any('%s %d'%(L[j],got[j]+1) in p['blocked_by'] for j in range(k)):
   r=solve(L,got+(i,))
   if r is not None:return r
def bring(f,names=None,coll=None):
 with D.libraries.load(ART+'/'+f) as (a,b):
  if coll:b.collections=[c for c in a.collections if c==coll]
  else:b.objects=[n for n in a.objects if names is None or names(n)]
 if coll:c=b.collections[0];S.collection.children.link(c);o=list(c.all_objects)
 else:
  o=[x for x in b.objects if x]
  for x in o:
   if x.name not in S.collection.objects:S.collection.objects.link(x)
 bpy.context.view_layer.update();return o
def freeze(obs,M=I4):
 dg=bpy.context.evaluated_depsgraph_get()
 for o in obs:
  if o.type=='MESH':e=o.evaluated_get(dg);m=D.meshes.new_from_object(e);m.transform(M@e.matrix_world);out.append(m)
LOW='_LOD1'
def part(n,M,k):
 o=bring(FILE[n]+'.blend',lambda q:not q.startswith(('Spot_','CarSpots','Key','Rim','Fill')));names={x.name.split('.')[0]:x for x in o};root=names[_p['PARTS'].get(n,{}).get('root',n)];kids=[x for x in root.children_recursive if x.type=='MESH'];light=[x for x in kids if x.name.split('.')[0].endswith(LOW)]
 use=[x for x in kids if '_LOD' not in x.name and not any(q in x.name for q in('HitchArms','BumperArms','RoofArms','Beam'))]
 if n=='Coffin':use=[x for x in use if not x.name.startswith('Bottle_') or x.name.startswith('Bottle_5')];[setattr(names[q],'location',names[q].location+V((0,0,.496))) for q in('Count_Rig','Coffin_Base')]
 if n=='BabySeat':use=[x for x in use if not x.name.startswith('Baby_') or x.name.startswith('Baby_Riptide')]
 if n=='NightShift' or n=='Flamingo':use=[x for x in use if not any(q in x.name for q in('Head_2','Head_3'))]
 act=[x for x in(root,*root.children_recursive) if x.animation_data and x.animation_data.nla_tracks];idle=None
 for x in act:
  for t in x.animation_data.nla_tracks:
   if any(q in t.name for q in('Idle','Loop','Sulk','Suck','Read','Rock','Aim','Rest','Sniffle','Score','Groove')):idle=idle or t.name
 for x in act:
  for t in x.animation_data.nla_tracks:t.mute=t.name!=idle
 S.frame_set(10);bpy.context.view_layer.update()
 for off in((-.235,.235) if n=='BabySeat' else (0,)):freeze(use,M@T((off*k,0,0))@Matrix.Scale(k,4)@root.matrix_world.inverted())
 if n=='Ant_L':r2=names['Ant_R'];freeze([x for x in r2.children_recursive if x.type=='MESH' and 'Beam' not in x.name],Matrix.Translation((-2*M.translation.x,0,0))@M@Matrix.Scale(k,4)@r2.matrix_world.inverted())
 for x in o:x.hide_render=True;x.hide_viewport=True
G=solve(L);assert G is not None,'no place';k=Q['size'];need=set()
for n,i in zip(L,G):
 p=P[n]['places'][i];need|=set(p.get('needs',()));print('RESULT',car,n,'->',p['name'],p['at'],p['turn_z'])
 if n=='SawFish':[part(n,T(h['at'],(0,0,h['turn_z'])),k) for h in P[n]['each']]
 else:part(n,T(p['at'],(0,0,p['turn_z'])),k)
C={'hero-buggy':(0,0,0),'monster-truck':(0,.16,.90),'ice-cream-truck':(0,.42,.22),'tow-truck':(0,-.10,.32),'shopping-cart':(0,.10,.62)}
if car=='hero-buggy':freeze([x for x in bring('hero-buggy/buggy.blend',coll='HERO BUGGY')])
elif car=='shopping-cart':freeze([x for x in bring('finds/shopping-cart.blend',lambda n:'LOD' not in n and n not in('Bricks',)) if not x.name.startswith('Rack_') or x.name in need])
elif car=='motorcycle':
 freeze([x for x in bring('motorcycle/motorcycle.blend')]);freeze([x for x in bring('car-places/motorcycle-racks.blend') if x.name in need])
else:freeze([x for x in bring('%s/%s.blend'%(car,car)) if not x.name.startswith(('QL','PROJ')) and 'LOD' not in x.name and not x.hide_render])
o=bring('drivers/nana-nitro/nana-nitro.blend');rig=next(x for x in o if x.type=='ARMATURE')
with D.libraries.load(ART+('/motorcycle/riding-actions.blend' if car=='motorcycle' else '/drivers/nana-nitro/nana-nitro.blend')) as (a,b):b.actions=[n for n in a.actions if n==('Nana_Ride' if car=='motorcycle' else next(q for q in a.actions if 'Seated' in q))] if car!='motorcycle' else ['Nana_Ride']
rig.animation_data.use_nla=False;rig.animation_data.action=b.actions[0];rig.animation_data.action_slot=b.actions[0].slots[0];S.frame_set(1);bpy.context.view_layer.update();freeze(o,Matrix.Translation(C.get(car,(0,0,0))))
for x in list(D.objects):x.hide_render=True
collection('show');studio()
for m in out:COL.objects.link(D.objects.new('v',m))
g=D.meshes.new('floor');g.from_pydata([(-200,-200,0),(200,-200,0),(200,200,0),(-200,200,0)],[],[(0,1,2,3)]);m=D.materials.new('sand');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.62,.42,.24,1);g.materials.append(m);COL.objects.link(D.objects.new('floor',g))
a,e=radians(180-az),radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c=D.cameras.new('c');q=D.objects.new('c',c);COL.objects.link(q);S.camera=q;c.lens=50;c.clip_end=500;q.location=V((0,.3,float({'motorcycle':1.0}.get(car,1.6))))+d*dist;q.rotation_euler=d.to_track_quat('Z','Y').to_euler();S.render.resolution_x=900;S.render.resolution_y=675;bpy.ops.wm.save_as_mainfile(filepath=WORK+'/scene_%s.blend'%car,compress=False)
