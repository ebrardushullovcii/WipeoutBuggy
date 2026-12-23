group='Cap'
bn='cap';basis=R('Y',-5)@R('X',-7);offset=V((0,4,H+102))
bind[bn]=(offset,offset+basis@Z*113,'head')
body([(-20,170,132),(-15,184,149),(-10,192,155),(-5,193,156),(44,190,155),(58,181,147)],['ink','gold','ink','band','navy'],32)
def ellipse(a,b,z,y=0):
 return [V((a*sin(t),y-b*cos(t),z))for t in [tau*i/36 for i in range(36)]]
loop(ellipse(192,156,39),4,'gold',6,Z)
body([(35,167,141),(46,197,163,-9),(68,223,184,-23),(97,238,204,-34),(117,233,202,-36),(129,210,179,-38),(142,163,135,-39),(151,82,75,-40),(153,4,4,-40)],'crown',32,extra=lambda p,t,i:p+Z*(-cos(t)*[0,0,7,12,11,10,7,4,0][i])+Z*max(0,cos(t))*[0,0,16,26,24,21,14,5,0][i])
loop([p+Z*(abs(cos(tau*j/36))*12)for j,p in enumerate(ellipse(236,204,99,-34))],4,'navy',6,Z)
# patent leather visor and piped edge
rows=[]
for i in range(25):
 t=(i/24-.5)*pi
 u=cos(t)
 a=V((188*sin(t),-143*u,-5))
 b=V((198*sin(t),-253*u,-13*u-6))
 row=[]
 for h,k in [(0,3),(.5,10),(.94,6),(1,1),(1,-5),(.94,-9),(.5,-5),(0,-11)]:
  row.append(vert(a.lerp(b,h)+Z*k))
 rows.append(row)
 if i:
  for j in range(8):face([rows[-2][j],row[j],row[(j+1)%8],rows[-2][(j+1)%8]],['ink','navy','ink','gold','bronze','ink','ink','ink'][j],flip=True)
face(rows[0],'ink');face(rows[-1],'ink',flip=True)
group='Braid'
for k in range(2):
 strand=[]
 for i in range(85):
  t=(i-42)*.037
  a=pi*k+i*1.07
  strand.append(((196+4*sin(a))*sin(t),-(166+4*sin(a))*cos(t),25-9*cos(t)+4*cos(a)))
 tube(strand,5.3,'gold' if k else 'light',5,Z)

for d in [-1,1]:
 ball((d*194,-14,16),(12,27,27),'bronze',12,6,R('Y',90))
 ball((d*201,-14,16),(10,23,23),'gold',12,6,R('Y',90))
 ball((d*209,-14,16),(5,11,11),'navy',8,4,R('Y',90))
 # laurel on the peak
 for i in range(5):
  t=.19+i*.18
  p=V((d*175*sin(t),-220*cos(t),-1-5*cos(t)))
  ball(p,(19,8,3.8),'gold',7,4,R('Z',d*(degrees(t)+26))@R('X',9))
group='Insignia'
B=R('X',25);P=V((0,-218,70))
def medal(x,y,z):return P+B@V((x,y,z))
for y,a,c in [(0,65,'navy'),(-8,60,'gold'),(-14,54,'navy')]:
 ball(medal(0,y,0),(a,a,14),c,24,6,B@R('X',90),k=.92)
def line(ps,rs=5,c='gold'):tube([medal(x,-28,z)for x,z in ps],rs,c,7,Y)
loop([medal(11*cos(t),-28,30+11*sin(t))for t in [tau*i/14 for i in range(14)]],4,'light',6,Y)
line([(0,20),(0,-37)],6)
line([(-22,11),(22,11)],4.6,'light')
for d in [-1,1]:
 line([(0,-36),(d*14,-31),(d*27,-23),(d*34,-12)],[7,6,5,5])
 line([(d*29,-19),(d*33,-15),(d*36,-3)],[6,11,0],'light')
 for j in range(3):
  ball((d*(74+j*21),-201+j*9,64+j*6),(12,14,24-j*3),'gold',8,5,R('Z',d*30)@R('Y',d*48))
group='Signal'
flagstart=offset+basis@V((-203,5,20))
basis=I;offset=Z*0
chain=[flagstart+V((-124*i,0,0))for i in range(6)]
signals=[]
for i in range(5):
 nm='pennant_%02d'%(i+1);bind[nm]=(chain[i],chain[i+1],signals[-1] if i else 'cap');signals.append(nm)
rows=[]
for i in range(21):
 u=i/20
 row=[]
 j=min(i//4,4);b=signals[j]
 w=mix(signals[j-1],b,.5) if not i%4 and i and i<20 else b
 for k in range(7):
  v=k/6
  point=flagstart+V((-620*u+112*(1-abs(v*2-1))*max(0,(u-.73)/.27),12*sin(3*pi*u+v*1.3)*u,(v-.5)*(31+120*sin(min(1,u*2.65)*pi/2)+42*u)))
  row.append(vert(point,w))
 rows.append(row)
 if i:
  for k in range(6):face([rows[-2][k],row[k],row[k+1],rows[-2][k+1]],'flag',[((i-1)/20,k/6),(u,k/6),(u,(k+1)/6),((i-1)/20,(k+1)/6)])
