# Pictures of the five karts and of the boss parts, and posed models for the picture on the coast road.
# python source/kart_pictures.py bake                          -> work/karts-posed.blend, for scene_kart_race.py
# python source/kart_pictures.py <who>[:outfit] [px] [samples] -> work/kart-<who>.png. Outfits: coast, desert, dam. Bosses by name, or parts
import os,sys
S=os.path.dirname(os.path.abspath(__file__));JOB=sys.argv[1:]+['bake'][len(sys.argv)-1:];sys.argv=['x'];g={'__name__':'k','__file__':S+'/karts.py'};exec(compile(open(S+'/karts.py',encoding='utf8').read(),S+'/karts.py','exec'),g);globals().update(g)
PX=int(JOB[1]) if len(JOB)>1 else 800;SP=int(JOB[2]) if len(JOB)>2 else 24;OUT=ROOT+'/work';os.makedirs(OUT,exist_ok=True)
fit=lambda who,o:RG.WHO[who][0] if o=='coast' else ('car-hunters/car-hunter-%s.blend' if who=='car-hunter' else 'more-enemies-%s/%s-%%s.blend'%(o,who))%o
# where the parts go: scale of the wheels, (x, y) of the front and rear pair, place and scale of the wing
BOSS={'surf-van':(1.0,(3.0,-3.43),(3.0,3.43),(0,4.6,7.4),1.0),'board-giant':(.80,(3.45,-1.95),(3.45,1.0),(0,2.5,7.3),1.35),'shark-rider':(.85,(2.9,-2.6),(2.7,2.6),(0,3.0,4.2),1.0),'kite-captain':(.45,(1.0,-.85),(1.0,.85),(0,.75,2.5),.5),'surfer-king':(1.9,(8.9,-3.6),(8.9,4.2),(0,4.6,10.6),1.9)}
# (clip, frame, azimuth, height angle, width of the view in m, height of the aim)
VIEW={'tower-breaker':('Kart',3,34,9,4.5,1.35),'car-hunter':('Kart',4,-42,11,6.3,1.35),'kite-surfer':('Kart',3,40,7,7.2,2.15),'small-surfer':('Kart',3,34,10,3.3,1.10),'crowd-carrier':('Kart',3,36,8,7.6,2.45)}
def studio(az,el,w,aim,res):
 s=bpy.context.scene;D=bpy.data;a,e=radians(az),radians(el);v=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
 for rx,rz,en,c,an in((46,-34,3.8,(1,.94,.84),.25),(58,55,1.2,(.75,.88,1),.6),(-62,20,2.6,(.8,.95,1),.3)):l=D.lights.new('L','SUN');l.energy=en;l.color=c;l.angle=an;o=D.objects.new('L',l);s.collection.objects.link(o);o.rotation_euler=(radians(rx),0,radians(rz)+a)
 W=D.worlds.new('w');s.world=W;W.use_nodes=True;n=W.node_tree;b=n.nodes['Background'];b.inputs[0].default_value=(.62,.78,.88,1);b.inputs[1].default_value=.8
 q=n.nodes.new('ShaderNodeBackground');q.inputs[0].default_value=(.33,.60,.66,1);lp=n.nodes.new('ShaderNodeLightPath');mx=n.nodes.new('ShaderNodeMixShader')
 for x,y in((lp.outputs['Is Camera Ray'],mx.inputs[0]),(b.outputs[0],mx.inputs[1]),(q.outputs[0],mx.inputs[2]),(mx.outputs[0],n.nodes['World Output'].inputs[0])):n.links.new(x,y)
 me=D.meshes.new('floor');me.from_pydata([(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[],[(0,1,2,3)]);o=D.objects.new('floor',me);s.collection.objects.link(o);o.is_shadow_catcher=True
 c=D.objects.new('c',D.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.lens=70;c.data.clip_end=2000;c.location=V(aim)+v*w*70/36;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=SP;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.15;s.render.resolution_x,s.render.resolution_y=res;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
def shoot(name):bpy.context.scene.render.filepath=OUT+'/kart-%s.png'%name;bpy.ops.render.render(write_still=True);print('OUT',name)
def pose(k,clip,f):
 car,r,rig,ob,acts=k;ob[1].hide_render=True
 for t in rig.animation_data.nla_tracks:t.mute=t.name!=clip
 r.use(acts[clip],f)
def bake():
 K=build(None,0);out=set();dg=None
 for k in K:
  for clip,f in(('Kart',3),('Kart',9),('KartWheelie',4),('KartPitStop',5)):
   pose(k,clip,f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   for i,o in enumerate([k[3][0]]+list(k[1].meshes)):me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.transform(o.matrix_world);out.add(bpy.data.objects.new('%s_%s_%d_%d'%(k[0].who,clip,f,i),me))
 bpy.data.libraries.write(OUT+'/karts-posed.blend',out,path_remap='ABSOLUTE',compress=False);print('OUT baked',len(out))
if JOB[0]=='bake':bake()
elif JOB[0]=='parts':
 begin();P_=boss_parts()
 for o in P_:o.hide_render='LOD' in o.name
 for i,x in enumerate((-6.6,-2.6,2.6,6.6)):P_[i].location=(x,0,1.5 if i<2 else 1.7);P_[i].rotation_euler=(0,0,radians(-62 if i%2==0 else 62))
 P_[4].location=(0,5.0,2.9);studio(0,9,17.5,(0,1,2.9),(int(PX*1.6),PX));shoot('parts')
elif JOB[0] in BOSS:
 who=JOB[0];begin();P_=boss_parts();s=bpy.context.scene;path,rn,_,pre=RG.WHO[who];stage=lambda n:n.startswith(pre) and '0' in n[len(pre):].split('_')[0]
 with bpy.data.libraries.load(ART+'/'+path) as (a,b):b.objects=[n for n in a.objects if stage(n) and not n.endswith(('LOD1','LOD2')) or n==rn]
 for o in b.objects:
  if o.name not in s.collection.all_objects:s.collection.objects.link(o)
  o.hide_render=False
  if o.type=='ARMATURE' and o.animation_data:
   o.animation_data.action=None
   for t in o.animation_data.nla_tracks:t.mute=True
 k,f_,r_,wing,kw=BOSS[who];H={'surf-van':(17,4.9),'board-giant':(17,7.0),'shark-rider':(17,3.9),'kite-captain':(15,5.6),'surfer-king':(28,8.6)}[who]
 for o in P_:o.hide_render='LOD' in o.name
 for i,(sg,(x,y)) in enumerate(((1,f_),(-1,f_),(1,r_),(-1,r_))):P_[i].location=(sg*x,y,(1.5 if i<2 else 1.7)*k);P_[i].scale=(k,)*3
 P_[4].location=wing;P_[4].scale=(kw,)*3;studio(48,9,H[0],(0,0,H[1]),(PX,PX));shoot(who)
else:
 who,_,o=JOB[0].partition(':');RG.WHO[who]=(fit(who,o or 'coast'),)+RG.WHO[who][1:];K=build([who],0);clip,f,az,el,w,z=VIEW[who];studio(az,el,w,(0,.1,z),(PX,PX))
 if o:pose(K[0],clip,f);shoot(who+'-'+o)
 else:
  for clip,f,a in((clip,f,az),('KartWheelie',5,az+100),('KartPitStop',5,az)):
   c=bpy.context.scene.camera;a,e=radians(a),radians(el);v=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c.location=V((0,.1,z))+v*w*70/36;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();pose(K[0],clip,f);shoot(who+'-'+clip)
