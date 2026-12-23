import json
ran.seed(723)
exec(open('source/derby.py').read())
game=coll('11 | Gameplay • metres');baseC=coll('12 | High Tide • healthy')
def marker(name,p,ang=pi/2,size=1.4,**props):
 o=obj(name,None,game,p,ang-pi/2);o.empty_display_type='ARROWS';o.empty_display_size=size
 for k,v in props.items():o[k]=v
 return o
def trace(name,q,**props):
 c0=data.curves.new(name,'CURVE');c0.dimensions='3D';sp=c0.splines.new('POLY');sp.points.add(len(q)-1)
 sp.points.foreach_set('co',np.c_[q,np.ones(len(q))].astype('f').ravel())
 o=obj(name,c0,game);o.show_in_front=True
 for k,v in props.items():o[k]=v
 return o
marker('Tank',tank,size=4,asset='water-tank',front='-Y')
for word,v in [('Entry',88),('Repair',104),('Exit',120)]:marker('Garage_'+word,(32,v,17.09))
marker('PlayerStart',here(32,60,.09));marker('RaceGate',gate,0,4,barrier=lock.name,level='race-coast')
trace('GarageLine',[(32,v,height(32,v)+.09) for v in range(49,163)])
marker('RaceTransfer',(232,146,3.08),0)
for i,q in enumerate(lines,1):
 dx,dy,_=q[1]-q[0]
 marker('Spawn_%02d'%i,q[0],atan2(dy,dx),3,route=i)
 trace('SurferPath_%02d'%i,q,route=i,display_name=names[i-1],length_m=float(distance(q)),speed_mps=4.0)
 marker('Attack_%02d'%i,q[-1],atan2(104-q[-1,1],32-q[-1,0]))
for i,(a,v,ang) in enumerate([(-37,-44,0),(-31,-25,90),(26,-44,0),(45,-27,90),(-34,-62,180),(31,-62,0),(-25,36,90),(32,54,90),(32,151,90),(-84,25,90),(-148,66,0),(90,191,0),(131,-6,-90),(-126,203,90),(175,145,0),(-145,-38,35),(208,25,170),(-204,162,-28),(108,265,-110),(-74,130,-55),(139,49,90),(9,208,-90),(-152,137,15),(94,74,160)],1):marker('Recovery_%02d'%i,here(a,v,.25),radians(ang))
b=Batch()
b.box((0,0,.016),(7.97,7.97,.076),'317b70',bev=.035)
b.box((0,0,.051),(7.58,7.58,.027),'589c78')
for k in range(4):
 m=Matrix.Rotation(k*pi/2,3,'Z')
 for i in range(5):b.box(m@V(((i-2)*.96,-3.78,.074)),(.74,.095,.023),milk,m)
 for dx,dy in [(1.4,.25),(.25,1.4)]:b.box(m@V((-3.91+dx/2,-3.91+dy/2,.089)),(dx,dy,.04),butter,m)
 b.pole(m@V((3.42,3.42,.074)),m@V((3.42,3.42,.102)),.12,navy)
for dx,dy in [(.43,2.42),(2.42,.43)]:b.box((0,0,.089),(dx,dy,.04),'e1ffcf')
ring(b,Z*.08,1.7,.044,'a4d8af',X,Y,36)
b.save('Berth • 8 m',paint)
for j,(family,a,v,h0) in enumerate(plots,1):
 put('Berth • 8 m',hardware,(a,v,h0))
 o=marker('TowerSquare_%02d'%j,(a,v,h0+.11),size=4,side_m=8.,route=family)
 o.empty_display_type='CUBE';o.scale.z=.024
# Flat roof fishing sheds with a continuous collision volume under each deck.
b=Batch()
b.box((0,0,2.48),(11.2,11.2,5.21),aqua)
for k in range(4):
 m=Matrix.Rotation(k*pi/2,3,'Z')
 for j in range(19):b.box(m@V((0,-5.68,.14+j*.26)),(11.42,.17,.25),rgb(mint)*rand(.58,.92),m)
 for u in [-5.6,5.6]:b.box(m@V((u,-5.77,2.52)),(.33,.37,5.37),milk,m)
 for u in [-3.63,0,3.63]:
  for y0,w,z0,c0 in [(-5.79,2.5,2,milk),(-5.87,2.2,1.73,navy),(-5.93,.13,1.8,milk)]:
   b.box(m@V((u,y0,2.91)),(w,.14,z0),c0,m)
 b.box(m@V((0,-5.92,4.84)),(12.18,.37,.54),coral,m)
for k in range(24):b.box((k*.5-5.75,0,5.07),(.49,12,.26),pick(timbers))
b.save('Net shed • roof deck',paint)
loot=[]
for label,a,v,dx,dy,l,h in stunts:
 u,w=a+dx*l,v+dy*l
 if 'Loft' in label:put('Net shed • roof deck',hardware,(u,w,h-5.2))
 for side in [-1,1]:
  for j in [-13,-6,0]:
   put('Sail 2' if j==0 else 'Course stake',mark,here(a+j*dx+5.35*side*dy,v+j*dy-5.35*side*dx,-.1),atan2(dy,dx)-side*pi/2)
 loot.append((label,u,w,h if 'Loft' in label else height(u,w)))
 marker('Launch_'+label.replace(' ',''),here(a,v),atan2(dy,dx))
for label,a,v,h in [('Light Ledge',69,-52,14),('Gorge Flight',8,-44,18),('Spray',13,-12.55,12.1),('North Cut',-25,61,14.8),('West Bluff',-106,29,height(-106,29)),('Spring',1,18,16.02),('East Knoll',94,28,height(94,28)),('Windmill',66,202,height(66,202)+4)]:
 loot.append((label,a,v,h))
b=Batch()
for r in [1.97,2.35]:ring(b,Z*.12,r,.062,butter,X,Y,36)
for i in range(7):
 a=tau*i/7;p=polar(a)*1.84+Z*rand(.69,2.94)
 b.pole(p,p+Z*.68,.055,'ffde57',.012,6)
for i in range(2):
 for j in [-1,1]:
  p=V((0,0,3.2+i*.56));q=p+V((j*.89,0,.45))
  arm(b,p,q,.22,.21,butter)
b.save('Cache • gold glints',light)
for j,(label,a,v,h) in enumerate(loot,1):
 marker('Loot_%02d'%j,(a,v,h+.82),size=1.8,display_name=label)
 if j!=5:put('Salvage • prize',hardware,(a,v,h+.12),pi if j==1 else -.2)
 put('Cache • gold glints',mark,(a,v,h+.1),pi if j==1 else -.2)
exec(open('source/districts.py').read())
# The healthy state is kept separate so gameplay can substitute the destructible tank.
with data.libraries.load(os.path.abspath('../water-tank/water-tank.blend')) as (lib,dst):
 dst.objects=[n for n in lib.objects if n.startswith('HT_S0') and 'Blink' not in n]
for o in dst.objects:
 baseC.objects.link(o)
 if not o.parent:o.location+=V(tank)
for i in [-1,1]:
 p0=data.lights.new('Service lamps','AREA');p0.energy=600;p0.shape='DISK';p0.size=4;p0.color=(1,.83,.51)
 obj('Service lamps',p0,baseC,(32,104+i*8,21.9))
with open('work/layout.json','w') as file:
 json.dump(dict(lines=[q.tolist() for q in lines],loot=loot,plots=plots,gate=gate),file)
