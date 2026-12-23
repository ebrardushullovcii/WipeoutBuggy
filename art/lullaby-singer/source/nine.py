# All nine towers asleep, side by side: nine.py [px] [samples] -> work/nine.png
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());exec(open(SRC+'/towers.py').read());exec(open(SRC+'/places.py').read());D=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.world=D.worlds.new('w');ALL=collection('all')
def moment(mesh,clip_,f):
 o,r=[D.objects[n] for n in(mesh,mesh.split('_')[0])];r.animation_data_create();a=D.actions[clip_];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];S.frame_set(f);bpy.context.view_layer.update();return D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
with D.libraries.load(ROOT+'/sleep.blend') as (a,b):b.objects=['nightcap_LOD0','nightcap','zzz_LOD0','zzz'];b.actions=['Cap_Sleep','Zzz_Loop']
for o in b.objects:S.collection.objects.link(o);o.hide_render=True
SHOW=collection('show');W=14.5;H=31
for i,k in enumerate(PLACES):
 COL=ALL;t=Tower(k).mix(0,0)
 for n,x in EYES.get(k,{}).items():t.by[n].matrix_basis=t.by[n].matrix_basis@Matrix.Rotation(radians(x),4,'X')
 bpy.context.view_layer.update();r,c=divmod(i,5);G=T(((c+.5*r)*W,0,-r*H))@T(r=(0,0,-12))
 for o in t.on:
  if '_FX_' not in o.name and o.name.split('.')[0] not in HIDE.get(k,[]):q=D.objects.new('v',o.data);SHOW.objects.link(q);q.matrix_world=G@o.matrix_world
 M=G@cap_at(t,0,0);q=D.objects.new('v',moment('nightcap_LOD0','Cap_Sleep',1+i*17%90));SHOW.objects.link(q);q.matrix_world=M
 q=D.objects.new('v',moment('zzz_LOD0','Zzz_Loop',18+(i%3)*4));SHOW.objects.link(q);q.matrix_world=Matrix.Translation(M.translation+V((0,0,zzz_height(M.to_scale().x))))@Matrix.Scale(ZZZ_SIZE,4)
for o in ALL.objects:o.hide_render=True
COL=SHOW;studio();c=D.cameras.new('c');c.type='ORTHO';o=D.objects.new('c',c);SHOW.objects.link(o);S.camera=o;c.clip_end=900;px=int(ARGS[0]) if ARGS else 1600;w,h=5*W,2*H;S.render.resolution_x=px;S.render.resolution_y=round(px*h/w);c.ortho_scale=w;o.location=(2*W,-400,-H/2+14.6);o.rotation_euler=(pi/2,0,0);S.world.node_tree.nodes['Background'].inputs[1].default_value=.75
S.cycles.samples=int(ARGS[1]) if len(ARGS)>1 else 32;S.cycles.texture_limit_render='1024';S.render.filepath=WORK+'/nine.png';bpy.ops.render.render(write_still=True)
