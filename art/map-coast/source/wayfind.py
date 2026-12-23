# High visibility rescue boards. Raised yellow double chevrons tell you to climb.
b=Batch()
for z0,z1,r0,r1,hue in [(-.59,1.51,.13,.12,navy),(.42,.64,.138,.139,milk),(.84,1.07,.138,.139,coral),(1.36,1.68,.38,.52,coral)]:
 b.pole(Z*z0,Z*z1,r0,hue,r1,n=12)
for yy,w,h,hue in [(0,.84,1.33,milk),(-.084,.765,1.245,navy)]:
 b.rows([[(w*cos(t),yy+off,2.35+h*sin(t)) for t in np.arange(24)*tau/24] for off in [.075,-.075]],hue,False,True,True)
for h in [1.68,2.38]:
 b.add([(u,-.17,h+v) for u,v in [(-.56,0),(0,.37),(.56,0),(.56,.42),(0,.8),(-.56,.42)]],[(0,1,2,3,4,5)],butter)
b.save('Climb • wayfinder',shader('Rescue enamel',.6,.36,.64))
for o in list(green.objects)+list(mark.objects)+list(hardware.objects)+list(cliff.objects)+list(low.objects):
 a,v,h=o.location
 if o.name.startswith(('Drum','Tuff','Coconut','Bend','Course','Wax','Heliconia','Parasol','Sail')) and (at(fan,a,v)>.055 or (-68<v<3 and abs(a-1.4)<6.4+o.scale.x) or (abs(v+44)<4.9 and -39<a<44)):
  data.objects.remove(o,do_unlink=True)
for name,a,v,c0,d0,h0 in exits:
 sign=1 if c0>a else -1
 for side in [-1,1]:
  u=a+sign*6.8
  put('Climb • wayfinder',mark,here(u,v+side*3.88,-.08),-sign*pi/2+side*sign*.18,.92 if v!=-62 else .68)
  for j in range(3):
   u=a+sign*(12+j*4.8)
   if abs(c0-u)<3:continue
   put('Course stake',mark,here(u,v+side*4.12,-.09),0,.88)

# Keep broad access to the spring and reduce pinches inside vegetation clumps.
for o in list(green.objects)+list(mark.objects)+list(hardware.objects)+list(cliff.objects)+list(low.objects):
 a,v,h=o.location
 if (o.name.startswith(('Tuff','Coconut','Drum')) and (hypot(a+44,v-52)<3.35 or hypot(a+50,v+68)<2.4 or (-3.2<a<4 and 23<v<32))) or (o.name.startswith(('Heliconia','Wax','Island poppies','Sea oats')) and ((abs(a+31)<3.35 and -30<v<30) or (abs(a+25)<3.45 and 36<v<75) or at(marks,a,v)>.49 or hypot(a+40,v-22)<2.4)):
  data.objects.remove(o,do_unlink=True)
# Basalt headwalls bordering the jumps and a narrow fringe of tropical plants.
ran.seed(272)
for u,v,r,h0 in [(-6.55,-46.15,1.38,12.06),(-8.4,-50.4,2.45,12.55),(-9.9,-51.1,2.18,9.17),(-6.65,-42,1.46,11.24),(-8.4,-38.4,2.0,10.39),(-7.4,-36,1.79,6.51),
                 (9.55,-45.9,1.79,8.58),(10.3,-50.8,2.31,7.82),(9.63,-42.2,1.83,8.35),(9.6,-40,1.64,5.96),
                 (-8.68,-10.7,2.12,6.64),(-6.85,-11.8,1.93,4.64),(-7.78,3.44,1.41,5.48),(-12.48,3.87,1.67,7.84)]:
 rockAt((u,v,-.85),(r,r*1.06,h0))
for u,v,ang,sc in [(-16,-51,-1.54,.94),(-17,-37.6,2.48,.82),(28,-51,-.45,.96),(-15.8,4.3,.75,.87),(-15,-11.1,2.18,.79),(-17,-56,1.89,.68),(21,-54,-.66,.64)]:
 palm(u,v,sc,ang)
for u,v in [(-14,2.8),(-14,-9.5),(-19,-8.7),(-20,2),(-10,-9.9),(-15,-50.5),(-16,-37),(-9.8,-50),(14,-49.7),(16,-38.8),(22,-37.6),(-38,-13),(-25,-13),(-38,6),(-24.4,7),(-38,24),(-24,24),(-14,-55),(15,-55),(23,-55)]:
 for j in range(24):
  a=u+rand(-2.8,2.8);w0=v+rand(-1.32,1.32)
  if height(a,w0)<.23 or at(grad,a,w0)>1.44 or at(D,a,w0)<4.82 or at(marks,a,w0)>.38 or abs(w0+44)<4.55 or abs(a+31)<4.1:continue
  put('Heliconia %d'%ran.randrange(6) if j%3==0 else 'Island poppies %d'%pick([0,1,2,5]),low,here(a,w0,-.127),rand(0,tau),rand(.61,1.32))
# Low foam at the bottom of the falls and sandstone seams.
for u,v in [(-8.31,2.38),(-8.37,-9.3),(-10.8,1.4),(-11.2,-8.3)]:
 for j in range(8):
  a=u+rand(-1.12,1);w0=v+rand(-.6,.6);r=rand(.26,.76)
  if abs(w0+3)<4.25:continue
  rockAt(here(a,w0,-r*.61),(r,r*.81,r*1.42))
# Clear the pressure vent, both wheel lanes and the sight line from the west.
for o in list(low.objects)+list(green.objects)+list(cliff.objects)+list(mark.objects):
 u,v,h=o.location
 if (o.name.startswith(('Heliconia','Wax','Island poppies','Sea oats')) and hypot(u+40,v-22)<3.45) or (o.name.startswith(('Tuff','Coconut','Drum','Sail','Course','Heliconia','Bend')) and (6<u<29 and -15.5<v<-8.2)):
  data.objects.remove(o,do_unlink=True)
# Vent just off the through lane. Non-solid, including its partially submerged ring.
ran.seed(644)
b=Batch()
ring(b,Z*.055,2.37,.134,[coral,milk],X,Y,40)
ring(b,Z*.047,2.11,.085,aqua,X,Y,44)
for j in range(18):
 t=j*tau/18
 b.ball(polar(t)*2.34+Z*.15,(.084,.084,.064),butter,7,4)
for j in range(35):
 a=j*tau/35;h=rand(1.69,3.74);r=rand(.72,1.21);w0=rand(.13,.32)
 rows=[];cl=[]
 for t in np.linspace(0,1,17):
  mid=polar(a)*r*(1.26-2.2*t+1.5*t*t)+Z*(h*(t*1.73-.73*t*t))+X*(1.52*t*t)
  side=polar(a+pi*.5+t*.7)*w0*(1.3-.84*t)
  rows.append([mid-side,mid+polar(a)*.132,mid+side])
  cl.extend([mix(rgb(pick(['009ede','02ddf4','26f6ff'])),rgb('eaffff'),t*t) for k in range(3)])
 b.rows(rows,cl)
for j in range(165):
 a=rand(0,tau);t=rand(.04,1.1);r=rand(.043,.174)
 p=polar(a)*rand(.79,1.91)+X*(1.66*t*t)+Z*(t*4.17)
 b.ball(p,(r,r,r*1.62),pick(['99ffff','ffffff','59edff']),6,4)
for j in range(98):
 t=rand(0,tau);r=rand(.087,.44)
 b.ball(polar(t)*rand(1.12,1.79)+Z*.11,(r,r,.57*r),pick(['caffff','89ffff','feffff']),7,4)
b.save('Blowhole • spring',spray)
jet=put('Blowhole • spring',sea,(6,-12.55,0))
jet['trigger_radius_m']=2.35;jet['launch_velocity_mps']=[7.3,0.,17.2];jet['non_solid']=True
# Windward column faces break up the profile without extending above the jump.
for u,v,r,h0 in [(-6.27,-44.6,1.38,10.68),(-6.55,-49.6,2.33,11.85),(-7.44,-51.25,2.21,9.27),(-9.12,-53,2.28,6.4),(-6.21,-42,1.31,10.41)]:
 rockAt((u,v,-.82),(r,r*1.08,h0))

for u,v,r,h0 in [(-5.24,-46.3,1.64,8.21),(-5.17,-49.15,1.84,5.41),(-6.22,-51.6,1.62,3.61),(-5.08,-43,1.12,4.66)]:
 rockAt((u,v,-.42),(r,r*1.2,h0))
# The two downstream beacons present a fork to a driver facing the sea.
for sign in [-1,1]:
 u=.8+sign*6.94
 put('Bend %d'%int(sign<0),mark,(u,-66.5,-.14),pi+sign*.29,1.17)
 put('Channel float %d'%int(sign==1),sea,(u,-66.5,0),0,.66)
