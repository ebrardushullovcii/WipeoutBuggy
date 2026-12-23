# First pictures: a part on the buggy, seen from behind like in the game. oncar.py name weapon level clip frame part:x,y,z,turn[:clip:frame] ...  -> work/scene_car_<name>.blend
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
exec(open(SRC+'/%s.py'%ARGS[1]).read());exec(open(SRC+'/cars.py').read());ART=os.path.dirname(ROOT);D=bpy.data;S=begin();ONLY=('buggy',);build();studio();level(int(ARGS[2]));out=[]
def frozen(root,clipname,f,M,skip=()):
 play(clipname);S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for o in(root,*root.children_recursive):
  if o.type=='MESH' and not o.hide_render:
   e=o.evaluated_get(dg);m=D.meshes.new_from_object(e);m.transform(M@root.matrix_world.inverted()@e.matrix_world);out.append(m)
EXTRA=[]
for a in ARGS[3:]:
 n,p,c,f=a.split(':');x,y,z,t=map(float,p.split(','));frozen(D.objects[n],c,int(f),T((x,y,z),(0,0,t)))
for o in list(D.objects):
 if o.type in('MESH','EMPTY','ARMATURE'):D.objects.remove(o)
for m in out:S.collection.objects.link(D.objects.new('v',m))
CM=car_meshes('buggy')
if ARGS[0]=='ghosts':
 # the ghost keeps the car's own wheels
 for o in CM:
  if o.name.startswith('Wheel'):n=D.objects.new('v',o.data);S.collection.objects.link(n);n.matrix_world=T((1.3,6.6,.06),(0,0,8))@o.matrix_world
with D.libraries.load(ART+'/drivers/nana-nitro/nana-nitro.blend') as (a,b):b.objects=a.objects;b.actions=[n for n in a.actions if 'Seated' in n]
na=[o for o in b.objects if o];[S.collection.objects.link(o) for o in na];r=next(o for o in na if o.type=='ARMATURE');r.animation_data.use_nla=False;r.animation_data.action=b.actions[0];r.animation_data.action_slot=b.actions[0].slots[0]
collection('floor');g=D.meshes.new('floor');g.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]);m=D.materials.new('sand');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.72,.50,.27,1);g.materials.append(m);COL.objects.link(D.objects.new('floor',g))
q={'ghosts':(150,11,(.35,3.0,1.35),9.6),'sunscreen':(28,13,(0,1.0,1.30),6.6)}.get(ARGS[0],(28,13,(0,.35,1.75),6.4))
az,el,t,sz=q;az=180-az if ARGS[0]!='ghosts' else 180-az;a,e=radians(az),radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c=D.cameras.new('c');o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;c.lens=50;c.clip_end=300;o.location=V(t)+d*sz*1.25;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();S.render.resolution_x=1200;S.render.resolution_y=800;bpy.ops.wm.save_as_mainfile(filepath=WORK+'/scene_car_%s.blend'%ARGS[0],compress=False)
