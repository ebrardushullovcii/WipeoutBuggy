exec(compile(open('build.py').read(),'build.py','exec'))
assets=list(s.objects)
with bpy.data.libraries.load(os.path.abspath('../../hero-buggy/buggy.blend')) as (src,dst):dst.scenes=src.scenes
scene=dst.scenes[0]
bpy.context.window.scene=scene
s=scene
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
 def shore(x):return (15 if action else 14.9)+.61*sin(x*.577)+.37*sin(x*1.12)
 ribbon('Strand',[((x,-95,-.012),(x,shore(x),-.012)) for x in range(-52,53)],sand,stage)
 ribbon('Wash',[((x,shore(x),-.015),(x,shore(x)+1.96,-.041)) for x in range(-52,53)],wet,stage)
 for i in range(210):
  x=rand(-34,34);y=rand(17.6 if action else 17.2,33);l=rand(.46,3.98)
  ribbon('Foam',[((x+l*j/12,y+.12*sin(j*.68),-.019),(x+l*j/12,y+.12*sin(j*.68)+.094*sin(j*pi/12),-.019)) for j in range(13)],'Suds',stage)
 for i in range(473):
  x=rand(-15,15);y=rand(-8,7);r=rand(.011,.09)
  cylinder('Chip',(x,y,-.039),(x+.45*r,y,.39*r),r,random.choice(['Stone 0','Stone 3','Stone 4']),r*.61,5,stage)
action=os.getenv("VIEWS")=="action"
stage_beach()
exec(open("coast.py").read())
def tower(f,p,x,y,yaw=0,angle=0):
 obs={o:o.copy() for o in assets if visible(o,f,p)}
 for o,b in obs.items():
  b.parent=obs.get(o.parent);s.collection.objects.link(b)
 obs[base].location=(x,y,0)
 obs[head].rotation_euler.z=radians(yaw);obs[tilt].rotation_euler.x=radians(angle)
 return obs
def shot(name,loc,tgt,lens,ortho=False):
 cam=s.camera;cam.location=loc;cam.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler()
 cam.data.dof.use_dof=False
 if ortho:cam.data.type='ORTHO';cam.data.ortho_scale=lens
 else:cam.data.lens=lens
 stage.rotation_euler.z=atan2(loc[0]-tgt[0],tgt[1]-loc[1])
 s.render.filepath=os.path.join(D,os.getenv('OUT','work'),name+'.png')
 bpy.ops.render.render(write_still=True)
view=os.getenv('VIEWS','flood')
if view in ('flood','pressure'):
 B['Backdrop'].location=(0,100,49);B['Backdrop'].scale=(10,1,7)
 B['Sky • clouds'].location=(0,54,13);B['Sky • clouds'].scale=(4,1,3.4)
 B['Surf bounce'].location=(-11,-22,26);B['Surf bounce'].data.energy=8400;B['Edge'].location=(6,12,26);B['Edge'].data.energy=8950
 font=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','screens','fonts','ArchivoBlack-Regular.ttf'))
 navy=col('Depth','203648')
 for i,x in enumerate(([-32.5,-21.49,-10.42,1.13,14.02,31.59] if view=='flood' else [-29.23,-17.98,-6.81,4.69,16.36,29.46])):
  t=i+1
  tower(t if view=='flood' else 0,t if view=='pressure' else 0,x,0,(32 if view=='flood' else 25)-x*.455,3)
  c=bpy.data.curves.new('Number','FONT');c.body=str(t);c.font=font;c.size=2.63;c.extrude=.13;c.bevel_depth=.041;c.align_x='CENTER'
  o=B.new('Number',c);s.collection.objects.link(o);o.location=(x*118/126,-8,.023);o.rotation_euler=(radians(83),0,0);c.materials.append(bpy.data.materials[navy])
 root.location=(-24.98 if view=='flood' else -21.87,-6.61,0);root.rotation_euler.z=.44
 for x,y,h,l in [(-45,16,12,3),(50,18,13,-3),(-16,24,6,2),(11,22,5,-2)]:palm(x,y,h,l)
 shot('path-'+view,(2.5,-126,20),(2.5,0,11.17),55 if view=='flood' else 60)
if view=='hero':
 tower(6,0,-8.63,0,26,6)
 tower(0,6,8.68,0,-38,4)
 root.location=(0,-4.47,0);root.rotation_euler.z=-.593
 for x,y,h,l in [(-24,8,13.2,2),(24,8,13.7,-2),(-20,10,8.5,1.8),(20,11,8,-2)]:palm(x,y,h,l)
 B['Edge'].location=(4,12,23);B['Edge'].data.energy=7800
 B['Surf bounce'].location=(-9,-14,19);B['Surf bounce'].data.energy=4760
 shot('hero',(0,-51,12.86),(0,0,11.94),37.5)
if view=='top':
 tower(6,0,-12.9,0,22,4);tower(0,0,0,0,29,4);tower(0,6,12.9,0,32,4)
 car.hide_render=True
 shot('top',(-.57,-23,53),(-.57,0,10.3),49,True)
if view=='action':exec(open('action.py').read())
if view in ['mix1','mix2']:
 opts=[(f,p) for f,p in mixes if f*p!=0]
 car.hide_render=True
 if view=='mix2':opts=opts[10:]
 for i,(f,p) in enumerate(opts[:10]):
  tower(f,p,18*(i%5-2),0,35 if i<5 else -32,14 if i<5 else -8)[base].location.z=28 if i<5 else 0
 shot(view,(0,-121,28),(0,0,26),93,True)
