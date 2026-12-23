# Renders every icon from the models: 640 px transparent renders, then finish_icons.py trims, outlines and tiles them.
import os;D=os.path.dirname(os.path.abspath(__file__));exec(open(D+'/items.py').read());exec(open(D+'/effects.py').read())
begin();build_weapons(False);build_items(False);FXO=build_effects(False);exec(open(D+'/stage.py').read());O=bpy.data.objects
fetch_car();fetch_surfers((1,),(),True);s=S;s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','32'));s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.render.film_transparent=True;s.render.resolution_x=s.render.resolution_y=int(os.getenv('PX','640'));s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.12;s.world.use_nodes=True
q=s.world.node_tree.nodes['Background'];q.inputs[0].default_value=(.72,.85,1,1);q.inputs[1].default_value=.75
def sun(r,e,c,a):l=bpy.data.lights.new('L','SUN');l.energy=e;l.color=c;l.angle=a;o=bpy.data.objects.new('L',l);s.collection.objects.link(o);o.rotation_euler=[radians(x) for x in r]
sun((46,0,-34),4.0,(1,.94,.84),.25);sun((58,0,55),1.3,(.75,.88,1),.6);sun((-62,0,20),3.2,(.8,.95,1),.3)
for o in list(s.objects):
 if o.type not in('LIGHT','CAMERA'):o.hide_render=True
TMP=[]
def I(me,M):o=inst(me,M);TMP.append(o);return o
def posed(rig,mesh,clipname,f,M):
 r=O[rig];track(r,clipname,f);S.frame_set(f);I(bpy.data.meshes.new_from_object(O[mesh].evaluated_get(bpy.context.evaluated_depsgraph_get())),M)
d=lambda n:O[n].data
def view(az,el,up=0):a,e=radians(az),radians(el);return V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
def i_wave():
 # one fat breaking hook seen end-on, with a surfer who had no say in it
 b=B();sec,frm=wave(b,lambda t:V((-.75+1.5*t,0,0)),lambda t:2.15+.12*sin(pi*t),lambda t:1.0,lambda t:1.06,14,4,uscale=.2,endcap=2,rm=1.15);w=b.make('icon wave',sharp=75);TMP.append(w)
 q=sec(.5,5);n0=set(S.objects);rider(T((0,q.y-.05,q.z+.04),(20,0,180)),1,238,.98);TMP.extend([o for o in S.objects if o not in n0]);return view(62,10)
def i_shark():posed('Shark','Shark_Mesh','Shark_Bite',11,I4);return view(48,12)
def i_ball():
 I(d('BeachBall_Ball'),T(r=(8,-12,40)));return view(8,14)
def i_coco():I(d('Coconut_Bomb'),T(r=(0,-8,12)));return view(6,12)
def i_duck():
 I(d('Duck'),T((0,-.32,0),(0,0,18),1.12));I(d('Duck'),T((-.52,.55,.05),(0,0,18),.92));I(d('Duck'),T((.60,.50,.05),(0,0,18),.92));return view(2,14)
def i_board():
 I(d('Boomerang'),T(r=(66,0,0))@T(r=(0,0,-12)));b=B()
 for k,(r,w) in enumerate(((1.10,.075),(1.28,.055))):
  for a0 in(205,25):b.tube([(r*cos(radians(a)),.05,r*.86*sin(radians(a))+.12) for a in range(a0,a0+62,8)],[0]+[w*(j/7) for j in range(1,8)],('cream','yellow')[k],7)
 TMP.append(b.make('swoosh'));return view(0,12)
def i_balloon():I(d('WaterBalloon_Mesh'),T(r=(0,12,10)));return view(4,8)
def i_banana():
 M=T(r=(0,0,30));I(d('BananaBoard_Deck'),M);[I(d('BananaBoard_Wheels_'+n),M@Matrix.Translation(O['BananaBoard_Wheels_'+n].location)) for n in('Front','Rear')];return view(12,30)
def i_mini():I(d('MiniWave_Mesh'),T(r=(0,0,14)));return view(0,12)
def i_gull():
 for m in('Seagull_Mesh','Seagull_Swag'):posed('Seagull','Seagull','Gull_Fly',8,I4) if False else posed('Seagull',m,'Gull_Fly',8,T(r=(0,0,24)))
 return view(0,10)
def i_giant():
 # the real buggy, enormous, over one very small surfer
 o=bpy.data.objects.new('big',None);S.collection.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=CAR;o.rotation_euler=(radians(-4),0,radians(24));TMP.append(o)
 for me in KIDS[0]:I(me,T((-.95,-2.65,-.02),(0,0,150),.55))
 b=B()
 for x,z in((1.42,2.12),):b.prism([(x_*1.55,z_*1.55) for x_,z_ in[(-.11,-.36),(.11,-.36),(.11,.02),(.30,.02),(0,.42),(-.30,.02),(-.11,.02)]],.2,'lime','teal',.035,T((x,-.6,z),(0,0,8))@FRONT())
 TMP.append(b.make('up'));return view(0,9)
def fx(n,v):
 def g():I(FXO[n].data,I4);return view(*v)
 return g
ICONS={'personal-wave':i_wave,'shark-pack':i_shark,'beach-ball':i_ball,'coconut-mortar':i_coco,'rubber-duck-army':i_duck,'boomerang-surfboard':i_board,'water-balloon':i_balloon,'banana-board':i_banana,'mini-wave':i_mini,'seagull-thief':i_gull,
 'more-at-once':fx('more-at-once',(8,8)),'bigger-area':fx('bigger-area',(0,12)),'faster-firing':fx('faster-firing',(16,8)),'speed-is-power':fx('speed-is-power',(-12,8)),'air-time':fx('air-time',(8,8)),'giant-mode':i_giant}
c=bpy.data.cameras.new('icon');cam_=bpy.data.objects.new('icon',c);s.collection.objects.link(cam_);s.camera=cam_;c.lens=85
for n in (os.getenv('ONLY') or ' '.join(ICONS)).split():
 v=ICONS[n]();bpy.context.view_layer.update();P=[]
 for o in TMP:
  if o.type=='MESH':P+=[o.matrix_world@o.data.vertices[i].co for i in range(0,len(o.data.vertices),3)]
  else:P+=[o.matrix_world@(m.matrix_world@V(k)) for m in CAR.objects if m.name.split('.')[0]!='Beach pennant' for k in m.bound_box]
 cam_.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();R3=cam_.rotation_euler.to_matrix().transposed();L=[R3@p for p in P];mid=V([(min(a[k] for a in L)+max(a[k] for a in L))/2 for k in range(3)]);h=max(max(a[k] for a in L)-min(a[k] for a in L) for k in(0,1));dist=h/2/(18/85)*1.16+(max(a.z for a in L)-mid.z)
 cam_.location=R3.transposed()@mid+v*dist;c.clip_end=200;s.render.filepath=ROOT+'/work/icons_raw/'+n+'.png';bpy.ops.render.render(write_still=True)
 for o in TMP:bpy.data.objects.remove(o,do_unlink=True)
 TMP.clear()
