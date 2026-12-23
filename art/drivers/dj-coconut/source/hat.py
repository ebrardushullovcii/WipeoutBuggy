group='Coconut'
pivot('hat',(0,0,37),Z*162)
# A cut, slightly ragged half shell with the white flesh visible below its edge
def split(v,t,i):
 v.z+=max(0,1-(max(i-4,0)/8))*(61*cos(t)+6*sin(5*t)+6*sin(12*t)+3*cos(21*t))
 return v
body([(18,183,171),(13,211,193),(19,231,212),(39,237,218),(42,243,223),(72,242,223),(105,235,218),(137,223,208),(167,204,192),(195,174,165),(219,133,128),(240,84,82),(250,41,40),(252,8,8)],['cream','ice','ice','husk']+['coir']*9,52,extra=split)
# EQ tape between the earcups, on the trailing side of the helmet
band=[]
for i in range(33):
 a=1.48+(tau-2*1.48)*i/32
 band.append([vert((x*sin(a),-y*cos(a),h+21*cos(a)+24)) for x,y,h in [(240,220,41),(249,231,48),(245,225,99),(226,210,105)]])
for i in range(32):
 for j,c in enumerate(['rose','meter','mint']):
  q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
  face([band[k][r] for k,r in q],c,[(k/32,r-j) for k,r in q])
# Three recessed eyes in the husk
for x,z,r in [(-32,157,22),(38,159,20),(7,198,16)]:
 Q=R('Z',x*.25)@R('X',-28 if z<180 else -40)
 p=V((x,-sqrt(1-(x/216)**2)*(209 if z<180 else 188),z))
 ball(p,(r+6,8,r+5),'husk',12,6,Q)
 disc(p-Q@Y*8,Q@X*r,Q@Z*r,-3,'shell',14)
 disc(p-Q@Y*8,Q@X*r*.68,Q@Z*r*.70,1,'black',12)
# Bendy candy-striped straw with a hollow top
pivot('straw',(93,-17,197),V((65,-6,137)),'hat')
path=[V((x,-17,z)) for x,z in [(89,195),(100,222),(111,249),(122,276),(133,303),(140,317),(152,327),(167,332),(182,331),(212,324),(242,317),(272,310)]]
tube(path,[15,15,15,15,16,17,17,17,16,15,15,15],['rose','white','rose','white','rose','white','rose','white','rose','white','rose'],14,Y)
disc(path[-1]+X,Y*11,norm(V((7,0,30)))*11,0,'wine',14)
# Cocktail umbrella on a sprung pick
pivot('pick',(-123,0,169),V((-265,0,30)),'hat')
U=V((-418,33,217));Q=R('Z',-24)@R('Y',-49)
tube([(-123,0,169),(-211,-8,150),(-268,-14,127),U-Q@Z*154,U],[8,8,8,8,6],'yellow',9,Y)
pivot('shade',U,Q@Z*44,'pick')
ball(U+Q@Z*6,13,'lemon',10,5)
def paper(a,h,b):
 return U+Q@V((h*cos(a),h*sin(a),b))*1.16
for i in range(10):
 a=tau*i/10;b=tau*(i+1)/10
 def rib(t,r):
  return paper(t,r,-.42*r-.0015*r*r+6*sin(5*(t-a))*r/122)
 rows=[[vert(rib(a+(b-a)*j/4,r)) for j in range(5)]for r in [5,57,106,121]]
 for l in range(3):
  for j in range(4):
   face([rows[l][j],rows[l+1][j],rows[l+1][j+1],rows[l][j+1]],('cream' if l==1 and j==1 else ['rose','yellow','teal','rose','lemon'][i%5]))
 tube([rib(a,r) for r in [4,57,106,122]],[3,3,3,2],'cream',5,Y if i%5!=2 else X)
 ball(rib(a,122),5,'gold',6,4)
# Vinyl headphones with spinning highlight wedges and a raised music note
group='Headphones'
for d,side in [(-1,'.R'),(1,'.L')]:
 bn='head';P=V((d*212,0,-28))
 def hub(x,y=0,z=0):return P+V((d*x,y,z))
 rings([(hub(x),d*Y*r,Z*r) for x,r in [(-42,68),(-33,87),(-21,99),(-1,104),(20,99),(27,86),(30,100),(42,105),(58,103),(64,95),(67,88),(71,88),(73,76)]],['ink','deep','boot','deep','ink','rose','nylon','rose','red','mint','teal','deep'],26)
 tube([hub(15,-67,45),hub(24,-49,87),hub(28,0,109),hub(24,49,87),hub(15,67,45)],12,'rose',9,X)
 for sign in [-1,1]:ball(hub(25,sign*71,40),13,'gold',9,5)
 pivot('platter'+side,hub(73),X*d*28)
 disc(hub(74),d*Y*75,Z*75,1,'ink',28)
 for r in [46,57,68]:
  loop([hub(76,r*cos(tau*i/24),r*sin(tau*i/24)) for i in range(24)],1.6,'boot',4,X)
 for j in [0,pi]:
  for a in [.36,.56]:
   p=[(j+a,37),(j+a,73),(j+a+.11,73),(j+a+.11,37)]
   face([vert(hub(79,d*r*cos(t),r*sin(t)))for t,r in p],'steel')
 bn='head'
 disc(hub(80),d*Y*39,Z*39,2,'lemon',18)
 ball(hub(84,-8*d,-9),(4,12,9),'ink',8,5)
 tube([hub(84,0,-10),hub(84,0,19),hub(84,d*16,12)],[4,5,5],'ink',6,X)
offset=Z*0
