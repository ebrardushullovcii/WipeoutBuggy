# Loose low flowers and sunlit blades. Each linked mesh is a small mixed stand.
for idx,hue in enumerate([milk,butter,'ffd736','ff7232','fff8d3','ff5f52','ffb327']):
 b=Batch()
 for j in range(23):
  t=rand(0,tau);p=polar(t)*rand(.06,.82)-Z*.086;d=polar(t+1.25);l=rand(.19,.49);v=p+polar(t)*l*.42+Z*l
  b.add([p-d*.056,p+d*.056,v+Z*.13],[(0,1,2)],['407519','81a319',pick(['cdf557','f4df57','a8e639','7cca25'])])
  if j>idx%4+2:continue
  b.pole(p,v,.012,'519227',.008,3)
  for k in range(5):
   t0=k*tau/5+t;d=polar(t0);s0=polar(t0+pi/2)
   b.add([v,v+d*.084-s0*.05+Z*.025,v+d*.131+Z*.056,v+d*.084+s0*.05+Z*.025],[(0,1,2,3)],[rgb(hue)*.77,hue,hue,hue])
  b.pole(v,v+Z*.038,.045, butter if idx%3!=2 else 'ce6220',.033,5)
 b.save('Island poppies %d'%idx,leaf)
def rockAt(p,sc,col=cliff):return put('Tuff %02d'%ran.randrange(8),col,p,rand(-pi,pi),sc)
def clearLine(a,b,r):
 return at(fan,a,b)>.03 or (abs(a-1.5)<8+r and -72<b<4) or (-42-r<a<45+r and abs(b+44)<5+r) or (-42-r<b<37 and abs(a+31)<6+r) or (28<b<80 and abs(a+25)<5+r) or (at(F,a,b)<4+r)
def free(a,b,r):
 return at(D,a,b)>5.5+r and at(E,a,b)>3.3+r and at(pad,a,b)>r+.25 and not clearLine(a,b,r) and not(hypot(a-74,b+54)<8+r) and not(abs(a-1)<6+r and 3<b<22) and all(hypot(a-u,b-v)>5*scale+r for _,u,v,_,scale in huts)
def palm(a,b,r,t):return put('Coconut • wind %d'%ran.randrange(5),green,here(a,b,-.17),t,r)
# Broken shelves at selected points, including a few pale, tilted slabs
for i in range(1700):
 a,b=rand(-100,100),rand(-82,100);h=height(a,b)
 if h<-.8 or at(grad,a,b)<.93 or abs(a)<15 or sin(.087*a-.087*b)<-.25:continue
 r=rand(1.1,4.4)
 if not free(a,b,r*.88):continue
 o=rockAt((a,b,h-r*1.53),(r,r*rand(.6,1.42),r*rand(1.48,2.1)))
 o.rotation_euler.x=rand(-.27,.27)
# Palm groves grow in clumps at the beach, at the edges and in sparse inland islands.
groves=[(-71,-46),(-66,-12),(-56,14),(-14,24),(-52,81),(6,70),(56,68),(77,29),(67,1),(26,27),(-12,-10),(-17,-61),(16,-56),(61,-59),(82,-44),(20,16),(-41,53),(-48,-23),(-78,52),(-3,78),(40,60),(74,-24),(-18,-31)]
for a,b in groves:
 for j in range(ran.randint(2,4)):
  u,v=a+rand(-4.1,4.1),b+rand(-4.1,4.1)
  if free(u,v,1.35) and height(u,v)>.46 and at(grad,u,v)<.59:
   palm(u,v,rand(.62,1.28),rand(0,tau))
 for j in range(ran.randint(8,17)):
  u,v=a+rand(-5.7,5.7),b+rand(-5.7,5.7)
  if not free(u,v,.84) or height(u,v)<.22 or at(grad,u,v)>.7:continue
  if j%7==3:
   r=rand(.56,2.1);rockAt(here(u,v,-r*.27),(r,r*rand(.63,1.41),r*rand(.54,1.02)))
  else:
   name='Heliconia %d'%ran.randrange(6) if j%4 else 'Wax myrtle %d'%ran.randrange(4)
   put(name,low,here(u,v,-.15),rand(0,tau),(rand(.69,1.51),rand(.68,1.48),rand(.54,1.33)))
# Loose ribbons of low ground cover, different flower colours in different patches
for i in range(1720):
 a,b=rand(-95,95),rand(-85,96)
 if i<440:
  p=pick(main);t=rand(0,tau);a,b=p[0]+7.8*cos(t),p[1]+7.8*sin(t)
 col0=pick([0,0,1,2,3,4,4,5,6]);t=rand(-.85,.41)
 for j in range(ran.randint(2,7)):
  l=rand(-4.6,4.6);u,v=a+l*cos(t),b+l*sin(t)+rand(-1.46,1.46)
  h=height(u,v);d=at(D,u,v)
  if h<.23 or at(grad,u,v)>.64 or at(pad,u,v)<.4 or (abs(u)<15 and abs(v+22)<8):continue
  if d<4.92 or h<2.83 or ran.random()<.09 or at(E,u,v)<2.44:
   if ran.random()<.57 or (d<4 and -71<v<-40):continue
   put('Shingle %02d'%ran.randrange(5),low,here(u,v,-.032),rand(0,tau),rand(.29,.69) if d<4 else rand(.58,1.31))
  else:
   name='Island poppies %d'%col0 if ran.random()<.32 else 'Sea oats %d'%pick([0,1,1,3,3,0])
   if j==4 and free(u,v,.36) and ran.random()<.44:name='Heliconia %d'%ran.randrange(6)
   o=put(name,low,here(u,v,-.043),rand(0,tau),rand(.48,1.16))
   o.rotation_euler=V((height(u-.5,v)-height(u+.5,v),height(u,v-.5)-height(u,v+.5),1)).to_track_quat('Z','Y').to_euler()
   o.rotation_euler.rotate_axis('Z',rand(0,tau))
