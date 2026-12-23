group='Sou’wester';bn='hat'
def pivot(k,p,axis,parent='hat'):
 global bn
 bn=k;bind[k]=(V(p)+offset,V(p)+offset+axis,parent)
pivot('hat',(0,0,82),Z*90,'head')
def brim(v,t,i):
 v.y-=max(0,v.y-204)*.65
 v.z+=((cos(t)*42+25*max(0,cos(t))**2+11*cos(2*t+.2))*min(1.,i*.3+1))*(1 if i<6 else max(0,1-(i-5)*.24))
 return v
body([(73,183,162),(37,281,249),(33,296,265),(40,304,270),(54,301,268),(62,291,259),(97,224,206),(140,219,197),(179,208,186),(209,182,163),(225,149,133),(237,88,78),(239,33,29)],['deep','deep','gum','yellow','lemon','oil','oil','oil','oil','oil','oil','yellow'],48,extra=brim)
def band(v,t,i):
 v.z+=(42*cos(t)+25*max(0,cos(t))**2+11*cos(2*t+.2))*(.81-.34*i)
 return v
body([(95,228,210),(149,222,201)],'tape',40,extra=band,cap=False)
for d in [-1,1]:
 for i in range(2):
  Q=R('Z',d*(54+i*11))
  p=Q@V((0,-202,170-i*7))
  ball(p,(13,9,13),'gold',9,5,Q)
  disc(p-Q@Y*10,Q@X*8,Z*8,1,'ink',9)
# Spring bobber
pivot('float',(90,0,182),V((62,0,94)))
tube([(90,0,184),(130,0,241),(146,0,263)],[16,10,12],['deep','gold'],10,Y)
Q=R('Y',34);p=V((161,0,282))
rings([(p+Q@Z*z,Q@X*r,Q@Y*r) for z,r in [(-58,8),(-54,27),(-43,43),(-25,56),(-7,61),(0,63),(6,63),(14,60),(33,51),(48,38),(56,21),(58,11)]],['gold','cream','cream','cream','deep','gold','red','rose','rose','rose','gold'],18)
tube([p+Q@Z*z for z in [53,62,79,82]],[16,14,11,6],['cream','deep','cream'],10,Y)
# Soft bait. Broad bifurcated tail reads above the seat from both sides.
group='Trophy'
pivot('lure',(-212,0,149),-X*124)
def fish(x,y,z):return V((-x-69,y,139+.165*(x-180)+z))
rings([(fish(x,0,0),-Z*h,-Y*w) for x,w,h in [(146,8,7),(159,38,39),(181,54,61),(221,63,78),(261,61,75),(297,51,62),(333,32,36),(367,16,18),(384,13,14)]],'lure',22)
for d in [-1,1]:
 ball(fish(197,d*52,14),(30,24,31),'gold',12,7)
 ball(fish(195,d*64,15),(25,17,25),'white',12,7)
 ball(fish(188,d*76,18),(14,7,16),'ink',10,6)
 ball(fish(184,d*82,25),5,'white',7,4)
 tube([fish(x,y*d,z) for x,y,z in [(235,56,23),(245,62,2),(239,59,-27),(225,49,-40)]],[0,4,4,0],'deep',6,Y)
 tube([fish(x,y*d,z) for x,y,z in [(255,55,-3),(278,69,-7),(306,75,-10),(333,72,-7)]],[7,(10,19),(8,11),0],'azure',9,Y)
for d in [-1,1]:
 tube([fish(x,d*y,z) for x,y,z in [(155,27,-10),(170,46,-17),(189,52,-17),(203,54,-7)]],[2,3,3,0],'ink',6,Y)
 for j in range(4):
  ball(fish(258+17*j,d*(61-5*j),22-j*3),(4,4,5),'lemon',6,4)
# Hinged spoon on the belly
loop([fish(277+13*cos(tau*i/14),0,-71+14*sin(tau*i/14)) for i in range(14)],4,'gold',7)
loop([fish(277,10*cos(tau*i/12),-93+12*sin(tau*i/12)) for i in range(12)],3,'steel',6,X)
pivot('spoon',fish(277,0,-100),-Z*62,'lure')
tube([fish(x,0,z) for x,z in [(277,-101),(277,-110),(279,-131),(283,-156),(283,-165)]],[(4,4),(9,7),(18,7),(14,5),(0,0)],'rose',10,X)
ball(fish(280,-6,-136),(9,3,12),'cream',8,5)
bn='lure'
tube([fish(x,0,z) for x,z in [(223,52),(244,74),(268,93),(309,95)]],[(22,35),(18,32),(11,23),0],'yellow',10,Y)
for i in range(3):
 tube([fish(303+i*21,0,53-i*12),fish(319+i*21,0,80-i*12)],[(9,13),0],'lemon',8,Y)
pivot('fluke',fish(367,0,0),-X*70,'lure')
for d in [-1,1]:
 tube([fish(x,0,z*d) for x,z in [(356,0),(384,9),(410,34),(430,66),(439,104)]],[(12,12),(17,25),(17,27),(11,18),0],'yellow',11,Y)
 tube([fish(x,-y,z*d) for x,y,z in [(383,16,12),(411,16,33),(429,11,67)]],[0,5,0],'orange',6,Y)
offset=Z*0
