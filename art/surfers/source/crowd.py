exec(open('source/stage.py').read())
random.seed(28);rand=random.uniform
s=stage();s.view_settings.exposure=-.245
car=bpy.data.collections['SUNSKIPPER 05 | Game mesh'];car.hide_render=False
for o in car.objects:
 if not o.parent:o.matrix_world=Matrix.Rotation(pi,4,'Z')@o.matrix_world
for name in ['Beach','Waves','Palms','Islets','Sand grains']:bpy.data.objects[name].hide_render=True
bpy.data.objects['Backdrop'].location.y=79
bpy.data.objects['Sky • clouds'].location.y=60
bpy.data.objects['Sky • clouds'].scale=(2.5,1,1.85)
bpy.data.objects['Tidal flat'].scale=(2.75,2.75,1)
bpy.data.objects['Sun'].rotation_euler=(.74,-.14,.41)
s.world.node_tree.nodes.get("Background").inputs[1].default_value=.62
def raw(name,verts,faces,mat,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(bpy.data.materials[mat]);me.polygons.foreach_set("use_smooth",[smooth]*len(faces))
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o);return o
def ribbon(name,rows,mat):
 return raw(name,[p for pair in rows for p in pair],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rows)-1)],mat)
def col(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,)
 m.use_nodes=True;m.node_tree.nodes.get("Principled BSDF").inputs[0].default_value=m.diffuse_color
 return name
coral=col('Papaya','ff421e');teal=col('Mint','00babc');cream=col('Vanilla','ffefba');gold=col('Butter','ffbd19');dark=col('Asphalt','293448')
def cyl(name,a,b,r,m,r2=None,n=10):
 a,b=V(a),V(b);d=(b-a).normalized();u=d.cross(V((0,1,0)) if abs(d.y)<.9 else V((1,0,0))).normalized();v=d.cross(u)
 o=raw(name,[p+r1*(u*cos(t*tau/n)+v*sin(t*tau/n)) for p,r1 in [(a,r),(b,r2 or r)] for t in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[list(range(n))[::-1],list(range(n,2*n))],m);return o
sand='Dune • mica';wet='Foreshore'
def shore(y):return -8.819+.45*sin(y*1.31)+.46*cos(y*.49)
def lane(y):return .55*sin(y*.223)
for side in [-1,1]:
 for j in range(-8,48):
  ribbon('Shoulder',[((side*5.861+lane(y),y,-.004),(side*6.189+lane(y),y,-.004)) for y in (j,j+1)],cream if j%2 else coral)
  ribbon('Ruts',[((side*5.827+lane(y),y,-.005),(side*6.25+lane(y),y,-.005)) for y in (j,j+1)],wet)
ribbon('Strand',[((shore(j),j,-.008),(21+lane(j),j,-.008)) for j in range(-10,55)],sand)
ribbon('Sandbar',[((shore(j)-1.08,j,-.06),(shore(j),j,-.008)) for j in range(-10,55)],wet)
for i in range(160):
 y=rand(-8,44);x=rand(-36,-9.3);l=rand(.4,2.65)
 ribbon('Whitecaps',[((x+.059*sin(y*4+k*.86),y+k*l/13,-.02),(x+.059*sin(y*4+k*.86)+.068*sin(k*pi/14),y+k*l/13,-.02)) for k in range(15)],'Suds')
for index in [-1,1]:
 for r in range(3):
  stripe=index*(.88+r*.115)
  def track(y):return lane(y)+stripe+.33*sin(y*.5)
  ribbon('Tracks',[((track(y)-.042,y,-.006),(track(y)+.042,y,-.006)) for y in [j*.25 for j in range(-28,171)]],wet)
 for j in range(-3,51):
  y=j*2.51
  if y>47:continue
  x=index*6.27+lane(y);h=.84+.1*cos(y)
  cyl('Post',(x,y,-.06),(x,y,h),.098,'Palm bark',.076)
  cyl('Post cap',(x,y,h-.245),(x,y,h+.015),.096,coral if j%2 else teal)
  cyl('Tape',(x,y,h-.164),(x,y,h-.095),.097,cream)
  if j>0:
   for k in range(6):
    def sp(t):return (x+(lane(y+2.51)-lane(y))*t,y+2.51*t,.701-.265*sin(pi*t))
    cyl('Hemp',sp(k/6),sp((k+1)/6),.033,cream,n=6)
  if j%4==1:
   cyl('Pole',(x,y,h),(x,y,3.62),.044,dark)
   for k,m in enumerate([coral,cream,gold,teal,cream]):
    q=[0,.48,.53,.76,.94,1];u,v=q[k:k+2]
    ribbon('Sail',[((x+index*.66*t,y+.17*sin(t*4),3.61-.25*t),(x+index*.66*t,y+.17*sin(t*4),1.46+.35*t)) for t in [u,(u+v)/2,v]],m)
def palm(x,y,h):
 lean=rand(-1.25,1.25)
 def pt(t):return V((x+lean*t*t,y+.27*sin(t*4),h*t-.15))
 for i in range(12):cyl('Coconut',pt(i/12),pt((i+1)/12),.047*h*(1-i*.036),'Palm bark' if i%3 else 'Palm rings',.043*h*(1-i*.036))
 for j in range(14):
  theta=2.399*j;d=V((cos(theta),sin(theta),0));v=V((d.y,-d.x,0));l=h*rand(.48,.83);b=.94-j*.068
  pts=[]
  for k in range(13):
   t=k/12;w=.12*l*sin(pi*t)**.73*(.53 if random.random()<.2 else 1);c=pt(1)+l*(d*t+V((0,0,t*(b-.732*t))))
   pts.extend([c+w*v,c+V((0,0,w*.6)),c-w*v])
  raw('Canopy',pts,[(k*3+i,k*3+i+1,k*3+i+4,k*3+i+3) for k in range(12) for i in [0,1]],'Frond '+str(random.randrange(4)),True)
for y in [1.3,7.3,15,17,23,31,36,42]:
 palm(7.67,y,rand(4.88,7.92))
for y in [4.2,14.7,29,36]:palm(-7.78,y,rand(4.87,6.82))
for i in range(265):
 y=rand(-6,28);x=rand(-6.85,6.85);r=rand(.007,.065)
 cyl('Chips',(x,y,-.036),(x+r*.35,y,.41*r),r,random.choice(['Stone 2','Stone 0','Stone 3']),r*.53,5)
for i in range(36):
 x=rand(10.5,16);y=rand(-1,46);h=rand(1.2,5.68);r=rand(2.3,4)
 cyl('Bluffs',(x,y,-.21),(x-.55,y,h),r,'Stone '+str(random.randint(0,4)),r*.65,n=8)
 cyl('Hedge',(x-.55,y,h-.34),(x-.7,y,h+.52),r*.774,'Frond '+str(random.randint(0,3)),r*.64,n=8)
# frozen frames from skinned rigs
def poses(name,frames):
 objs=add(name);out=[]
 for frame in frames:
  s.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
  out.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in objs if o.type=='MESH'])
 for o in objs:o.hide_render=True
 return out
kids=poses('surfer',[1,3,5,7,9,11,13,15,17,19]);boss=poses('tower-breaker',[1,5,9,12,16,22,26])
def actor(x,y,b=False):
 h=rand(.946,1.067);angle=-.072*x+rand(-.28,.28)
 for me in (random.choice(boss if b else kids) if y>12 else (boss[int(abs(x*5))%7] if b else kids[int((x+6)*4)%10])):
  o=bpy.data.objects.new('Stomper' if b else 'Grom',me);s.collection.objects.link(o);o.location=(x+lane(y),y,0);o.scale=(h,)*3;o.rotation_euler.z=angle
for x,y,b in [(-4.81,6.24,0),(-2.27,8.8,1),(.59,10.5,0),(2.47,7.47,0),(4.37,9.08,0),(-4.84,11.4,0),(-2.16,11.78,0),(-.32,13.22,0),(3.79,12.95,1)]:actor(x,y,b)
for j in range(11):
 for i in range(5):
  actor(-4.85+2.38*i+rand(-.318,.318),15.68+j*2.23+rand(-.65,.65),(j,i) in [(1,2),(3,0),(5,3),(8,1)])
shoot('crowd',(1.14,-6.81,4.19),(-.32,10.44,.03),33,13)
