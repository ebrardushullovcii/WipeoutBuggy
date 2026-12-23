random.seed(42)
# beach road tracking from the jetty past the pump
sun=B['Sun'];sun.rotation_euler=(.47,-.644,-.435)
B['Surf bounce'].location=(-13,-15,14)
B['Surf bounce'].data.energy=3280
B['Edge'].location=(5,-9,14);B['Edge'].data.energy=2920
coral=col('Salvage','ff562a');mint=col('Wash','00c9b6');cream=col('Snow','fff4c8');sunny=col('Sunrise','ffbb19')
def lane(y):return 4.1*sin((y+18)*.092)+.082*(y+18)+2.65*max(0,min(1,(y+12)/9))
for side in [-1,1]:
 for j in range(-44,20):
  def stripe(x,w,z,m):ribbon('Course',[((lane(y)+x-w,y,z),(lane(y)+x+w,y,z)) for y in [j,j+.5,j+1]],m)
  stripe(side*6.21,.255,-.004,wet)
  stripe(side*6.21,.17,.002,cream if j%2 else coral)
  for b in [-.124,0,.124]:stripe(side*1.14+b,.037,-.006,wet)
 for j in range(-14,6):
  y=j*2.84;x=lane(y)+side*6.54;h=rand(.71,.9)
  cylinder('Bollard',(x,y,-.05),(x,y,h),.102,'Palm bark',.082)
  cylinder('Cap',(x,y,h-.244),(x,y,h),.103,coral if j%2 else mint)
  cylinder('Trim',(x,y,h-.145),(x,y,h-.084),.104,cream)
  if side==1 and j%3==1:
   cylinder('Mast',(x,y,h),(x,y,4.45),.044,'Palm rings')
   for k,m in enumerate([coral,cream,sunny,mint,cream]):
    a,b=[0,.46,.51,.72,.94,1][k:k+2]
    ribbon('Banner',[((x+.18*sin(t*5),y+.88*t,4.43-.25*t),(x+.18*sin(t*5),y+.88*t,1.43+.68*t)) for t in [a,(a+b)/2,b]],m)
  if side==1:
   for k in range(6):
    def pt(t):return lane(y+t*2.84)+side*6.54,y+t*2.84,.66-.19*sin(t*pi)
    cylinder('Lanyard',pt(k/6),pt((k+1)/6),.028,cream,n=6)
for x,y,h in [(9,16,9.6),(11,13,6.9),(12,-7,5.6),(10,-29,10),(8,-30,7.2),(7,-34,8.2)]:
 palm(x,y,h,rand(-2.59,2.61),None)
# snapshot the approved rigs at different walk phases
def poses(name,frames):
 with bpy.data.libraries.load(os.path.abspath('../../surfers/'+name+'.blend')) as (a,b):b.objects=a.objects
 for o in b.objects:s.collection.objects.link(o)
 out=[]
 for f in frames:
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  out.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in b.objects if o.type=='MESH'])
 for o in b.objects:o.hide_render=True
 return out
kids=poses('surfer',[1,4,7,10,13,16,19]);boss=poses('tower-breaker',[1,6,12,18,24])
def actor(x,y,z=0,b=False,angle=0,roll=0,yaw=0):
 h=rand(.94,1.05)
 for mesh in random.choice(boss if b else kids):
  o=bpy.data.objects.new('Breaker' if b else 'Grom',mesh);s.collection.objects.link(o)
  o.location=(x,y,z);o.scale=(h,)*3;o.rotation_euler=(radians(angle),radians(roll),radians(yaw+228))
actor(0,-21,0,True,5,1,5)
for j in range(6):
 for i in range(5):
  y=-23.91-2.46*j+rand(-.31,.31);x=lane(y)+2.34*(i-2)+rand(-.35,.35)
  actor(x,y,0,(j,i) in [(0,1),(1,3),(2,0),(3,2),(5,4)],rand(0,10),rand(-4,4),rand(-14,25))
for x,y in [(4,-17.96),(5.31,-20.77),(-4.96,-22.18),(2.89,-22.46),(-3.8,-24.82)]:
 actor(x,y,0,False,7,-5,18)
surf=col('Riptide','00b9fa');foam=col('Spindrift','ddffff');beamIce=col('Glass','47efff');azure=col('Aquifer','1748e0')
for mat in [surf,beamIce,foam,azure]:
 b=bpy.data.materials[mat].node_tree.nodes['Principled BSDF']
 b.inputs['Roughness'].default_value=.177
 b.inputs['Coat Weight'].default_value=.36
 b.inputs['Emission Color'].default_value=b.inputs[0].default_value;b.inputs['Emission Strength'].default_value=.37
def sweep(pts,radii,m,n=9):
 verts=[];faces=[]
 for i,q in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  if not i:u,v,t=frame(t)
  else:v=t.cross(u).normalized();u=v.cross(t)
  for j in range(n):
   a=tau*j/n;verts.append(q+radii[i]*(u*cos(a)+v*sin(a)))
   k=i*n+j;l=i*n+(j+1)%n
   if i:faces.append((k-n,l-n,l,k))
 raw('Spray',verts,faces,m,True)
def splash(p,d,length,r,m):
 sweep([p+d*(length*(j/6-.5)) for j in range(7)],[r*sin(pi*j/6)**.6 for j in range(7)],m,7)
# Ice prison on the lead breaker
glass=col('Rime veil','28cbff')
b=bpy.data.materials[glass];nt=b.node_tree;n=nt.nodes;l=nt.links.new
pr=n.get('Principled BSDF');pr.inputs['Roughness'].default_value=.19
m=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.64,.939,1,1)
m.inputs[0].default_value=.19;l(tr.outputs[0],m.inputs[1]);l(pr.outputs[0],m.inputs[2]);l(m.outputs[0],n.get('Material Output').inputs[0])
core=col('Zero filament','adffff')
b=bpy.data.materials[core].node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(.27,.956,1,1);b.inputs['Emission Strength'].default_value=3.6
F0=F*21
def prison(p,ht,r,m):
 u,v,w=frame(ht)
 h=ht.length
 rows=[]
 for f,g in [(0,.782),(.129,1),(.822,.884),(.969,.573),(1,.04)]:
  rows.append([p+w*h*f+g*r*(u*cos(i*pi/4+.219)+v*sin(i*pi/4+.219)) for i in range(8)])
 raw('Frozen solid',sum(rows,[]),[(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(4) for i in range(8)],m)
 for j in range(8):
  sweep([row[j] for row in rows],[.046,.054,.026,.033,.02],beamIce,6)
  if j%2:sweep([rows[2][j],rows[2][(j+1)%8]],[.029,.049],foam)
prison(F0,Z*4.822,2.158,glass)
start()
for j in range(23):
 d=polar(j*tau/23);p=F0+rand(1.16,2.75)*d
 v=(d*rand(.243,1.32)+Z).normalized()
 crystal(p-Z*.203,v,rand(.843,2.791) if d.x>-.49 else rand(.512,1.58),rand(.216,.638))
for i in range(65):
 d=polar(rand(0,tau));p=F0+d*rand(2.12,3.81)+Z*rand(.288,4.821)
 crystal(p,(d+Z*.492).normalized(),rand(.173,.717),rand(.048,.201))
for i in range(9):
 d=polar(rand(0,tau));star(F0+d*rand(1.916,3.766)+Z*rand(.468,5.78),-X,rand(.153,.444),white)
for j in range(3):
 ball(F0,(3.87-.723*j,4.89-.743*j,.073+j*.039),[ice,frost,sky][j],26,6)
obj=finish('Freeze burst',O)
pitch=degrees(atan2(H.z-2.653,21-2.51))
place(0,6,O,0,pitch)
d=F*cos(radians(pitch))-Z*sin(radians(pitch));end=F0+Z*2.653;startpoint=H+d*5.579;u,v,_=frame(d)
sweep([startpoint,end],[.342,.516],core,20)
for j in range(7):
 a=tau*j/7
 def pt(t):
  th=a+10.447*t
  return startpoint.lerp(end,t)+(u*cos(th)+v*sin(th))*(.416+.131*t+.12*cos(12*t+a)+.376*t**6)
 sweep([pt(t/72) for t in range(73)],[.084+.058*(.5+.5*sin(a+t*.156)) for t in range(73)],[azure,beamIce,surf][j%3],7)
for j in range(3):
 t=.118+.285*j;p=startpoint.lerp(end,t)
 pts=[p+(u*cos(tau*k/36)+v*sin(tau*k/36))*(.92+.148*j) for k in range(37)]
 sweep(pts,[.057]*37,beamIce,7)
for i in range(89):
 a=rand(0,tau);t=rand(.04,.98)
 splash(startpoint.lerp(end,t)+(u*cos(a)+v*sin(a))*rand(.61,1.438),d,rand(.177,1.347),rand(.018,.071),random.choice([core,foam,beamIce]))
shot('action',(-32,-17.46,7.88),(0,-10.458,9.325),26.9,0,0,(-7.58,-9.21,0),-42)
