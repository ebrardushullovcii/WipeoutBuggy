# Rendering-only foamy impact splines and droplets. No dynamics in exported assets.
import sys
sys.path.insert(0,os.path.abspath('source'));sys.dont_write_bytecode=True
exec(open('source/core.py').read())
random.seed(81)
def spray_object():
 m=bpy.data.meshes.new('Splash');m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new('Wash',m);sc.collection.objects.link(o)
 colors={'surf':'1bceef','blue':'0688ea','milk':'d7ffff','glow':'fff293','pop':'ffa704','ice':'6af7ff','coral':'ff2457','white':'ffffff'}
 for key,c in colors.items():
  mat=bpy.data.materials.new(key);mat.use_nodes=True;shader=mat.node_tree.nodes['Principled BSDF'];shader.inputs[0].default_value=tuple((n/255)**2.2 for n in bytes.fromhex(c))+(1,);shader.inputs['Roughness'].default_value=.24
  shader.inputs['Emission Color'].default_value=shader.inputs[0].default_value;shader.inputs['Emission Strength'].default_value=.33 if key in ('milk','white','glow','pop') else .115
  m.materials.append(mat)
 m.polygons.foreach_set('material_index',[list(colors).index(i) for i in ids]);m.polygons.foreach_set('use_smooth',[True]*len(ids))
def burst(p,size,limit=1):
 p=V(p)
 for j in range(19):
  t=tau*j/19;d=X*cos(t)+Y*sin(t)
  h=random.uniform(.3,1.06)*limit;rad=random.uniform(1,1.83)
  path=[p+size*(d*(rad*u+.153)+Z*h*(2.91*u-1.84*u*u)) for u in [0,.18,.42,.637,.797,1]]
  arc(path,[r*size for r in [.224,.191,.128,.066,.051,.013]],random.choice(['blue','surf','surf','ice']),7)
  for k in range(4):
   u=random.uniform(.65,1.31);r=random.uniform(.011,.067)*size
   pt=p+size*(d*(rad*u+.267)+Z*h*(3.17*u-1.84*u*u))+V((random.uniform(-.156,.156),0,random.uniform(-.13,.28)))*size
   ball(pt,(r,r,r*1.62),random.choice(['milk','surf','ice','white']),8,5,(0,cos(t),0))
  for k in range(9):
   r=random.uniform(.041,.169)*size
   pt=p+size*(d*random.uniform(.1,.89)+Z*random.uniform(.07,.391))
   ball(pt,(r*1.2,r,r),'milk' if k%3 else 'white',8,5)
def star(c,r,m):
 c=V(c)
 pts=[c+V((sin(i*pi/5+.33),0,cos(i*pi/5+.33)))*r*(.471 if i%2 else 1) for i in range(10)]
 for sign in [-1,1]:
  center=vtx(c+Y*.213*sign*r);q=[vtx(p) for p in pts]
  for i in range(10):f([center,q[i-1],q[i]],m,flip=sign<0)
if view=='wipeout':
 burst((-.977,-.285,.038),.86,1.084);burst((.137,.272,.012),1.089,1.091)
 for i in range(68):
  t=tau*i/68;d=random.uniform(.68,1.95);r=random.uniform(.084,.351)
  ball((-.309+1.16*d*cos(t),d*sin(t),.034),(r*1.637,r,.033),'milk' if i%4==0 else 'surf',10,4)
 for c,r in [((1.616,-.181,3.36),.196),((1.937,-.234,3.03),.089),((.128,.02,2.759),.129)]:star(c,r,'pop')
 for i in range(18):
  k=random.choice([-1,1]);y=random.uniform(-1.008,.97);h=random.uniform(.611,1.938);x=random.uniform(1.827,2.51)
  ball((k*x,y,h),(.053,.057,.118),'milk' if i%2 else 'surf',8,6,(0,k*.78,0))
else:
 burst((-5.794,-20.879,12.087),.519,1.532)
 burst((-4.615,-24.642,12.079),.538,1.078)
 burst((-2.994,-23.982,12.079),.392,1.01)
 for i in range(9):
  d=V((-.35,random.uniform(-.484,.514),random.uniform(.281,1.315)));p=V((-5.759,-20.936,12.579))
  tube([p,p+d*.43,p+d*.78],[.011,.041,.005],'glow' if i%2 else 'pop',6)
 p=V((-3.319,-22.144,15.272))
 ball(p,(.284,.264,.337),'coral',18,11,(.492,.829,0))
 tube([p+V((.128,-.08,.172)),p+V((.26,-.109,.253)),p+V((.351,-.139,.318))],[.135,.041,.101],'coral',10)
 for i in range(8):
  ball(p+V((random.uniform(.39,1.39),-.085,random.uniform(-.118,.355))),(.139,.043,.041),'ice' if i%3 else 'milk',7,4)
spray_object()
