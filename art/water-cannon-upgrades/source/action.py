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
for x,y,h in [(9,5,10.6),(11,2,7.9),(12,-8,6.4),(10,-31,8.5),(8,-33,6.1),(7,-34,8.2)]:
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
for args in [(-5.23,-22.1,7.21,False,60,-14,6),(-2.17,-24.96,11.89,False,108,22,-14),(2.57,-20.89,7.34,True,53,12,-4),(-1.42,-22.1,.73,False,31,5,18),(-5.53,-21.7,1.44,False,33,-6,15),(3.74,-16.36,.5,False,19,7,-8),(-.92,-18.81,6.98,False,49,9,9),(-4.7,-24.02,4.63,False,79,30,52),(2.18,-24.89,5.81,False,131,-42,27)]:actor(*args)
for j in range(6):
 for i in range(5):
  y=-23.76-2.12*j+rand(-.31,.31);x=lane(y)+2.34*(i-2)+rand(-.35,.35)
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
tower(6,0,0,0,0,19)
ang=radians(19)
for side in S:
 def pos(t):
  y=6.09*cos(ang)+t*(18.19-6.09*cos(ang))
  return H+X*(side*(1.634+.568*t))+F*(y+.183*sin(ang))-Z*(y*tan(ang)+1.706*t*t-.183*cos(ang))
 def spiral(t,a):return X*cos(a+t*5.31)+(Z*cos(ang)+F*sin(ang))*sin(a+t*5.31)
 def rad(t):return .921-.153*sin(pi*t)+.769*t**3+.042*cos(t*29)
 sweep([pos(j/80) for j in range(81)],[rad(j/80) for j in range(81)],surf,24)
 for i in range(19):
  a=tau*i/19;w=rand(.052,.178)
  ts=[j/58 for j in range(59)]
  sweep([pos(t)+spiral(t,a)*rad(t)*(.94+.093*cos(a*8+t*18)) for t in ts],[w*(1+.32*sin(t*28+a)) for t in ts],random.choice([foam,ice,ice,surf,azure]),8)
 for i in range(69):
  a=rand(0,tau);t=rand(.02,.985);d=F*cos(ang)-Z*sin(ang);r=rand(.021,.103)
  splash(pos(t)+spiral(t,a)*(rad(t)+rand(.15,.44+t*.66)),d,rand(.14,1.63),r,random.choice([ice,foam,foam]))
# Arcing sheet, broken curling lip, churn in its wake
profile=[(-8,.09),(-6,.338),(-3,.947),(-1,2.04),(-.44,3.51),(.233,4.407),(1.238,4.85),(2.306,4.767),(3.032,4.18),(3.422,3.279),(3.384,2.75),(2.957,2.71),(2.548,3.463),(1.844,3.747),(1.274,3.367),(1.233,2.532),(1.782,1.071),(3.372,.17),(4.44,.024)]
def roller(x,j):
 y,z=profile[j]
 return V((x+(.272*sin(j*.921)+.366*cos(j*2.1))*(x/7)**5,-17.936-y+.044*x*x+.267*sin(x*1.05)+.834*cos(x*3.166)*max(0,(3-j)/3),.028+z*(1-.0049*x*x+.041*cos(x*2.1))))
for j in range(len(profile)-1):
 m=[ice,surf,surf,azure,surf,ice,ice,foam,foam,ice,surf,surf,azure,azure,surf,azure,surf,ice][j]
 ribbon('Breaker',[(roller(k/5,j),roller(k/5,j+1)) for k in range(-35,36)],m)
for sd in S:
 edge=[roller(7*sd,j) for j in range(len(profile))]
 raw('Curl',edge,[list(range(len(edge)))],surf)
 for j in (3,5,7,8,9,12,14,15,16):
  p=roller(7*sd,j)
  splash(p,Y,rand(.652,1.953),rand(.337,.698),random.choice([ice,surf,foam]))
for i in range(105):
 x=rand(-7,7);p=roller(x,random.choice([6,7,8,9]))
 splash(p+Z*rand(-.254,.465),X,rand(.51,1.711),rand(.18,.528),random.choice([ice,foam,foam]))
 splash(p+Z*rand(.66,1.846)+F*rand(-.65,1.55),F+Z*.546,rand(.185,.742),rand(.069,.209),random.choice([ice,foam]))
for i in range(67):
 x=rand(-6.85,6.85)
 path=[roller(x+sin(j*.27)*.2,j)+Z*.089 for j in range(8)]
 sweep(path,[rand(.018,.125) for _ in path],random.choice([foam,ice,surf]))
for i in range(172):
 p=V((rand(-6.61,6.61),rand(-21.644,-11.38),.08))
 splash(p,F,rand(.721,3.72),rand(.09,.299),random.choice([foam,surf,ice]))
for side in S:
 for i in range(22):
  d=polar(rand(0,tau));l=rand(1.31,4.2);h=rand(.85,5.26);r=rand(.13,.42)
  def jet(t):return V((side*5.5,-17.31,.13))+d*l*t+Z*h*(t*1.81-t*t*1.23)+F*1.5*t
  ts=[j/13 for j in range(14)]
  sweep([jet(t) for t in ts],[r*(1-t*.99)**.89 for t in ts],random.choice([ice,surf,foam]))
  for j in range(4):
   t=rand(.7,1.29);splash(jet(t)+Z*rand(-.34,.34)+polar(rand(0,tau))*rand(0,.51),d,rand(.124,.584),rand(.039,.138),random.choice([foam,ice]))
root.location=(-7.41,-8.62,0);root.rotation_euler.z=-.663
for i in range(180):
 q=roller(-7,random.randrange(16))
 splash(q+polar(rand(0,tau))*rand(.07,.66),polar(rand(0,tau)),rand(.51,1.84),rand(.096,.266),random.choice([foam,ice,foam,surf]))
shot('action',(-33,-26,11.4),(-.26,-13,10.933),26.1)
