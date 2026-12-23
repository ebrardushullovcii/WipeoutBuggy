exec(compile(open('build.py').read(),'build.py','exec'))
with bpy.data.libraries.load(os.path.abspath('../../hero-buggy/buggy.blend')) as (src,dst):dst.scenes=src.scenes
scene=dst.scenes[0]
bpy.context.window.scene=scene
s=scene
for o in [head,base,gun]:s.collection.objects.link(o)
B=bpy.data.objects;car=bpy.data.collections['HERO BUGGY']
root=bpy.data.objects.new('Car',None);s.collection.objects.link(root)
for ob in car.objects:
 if not ob.parent:ob.parent=root
stage=B['Shoreline • turntable'];stage.rotation_euler.z=0
for n in ['Beach','Waves','Palms','Islets','Sand grains']:B[n].hide_render=True
B['Backdrop'].location.y=76;B['Backdrop'].location.z=39.55;B['Backdrop'].scale=(6,1,5)
B['Sky • clouds'].location=(0,61,13);B['Sky • clouds'].scale=(3,1,3.35)
B['Tidal flat'].scale=(6,6,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.52
s.view_settings.exposure=-.255
for l,h,e,size in [('Surf bounce',(-7,-8,14),2100,9),('Edge',(2,7,17),3650,7)]:
 o=B[l];o.location=h;o.data.energy=e;o.data.size=size;o.rotation_euler=(Z*7-V(h)).to_track_quat('-Z','Y').to_euler()
B['Sun'].rotation_euler=(.768,-.295,.612)
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL';p.get_devices()
for dev in p.devices:dev.use=dev.type=='METAL'
s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','4'));s.cycles.use_denoising=True;s.cycles.max_bounces=5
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
 ribbon('Strand',[((x,-42,-.012),(x,shore(x),-.012)) for x in range(-52,53)],sand,stage)
 ribbon('Wash',[((x,shore(x),-.015),(x,shore(x)+1.96,-.041)) for x in range(-52,53)],wet,stage)
 for i in range(210):
  x=rand(-34,34);y=rand(17.6 if action else 10.2,33);l=rand(.46,3.98)
  ribbon('Foam',[((x+l*j/12,y+.12*sin(j*.68),-.019),(x+l*j/12,y+.12*sin(j*.68)+.094*sin(j*pi/12),-.019)) for j in range(13)],'Suds',stage)
 for i in range(473):
  x=rand(-15,15);y=rand(-8,7);r=rand(.011,.09)
  cylinder('Chip',(x,y,-.039),(x+.45*r,y,.39*r),r,random.choice(['Stone 0','Stone 3','Stone 4']),r*.61,5,stage)
action=os.getenv("VIEWS")=="action"
stage_beach()
exec(open("coast.py").read())
def shot(name,loc,tgt,lens,yaw,pitch,carpos,ang):
 cam=s.camera;cam.location=loc;cam.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(V(tgt)-V(loc)).length-1.2;cam.data.dof.aperture_fstop=6
 stage.rotation_euler.z=atan2(loc[0]-tgt[0],tgt[1]-loc[1]) if action else atan2(loc[0],-loc[1])
 head.rotation_euler.z=radians(yaw);gun.rotation_euler.x=-radians(pitch)
 root.location=carpos;root.rotation_euler.z=radians(ang)
 car.hide_render=name not in ['hero','action']
 s.render.filepath=os.path.join(D,os.getenv('OUT','source/work'),name+'.png')
 bpy.ops.render.render(write_still=True)
for name in os.getenv('VIEWS','hero,detail,top').split(','):
 if name=='hero':shot(name,(-13,-24,2.84),(-.59,-.25,7.19),32,19,2,(-6.19,-2.56,0),17)
 if name=='detail':shot(name,(9,-14,14.89),(0,-1.05,11.849),44.5,-4,2,(0,0,0),0)
 if name=='top':shot(name,(10,-11,31),(0,-.45,7.78),39,-19,0,(0,0,0),0)
 if name=='action':exec(open('action.py').read())
