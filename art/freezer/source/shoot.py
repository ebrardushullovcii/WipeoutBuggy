exec(compile(open('build.py',encoding='utf8').read(),'build.py','exec'))
with bpy.data.libraries.load(os.path.abspath('../../hero-buggy/buggy.blend')) as (src,dst):dst.scenes=src.scenes
scene=dst.scenes[0]
bpy.context.window.scene=scene
s=scene
for o in [o for group in parts.values() for o in group]:s.collection.objects.link(o)
B=bpy.data.objects;car=bpy.data.collections['HERO BUGGY']
root=bpy.data.objects.new('Car',None);s.collection.objects.link(root)
for ob in car.objects:
 if not ob.parent:ob.parent=root
stage=B['Shoreline • turntable'];stage.rotation_euler.z=0
for n in ['Beach','Waves','Palms','Islets','Sand grains']:B[n].hide_render=True
B['Backdrop'].location.y=76;B['Backdrop'].location.z=39.55;B['Backdrop'].scale=(6,1,5)
B['Sky • clouds'].location=(0,61,13);B['Sky • clouds'].scale=(3,1,3.35)
B['Tidal flat'].scale=(10,10,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.52
s.view_settings.exposure=-.255
for l,h,e,size in [('Surf bounce',(-7,-8,14),2100,9),('Edge',(2,7,17),3650,7)]:
 o=B[l];o.location=h;o.data.energy=e;o.data.size=size;o.rotation_euler=(Z*7-V(h)).to_track_quat('-Z','Y').to_euler()
B['Sun'].rotation_euler=(.768,-.295,.612)
p=bpy.context.preferences.addons['cycles'].preferences
GPU='METAL' if sys.platform=='darwin' else 'OPTIX'
p.compute_device_type=GPU;p.get_devices()
for dev in p.devices:dev.use=dev.type==GPU
s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','4'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=int(os.getenv('PCT','45'))
s.render.image_settings.file_format='PNG'
rand=random.uniform
def raw(name,verts,faces,mat,smooth=False,parent=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(bpy.data.materials[mat]);me.polygons.foreach_set('use_smooth',[smooth]*len(faces))
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.parent=parent;return o
def ribbon(name,rows,mat,parent=None):
 return raw(name,[p for pair in rows for p in pair],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rows)-1)],mat,False,parent)
def col(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,)
 m.use_nodes=True;m.node_tree.nodes.get("Principled BSDF").inputs[0].default_value=m.diffuse_color
 return name
def cylinder(name,a,b,r,m,r2=None,n=10,parent=None):
 a,b=V(a),V(b);u,v,d=frame(b-a)
 return raw(name,[p+r1*(u*cos(t*tau/n)+v*sin(t*tau/n)) for p,r1 in [(a,r),(b,r2 or r)] for t in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[list(range(n))[::-1],list(range(n,2*n))],m,False,parent)
sand='Dune • mica';wet='Foreshore'
def stage_beach():
 def shore(x):return (15 if action else 7.9)+.61*sin(x*.577)+.37*sin(x*1.12)
 ribbon('Strand',[((x,-96,-.012),(x,shore(x),-.012)) for x in range(-52,53)],sand,stage)
 ribbon('Wash',[((x,shore(x),-.015),(x,shore(x)+1.96,-.041)) for x in range(-52,53)],wet,stage)
 for i in range(210):
  x=rand(-34,34);y=rand(17.6 if action else 10.2,33);l=rand(.46,3.98)
  ribbon('Foam',[((x+l*j/12,y+.12*sin(j*.68),-.019),(x+l*j/12,y+.12*sin(j*.68)+.094*sin(j*pi/12),-.019)) for j in range(13)],'Suds',stage)
 for i in range(473):
  x=rand(-15,15);y=rand(-8,7);r=rand(.011,.09)
  cylinder('Chip',(x,y,-.039),(x+.45*r,y,.39*r),r,random.choice(['Stone 0','Stone 3','Stone 4']),r*.61,5,stage)
action=os.getenv("VIEWS")=="action"
stage_beach()
exec(open("coast.py",encoding="utf8").read())
def shot(name,loc,tgt,lens,yaw,pitch,carpos,ang):
 cam=s.camera;cam.location=loc;cam.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(V(tgt)-V(loc)).length-1.2;cam.data.dof.aperture_fstop=6
 stage.rotation_euler.z=atan2(loc[0]-tgt[0],tgt[1]-loc[1]) if action else atan2(loc[0],-loc[1])
 head.rotation_euler.z=radians(yaw);gun.rotation_euler.x=-radians(pitch)
 root.location=carpos;root.rotation_euler.z=radians(ang)
 car.hide_render=name not in ['hero','action']
 s.render.filepath=os.path.join(D,os.getenv('OUT','work'),name+'.png')
 bpy.ops.render.render(write_still=True)
for o in [o for group in parts.values() for o in group]:o.hide_render=True
def place(b,e,pos,yaw=0,pitch=0,turn=0):
 group={}
 for o in active(b,e):
  obj=o.copy();s.collection.objects.link(obj);obj.hide_render=False;group[o]=obj
 for o,obj in group.items():
  if o.parent:obj.parent=group[o.parent]
 group[base].location=pos;group[base].rotation_euler.z=radians(turn)
 group[head].rotation_euler.z=radians(yaw);group[gun].rotation_euler.x=radians(pitch)
 return group
def ortho(name,h,ang,tgt):
 cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=h;cam.data.dof.use_dof=False
 cam.location=V(tgt)+V((0,-cos(radians(ang)),sin(radians(ang))))*67
 cam.rotation_euler=(V(tgt)-cam.location).to_track_quat('-Z','Y').to_euler()
 car.hide_render=True
 s.render.filepath=os.path.join(D,os.getenv('OUT','work'),name+'.png')
 bpy.ops.render.render(write_still=True)
if os.getenv('VIEWS','').startswith(('path','look')) or os.getenv('VIEWS')=='top':
 for o in bpy.data.objects:
  if o.name.startswith(('Palm','Trunk','Rock','Chip')):o.hide_render=True
 s.world.node_tree.nodes['Background'].inputs[1].default_value=.657
 B['Surf bounce'].data.energy=4900;B['Surf bounce'].data.size=26;B['Surf bounce'].location=(0,-15,20)
 B['Edge'].data.energy=6000;B['Edge'].data.size=22;B['Edge'].location=(0,7,21)
 B['Sun'].rotation_euler=(.416,-.402,-.464)
for name in os.getenv('VIEWS','hero').split(','):
 if name in ['mixedB','mixedE']:
  place(6 if name=='mixedB' else 2,2 if name=='mixedB' else 6,O,3,22)
  shot(name,(-23,-33,12.86),(0,0,10.96),34,0,0,O,0)
 if name=='hero':
  place(0,0,O,-11,5)
  shot(name,(-13,-24,2.84),(-.59,-.25,7.19),32,0,0,(-7.29,-2.74,0),17)
 if name.startswith('path'):
  bl=name.endswith('blizzard')
  for i in range(6):
   place(i+1 if bl else 0,0 if bl else i+1,X*[-28.43,-17.51,-6.59,4.33,15.68,28.49][i],7 if bl else 16,3 if bl else 8,15 if bl else 17)
  ortho(name,72.9,11,(0,0,10.84))
 if name=='top':
  for i,(b,e) in enumerate([(0,0),(6,0),(0,6)]):place(b,e,X*(i-1)*13.8,6,0,21)
  ortho(name,42,59,(0,0,9.43))
 if name=='action':exec(open('action.py',encoding='utf8').read())
 if name.startswith('look'):
  # close inspection. PAIRS="3,0;4,2" TURN=degrees ELEV=degrees WIDE=meters
  pairs=[tuple(map(int,q.split(','))) for q in os.environ['PAIRS'].split(';')];n=len(pairs);gap=float(os.getenv('GAP','14.5'))
  for i,(b,e) in enumerate(pairs):place(b,e,X*(i-(n-1)/2)*gap,float(os.getenv('YAW','7')),3,float(os.getenv('TURN','15')))
  ortho(name,float(os.getenv('WIDE',str(gap*n))),float(os.getenv('ELEV','11')),(0,0,float(os.getenv('CZ','10.4'))))
