# A continuous top from edge to edge. Wood joints, guides and paint have no side faces.
def stripe(b,origin,span,c):
 for j in [-1,1]:
  v=V(origin)
  b.add([v+V((j*x,y,0)) for x,y in [(0,0),(span,-1.5),(span,-.64),(0,.86)]],[(0,1,2,3) if j>0 else (3,2,1,0)],c)
def lane_quad(batch,points,color):
 batch.add(points,[(0,1,2,3)],color)
def arrows(batch,top,stations,lanes,span):
 for l in stations:
  for center in lanes:
   for side in [-1,1]:
    for k,c in enumerate([navy,butter,milk]):
     u=l+k*.41
     for n in range(6):
      a=n*span/6;b=a+span/6
      pts=[top(u-x*.47+delta,center+x*side)+Z*.031 for x,delta in [(a,0),(b,0),(b,.41),(a,.41)]]
      lane_quad(batch,pts if side==1 else pts[::-1],c)
for i,name in enumerate(['Needle Pier','Flume Nine']):
 a0,a1=cuts[i];distance=cutlen(i);t=yaw(a0)
 b=Batch();r=shortcut_width(i,distance/2)
 def chord(l,u=0,z=0):return V(short(i,l,u))+Z*z
 # Boards are continuous across the two flared mouths, including the fork and join.
 for n in range(324):
  ll=[n*distance/324,(n+1)*distance/324]
  points=[]
  for d in ll:
   w=shortcut_width(i,d)
   points.append([chord(d,u) for u in [-w,-w+.16,-w+.65,-w+.79,0,w-.79,w-.65,w-.16,w]])
  tone=pick(timbers) if not i else pick([aqua,'2eb8b0','267882','309995'])
  guide=butter if (n//4)%2 else navy
  for k,c in enumerate([navy,guide,milk,tone,tone,milk,guide,navy]):
   lane_quad(b,[points[0][k],points[0][k+1],points[1][k+1],points[1][k]],c)
 b.save(name+' • boardwalk',wood,road)
 b=Batch()
 for j in [-1,1]:
  for d in np.linspace(0,distance,27):
   p=chord(d,j*(shortcut_width(i,d)-.39),-.42)
   if d>0:b.pole(prev,p,.39,navy if i==0 else coral,n=12)
   prev=p
   if d<57 or d>distance-57:continue
   q=chord(d,j*(r-.37))
   b.pole(q-Z*26,q-Z*.38,.34,'954629' if not i else iron,.33,10)
   for h in [-1.92,-1.57,-1.22]:b.pole(q+Z*h,q+Z*(h+.29),.353,milk if h==-1.57 else coral)
   for k in [-1,1]:b.pole(q-Z*3.72,q-Z*.57+fwd(a0)*k*3,.166,'b56137')
  for d in [57,distance-57]:
   put('Sail 2',mark,chord(d,j*(r+.78),-.42),t+pi*(j<0),1.13)
 arrows(b,chord,[17.7,21.2,24.7,67,103,142],[-2.52,2.52],2.21)
 for n in range(5):
  d=48+n*22.5;point(name+' • line %d'%n,chord(d,0,.14),t)
  point(name+' • recover %d'%n,chord(max(56,d)+5,0,.59),t,forward_speed=19)
 point(name+' • fork',chord(0),t,main_m=float(a0));point(name+' • join',chord(distance),t,main_m=float(a1))
 b.save(name+' • bents',paint,hardware)

for i,(d,g,m,h,gap) in enumerate(jumps):
 b=Batch()
 # Wing tops interpolate all the way to the surrounding earth. Keep the same
 # lateral samples from the foot to the lip to avoid pinching on a diagonal.
 uu=sorted(set(list(range(-27,28))+[-14.82,-14.03,14.03,14.82]))
 def kick(l,u):
  p=at(l,u);p.z=ramp_z(i,l,u)
  # End directly on the triangulated shoulder. Avoid a step even for a sideways wheel.
  if abs(u)==27:
   col=(p.x-x[0,0])/1.5;row=(p.y-y[0,0])/1.5
   ix,iy=int(col),int(row)
   dx,dy=col-ix,row-iy
   a=H[iy,ix];b=H[iy+1,ix+1]
   p.z=(a*(1-dx)+H[iy,ix+1]*(dx-dy)+b*dy if dx>=dy else a*(1-dy)+H[iy+1,ix]*(dy-dx)+b*dx)
  return p
 wings=Batch()
 rows=[[kick(d-20+k*.5,u) for u in uu] for k in range(41)]
 for k in range(40):
  tone=pick(timbers)
  for j,u in enumerate(uu[:-1]):
   w=abs((u+uu[j+1])*.5)
   color=tone
   if w>15:
    f=ease(15,23,w)
    color=(rgb('eab25e')*(1-f)+rgb('a2c344' if i==0 else 'e57335')*f)*(.95+.045*sin(k*.33+u))
   elif w>14.82:color=navy
   elif w>14:color=milk if (k//3)%2 else coral
   lane_quad(wings if w>15 else b,[rows[k][j],rows[k][j+1],rows[k+1][j+1],rows[k+1][j]],color)
 b.save('Kick %d • deck'%(i+1),wood,road)
 wings.save('Runout %d • sand'%(i+1),soil,road)
 b=Batch()
 arrows(b,kick,[d-14,d-9.6,d-5.2,d-1.56],[-9,0,9],3.66)
 for j in [-1,1]:
  for l in [d-19,d-10,d-1.5]:
   put('Sail 0',mark,kick(l,j*15.45),yaw(d)+pi*(j<0),1.65)
  for l in [d+gap+3,d+gap+15]:
   put('Sail 1',mark,at(l,j*(racing(l)+.85)),yaw(d)+pi*(j<0),1.66)
 marker('Jump %d • lip'%(i+1),d,gap_m=gap)
 marker('Jump %d • catch'%(i+1),d+gap)
 marker('Jump %d • miss reset'%(i+1),d+gap+7,0,.63,forward_speed=21)
 # Retaining walls dress the void only. They never participate in collision.
 for j in range(7):
  for off in [-1,1]:
   b.box(at(d+gap,off*16,-.51-.59*j),(32,.36,.59),pick(timbers),yaw(d))
 for j in range(-6,7):
  p=at(d+gap,j*5,-.18)-fwd(d)*.36
  b.pole(p-Z*14,p,.23,navy)
 b.save('Quay %d'%i,wood,hardware)
# Elevated service bridges. The centre span is a separate dynamic object.
b=Batch()
for j in [-1,1]:
 for v in [-2.15,2.15]:
  u=j*20.8
  cylinder(b,u,v,-3,11.2,.46,'8b4125')
  for h in [0,1.1,6.2,7.3,9.75,10.8]:cylinder(b,u,v,h,h+.33,.515,coral if h in [1.1,7.3] else hemp)
  arm(b,(u,v,3.89),(j*14.18,v,7.66),.59,.58,'ad5328')
  b.box((j*14.83,v,7.8),(15.3,.57,.64),navy)
  b.pole((j*7.95,v,7.71),(j*7.95,v,9.52),.114,navy)
  rope(b,(u,v,10.9),(j*7.94,v,9.43),.3,.079)
 arm(b,(u,-2.15,.9),(u,2.15,6.9),.37,.47,iron)
 arm(b,(u,2.15,.9),(u,-2.15,6.9),.37,.47,iron)
 for v in range(11):b.box((j*14.83,v*.49-2.45,8.25),(15.2,.48,.31),pick(timbers))
 for k in range(4):b.box((j*20.15,-2.56,3.66+k*.55),(1.44,.26,.49),coral if k%2 else milk)
assembly('Breakaway • trestle',b)
b=Batch()
for i in range(12):b.box((0,(i-5.5)*.44,.77),(14.36,.435,.36),pick(timbers))
for j in [-1,1]:
 b.box((0,2.2*j,.31),(14.39,.54,.62),navy)
 b.box((0,2.54*j,.5),(14.49,.22,.82),butter)
 for k in range(18):
  b.box(((k-8.5)*.794,j*2.674,.49),(.42,.055,.81),navy,Matrix.Rotation(.36,3,'Y'),.006)
 for u in [-6.93,0,6.93]:cylinder(b,u,j*2.44,.83,2.41,.102,hemp)
 for u in [-6.93,0]:rope(b,(u,j*2.44,2.41),(u+6.93,j*2.44,2.41),.46,.069,milk)
for k in range(6):
 u=2.21*(k-2.5)
 b.box((u,0,1.83),(1.93,2.09,1.84),pick(timbers))
 for j in [-1,1]:arm(b,(u-j*.86,-1.1,1.08),(u+j*.86,-1.1,2.61),.16,.15,hemp)
 for j in [-1,1]:b.box((u+j*.85,0,1.83),(.18,2.27,1.9),iron)
for j in [-1,1]:
 p=V((4*j,-2.76,1.07))
 for w,c,dep in [(2.6,navy,0),(2.39,coral,.14),(2.17,butter,.22)]:
  b.box(p-Y*dep,(w,.174,w),c,Matrix.Rotation(pi/4,3,'Y'),.08)
 b.box(p-Y*.39+Z*.34,(.4,.09,1.28),navy);disc(b,p-Y*.39-Z*.68,.228,.1,navy)
assembly('Breakaway • cargo span',b)
for j,d in enumerate([657,818,1470]):
 put('Breakaway • trestle',hardware,at(d),yaw(d))
 o=put('Breakaway • cargo span',falls,at(d,0,7.5),yaw(d));o.name='DROP %d • cargo span'%(j+1)
 marker('Release %d'%(j+1),d+7,trigger_target=o.name)
 marker('Pivot %d'%(j+1),d,0,7.5)
 if j==2:
  for fr,z0,rx,ry in [(1,7.5,0,0),(12,7.5,0,0),(28,3.85,.15,-.34),(34,1.04,.12,-.09)]:
   o.location=at(d,0,z0);orient(o,d,rx,ry)
   o.keyframe_insert('location',frame=fr);o.keyframe_insert('rotation_euler',frame=fr)

# Recovery beacons are separate from the collision surface. Use their targets for an instant forward reset.
b=Batch()
cylinder(b,0,0,-.51,.23,1.46,navy,n=28)
cylinder(b,0,0,.23,.31,1.33,aqua,n=28)
ring(b,Z*.31,1.39,.24,[milk,coral],X,Y,32)
for y0 in [-.51,.18]:stripe2=[(-.84,y0-.27, .34),(0,y0+.26,.34),(.84,y0-.27,.34),(.84,y0+.18,.34),(0,y0+.71,.34),(-.84,y0+.18,.34)];b.add(stripe2,[tuple(range(6))],milk)
assembly('Rescue • forward buoy',b)
for i,name in enumerate(['Needle Pier','Flume Nine']):
 a,_=cuts[i]
 for n in range(5):
  d=min(130,max(56,48+n*22.5))
  for side in [-1,1]:
   p=V(short(i,d,side*(shortcut_width(i,d)+2.1)));p.z=max(.14,terrain(p.x,p.y)+.47)
   put('Rescue • forward buoy',hardware,p,yaw(a))
   point(name+' • catch %d.%d'%(n,side),p,yaw(a),target=name+' • recover %d'%n)
for i,(d,g,m,h,gap) in enumerate(jumps):
 for side in [-1,1]:
  p=at(d+gap*.56,side*4.6);p.z=max(.14,terrain(p.x,p.y)+.39)
  put('Rescue • forward buoy',hardware,p,yaw(d),1.41)
  point('Jump %d • catch volume %d'%(i+1,side),p,yaw(d),target='Jump %d • miss reset'%(i+1))
