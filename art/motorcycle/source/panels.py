resume(root)
# Tank hand-shaped for the knees and for full-lock clearance
loft([(-642,880,72,61),(-600,885,154,120),(-537,893,202,162),(-444,910,227,179),(-339,907,215,170),(-259,899,187,144),(-199,884,141,114),(-138,866,98,80),(-69,851,88,54)],'blaze',40,.79,True)
spin((0,-427,1078),Z,[(0,64),(14,61),(18,56),(20,49),(25,48)],['rim','chrome','brass','steel'],24)
box((0,-426,1105),(57,15,11),'coal',4)
for d in [-1,1]:
 ax=d*X
 p=V((d*224,-432,903))
 spin(p,ax,[(-18,80),(0,83),(6,76),(7,71)],['wine','brass','rim'],32)
 disc(p+ax*8,Y*d*70,Z*70,'number')
 # oil reservoir under the saddle
 box((0,77,680),(222,266,166),'ocean',21)
 box((d*112,74,688),(19,201,97),'rim',7)
 label((d*122,74,688),Y*d*89,Z*41,'check')
 for yy in [0,153]:bolt((d*123,yy,627),ax,9)
 # hand bent intake snorkels
 pipe([(d*94,-531,670),(d*101,-533,613),(d*146,-512,538),(d*178,-439,492),(d*180,-379,483)],30,'bronze')
 for h in range(3):
  rod((d*103,-532,618+h*17),(d*103,-532,629+h*17),37,'steel',12)
# Narrow waist and rolled leather saddle
loft([(-143,834,89,40),(-46,817,102,50),(133,814,139,55),(267,847,178,57),(381,907,224,68),(563,1026,236,45),(734,1096,216,41)],'wine',24,.65)
loft([(-144,882,88,40),(-109,880,98,50),(-57,865,100,50),(21,860,123,45),(116,862,157,43),(218,864,185,46),(285,892,196,51),(362,953,211,59),(438,991,209,51),(481,999,183,33)],'seat',32,.58)
for d in [-1,1]:
 pipe([(x*d,y,z) for x,y,z in [(93,-133,897),(102,-54,866),(125,21,864),(160,116,864),(187,218,870),(199,285,901),(214,362,957),(212,438,991),(186,481,1006)]],5,'ivory',7,Z)
for y,w,z in [(25,108,903),(86,132,903),(145,146,904),(209,164,908),(264,165,932),(314,179,975),(369,185,1012)]:
 pipe([(-w,y,z-17),(-w*.7,y,z-3),(0,y,z+1),(w*.7,y,z-3),(w,y,z-17)],4,'hide',6,Y)
# Tail cowl and dorsal keel
loft([(329,910,148,51),(424,977,225,71),(563,1064,279,81),(713,1133,306,87),(882,1166,300,88),(1058,1177,251,83),(1228,1203,193,66),(1329,1213,141,49),(1364,1213,85,37)],'blaze',36,.76,True)
loft([(597,1135,39,16),(760,1193,46,43),(867,1244,41,66),(974,1293,35,94),(1097,1343,26,118),(1199,1408,18,91),(1287,1493,9,32),(1334,1541,3,4)],lambda i,j:'cream' if i in (2,9) else 'teal' if i in (0,1,10,11,12,23) else 'scarlet',24,.82)
for d in [-1,1]:
 ax=d*X
 p=V((d*277,767,1130));q=rot(X,9)
 rod(p,p+ax*36,105,'rim',36,7)
 disc(p+ax*37,q@Y*d*98,q@Z*98,'number',36)
 # paired boost nozzles wrapped in heat-stained metal
 a=V((d*401,365,662));u=V((d*.072,1,.326)).normalized()
 pipe([(d*140,-108,399),(d*171,11,389),(d*211,117,409),(d*257,198,501),(d*324,284,621),a,a+u*166],[47,48,49,53,61,68,72],'copper',16,Z)
 for k in range(4):
  mid=V((d*(240+16*k),166+22*k,470+28*k));v=V((d*.48,.76,1)).normalized()
  rod(mid,mid+v*14,62,'bronze',16)
 spin(a,u,[(0,70),(66,80),(110,111),(135,117),(216,130),(490,147),(719,159),(789,169),(829,168),(866,158),(898,157),(913,165),(957,165),(969,158),(969,130),(961,125),(908,118),(810,96),(768,82)],['blue','heat','bronze','brass','rim','coal','bronze','copper','heat','blue','steel','rim','chrome','brass','bronze','rim','heat','black'],40,False)
 for k in [180,665,802]:
  rad={180:132,665:160,802:174}[k]
  spin(a,u,[(k-11,rad-8),(k-6,rad),(k+6,rad),(k+12,rad-8)],['bronze','brass','bronze'],32,False)
 # ceramic heat shield with swept gills
 ex,ey,u=frame(u,ax)
 def pt(h,t,r):return a+u*h+(ex*cos(t)+ey*sin(t))*r
 rows=[]
 for h,r in [(202,137),(220,145),(645,166),(657,160)]:
  rows.append([pt(h+15*cos(t),t,r) for t in [(-2.91 if d>0 else -.91)+i*.166 for i in range(24)]])
 grid(rows,'red',False,False)
 for k in range(4):
  h=350+k*63
  for j,col in [(0,'rim'),(12,'brass')]:
   grid([[pt(h+t*58+l+j,t,149+(h-220+t*58)*.05+j*.24) for l in (0,11 if j else 27)] for t in [-.78+i*.16 for i in range(10)]],col,False,False,flip=True)
 for h,r in [(253,148),(609,166)]:
  for t in [-1.52*d,.48*d]:bolt(pt(h,t,r),ex*cos(t)+ey*sin(t),10)
 for k in range(12):
  t=tau*k/12
  bolt(pt(970,t,144),u,8)
  beam(pt(870,t,111),pt(944,t+.18,105),12,23,'copper',3,u.cross(ex*cos(t)+ey*sin(t)))
 tor(a+u*939,u,114,8,2,36)
 tor(a+u*869,u,91,9,3,32)
 spin(a,u,[(820,95),(834,76),(839,51),(853,41),(871,34)], [2,3,2,3],32)
 beam((d*220,527,1043),a+u*348,56,75,'rim',8,Y)
# stop light and plate
p=V((0,1350,1207))
spin(p,Y,[(0,119,.35),(20,126,.35),(35,114,.32),(42,100,.27)],['rim','chrome',2],28,k=.69)
q=rot(X,-13)
p=V((0,1365,1082))
box(p,(274,16,142),'rim',6,q)
label(p+q@Y*9,-X*131,q@Z*65,'plate')
for d in [-1,1]:bolt(p+q@V((117*d,11,52)),q@Y,7)
beam((0,1284,1180),p,64,44,'coal')
# Rounded nacelle with two slant-cut lamp hoods
resume(steer)
rows=[(931,-812,126,90),(944,-823,176,105),(969,-835,231,119),(1012,-849,295,128),(1095,-845,334,134),(1149,-829,332,129),(1187,-812,292,111),(1210,-783,202,92),(1222,-754,130,65)]
grid([ring((0,y,z),X*w,Y*h,36,.68) for z,y,w,h in rows],['rim','wine','red','red','red','tang','red','wine'])
for d in [-1,1]:
 ax=X*d
 Q=rot(Y,-d*17)@rot(Z,d*11)
 a=Q@X;b=Q@Z;v=Q@(-Y)
 p=V((d*161,-941,1089))
 spin(p,v,[(-54,114),(31,120),(50,115),(56,108),(64,102),(71,94),(70,86),(68,77),(72,71),(78,61),(82,49),(87,39)],['wine','rim','brass','chrome','rim',1,1,1,'chrome','glass','teal'],36,ref=a)
 tor(p+v*88,v,39,4,'mint',24)
 disc(p+v*89,a*33,b*33,1)
 hood=[]
 for dep,r,h in [(-46,127,132),(50,125,130),(86,117,114),(102,114,80),(105,111,61),(102,108,53)]:
  hood.append([p+v*(dep-21*t*t)+a*(r*t)+b*(36+(h-36)*sqrt(max(0,1-t*t))) for t in [j/12 for j in range(-12,13)]])
 grid(hood,['red','red','scarlet','cream','wine'],False,False,flip=True)
 pipe(hood[-1],6,'brass',8,b)
 for side in [0,-1]:pipe([row[side] for row in hood],[9,10,10,9,8,6],'scarlet',8,a)
 for t in [-1,1]:bolt(p+v*20+a*124*t+b*44,a*t,10)
 # amber running lights
 spin((d*292,-862,1048),v,[(-66,39),(15,41),(21,36),(34,31),(38,23)],['rim','brass','tang',3],16)
# inset curved grin
def smile(t,z,dep=0):return V((t*155,-966+44*t*t-.28*z-dep,979+29*t*t+z*(1-.69*t*t)))
grid([[smile(j/12,z,o) for j in range(-12,13)] for z,o in [(-46,0),(-39,8),(-29,9),(22,9),(30,7),(37,0)]],['wine','chrome','black','chrome','red'],False,False)
for z in [-16,-3,11]:pipe([smile(i/10,z,13) for i in range(-10,11)],3.5,'steel',6,Z)
# Flyscreen, race badge
grid([ring((0,y,z),X*w,Y*h,28,.78) for y,z,w,h in [(-746,1168,252,104),(-751,1201,242,111),(-729,1264,199,96),(-688,1329,126,61),(-674,1347,68,44),(-670,1352,21,14)]],['rim','glass','glass','teal','rim'])
q=rot(X,-26);v=q@-Y
p=V((0,-877,1247))
spin(p,v,[(-66,114),(0,115),(9,109)],['rim','brass'],36)
disc(p+v*10,X*105,q@Z*105,'number',36)
