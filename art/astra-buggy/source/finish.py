dg=bpy.context.evaluated_depsgraph_get()
stats=Counter()
for g,oo in groups.items():
 for o in oo:
  if o.modifiers:
   old=o.data;o.data=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();bpy.data.meshes.remove(old)
  d=o.data;stats[g]+=sum(len(f.vertices)-2 for f in d.polygons)
  m=o.data.materials[0].name
  if d.uv_layers:continue
  if m in uvmaps or m==rub:
   layer=d.uv_layers.new()
   matuv=uvmaps.get(m,.5);M0=o.matrix_world
   xyz=[M0@v.co for v in d.vertices]
   for f in d.polygons:
    uv=uvmaps.get(d.materials[f.material_index].name,matuv)
    normal=M0.to_3x3()@f.normal;axis=max(range(3),key=lambda i:abs(normal[i]))
    for li in f.loop_indices:
     x,y,z=xyz[d.loops[li].vertex_index]
     if uv=='wheel':
      c=wheels[g];R=c.z+.001;U=.5+(1 if x>0 else -1)*(y-c.y)/(2*R);B=.5+(z-c.z)/(2*R)
     elif uv=='side':U=.5+(1 if x>0 else -1)*(y+.028)/1.12;B=(z-.352)/.562
     elif uv=='mango':U=(x+y)*.65;B=min(.99,(z-.629)*1.23) if z>.705 else .093+(z-.705)*.289
     elif uv=='hood':U=.5+x/1.23;B=min(.997,max(.001,(y+1.705+min(0,z-.706)*.107)/1.322))
     elif uv=='plate':U=.5-x/.449;B=.5+(z-.68)/.197
     elif uv=='flag':U=(x+.595)/.558;B=(z-2.058)/.275
     else:U,B=[(y,z),(x,z),(x,y)][axis];U/=uv;B/=uv
     layer.data[li].uv=U,B
print('TRIANGLES',sum(stats.values()),stats,flush=True)
if os.getenv('VERIFY'):exec(open('verify.py').read())
bpy.ops.object.select_all(action='DESELECT')
for g,oo in groups.items():
 for o in oo:o.select_set(True)
 bpy.context.view_layer.objects.active=oo[0]
 if len(oo)>1:bpy.ops.object.join()
 o=oo[0];o.name=g;o.data.name=g
 o.data.transform(o.matrix_world);o.matrix_world=M.Identity(4)
 if g.startswith(('Wheel_', 'Caliper_')):
  pivot=wheels['Wheel_'+g[-2:]];o.data.transform(M.Translation(-pivot));o.location=pivot
 o.select_set(False)
 if len(o.data.uv_layers):o.data.uv_layers.active_index=0;o.data.uv_layers[0].active_render=True
for o in car.objects:
 if o.name=='Motor | Flat four':
  print('UV',o.data.uv_layers.keys(),[(l.name, l.active_render) for l in o.data.uv_layers])
  for f in o.data.polygons:
   if o.data.materials[f.material_index].name==logo:
    print('FAN',f.normal[:],[[tuple(round(t,2) for t in l.data[i].uv) for i in f.loop_indices[::6]] for l in o.data.uv_layers])
coll=scene
exec(open('shore.py').read())
def light(n,typ,p,energy,c,size):
 d=bpy.data.lights.new(n,typ);d.energy=energy;d.color=rgb(c)[:3]
 if typ=='AREA':d.shape='DISK';d.size=size
 if typ=='SUN':d.angle=size
 o=bpy.data.objects.new(n,d);coll.objects.link(o);o.location=p;o.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler()
 return o
sun=light('Sun','SUN',(4,-3,6),4.24,'fff0da',.115)
light('Surf bounce','AREA',(-3,-4,5),290,'d5edff',4)
light('Edge','AREA',(1,4,4),430,'fff7e6',3)
cams={}
for name,p,t,lens in [('hero',(5.232,-7.198,3.239),(0,-.084,.998),58),('rear',(-4.668,6.901,3.318),(0,.095,.848),58),('side',(8.19,0,1.89),(0,0,1.102),58),('detail',(1.535,4.59,1.985),(0,1.373,.976),58)]:
 d=bpy.data.cameras.new(name);d.lens=lens
 o=bpy.data.objects.new(name,d);coll.objects.link(o);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();cams[name]=o
s.camera=cams['hero']
def setup(name):
 cam=cams[name];s.camera=cam;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=cam.location.xy.length-(.65 if name!='detail' else 1.56);cam.data.dof.aperture_fstop=1.38 if name!='detail' else 4.4
 stage.rotation_euler.z=atan2(cam.location.x,-cam.location.y)
setup('hero')
if os.getenv('SAVE'):
 for o in car.objects:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=os.path.abspath('buggy.glb'),export_format='GLB',use_selection=True,export_yup=True,export_materials='EXPORT')
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.file.pack_all()
 for view in bpy.context.screen.areas:
  if view.type=='VIEW_3D':
   sp=view.spaces.active;sp.clip_start=.01;sp.clip_end=300
   sp.overlay.show_overlays=False
   sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.light='STUDIO';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
   sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=15
 bpy.context.view_layer.objects.active=car.objects['Front clip']
 for ob in car.objects:
  ob['vehicle']='Sunskipper 05'
  if ob.name.startswith('Wheel_'):ob['spin_axis']='Local X';ob['steer_axis']='Local Z';ob['radius_m']=.494 if 'Wheel_F' in ob.name else .57
 s.render.resolution_percentage=100;s.cycles.samples=16
 s.render.filepath='//renders/hero.png'
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('buggy.blend'))
for name in os.getenv('VIEWS','hero rear side').split():
 setup(name);s.render.filepath=os.path.abspath('renders/'+name+'.png');bpy.ops.render.render(write_still=True)
