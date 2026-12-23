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
for x,y,h in [(9,5,10.6),(11,2,7.9),(12,-8,6.4),(10,-27,10),(8,-30,7.2),(7,-34,8.2)]:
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
for args in [(-5.23,-18.9,3.34,False,60,-14,6),(-2.17,-22.56,5.68,False,108,22,-14),(2.57,-20.39,3.87,True,53,12,-4),(-1.42,-22.1,.73,False,31,5,18),(-5.53,-21.7,1.44,False,33,-6,15),(3.74,-16.36,.5,False,19,7,-8),(-.92,-18.49,1.6,False,49,9,9)]:actor(*args)
for j in range(6):
 for i in range(5):
  y=-23.76-2.46*j+rand(-.31,.31);x=lane(y)+2.34*(i-2)+rand(-.35,.35)
  actor(x,y,0,(j,i) in [(0,1),(1,3),(2,0),(3,2),(5,4)],rand(0,10),rand(-4,4),rand(-14,25))
# falling, twisting jet
surf=col('Riptide','00b9fa');foam=col('Spindrift','ddffff');ice=col('Glass','47efff');azure=col('Aquifer','008ce8')
for mat in [surf,ice,foam,azure]:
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
ang=radians(26);L=19.2
def pos(t):
 y=5.22*cos(ang)+t*(L-5.22*cos(ang))
 return H+F*y-Z*(y*tan(ang)+2.43*t*t)
def spiral(t,a):return X*cos(a+t*4.46)+(Z*cos(ang)+F*sin(ang))*sin(a+t*4.46)
def rad(t):return .79-.175*sin(pi*t)+.46*t**3+.042*cos(t*29)
sweep([pos(j/80) for j in range(81)],[rad(j/80) for j in range(81)],surf,24)
for i in range(22):
 a=tau*i/22;w=rand(.058,.183)
 ts=[j/70 for j in range(71)]
 sweep([pos(t)+spiral(t,a)*rad(t)*(.94+.093*cos(a*8+t*18)) for t in ts],[w*(1+.32*sin(t*28+a)) for t in ts],random.choice([foam,ice,ice,surf,azure]),8)
for i in range(74):
 a=rand(0,tau);t=rand(.02,.985);d=F*cos(ang)-Z*sin(ang);r=rand(.021,.103)
 splash(pos(t)+spiral(t,a)*(rad(t)+rand(.15,.44+t*.66)),d,rand(.14,1.63),r,random.choice([ice,foam,foam]))
impact=pos(1)
for i in range(30):
 d=polar(rand(0,tau));l=rand(1.31,5.2);h=rand(.35,3.26);r=rand(.13,.42)
 def jet(t):return impact+d*l*t+Z*h*(t*1.81-t*t*1.23)+F*1.5*t
 ts=[j/13 for j in range(14)]
 sweep([jet(t) for t in ts],[r*(1-t*.99)**.89 for t in ts],random.choice([ice,surf,foam]))
 for j in range(5):
  t=rand(.7,1.29);splash(jet(t)+Z*rand(-.34,.34)+polar(rand(0,tau))*rand(0,.51),d,rand(.124,.584),rand(.039,.138),random.choice([foam,ice]))
for i in range(106):
 a=rand(0,tau);r=rand(.37,4.9);p=impact+polar(a)*r;p.z=rand(0,.164)
 splash(p,polar(a),rand(.48,2.266),rand(.129,.372)*(1-r*.118),random.choice([foam,foam,ice]))
shot('action',(-25.09,-9.65,6.04),(0,-11.48,6.61),23.4,0,-26,(-6.72,-6.51,0),-46)
