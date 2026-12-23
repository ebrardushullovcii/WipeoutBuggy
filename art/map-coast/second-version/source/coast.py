# Local navigation aids for the boats. Buoys link the shallows to the deeper channel.
ran.seed(586)
for k,hue in enumerate([coral,aqua]):
 b=Batch()
 for lo,hi,r1,r2,hue1 in [(-.27,.14,.56,.75,navy),(.14,.56,.75,.48,hue),(.56,.73,.48,.35,milk),(.73,1.11,.35,.19,hue),(1.11,1.52,.09,.09,navy)]:
  b.pole(Z*lo,Z*hi,r1,hue1,r2,12)
 b.ball(Z*1.61,.16,butter,8,5)
 ring(b,Z*.14,.751,.045,hemp,X,Y,16)
 b.save('Channel float %d'%k,paint)
for j in range(24):
 u=rand(-96,96);v=rand(-100,98)
 if height(u,v)>-.94 or height(u,v)<-3.9 or (v<-77 and -85<u<-30):continue
 put('Channel float %d'%(j%2),sea,(u,v,0),0,1.2)
for i in range(6):
 for sign in [-1,1]:
  a=sign*(6+i*1.51);v=-73-7.2*i
  if height(a,v)>-.45:continue
  put('Channel float %d'%int(sign==1),sea,(a,v,.01),0,1.02)
# Foam skirts around exposed stacks with a broken white outer ripple.
for j,(u,v,r) in enumerate([(-131,116,17),(38,161,20),(147,-122,17),(-143,-51,23),(159,43,21),(-76,-173,19)]):
 b=Batch()
 for k in range(43):
  a=rand(0,tau);h=rand(.112,.287);w=rand(.18,.82);r0=r*rand(.69,1.24)
  b.rows([[V((u,v,.082))+polar(a+t*h)*(r0+q*w*sin(t*pi)) for q in [-1,1]] for t in np.linspace(0,1,9)],pick(['71e4ea','fcffff','8fdee4','00afb3']))
 b.save('Skerry • foam',spray,sea)
# Far gate on the final bend, a clear socket for the next road.
b=Batch()
p0,t0=sidept(main,len(main)-2,1,5.42);q0,_=sidept(main,len(main)-2,-1,5.42)
for p in (p0,q0):
 b.pole(p-Z*.65,p+Z*6,.22,navy,.136)
 for h in [.6,1.1,4.33,5.35]:b.pole(p+Z*h,p+Z*(h+.36),.232,coral)
 b.ball(p+Z*6.09,.25,butter)
bunting(b,p0+Z*5.87,q0+Z*5.87,.56,17)
b.save('North pennants',paint,mark)
# Salt-tolerant fringe below the light, backed by hummocks and scrub.
for u,v in [(-68,-68),(-74,-58),(-67,-32),(-77,23),(-65,64),(-12,-51),(-15,-63),(26,-61),(60,-51),(80,-26),(80,55),(52,72),(18,76),(67,30),(-37,83),(2,29),(40,27)]:
 for j in range(22):
  a=u+rand(-4.1,4.1);w=v+rand(-4,4)
  if not free(a,w,.68) or height(a,w)<.29 or at(grad,a,w)>.65:continue
  if j==0:palm(a,w,rand(.73,.96),rand(0,tau))
  elif j%8==3:
   r=rand(.48,1.47);rockAt(here(a,w,-.36*r),(r,.73*r,.95*r))
  elif j%6==1:put('Wax myrtle %d'%(j%4),low,here(a,w,-.15),rand(0,tau),(1.23,.84,.71))
  else:put('Heliconia %d'%ran.randrange(6),low,here(a,w,-.11),rand(0,tau),rand(.65,1.49))
# Small flying silhouettes above the crossing.
for idx in range(3):
 b=Batch()
 b.ball((0,0,.048),(.123,.34,.091),milk,8,4)
 b.ball((0,-.234,.11),(.094,.12,.095),milk,7,4)
 b.pole((0,-.32,.11),(0,-.46,.087),.043,butter,.008,5)
 for side in [-1,1]:
  tip=(idx-1)*.29
  rows=[[(side*u,w+e,z1+h) for e,h in [(-r,.0),(-r*.4,.039),(r,0)]] for u,w,r,z1 in [(0,.0,.144,.09),(.32,-.034,.162,.24),(.58,-.084,.145,.24+tip*.4),(.78,.01,.103,.13+tip*.8),(.98,.21,.004,.019+tip)]]
  b.rows(rows[:4],'fffbea');b.rows(rows[3:],navy)
 b.save('Tern %d'%idx,leaf)
for u,v,h,t in [(32,-93,23,.35),(95,-3,28,-.63),(-48,66,24,1.2),(-8,-5,22,.81),(-83,-82,18,-.17),(-28,-112,13,2.1)]:
 for k in range(4):
  o=put('Tern %d'%(k%3),sky,(u+k*3.2,v+rand(-3.5,3.5),h+rand(-1.5,1.5)),t+rand(-.3,.3),rand(.77,1.29))
  o.rotation_euler.y=rand(-.29,.29)

# Short flowering drifts and little wind-swept grassy clumps
for u,v,col0 in [(-42,27,3),(-46,23,1),(-34,11,4),(-24,9,2),(-43,3,5),(-31,29,0),(-27,-2,3),(-49,-3,1),(-39,27,0),(-28,-22,4),(28,-38,2),(20,-51,3),(35,32,5),(36,-9,2)]:
 for k in range(19):
  a=u+rand(-3.2,3.2);w=v+rand(-1.68,1.68)
  if at(D,a,w)<5.85 or at(grad,a,w)>.4 or at(pad,a,w)<.32 or hypot(a+39,w-23)<2.05:continue
  put('Island poppies %d'%col0,low,here(a,w,-.064),rand(0,tau),rand(.62,1.19))
for o in list(low.objects):
 if o.name.startswith(('Sea oats','Island poppies','Heliconia')) and hypot(o.location.x+39,o.location.y-23)<2.18:data.objects.remove(o,do_unlink=True)
