# Posed figures on a plain floor, from the finished files: show.py <name> <width in metres> <azimuth> <elevation> item ...   -> ../work/scene_<name>.blend, then draft.py <name>
# item = who:clip:frame[:turn[:x,y[,z]]]   who = Coast, Desert, Dam (with +tent for the tent), a surfer of the crowd such as kip, or rubber, leader. AT=x,z moves the middle of the picture, SIZE=1600x1000. A name that starts with icon_ gives a sticker without a floor
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());D=bpy.data;ART=os.path.dirname(ROOT);S=begin();NAME,WIDE,AZ,EL=ARGS[0],float(ARGS[1]),float(ARGS[2]),float(ARGS[3]);L=ARGS[4:];out=[];have={}
def figure(who,clip_,f):
 w=who.split('+')[0];file,ob=('hitchhiker/hitchhiker-%s'%w.lower(),'surfer-hitchhiker_LOD%s'%os.getenv('LOD','0')) if w in('Coast','Desert','Dam') else ('new-enemies/'+w,'surfer-%s_LOD0'%w) if w in('rubber','leader') else ('surfers/crowd/surfer-crowd','surfer-%s_LOD0'%w)
 if (file,ob) not in have:
  with D.libraries.load(ART+'/'+file+'.blend') as (a,b):b.objects=[n for n in a.objects if n in('surfer-crowd',ob) or 'tent_LOD0' in n];b.actions=list(a.actions)
  o=[x for x in b.objects if x];[S.collection.objects.link(x) for x in o];have[file,ob]=dict(arm=next(x for x in o if x.type=='ARMATURE'),ob=next(x for x in o if x.name.split('.')[0]==ob),tent=next((x for x in o if 'tent' in x.name),None),acts={x.name.split('.')[0]:x for x in b.actions})
 q=have[file,ob];arm=q['arm'];ac=q['acts'][clip_]
 if not arm.animation_data:arm.animation_data_create()
 arm.animation_data.use_nla=False;[setattr(p,'matrix_basis',I4.copy()) for p in arm.pose.bones];arm.animation_data.action=ac;arm.animation_data.action_slot=ac.slots[0];x=q['ob'];x.hide_viewport=x.hide_render=False;x.hide_set(False);S.frame_set(f);bpy.context.view_layer.update();r=[D.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get()))]
 if '+tent' in who:m=q['tent'].data.copy();m.transform(Matrix.Translation(q['tent'].location));r.append(m)
 return r
for i,q in enumerate(L):
 p=q.split(':');x=(i-(len(L)-1)/2)*WIDE/len(L);y=z=0
 if len(p)>4:x,y,z=(list(map(float,p[4].split(',')))+[0])[:3]
 for m in figure(p[0],p[1],int(p[2])):m.transform(T((x,y,z),(0,0,-AZ+(float(p[3]) if len(p)>3 else 0)))@Matrix.Scale(1.1 if p[0].split('+')[0] in('Coast','Desert','Dam','rubber') and not NAME.startswith('icon') else 1,4));out.append(m)
for o in list(D.objects):o.hide_render=True
collection('show');S.world=D.worlds.new('w');studio();[COL.objects.link(D.objects.new('v',m)) for m in out];SX,SY=map(int,os.getenv('SIZE','1600x1000').split('x'));S.render.resolution_x,S.render.resolution_y=SX,SY
if NAME.startswith('icon_'):
 S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';c=D.cameras.new('c');c.type='ORTHO';o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.rotation_euler=(pi/2-radians(EL),0,0);R3=o.rotation_euler.to_matrix().transposed();P=[R3@v.co for m in out for v in m.vertices];lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)];c.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.04;c.clip_end=400;o.location=R3.transposed()@V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]+20));S.render.resolution_x=S.render.resolution_y=900;bpy.ops.wm.save_as_mainfile(filepath=WORK+'/scene_%s.blend'%NAME,compress=False);sys.exit(0)
g=D.meshes.new('floor');g.from_pydata([(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[],[(0,1,2,3)]);m=D.materials.new('sand');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.42,.60,.66,1);g.materials.append(m);COL.objects.link(D.objects.new('floor',g))
c=D.cameras.new('c');o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;c.lens=70;c.clip_end=2500;e=radians(EL);r=WIDE/36*70*1.04;ax,az_=map(float,os.getenv('AT','0,1.6').split(','));o.location=V((ax,-cos(e)*r,az_+sin(e)*r));o.rotation_euler=(pi/2-e,0,0);bpy.ops.wm.save_as_mainfile(filepath=WORK+'/scene_%s.blend'%NAME,compress=False)
