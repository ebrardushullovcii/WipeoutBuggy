resume(rear)
rod(pivot-X*216,pivot+X*216,63,'coal',20,6)
for d in [-1,1]:
 ax=d*X
 st=pivot+ax*152;el=V((d*303,399,530));end=B+ax*303
 beam(st,el,83,111,'rim',13)
 beam(el,end,68,106,'coal',12)
 beam(el+ax*33,end+ax*33,7,48,'teal',2)
 rod(end-ax*51,end+ax*43,63,'rim',20,7)
 rod(end+ax*42,end+ax*51,47,'brass',16,3)
 bolt(end+ax*51,ax,28)
 if d<0:
  box(end+V((0,-115,58)),(70,75,137),'red',14,rot(X,-26))
  bolt(end+V((d*36,-115,60)),ax,14)
 for t in [0,.105,.21]:
  bolt(el.lerp(end,t)+ax*37,ax,10)
 start=V((d*321,313,919));finish=V((d*336,606,531));v=(finish-start).normalized()
 group('ShockTop_'+('L' if d>0 else 'R'),start,root)
 a,b,_=frame(v)
 rod(start,finish-v*168,38,'rim',14,5)
 for h in [35,252]:
  rod(start+v*h,start+v*(h+23),65,'brass',16,5)
 pipe([start+v*(61+190*i/96)+(a*cos(t)+b*sin(t))*52 for i,t in enumerate([tau*j/16 for j in range(97)])],11,'tang',7,v)
 group('ShockRod_'+('L' if d>0 else 'R'),finish,rear)
 rod(finish,start+v*136,23,'chrome',14)
 rod(finish,finish-v*67,37,'rim',14,5)
 for pt in [start,finish]:
  rod(pt-ax*46,pt+ax*43,43,'coal',14,4)
  bolt(pt+ax*43,ax,23)
 resume(rear)
resume(fork)
for d in [-1,1]:
 ax=d*X;org=F+ax*222
 rod(org-ax*34,org+ax*49,58,'rim',20,6)
 rod(org+ax*49,org+ax*60,43,'teal',16,4)
 bolt(org+ax*60,ax,27)
 spin(org,D,[(-25,41),(45,54),(226,46),(232,54),(261,54),(272,39),(608,39)],['coal','ocean','brass','teal','rim','chrome'],16)
 box(org+V((0,107,75)),(65,76,142),'red',15,rot(X,36))
 bolt(org+V((d*35,105,76)),ax,15)
 beam(org+D*165,org+D*455,39,56,'ocean',7)
 # Brake line
 pipe([org+V((d*9,135,69)),org+V((d*22,151,205)),org+D*321+Y*56,org+D*479+Y*39],9,'rim',8)
# sprung arch
angles=[-57,-53,-46,-35,-25,-15,0,15,30,45,60,73,82]
rows=[]
for t in angles:
 q=rot(X,t);a=1-max(0,abs(t+5)-39)*.0016
 rows.append([F+q@V((x*a,0,z)) for x,z in [(-185,365),(-179,398),(-144,432),(-89,454),(-49,460),(0,463),(49,460),(89,454),(144,432),(179,398),(185,365),(175,359),(166,391),(128,428),(0,443),(-128,428),(-166,391),(-175,359)]])
grid(rows,lambda i,j:'cream' if i in (0,9) else 'red' if i<10 else 'wine',flip=True)
grid([[p+(p-F).normalized()*1.4 for p in row[4:7]]for row in rows],'stripe',False,False,flip=True,uv=lambda i,j:(j/12,i/2))
resume(steer)
for d in [-1,1]:
 ax=d*X;org=F+ax*222
 spin(org,D,[(437,49),(443,58),(478,58),(489,52),(767,52),(788,58),(816,58),(826,43)],['rim','coal','brass','bronze','brass','rim','chrome'],18)
 bolt(org+D*826,D,24)
for l in [594,760]:
 beam(F+D*l-X*235,F+D*l+X*235,97,70,'rim',9,Y)
# Wide beach bars, hand stops and levers
for d in [-1,1]:
 ax=d*X
 g=V((d*290,-232,1160))
 pipe([(0,-564,1174),(d*87,-561,1174),(d*134,-530,1174),(d*160,-475,1174),(d*163,-311,1164),(d*182,-253,1160),(d*209,-232,1160),g],22,'chrome',14,Z)
 for l in [330,488]:
  rod((d*163,-l-14,1166),(d*163,-l+14,1166),27,'rim',12)
 spin(g,ax,[(-88,29),(-69,29),(-66,36),(-57,36),(-55,22),(62,22),(63,29),(81,29),(86,21)],['coal','brass','teal','rim','grip','bronze','teal','chrome'],16)
 for i in [-47,-35,41,52]:tor(g+ax*i,ax,22,2,'coal',12,4)
 pipe([g-ax*74,g-ax*76-Y*56,g-ax*51-Y*87,g+ax*79-Y*68],9,'steel',9,Z)
 rod(g+ax*73-Y*68,g+ax*86-Y*68,15,'chrome',10,4)
 beam((d*110,-566,1116),(d*110,-566,1182),46,55,'coal',7)
# speedometer
v=V((0,.8,.6))
p=V((0,-526,1176))
spin(p,v,[(-52,45),(-12,69),(0,69),(5,64),(5,55),(7,51)],['rim','teal','chrome','cream','glass'],24)
for i in range(11):
 q=rot(v,-125+i*25);u=q@X;w=q@v.cross(X)
 rod(p+v*9+w*37,p+v*9+w*47,3,4 if i<9 else 2,6)
rod(p+v*9,p+v*9+X*37,3,2,6)
resume(root)
rod(F+D*542+Y*64,F+D*746+Y*64,76,'coal',20,7)
beam(F+D*690+Y*65,pivot+Z*159,143,125,'rim',12)
for d in [-1,1]:
 ax=X*d
 pipe([(104*d,-597,960),(123*d,-517,598),(139*d,-420,318),(138*d,-367,295),(104*d,87,299),(100*d,169,354),(97*d,222,739),(132*d,339,912),(166*d,763,1100)],33,'rim',12)
 beam((141*d,-367,315),(138*d,-483,649),46,59,'tang')
 beam((124*d,97,481),(184*d,322,919),52,72,'teal')
 beam((134*d,320,915),(332*d,320,915),62,75,'coal',8,Y)
 bolt(pivot+ax*216,ax,32)
 # broad, rubber-topped footboards
 rod((d*91,-43,551),(d*268,-43,551),32,'steel',12)
 box((d*260,-55,571),(190,268,44),'coal',14)
 box((d*260,-55,595),(173,257,18),'grip',6)
 for i in range(-4,5):
  box((d*260,-55+i*26,604),(159,12,6),'edge',2)
 beam((d*351,-166,575),(d*351,57,575),12,22,'brass',3)
# dry sump and finned head
box((0,-178,427),(321,466,241),'coal',40)
box((0,-164,295),(302,523,68),'steel',17)
for i in range(5):box((0,-425,284+i*14),(218,12,7),'rim')
for d in [-1,1]:
 ax=d*X
 p=V((0,-251,469))
 spin(p,ax,[(107,150),(172,150),(185,138),(188,119),(193,106),(204,101),(211,96)],['rim','steel','coal','brass','bronze','rim'],32)
 for i in range(8):
  bolt(p+ax*189+rot(X,i*45)@Z*129,ax,10)
 disc(p+ax*212,ax.cross(Z)*-89,Z*89,'fire')
 for j in [-1,1]:
  q=rot(X,j*28)
  base=V((0,-249+j*56,530))
  # cylinder axes splay toward the two wheels
  q=rot(X,-j*28)
  beam(base,base+q@Z*241,268,141,'rim',15)
  for i in range(5):
   box(base+q@Z*(58+i*33),(298,176,15),'steel' if i%2 else 'chrome',5,q)
  box(base+q@Z*233,(318,186,64),'ocean',12,q)
  for i in [-1,1]:bolt(base+q@V((160*d,i*54,234)),ax,11)
 if d<0:break
# duplicate the clutch on the other side
p=V((0,-251,469))
spin(p,X,[(107,150),(172,150),(185,138),(188,119),(193,106),(204,101),(211,96)],['rim','steel','coal','brass','bronze','rim'],32)
for i in range(8):bolt(p+X*189+rot(X,i*45)@Z*129,X,10)
disc(p+X*212,Y*89,Z*89,'fire')
for j in [-1,1]:
 for i in [-1,1]:bolt(V((0,-249+j*56,530))+rot(X,-j*28)@V((160,i*54,234)),X,11)
