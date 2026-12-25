# Stickers of everyone who already exists as a model: enemies, bosses, drivers, motorcycle. Reads their files, never writes to them.
# ONLY="kite-surfer" PX=320 SPP=8 blender -b -t 3 -P cast.py      TRY="name|az|el|action|frame|l,b,r,t ..." tries other views
import os,json
exec(open(os.path.dirname(os.path.abspath(__file__))+'/common.py').read())
F={'kite-surfer':'more-enemies/kite-surfer','car-hunter':'more-enemies/car-hunter','crowd-carrier':'more-enemies/crowd-carrier','small-surfer':'more-enemies/small-surfer','surf-van':'bosses/surf-van','board-giant':'bosses/board-giant','big-tuna':'drivers/big-tuna/big-tuna','dj-coconut':'drivers/dj-coconut/dj-coconut','motorcycle':'motorcycle/motorcycle',
 'surfer':'surfers/surfer','tower-breaker':'surfers/tower-breaker','nana-nitro':'drivers/nana-nitro/nana-nitro','captain-crumbs':'drivers/captain-crumbs/captain-crumbs',
 'pinchy':'drivers/pinchy/pinchy','professor-puddle':'drivers/professor-puddle/professor-puddle','tina-torque':'drivers/tina-torque/tina-torque','lucky-lou':'drivers/lucky-lou/lucky-lou','sir-floats':'drivers/sir-floats/sir-floats','kevin-the-intern':'drivers/kevin-the-intern/kevin-the-intern','monster-truck':'monster-truck/monster-truck',
 'tow-truck':'tow-truck/tow-truck','ice-cream-truck':'ice-cream-truck/ice-cream-truck','kite-captain':'bosses/kite-captain','shark-rider':'bosses/shark-rider','surfer-king':'bosses/surfer-king/surfer-king',
 'brrnard':'drivers/brrnard/brrnard','scaredy-crow':'drivers/scaredy-crow/scaredy-crow','bella-forte':'drivers/bella-forte/bella-forte','captain-jetlag':'drivers/captain-jetlag/captain-jetlag','auntie-gravity':'drivers/auntie-gravity/auntie-gravity',
 'snow-cat':'snow-cat/snow-cat','popcorn-harvester':'popcorn-harvester/popcorn-harvester','runaway-piano':'runaway-piano/runaway-piano','lost-luggage':'lost-luggage/lost-luggage','flying-saucer':'flying-saucer/flying-saucer'}
# view: azimuth, elevation, clip, frame, part of the picture to keep
SHOT={'kite-surfer':(14,-55,'Fly',20,None),'car-hunter':(10,6,'Run',2,(.15,.17,.9,1)),'crowd-carrier':(10,4,'Shuffle',4,(0,.34,1,1)),'small-surfer':(24,2,'Run',2,(0,.3,1,1)),'surf-van':(16,2,'Drive',6,None),'board-giant':(0,2,'Block_Loop',10,(0,.42,1,1)),
 'big-tuna':(8,2,'Seated',1,(0,.585,1,1)),'dj-coconut':(-6,2,'Seated',1,(0,.59,1,1)),'motorcycle':(38,10,None,1,None),
 'surfer':(-6,3,None,1,(.17,.625,.86,1)),'tower-breaker':(6,2,None,1,(.22,.63,.78,1)),'nana-nitro':(-4,2,'Garage',1,(.42,.565,.90,1)),'captain-crumbs':(10,2,'Garage',1,(0,.5,1,1)),
 'pinchy':(8,4,'Garage',1,(0,.36,1,1)),'professor-puddle':(10,2,'Seated',1,(0,.6,1,1)),'tina-torque':(10,2,'Seated',1,(.14,.62,1,1)),'lucky-lou':(6,2,'Garage',1,(0,.585,.94,1)),'monster-truck':(34,8,None,1,None),
 'tow-truck':(38,10,None,1,None),'ice-cream-truck':(38,10,None,1,None),'kite-captain':(10,2,'Fly',1,(.26,.29,.69,.56)),'shark-rider':(16,4,'Swim',20,(0,.05,.8,1)),'surfer-king':(-4,2,'Ride',1,(0,.5,1,1)),
 'sir-floats':(6,2,'Garage',1,(0,.58,1,1)),'kevin-the-intern':(10,2,'Seated',1,(0,.6,1,1)),
 'brrnard':(8,2,'Garage',1,(0,.5,1,1)),'scaredy-crow':(8,2,'Garage',1,(.04,.53,1,1)),'bella-forte':(8,2,'Garage',1,(.17,.52,.97,1)),'captain-jetlag':(8,2,'Garage',1,(0,.5,1,1)),'auntie-gravity':(8,2,'Garage',1,(0,.5,1,1)),
 **{n:(38,10,None,1,None) for n in('snow-cat','popcorn-harvester','runaway-piano','lost-luggage','flying-saucer')},
 # wide stickers need a second one for small sizes: only the face
 'professor-puddle-small':(10,2,'Seated',1,(.55,.62,1,.95)),'lucky-lou-small':(6,2,'Garage',1,(.38,.6,.95,1)),'tina-torque-small':(10,2,'Seated',1,(.54,.63,1,1)),'sir-floats-small':(6,2,'Garage',1,(.42,.6,1,.97)),'kevin-the-intern-small':(6,2,'Garage',1,(.2,.6,.82,1)),
 'brrnard-small':(8,2,'Garage',1,(0,.6,1,1)),'scaredy-crow-small':(8,2,'Garage',1,(.12,.625,.95,.96)),'bella-forte-small':(8,2,'Garage',1,(.17,.62,.97,1)),'captain-jetlag-small':(8,2,'Garage',1,(0,.61,.92,1)),'auntie-gravity-small':(8,2,'Garage',1,(.08,.61,1,.9))}
base=lambda n:n.removesuffix('-small')
exec(open(HERE+'/worried.py').read())
def fetch(n):
 with bpy.data.libraries.load(ART+'/'+F[base(n)]+'.blend') as (a,b):
  b.objects=[o for o in a.objects if not o.endswith(('_LOD1','_LOD2')) and not (o[:3] in('SV_','BG_','KC_','SR_','KK_') and o[3]=='S' and o[4].isdigit() and '0' not in o.split('_')[1]) and 'Dizzy' not in o];names=list(a.actions);b.actions=list(names)
 for o in b.objects:bpy.context.scene.collection.objects.link(o)
 for o in b.objects:o.hide_render=o.hide_render or o.name.startswith('Riptide') or n=='surfer-king' and o.name.endswith(('_Wave','_Foam','_Board','_Carpet','_Plug'))   # only the king, his wave would hide his crown
 return b.objects,dict(zip(names,b.actions))
begin();stage();jobs=[]
if os.getenv('TRY'):
 for i,t in enumerate(os.getenv('TRY').split()):n,az,el,act,fr,cr=t.split('|');jobs.append((n,os.getenv('TAG','try')+'-%02d'%i,(float(az),float(el),act if act!='-' else None,int(fr),tuple(map(float,cr.split(','))) if cr!='-' else None)))
else:jobs=[(n,n,SHOT[n]) for n in (os.getenv('ONLY') or ' '.join(F)).split()]
# WORRIED=1: every driver's worried face too. WORRIED=only: just those
if os.getenv('WORRIED'):jobs=[j for n,out,c in jobs for j in (([(n,out,c)] if os.getenv('WORRIED')!='only' else [])+([(n,out+'-worried',c)] if base(n) in FEAR else []))]
last=None
for n,out,(az,el,act,fr,crop) in jobs:
 if base(n)!=last:
  if last:
   for o in obs:bpy.data.objects.remove(o,do_unlink=True)
  obs,A=fetch(n);last=base(n)
 for o in obs:
  if o.type=='ARMATURE' and act:o.animation_data_create();o.animation_data.use_nla=False;x=A.get(act) or next(v for k,v in A.items() if k.endswith('_'+act));o.animation_data.action=x;o.animation_data.action_slot=x.slots[0]
 bpy.context.scene.frame_set(fr);M=[o for o in obs if o.type=='MESH' and not o.hide_render];P=points(M);fear=worry(n,M,view(az,el)) if out.endswith('-worried') else None;snap(out,view(az,el),P,1.03 if crop else 1.16,crop,fear and fear[0])
 if fear:fear[1]();last=None if base(n)!=last else last
