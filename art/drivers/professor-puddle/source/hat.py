group='Helmet';offset=Z*H;bn='head'
# Spun copper helmet and broad open brass porthole, facing -Y
def bell(rows,colors,n=32):
 rings([((0,y,0),X*r,Z*r) for y,r in rows],colors,n,cap=False)
bell([(216,0),(208,73),(180,135),(136,190),(90,227),(33,249),(-24,252),(-75,244),(-121,228),(-151,206)],'copper')
bell([(-131,209),(-146,224),(-165,227),(-181,222),(-189,211),(-190,198),(-186,192),(-176,185),(-138,181),(-116,178),(-115,0)],['rust','brass','gold','brass','copper','gold','brass','deep','ink','ink'],40)
for j in range(12):
 a=(j+.5)*tau/12
 p=V((208*cos(a),-190,208*sin(a)))
 tube([p+Y*4,p-Y*7,p-Y*10],[11,11,8],'steel',6,X)
# Perforated side vents
for d in [-1,1]:
 rings([((x*d,19,0),d*Y*r,Z*r)for x,r in [(207,86),(243,99),(260,98),(266,90),(269,76),(266,68)]],['rust','copper','gold','brass','ink'],18)
 for j in [-1,0,1]:
  tube([(d*271,19+j*32,z) for z in [-64+abs(j)*7,64-abs(j)*7]],6,'brass',7,Y)
  tube([(d*272,19+y,j*32) for y in [-64+abs(j)*7,64-abs(j)*7]],5,'brass',7,Z)
# Rear inspection plate and red four-spoke valve
bell([(187,137),(202,139),(221,127),(225,111),(224,0)],['rust','gold','brass','enamel'],24)
tube([(0,219,0),(0,235,0)],29,'gold',10,X)
loop([(71*cos(i*tau/20),232,71*sin(i*tau/20))for i in range(20)],11,'rose',8,Y)
for v in (X,Z):tube([Y*232-v*72,Y*232+v*72],9,'red',7,Y)
ball((0,241,0),(18,12,18),'steel',8,5)
# Swivel on crown
body([(226,68,67),(241,89,82),(255,84,78),(263,54,53),(274,53,52),(278,43,42)],['rust','brass','gold','deep','lemon'],16)
group='Leak'
origin=V((-220,8,93));direction0=norm(V((-1,0,.48)))
tube([origin+direction0*q for q in [-24,11,26,46,58]],[42,45,40,44,40],['rust','gold','deep','brass'],12,Y)
P=origin+direction0*45
pivot('jet',P,-X*168)
def stream(x,y,z):return P+V((-x,y,z))
tube([stream(*q) for q in [(0,0,0),(35,0,17),(73,0,39),(121,0,60),(169,0,74),(222,0,88),(272,0,87),(321,0,78),(369,0,52),(406,0,10),(424,0,-39),(439,0,-64)]],[25,26,32,34,37,45,46,39,29,22,15,0],'water',12,Y)
for d in [-1,1]:
 tube([stream(x,d*y,z) for x,y,z in [(22,17,12),(83,27,52),(156,31,87),(244,41,100),(309,34,86),(386,22,32)]],[0,6,8,10,8,0],'ice',6,Z)
 tube([stream(x,d*y,z) for x,y,z in [(151,0,65),(206,30,59),(271,49,50),(322,67,24),(336,73,-19)]],[13,22,21,14,0],'cyan',8,Y)
 tube([stream(x,d*y,z)for x,y,z in [(310,12,73),(348,29,81),(400,42,93),(449,53,83)]],[20,20,13,0],'water',8,Z)
 for x,y,z,r in [(178,39,85,18),(206,53,94,23),(239,53,98,20),(309,41,91,24),(328,48,103,17),(350,43,99,13)]:
  ball(stream(x,y*d,z),r,'foam',8,5)
for i,(x,y,z,r) in enumerate([(366,-59,-6,16),(443,3,-99,21),(488,52,70,17),(145,-33,146,16),(355,23,153,14),(411,-41,138,9),(379,-76,-78,10)]):
 p=stream(x,y,z)
 pivot('drop'+str(i),p,Z*22,'jet')
 ball(p,(r,r,r*1.32),'cyan',9,6,R('Y',-26))
 ball(p+V((-r*.45,-r*.77,r*.36)),r*.28,'ice',6,4)
# A yellow bath toy bobs on the torrent
group='Lab assistant'
D=stream(261,0,133)
pivot('duck',D,Z*64,'jet')
offset+=D
ball((0,0,8),(82,62,54),'yellow',15,9)
ball((-30,0,64),(55,50,53),'lemon',15,9)
tube([(52,0,14),(74,0,22),(95,0,49)],[(40,24),(32,20),(0,0)],'lemon',9,Y)
for d in [-1,1]:
 ball((14,d*49,13),(45,18,24),'lemon',10,6,R('Y',-15))
 ball((-62,d*33,73),10,'ink',9,6)
 ball((-68,d*39,77),3.4,'white',6,4)
ball((-83,0,53),(31,32,13),'orange',11,5)
ball((-80,0,42),(24,28,9),'gum',10,5)
offset=Z*0
