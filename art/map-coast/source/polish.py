# safety barrels with raised lips
for j,c in enumerate([coral,aqua]):
 b=Batch()
 b.pole((0,0,0),(0,0,1.17),.406,c,n=18)
 for h in [.041,.34,.81,1.13]:b.pole(Z*h,Z*(h+.051),.427,navy,n=18)
 for h in [.405,.67]:b.pole(Z*h,Z*(h+.11),.411,milk,n=18)
 b.pole(Z*1.181,Z*1.191,.38,iron,n=18);b.pole((.21,0,1.19),(.21,0,1.235),.065,hemp)
 b.save('Drum %d'%j,paint)
for a,v in [(-17,-28),(-15,-16.51),(18,-16.7),(-49,-68),(55,-23),(17,-49),(-13,-49),(-25,-35)]:
 if at(D,a,v)<4.8:continue
 for j in range(3):
  p=here(a+.89*(j%2),v-.9*(j//2),-.072)
  if at(D,p.x,p.y)>4.8:put('Drum %d'%(j%2),hardware,p,rand(0,tau))
# denser fringe and leaves, keep launch clear
for j in range(1100):
 if j<620:
  a=rand(-34,48);v=-44+pick([-1,1])*rand(3.3,8.4)
 else:
  a=rand(-39,35);v=rand(-39,-12)
 if -7<a<12 and abs(v+44)<5 or height(a,v)<.6 or at(grad,a,v)>1 or at(D,a,v)<4.7 or at(E,a,v)<3:continue
 if abs(v+44)<4 or ran.random()<.58:name='Sea oats %d'%pick([0,1,1,2,3,3])
 else:name='Heliconia %d'%ran.randrange(6)
 put(name,low,here(a,v,-.08),rand(0,tau),rand(.4,1.24))
# touch knots and layered colour for weathered timber
b=Batch()
for i in range(60):
 a=i*.5-13.25
 for k in range(2):
  v=rand(-25.89,-18.14)
  b.ball((a+rand(-.128,.128),v,12.05),(.048,.147,.007),pick(["864524","ca7d3b"]),7,3)
b.save("Ironwood knots",wood,hardware)

for o in list(green.objects)+list(mark.objects)+list(hardware.objects):
 a,v,z1=o.location
 if (o.name.startswith('Coconut') and hypot(a-54,v+28)<5.2) or (o.name.startswith(('Drum','Bend','Sail','Course')) and at(E,a,v)<2.55 and at(D,a,v)>3.8):data.objects.remove(o,do_unlink=True)
np.save("work/elevation.npy",H)

for o in list(green.objects)+list(low.objects)+list(cliff.objects):
 a,v,z1=o.location
 if (o.name.startswith('Coconut') and hypot(a+14,v+11)<6) or (o.name.startswith(('Heliconia','Wax','Coconut','Tuff')) and at(F,a,v)<3.9+min(3,o.scale.x*.8)) or at(pool_dist,a,v)<1.12:
  data.objects.remove(o,do_unlink=True)
# Spring rim plantings. Broken faces at the waterfall shoulders.
ran.seed(88)
for a,v,r,h0 in [(-5,10,1.65,15.8),(-7,9,2.4,16.23),(-9,7,2.6,13.2),(-8,5,1.7,9.4),(-7,7,1.75,6.95),(7.8,9,2.1,15.8),(9.4,8,2.5,14.1),(7.3,7,1.54,8.3),(9,4,1.79,11.4),(10,1,1.7,7.65),(11,-6,2.3,9.3),(12,-9,1.4,10.8)]:
 rockAt((a,v,-.65),(r,r*1.13,h0))
for a,v in [(-6,15),(-3,24),(5,24),(10,16),(-8,17),(-10,10),(11,11)]:
 if a in [-6,5,10]:palm(a,v,rand(.77,.96),rand(0,tau))
 for j in range(11):
  u=a+rand(-2,2);w=v+rand(-1.64,1.64)
  if at(pool_dist,u,w)<.96 or at(grad,u,w)>.68:continue
  if j%5==1:
   r=rand(.49,1.3);rockAt(here(u,w,-.35*r),(r,1.3*r,.89*r))
  else:put('Heliconia %d'%ran.randrange(6),low,here(u,w,-.14),rand(0,tau),rand(.77,1.72))
# Thicken pockets of daisies below the grassy folds
for j in range(230):
 a=rand(-69,62);v=rand(-38,78)
 if at(D,a,v)<7 or at(E,a,v)<4 or at(pad,a,v)<1 or at(grad,a,v)>.32 or at(pool_dist,a,v)<1.18:continue
 hue=pick([0,0,1,2,3,4,5,6])
 for k in range(ran.randrange(4,11)):
  u,w=a+rand(-2.9,2.9),v+rand(-1.71,1.71)
  if at(D,u,w)<5.4 or at(pad,u,w)<.6 or at(grad,u,w)>.36 or height(u,w)<2.6:continue
  put('Island poppies %d'%hue,low,here(u,w,-.08),rand(0,tau),rand(.59,1.17))
