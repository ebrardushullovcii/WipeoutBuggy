# He on a car, beside the weapons the game would put there: on_car.py <name> <car> <Map> <az> <el> <distance> <places like 1,2,3, or auto> [weapon part ...] -> ../work/scene_<name>.blend, then draft.py <name>. TARGET=x,y,z and SIZE=1600x1000 change the view
import os,sys,json
SRC_=os.path.dirname(os.path.abspath(__file__));A_=sys.argv[sys.argv.index('--')+1:];NAME_,CAR_,MAP_=A_[:3];PLC=A_[6];sys.argv=[sys.argv[0],'--',CAR_]+A_[3:6]+A_[7:];__file__=os.path.normpath(SRC_+'/../../car-places/source/show.py');sys.path.insert(0,os.path.dirname(__file__))
t=open(__file__).read();a,_rest=t.split('for x in list(D.objects):x.hide_render=True',1);exec(a)
J=json.load(open(os.path.dirname(SRC_)+('/places.json' if os.path.exists(os.path.dirname(SRC_)+'/places.json') and not os.getenv('RAW') else '/work/ride_%s.json'%car)));J=J if 'places' in J else J['cars'][car]
if PLC=='auto':
 # what the game would do: up to four, each in the first free place
 on={'%s %d'%(a,b+1) for a,b in zip(L,G)};PLC=[]
 for p in J['places']:
  if not p.get('optional') and len(PLC)<4 and not on&set(p['blocked_by']) and not set(PLC)&set(p['not_with']):PLC.append(p['number'])
else:PLC=[int(x) for x in PLC.split(',') if x!='0']
o=bring('hitchhiker/hitchhiker-%s.blend'%MAP_.lower(),lambda n:n in('surfer-crowd','surfer-hitchhiker_LOD0'));arm=next(x for x in o if x.type=='ARMATURE');body=next(x for x in o if x.type=='MESH');body.hide_render=body.hide_viewport=False;need=set()
with D.libraries.load(ART+'/hitchhiker/hitchhiker-%s.blend'%MAP_.lower()) as (x_,y_):y_.actions=['Hitch_Ride_A','Hitch_Ride_B']
AC={x.name.split('.')[0]:x for x in y_.actions}
if not arm.animation_data:arm.animation_data_create()
for i,n in enumerate(PLC):
 p=J['places'][n-1];ac=AC[p['clip']];arm.animation_data.action=ac;arm.animation_data.action_slot=ac.slots[0];S.frame_set(5+7*i);bpy.context.view_layer.update();freeze([body],T(p['at'],(0,0,p['turn_z']))@Matrix.Scale(J['size'],4));need|=set(p.get('needs',[]))
 print('RESULT rider',n,p['clip'],p['at'],p['turn_z'])
if need:freeze([x for x in bring('car-places/motorcycle-racks.blend') if x.name.split('.')[0] in need])
if MAP_!='Coast':_rest=_rest.replace('(.62,.42,.24,1)','(.52,.17,.06,1)' if MAP_=='Desert' else '(.45,.47,.48,1)')
_rest=_rest.replace("WORK+'/scene_%s.blend'%car","'%s/../work/scene_%s.blend'"%(SRC_,NAME_))
_rest=_rest.replace('200,','900,').replace('clip_end=500','clip_end=2500')
if os.getenv('TARGET'):_rest=_rest.replace("V((0,.3,float({'motorcycle':1.0}.get(car,1.6))))","V((%s))"%os.environ['TARGET'])
if os.getenv('SIZE'):w,h=os.environ['SIZE'].split('x');_rest=_rest.replace('resolution_x=900','resolution_x=%s'%w).replace('resolution_y=675','resolution_y=%s'%h)
exec('for x in list(D.objects):x.hide_render=True'+_rest)
