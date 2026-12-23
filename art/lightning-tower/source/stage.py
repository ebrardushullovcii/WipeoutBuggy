# Shared beach stage for all shots, the water cannon's set-up. env: PCT, SPP, OUT
exec(compile(open('build.py').read().split("if 'save' in sys.argv")[0],'build.py','exec'))
from tiers import *
ART=os.path.abspath('../..')
with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (src,dst):dst.scenes=src.scenes
s=dst.scenes[0];bpy.context.window.scene=s
B=bpy.data.objects;car=bpy.data.collections['HERO BUGGY']
root=B.new('Car',None);s.collection.objects.link(root)
for ob in car.objects:
 if not ob.parent:ob.parent=root
stage=B['Shoreline • turntable'];stage.rotation_euler.z=0
for n in['Beach','Waves','Palms','Islets','Sand grains']:B[n].hide_render=True
s.world.node_tree.nodes['Background'].inputs[1].default_value=.52
s.view_settings.exposure=-.255
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX';p.get_devices()
for dev in p.devices:dev.use=dev.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=int(os.getenv('SPP','24'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=16
s.cycles.sample_clamp_indirect=4
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=int(os.getenv('PCT','50'))
s.render.image_settings.file_format='PNG';s.render.use_persistent_data=False
def bloom(strength=.35,size=.5,threshold=1.6):
 g=bpy.data.node_groups.new('Bloom','CompositorNodeTree');g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 r=g.nodes.new('CompositorNodeRLayers');r.scene=s;q=g.nodes.new('CompositorNodeGlare');o=g.nodes.new('NodeGroupOutput')
 q.inputs['Type'].default_value='Bloom'
 for k,v in(('Threshold',threshold),('Strength',strength),('Size',size)):q.inputs[k].default_value=v
 g.links.new(r.outputs['Image'],q.inputs['Image']);g.links.new(q.outputs['Image'],o.inputs[0]);s.compositing_node_group=g
rand=random.uniform;random.seed(43)
def raw(name,verts,faces,mat,smooth=False,parent=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(bpy.data.materials[mat]);me.polygons.foreach_set('use_smooth',[smooth]*len(faces))
 o=B.new(name,me);s.collection.objects.link(o);o.parent=parent;return o
def ribbon(name,rows,mat,parent=None):return raw(name,[p for q in rows for p in q],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rows)-1)],mat,False,parent)
def col(name,c,em=0):
 m=bpy.data.materials.new(name);m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,);m.use_nodes=True
 b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=m.diffuse_color;b.inputs['Emission Color'].default_value=m.diffuse_color;b.inputs['Emission Strength'].default_value=em;return m.name
def cylinder(name,a,b,r,m,r2=None,n=10,parent=None):
 a,b=V(a),V(b);u,v,d=frame(b-a)
 return raw(name,[p+r1*(u*cos(t*tau/n)+v*sin(t*tau/n)) for p,r1 in[(a,r),(b,r2 or r)] for t in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[list(range(n))[::-1],list(range(n,2*n))],m,False,parent)
sand='Dune • mica';wet='Foreshore'
def beach(y0=7.9,W=52,chips=473,area=(15,-8,7),foam=210,far=33):
 shore=lambda x:y0+.61*sin(x*.577)+.37*sin(x*1.12)
 ribbon('Strand',[((x,-60,-.012),(x,shore(x),-.012)) for x in range(-W,W+1)],sand,stage)
 ribbon('Wash',[((x,shore(x),-.015),(x,shore(x)+1.96,-.041)) for x in range(-W,W+1)],wet,stage)
 for i in range(foam):
  x=rand(-W*.65,W*.65);y=rand(y0+2.3,far);l=rand(.46,3.98)
  ribbon('Foam',[((x+l*j/12,y+.12*sin(j*.68),-.019),(x+l*j/12,y+.12*sin(j*.68)+.094*sin(j*pi/12),-.019)) for j in range(13)],'Suds',stage)
 for i in range(chips):
  x=rand(-area[0],area[0]);y=rand(area[1],area[2]);r=rand(.011,.09)
  cylinder('Chip',(x,y,-.039),(x+.45*r,y,.39*r),r,random.choice(['Stone 0','Stone 3','Stone 4']),r*.61,5,stage)
def palm(x,y,h,lean,parent=stage):
 pt=lambda t:V((x+lean*t**1.59,y+.49*sin(t*4.1),h*t-.155))
 for i in range(15):cylinder('Trunk',pt(i/15),pt((i+1)/15),.049*h*(1-i*.034),'Palm bark' if i%3 else 'Palm rings',.044*h*(1-i*.034),10,parent)
 for j in range(15):
  theta=2.399*j;d=polar(theta);v=V((d.y,-d.x,0));l=h*rand(.44,.763);b=1.01-j*.068;pts=[]
  for k in range(15):
   t=k/14;w=.118*l*sin(pi*t)**.71*(.36 if random.random()<.21 else 1);c=pt(1)+l*(d*t+Z*t*(b-.78*t));pts.extend([c+w*v,c+Z*w*.64,c-w*v])
  raw('Palm',pts,[(k*3+i,k*3+i+1,k*3+i+4,k*3+i+3) for k in range(14) for i in[0,1]],'Frond '+str(random.randrange(4)),True,parent)
def rocks(x,y=5.5,n=9):
 for j in range(n):
  a=x+rand(-2.7,2.7);q=y+rand(-1.5,1.5);r=rand(.56,1.46);cylinder('Rock',(a,q,-.3),(a+.4,q,rand(.33,1.28)),r,'Stone '+str(random.randrange(4)),r*.58,10,stage)
def lights(sun=(.768,-.295,.612),a=((-7,-8,14),2100,9),b=((2,7,17),3650,7)):
 for l,(h,e,size) in(('Surf bounce',a),('Edge',b)):
  o=B[l];o.location=h;o.data.energy=e;o.data.size=size;o.rotation_euler=(Z*7-V(h)).to_track_quat('-Z','Y').to_euler()
 B['Sun'].rotation_euler=sun
def backdrop(y=76,z=39.55,sc=(6,1,5),cy=61,cz=13,cs=(3,1,3.35)):
 B['Backdrop'].location.y=y;B['Backdrop'].location.z=z;B['Backdrop'].scale=sc
 B['Sky • clouds'].location=(0,cy,cz);B['Sky • clouds'].scale=cs;B['Tidal flat'].scale=(6,6,1)
def tower(st,ov,loc=O,yaw=0,head=0,jaw=4,extra=None):
 'an instance showing exactly the parts the tier table lists'
 show=set(visible(st,ov));m={}
 for n,o in P.items():
  if n not in show:continue
  c=B.new(n,o.data);s.collection.objects.link(c);c.location=o.location;m[n]=c
 for n,c in m.items():
  if P[n].parent:c.parent=m[P[n].parent.name]
 m['LW_Body'].location=loc;m['LW_Body'].rotation_euler.z=radians(yaw);m['LW_Head'].rotation_euler.z=radians(head);m['LW_Jaw'].rotation_euler.x=radians(jaw)
 if 'O6_Battery' in m:m['O2_Stars'].rotation_euler.z=radians(36)
 if extra:
  for n,(ax,a) in extra.items():
   if n in m:m[n].rotation_euler['XYZ'.index(ax)]=radians(a)
 return m
def shoot(name,loc,tgt,lens,follow=True,fstop=6,ortho=None):
 cam=s.camera;loc=V(loc);tgt=V(tgt);cam.location=loc;cam.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.clip_end=400
 cam.data.dof.use_dof=bool(fstop);cam.data.dof.focus_distance=(tgt-loc).length-1.2
 if fstop:cam.data.dof.aperture_fstop=fstop
 if follow:stage.rotation_euler.z=atan2(loc.x,-loc.y)
 s.render.filepath=os.path.join(os.path.abspath(os.getenv('OUT','work')),name+'.png');bpy.ops.render.render(write_still=True)
