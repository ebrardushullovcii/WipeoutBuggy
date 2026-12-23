# The leader's chest: our loot chest on its own 12 bones, with new clips, and lighter versions for a ride on somebody's back. chest.py -> leader-chest.blend + .glb
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read())
ART=os.path.dirname(ROOT);S=begin();S.render.fps=30;K=.60
with bpy.data.libraries.load(ART+'/weapons-and-items/items.blend') as (a,b):b.objects=[n for n in a.objects if n.startswith('LootBox')]
O={o.name:o for o in b.objects if o};collection('Leader chest');[COL.objects.link(o) for o in O.values()];rig=O['LootBox_Rig'];mesh,shades=O['LootBox_Mesh'],O['LootBox_Shades'];rig.location=(0,0,0);rig.parent=None
O['LootBox_Bubbles'].hide_render=True;O['LootBox_Bubbles'].hide_set(True)
for t in list(rig.animation_data.nla_tracks):t.mute=True
P=rig.pose.bones
for p in P:p.rotation_mode='QUATERNION'
def face(lid=5,look=(0,0),big=0,tongue=0,curl=0,wag=0,shade=0,shy=(0,0,0),rt=0,sq=0,at=(0,0,0),turn_=(0,0,0),k=1):
 # lid in degrees, look: eyes sideways and up in degrees, tongue 0..1 out, shade 0..1 on the nose
 rest(rig);turn(rig,'lid',-lid,0,0)
 for e in('eye.L','eye.R'):turn(rig,e,lid*.93-look[1],0,look[0]);P[e].scale=(1+.22*big,)*3
 for n in('prize1','prize2','prize3'):P[n].scale=(.001,)*3
 t=max(0,tongue);P['tongue1'].scale=(.35+.65*t,max(.02,t),.6+.4*t) if t>.04 else (.001,)*3;turn(rig,'tongue1',0,0,wag*.5);turn(rig,'tongue2',70*(1-t)+curl,0,wag);turn(rig,'tongue3',95*(1-t)+curl*1.3,0,wag*1.4)
 P['shades'].scale=(max(.001,shade),)*3;shift(rig,'shades',shy);turn(rig,'shades',rt,0,0)
 P['root'].scale=(k*(1-sq*.5),k*(1+sq),k*(1-sq*.5));shift(rig,'root',at);turn(rig,'root',*turn_)
def ride(f):
 # on his back: sulks, rolls its eyes, puts out its tongue over his head, and looks innocent again
 t=f-1;a=tau*t/18;bob=.018*sin(2*a);rl=smoothstep(14,18,t)*(1-smoothstep(38,42,t));w=tau*(t-16)/22;tg=ease([(0,0),(46,0),(51,1),(68,1),(72,0),(90,0)],t);bl=sin(t*2.6)*tg
 lx,ly=(-16*rl*cos(w)*1.2,-6+rl*(26*sin(w)+6)) if rl>.01 else (ease([(0,0),(8,-20),(14,-16),(16,-19)],t) if t<16 else ease([(42,0),(46,0),(74,0),(76,22),(86,22),(90,0)],t),-6)
 face(5+3*sin(2*a)+34*tg+4*abs(bl)+(9 if 77<=t<=79 else 0),(lx,ly),.25*tg,tg*.80,-6*tg+7*bl,9*bl,0,sq=.03*sin(2*a+1),at=(0,0,bob),turn_=(0,1.6*sin(a),0))
def free(f):
 # pushes itself off his back, grows to its real size in the air, lands, laughs, and puts its shades on. Ends on the first frame of Loot_Idle
 t=f-1;u=min(1,max(0,(t-3)/21));k=K+(1-K)*smoothstep(3,20,t);x=lerp_(START,V((0,0,0)),smoothstep(3,24,t));h=(1-u)*START.z+1.75*4*u*(1-u) if t>3 else START.z
 sq=ease([(0,0),(3,-.26),(7,.24),(15,.05),(23,.22),(26,-.30),(31,.14),(35,-.06),(39,0),(70,0)],t);j=ease([(38,0),(42,.32),(46,0),(50,.22),(54,0),(70,0)],t) if t>38 else 0;lid=ease([(0,8),(4,60),(18,80),(26,20),(34,70),(50,66),(56,5+2*sin(0)),(70,5)],t);tg=ease([(0,0),(5,.9),(22,1),(27,.3),(34,1),(50,.9),(55,0),(70,0)],t)
 s_=smoothstep(52,55,t);d=ease([(52,1.25),(59,-.06),(62,.03),(65,0),(70,0)],t)
 face(lid+3*abs(sin(t*.9))*(28<t<50),(0,-6*(1-smoothstep(58,66,t))+22*(t<24)+20*(52<t<60)),.8*(t<50),tg,4*sin(t*1.1)*tg,10*sin(t*.8)*tg,s_,(0,0,d),-60*max(0,d),sq,(x.x,x.y,h+j),(360*smoothstep(4,23,t)*-1,0,8*sin(t*.7)*(26<t<54)),k)
START=V((0,-.38,1.60))
def lerp_(a,b,u):return a+(b-a)*u
clip(rig,'Chest_Ride',91,ride,1);clip(rig,'Chest_Free',71,free,1)
exec(open(SRC+'/lighter.py').read())
low=[]
for o,sh in((mesh,(.42,.15,.045,.014)),(shades,(1,.4,.15,.10))):
 for i,s_ in enumerate(sh):
  q=lighter(o,i,s_ if s_<1 else .999);q.name=q.data.name=('Chest' if o is mesh else 'Chest_Shades')+'_LOD%d'%i;low.append(q);print('RESULT',q.name,tris(q))
for o in(mesh,shades):o.hide_render=True;o.hide_set(True)
for q in low:q.hide_render=not q.name.endswith('LOD0');q.hide_set(q.hide_render)
for a_ in bpy.data.actions:a_.use_fake_user=True
bpy.context.scene.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/leader-chest.blend',compress=True)
for t in rig.animation_data.nla_tracks:t.mute=False
for q in bpy.data.objects:q.hide_set(False);q.select_set(q is rig or q in low)
bpy.ops.export_scene.gltf(filepath=ROOT+'/leader-chest.glb',export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_optimize_animation_size=False,export_image_format='AUTO');print('RESULT saved chest',[t.name for t in rig.animation_data.nla_tracks])
