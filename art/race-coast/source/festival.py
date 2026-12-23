# Enamel festival gantries. All kit pieces face -Y, Z up.
def cylinder(b,x,y,z0,z1,r,c,r1=None,n=20):b.pole((x,y,z0),(x,y,z1),r,c,r1,n)
def arm(b,p,q,w,h,c):
 v=V(q)-V(p);b.box((V(p)+V(q))/2,(w,h,v.length),c,v.to_track_quat('Z','Y').to_matrix(),.06)
def disc(b,p,r,d,c,n=32):b.pole(V(p)+Y*d/2,V(p)-Y*d/2,r,c,n=n)
def checker(b,p,w,h,n=10):
 for j in range(2):
  for k in range(n):b.box(V(p)+X*w*((k+.5)/n-.5)+Z*(j-.5)*h/2,(w/n,.066,h/2),milk if (k+j)%2 else navy,bev=.003)
def mascot(b,p,r):
 # Sunbreak's duck in blue racing goggles
 p=V(p)
 def bulb(x,y,z,a,d,h,c):b.ball(p+V((x,y,z))*r,(a*r,d*r,h*r),c,20,13)
 bulb(0,0,0,1,.89,.94,'ffcd0e')
 bulb(0,-.84,-.32,.65,.52,.17,'fb5a0b')
 bulb(0,-.86,-.19,.76,.54,.136,'ff8410')
 for j in [-1,1]:
  x=.411*j
  for y,rad,c in [(-.76,.44,navy),(-.84,.38,milk),(-.92,.337,aqua),(-.96,.29,'163347')]:disc(b,p+V((x,y,.18))*r,rad*r,.102*r,c)
  bulb(x-.076,-1.02,.28,.089,.032,.091,'ffffff')
  bulb(x+.093,-1.023,.136,.042,.023,.04,mint)
  bulb(j*.934,0,.127,.095,.45,.17,navy)
 for j in range(3):bulb((j-1)*.19,0,.89,.13,.16,.31-j*.049,butter)
for word in ['START','FINISH']:
 b=Batch()
 for j in [-1,1]:
  u=20.4*j
  for h0,h1,r0,c in [(-2,1.4,.74,navy),(1.4,6.88,.49,aqua),(6.88,9.88,.22,navy),(9.85,10.1,.29,butter)]:
   cylinder(b,u,0,h0,h1,r0,c)
  for h0 in [1.1,1.48,3.5,3.78,6.05,7.19]:cylinder(b,u,0,h0,h0+.14,.63,milk if h0 in [1.48,3.78] else coral)
  for k in [-1,1]:arm(b,(u,k*2,.1),(u,0,4.41),.28,.25,iron)
  b.add([(u,0,9.7),(u+j*3,-.04,9.04),(u,0,8.18)],[(0,1,2)],coral)
  for h0 in [5.55,7.32]:arm(b,(u,0,h0),(0,0,h0+.67),.36,.34,navy)
  checker(b,(j*12.75,-.22,6.73),14.84,1.55,20)
  for i in range(8):
   a=j*(i*1.92+5.83)
   b.ball((a,-.36,5.93-i*.044),.118,butter)
  ring(b,(j*5.51,-.63,7.29),1.04,.275,[coral,milk])
  bunting(b,(u,0,8.41),(j*1.7,0,9.5),1.04,12)
 for w,y0,h0,c in [(10.3,0,3.22,navy),(9.98,-.25,2.94,butter),(9.71,-.36,2.72,coral if word=='START' else aqua)]:
  b.box((0,y0,7.13),(w,.36,h0),c,bev=.15)
 textplate(b,word,(.037,-.585,7.00),8.28,1.87,navy,.114)
 textplate(b,word,(0,-.681,7.13),8.28,1.87,milk,.148)
 mascot(b,(0,0,10.11),1.65)
 for k in [-1,1]:
  for j in range(4):disc(b,(k*4.57,-.58,6.33+.52*j),.122,.09,milk)
 name=assembly('Duck derby • '+word,b)
 d=4 if word=='START' else L
 put(name,hardware,at(d),yaw(d))
 b=Batch()
 for i in range(-18,18):
  for j in [-1,0,1]:
   b.box((.55*i+.275,j*.55,0),(.549,.549,.014),navy if (i+j)%2 else milk,bev=.002)
 for j in [-1,1]:b.box((0,.94*j,.002),(19.8,.15,.018),coral)
 ob=put(assembly('Line • '+word,b),mark,at(d,0,.024),yaw(d))
 # Follow the crown so the grid never sinks or floats at the edges.
 for v in ob.data.vertices:v.co.z+=surface(d+v.co.y,v.co.x)-grade(d)
b=Batch()
for u in [-1,1]:
 b.box((u*1.95,0,0),(.134,4.7,.009),milk)
 b.box((u*1.38,2.35,0),(1.26,.141,.009),milk)
 b.box((u*1.67,-2.35,0),(.71,.141,.009),milk)
assembly('Box • starter',b)
for i in range(8):
 d=-3-(i//2)*7;u=(-1 if i%2==0 else 1)*3.5
 orient(put('Box • starter',mark,at(d,u,.011)),d,0,.00188*u)
# Flat roofs, broad decks and solid plinths. The first roof meets the launch bank.
for idx,c in enumerate([aqua,coral,butter]):
 b=Batch()
 b.box((0,-.55,-1.47),(7.62,6.31,5.18),'81432a')
 b.box((0,-.55,1.17),(7.86,6.45,.34),'b76c38')
 for j in range(12):b.box((0,0,1.48+j*.25),(6.66,4.55,.25),rgb(c)*(.84+.15*sin(.7*j)))
 for a in [-3.32,3.32]:
  for v in [-2.31,2.31,-3.65]:b.box((a,v,2.89),(.21,.21,3.26),milk)
 for a in [-1.91,1.91]:
  b.box((a,-2.34,3),(1.93,.12,1.64),milk)
  b.box((a,-2.42,3),(1.67,.08,1.43),navy)
  b.box((a,-2.5,3),(.073,.13,1.45),milk)
 b.box((0,-2.35,2.54),(1.41,.11,2.43),'653725')
 b.box((0,-.55,4.43),(8.6,7.9,.25),milk)
 for j in range(14):b.box(((j-6.5)*.61,-.55,4.614),(.61,7.83,.124),[coral,aqua,coral][idx],bev=.014)
 for j in range(6):b.box((0,-4.02-j*.39,.49-j*.116),(2.81,.45,1.5-j*.232),timbers[j%4])
 ring(b,(2.8,-3.89,2.53),.56,.138,[coral,milk])
 name='Boathouse %d'%idx
 kit[name].name='Retired cabin %d'%idx
 b.save(name,paint)
# Sprint fences, painted pennant ropes and boardwalk
for side in [-1,1]:
 for d0,d1 in [(-33,14),(L-47,L+12)]:
  b=Batch()
  for d in np.linspace(d0,d1,6):
   p=at(d,side*11.8);q=p+Z*6.88
   b.pole(p-Z*2,q,.123,navy,.074)
   b.ball(q,.198,butter)
   if d>d0:bunting(b,last,q,.95,14)
   last=q
   place('Sail %d'%ran.randrange(3),d,side*11.9,r=1.24,t=pi*(side<0))
  b.save('Overhead • colours',paint,mark)
 for d in [-21,15,L-10,L-35]:
  for j in range(3):place('Drum %d'%(j%2),d+j*.88,side*(width(d)+3.45),r=1.02)
 for d in ([-19,-7,5] if side==1 else []):
  place('Boathouse %d'%((d+19)//12),d,side*32,hardware,1.03,-.03,pi)
  place('Parasol %d'%ran.randrange(3),d+5,side*25,hardware,1.4,-.19)
# Tank 02, a pressure vessel with a flanged sight gauge, riveted belly and step ladder.
b=Batch()
for j in range(8):
 v=polar(j*pi/4+pi/8)*8;u=polar((j+1)*pi/4+pi/8)*8
 b.pole(v-Z*5,v+Z*13,.89,navy,.66,14)
 for h in [.1,1,8.9,9.36,11.9]:b.pole(v+Z*h,v+Z*(h+.36),1.01,coral if h in [1,8.9] else butter)
 arm(b,v+Z*1.6,u+Z*9.78,.61,.41,iron)
 arm(b,u+Z*1.6,v+Z*9.78,.48,.42,aqua)
for h,k,r0,r1,c in [(7.3,10,4,9,iron),(9.8,11,9.9,10,navy),(11,12,10,10.8,coral),(12,13,11.1,11.1,hemp),(13,29,10.76,10.76,'008e9a'),(29,30,11.21,11.21,milk),(30,31,11.46,11.46,coral),(31,32,12.18,12.18,navy),(32,35,12.23,5.44,coral),(35,35.38,5.7,5.7,butter),(35,36,1.6,1.6,navy)]:
 cylinder(b,0,0,h,k,r0,c,r1,64)
for j in range(48):
 d=polar(j*tau/48)
 b.pole(d*10.75+Z*12.7,d*10.75+Z*29.6,.085,'33c4bc',n=6)
 for h in [12.5,14,26.9,29.47,30.55]:b.ball(d*(11.18 if h>29 else 10.84)+Z*h,.136,navy,7,4)
 b.pole(d*11.85+Z*31.6,d*11.85+Z*33.72,.075,hemp,n=7)
for h,r,c in [(14,10.78,navy),(27,10.78,navy),(31.8,12.12,butter),(33,11.85,hemp),(33.7,11.85,hemp)]:ring(b,Z*h,r,.156,c,X,Y,64)
for j in [-1,1]:
 v=V((j*8.68,-7,0))
 b.pole(v-Z*2,v+Z*24,1.02,coral,n=24)
 for k in [1,4,11,13,19,22]:b.pole(v+Z*k,v+Z*(k+.54),1.22,hemp,n=24)
 b.ball(v+Z*24,1.04,coral)
 b.pole(v+Z*24,v+Z*24+Y*4,1.04,coral,n=24)
 ring(b,v+Z*7-Y*1.75,1.86,.219,coral)
 disc(b,v+Z*7-Y*1.2,.54,2,navy)
 for i in range(6):b.pole(v+Z*7-Y*1.75,v+Z*7-Y*1.75+1.77*V((sin(i*pi/3),0,cos(i*pi/3))),.132,coral)
for r,y0,c in [(6.9,-10.06,navy),(6.56,-10.46,butter),(6.22,-10.71,milk),(5.83,-11,aqua)]:disc(b,(0,y0,21),r,.72,c,56)
textplate(b,'02',(0,-11.54,21.68),8,6,milk,.31)
textplate(b,'REDWATER',(0,-11.52,18.03),7.48,.92,butter,.23)
for j in range(4):b.ball((0,-11.75,25.4+j*.33),(.86-.19*j,.19,.53),milk)
cylinder(b,0,0,35.4,43,.18,navy)
b.add([(0,0,42.9),(8,0,41.11),(0,0,39.45)],[(0,1,2)],coral)
put(assembly('Redwater • tank 02',b),hardware,at(L+38,-3,-.1),yaw(L))
marker('Tank 02',L+38,-3)
