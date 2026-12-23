# icon.py <weapon>: 640 px transparent render, then finish_icon.py trims and outlines it like the first sixteen icons
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read());exec(open(SRC+'/%s.py'%ARGS[0]).read());s=begin();R_=build();s.render.film_transparent=True;studio()
s.view_settings.exposure=-.12;s.render.image_settings.color_mode='RGBA';s.cycles.max_bounces=5
if 'icon_scene' in globals():obs,az,el=icon_scene()
else:
 r,c,f,az,el=ICON;r=r.split('+');[setattr(bpy.data.objects[n],'location',INSPECT[n]) for n in r];show([bpy.data.objects[n] for n in r]);play(c);s.frame_set(f);obs=[o for n in r for o in bpy.data.objects[n].children_recursive if o.type=='MESH' and not o.hide_render]
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();P=[]
for o in obs:e=o.evaluated_get(dg);m=e.to_mesh();P+=[o.matrix_world@v.co for v in list(m.vertices)[::3]];e.to_mesh_clear()
a,e=radians(az),radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c=bpy.data.cameras.new('icon');o=bpy.data.objects.new('icon',c);s.collection.objects.link(o);s.camera=o;c.lens=85;c.clip_end=500;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();R3=o.rotation_euler.to_matrix().transposed();L=[R3@p for p in P];mid=V([(min(q[k] for q in L)+max(q[k] for q in L))/2 for k in range(3)]);h=max(max(q[k] for q in L)-min(q[k] for q in L) for k in(0,1))
o.location=R3.transposed()@mid+d*(h/2/(18/85)*1.16+max(q.z for q in L)-mid.z);s.render.resolution_x=s.render.resolution_y=640;s.cycles.samples=int(ARGS[1]) if len(ARGS)>1 else 32;s.render.filepath=WORK+'/icon_'+FILE+'.png';bpy.ops.render.render(write_still=True)
