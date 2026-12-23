# shot_map.py desert|dam [percent] [samples]: the hotel, him and his guests on the other two maps. The maps are only read
import os;exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py'),encoding='utf8').read(),'base','exec'))
WHERE=ARGS[0];PCT=int(ARGS[1]) if len(ARGS)>1 else 40;SPP=int(ARGS[2]) if len(ARGS)>2 else 10;D=bpy.data
x0,y0,q0=dict(desert=(-152,66,4),dam=(-126,30,-69))[WHERE];bpy.ops.wm.open_mainfile(filepath=ART+dict(desert='/map-redwater/map-redwater.blend',dam='/map-dam/map-dam.blend')[WHERE],load_ui=False);S=bpy.context.scene;S.render.fps=30
for o in S.objects:
 if WHERE=='dam' and (o.name.startswith(('Ultimate wave','Lake • jade','King stand-in','Berth','Foundation','Garage','Tank ','Tuft'))):o.hide_render=True
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();F=V((cos(radians(q0)),sin(radians(q0)),0));L_=V((-F.y,F.x,0))
def on(p):h=S.ray_cast(dg,V((p[0],p[1],60 if WHERE=='desert' else 90)),V((0,0,-1)));return h[1]
def at(f,l):return V((x0,y0,0))+F*f+L_*l
def yaw(d):return degrees(atan2(d.y,d.x))+90
P_={k:on(at(*k)) for k in((0,0),(17,1.6),(9.3,-2.3),(14.0,-3.5),(13.0,-1.1),(12.2,1.0),(12.4,3.3),(10.7,4.4),(15.5,-5.2),(17.6,7.0),(19.8,-4.8),(11.1,2.2),(9.7,3.3))}
def take(file,meshes,clip_,f,rig):
 with D.libraries.load(file) as (a,b):b.objects=[n for n in a.objects if n in meshes or n==rig];b.actions=[n for n in a.actions if n==clip_]
 c=D.collections.new('take');S.collection.children.link(c);o=[x for x in b.objects if x];[c.objects.link(x) for x in o];arm=next(x for x in o if x.type=='ARMATURE');act=b.actions[0];arm.animation_data_create();arm.animation_data.use_nla=False
 for t in arm.animation_data.nla_tracks:t.mute=True
 arm.animation_data.action=act;arm.animation_data.action_slot=act.slots[0];S.frame_set(f);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();ms=[]
 for x in o:
  if x.type=='MESH':x.hide_render=False;x.hide_viewport=False;x.hide_set(False);ms.append(D.meshes.new_from_object(x.evaluated_get(g),depsgraph=g))
 D.batch_remove(o);D.collections.remove(c);return ms
def put(ms,M):
 for m in ms:o=D.objects.new('x',m);S.collection.objects.link(o);o.matrix_world=M
cam=P_[0,0]+Z*2.5;h=P_[17,1.6];put(take(ROOT+'/hotel-%s.blend'%WHERE,['hotel_open_LOD0'],'Hotel_Open',9,'hotel'),Matrix.Translation(h-Z*.08)@T(r=(0,0,yaw(cam-h)-24)))
b=P_[9.3,-2.3];put(take(ROOT+'/builder-%s.blend'%WHERE,['builder_LOD0'],'Build_Proud' if WHERE=='desert' else 'Build_Dig',24 if WHERE=='desert' else 9,'surfer-crowd'),Matrix.Translation(b)@T(r=(0,0,yaw(cam-b)+(14 if WHERE=='desert' else -34)),s=1.1))
G=[take(ART+'/more-enemies-%s/small-surfer-%s.blend'%(WHERE,WHERE),['small-surfer_LOD0'],'Run',f,'small-surfer') for f in(1,4,7,10)];ran=random.Random(4)
for i,(k,p) in enumerate(list(P_.items())[3:]):put(G[i%4],Matrix.Translation(p)@T(r=(0,0,yaw(cam-p)+ran.uniform(-30,30))))
c=D.cameras.new('shot');o=D.objects.new('shot',c);S.collection.objects.link(o);S.camera=o;o.location=cam;t=h.lerp(b,.42)+Z*1.55;o.rotation_euler=(t-cam).to_track_quat('-Z','Y').to_euler();c.lens=39;c.clip_end=2400
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.texture_limit_render='512';S.render.resolution_x=1600;S.render.resolution_y=1000;S.render.resolution_percentage=PCT;S.render.image_settings.file_format='PNG';S.render.filepath=ROOT+'/work/%s.png'%WHERE;bpy.ops.render.render(write_still=True)
