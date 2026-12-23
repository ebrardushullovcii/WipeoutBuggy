def rope(b,p,q,sag,r,c=hemp,n=10):
 p,q=V(p),V(q)
 def pt(t):return p+(q-p)*t-Z*sag*4*t*(1-t)
 for i in range(n):b.pole(pt(i/n),pt((i+1)/n),r,c,n=6)
def ring(b,p,r,rr,mat,side=X,up=Z,n=28):
 for j in range(n):
  def pt(i):return V(p)+r*(side*cos(tau*i/n)+up*sin(tau*i/n))
  b.pole(pt(j),pt(j+1),rr,mat if isinstance(mat,str) else mat[(j*8//n)%2],n=8)
def bunting(b,p,q,sag,n):
 p,q=V(p),V(q);rope(b,p,q,sag,.026,milk,18)
 def pt(t):return p+(q-p)*t-Z*sag*4*t*(1-t)
 for j in range(n):
  k=(j+.5)/n;m=pt(k)
  b.add([pt(k-.42/n),pt(k+.42/n),m-Z*rand(.48,.84)+V((.16,.1,0))],[(0,1,2)],pick([coral,milk,butter,mint,coral]))
# bridge kit
b=Batch()
b.pole((0,0,-.74),(0,0,1.36),.206,'804124',.19,12)
for h,r,c,k in [(.78,.216,hemp,.16),(.985,.204,coral,.39),(1.113,.209,milk,.093),(1.37,.216,navy,.066)]:
 b.pole((0,0,h),(0,0,h+k),r,c,n=12)
b.save('Bridge • capstan',paint)
b=Batch()
for i in range(60):
 a=i*.5-13.25
 b.box((a,-22,11.905+rand(-.016,.016)),(.489,rand(9.8,10.16),.27),pick(timbers),rand(-.003,.003),.032)
 for sign in [-1,1]:
  for off in [2.25,4]:
   p=V((a,-22+sign*off,12.044));b.pole(p,p+Z*.024,.049,iron,n=6)
  b.box((a,-22+sign*4.01,12.062),(.456,.41,.03),milk if (i//3)%2 else coral,bev=.009)
 for k in range(3):
  b.box((a+rand(-.16,.16),-22+rand(-3,3),12.046),(.025,rand(.28,2.5),.008),pick(timbers),rand(-.009,.009))
for sign in [-1,1]:
 v=-22+sign*4.59
 b.box((1.5,v,11.4),(30,.49,.86),'753922')
 for i in range(11):
  a=-13.5+3*i;p=V((a,v,12))
  put('Bridge • capstan',hardware,p)
  if i<10:
   for level in [.49,1.15]:rope(b,p+Z*level,p+Z*level+X*3,.17,.063)
  if i in [2,5,8]:
   b.pole((a,v,-1),p,.43,'89442c',.33,12)
   for k in [-1,1]:b.pole((a,v,6.76),(a+k*4.4,v,11.29),.234,'af6434')
   for h in [1.04,1.21,1.38,6.71,6.85,10.36]:b.pole((a,v,h),(a,v,h+.14),.479 if h<2 else .414,hemp)
   b.box((a,-22,10.87),(.53,10.6,.48),'964831')
b.save('The stitch • causeway',wood,hardware)
b=Batch()
for a in [-13.42,16.4]:
 for u in [-1,1]:
  p=V((a,-22+u*4.67,12));b.pole(p,p+Z*6.96,.148,navy,.08);b.ball(p+Z*6.98,.17,butter)
  for h in [1.66,1.96,5.57]:b.pole(p+Z*h,p+Z*(h+.17),.154,coral)
 bunting(b,(a,-26.67,18.83),(a,-17.33,18.83),.76,13)
b.save('Regatta pennants',paint,mark)
for idx,hue in enumerate([coral,aqua,butter]):
 b=Batch()
 b.pole((0,0,-.4),(0,0,4.55),.086,navy,.04)
 b.ball((0,0,4.54),.101,butter)
 for j,(l,r,c) in enumerate([(0,.09,milk),(.09,.55,hue),(.55,.61,milk),(.61,.78,aqua if idx!=1 else coral),(.78,.91,butter),(.91,1,milk)]):
  b.rows([[V((u*.87,.16*sin(5*u),z)) for z in [1.12+u*.67,4.45-.32*u]] for u in np.linspace(l,r,4)],c)
 b.save('Sail %d'%idx,paint)
b=Batch()
b.pole((0,0,-.18),(0,0,.98),.132,'884428',.117)
for h,c in [(.66,coral),(.77,milk),(.88,coral)]:b.pole((0,0,h),(0,0,h+.11),.13,c)
b.save('Course stake',paint)
for idx in [0,1]:
 b=Batch()
 b.box((0,0,.81),(.163,.15,2.05),'98542f')
 b.box((0,0,1.59),(2.37,.18,1.22),milk,bev=.07);b.box((0,-.086,1.59),(2.26,.1,1.12),navy)
 for j in [-1,0,1]:
  l=j*.714
  b.add([(l+dx*(1 if idx else -1),-.144,1.59+h) for dx,h in [(-.33,-.416),(.017,-.416),(.334,0),(.017,.416),(-.33,.416),(-.022,0)]],[(0,1,2,3,4,5)],butter)
 b.save('Bend %d'%idx,paint)
def sidept(path,i,side,dist):
 u,v,_=path[i];dx,dy,_=path[i+1]-path[i-1];a=atan2(dy,dx);p=here(u-sin(a)*side*dist,v+cos(a)*side*dist,-.08)
 return p,a
for i in range(6,len(main)-2,3):
 for sign in [-1,1]:
  p,a=sidept(main,i,sign,5.39)
  if -15<p.x<18 and -33<p.y<-13:continue
  if clearLine(p.x,p.y,0) or at(E,p.x,p.y)<4:continue
  if i%12==6 and (i<33 or i%24==6):put('Sail %d'%(i//12%3),mark,p,a+sign*1.24)
  elif i%12==0:put('Course stake',mark,p)
for i,sign in [(17,1),(35,1),(97,-1),(103,-1),(132,-1),(168,1),(208,-1),(217,-1)]:
 p,a=sidept(main,i,sign,6.3)
 if not clearLine(p.x,p.y,0):put('Bend %d'%int(sign==1),mark,p,a-pi*.5)
for i in range(6,len(spur)-3,8):
 p,a=sidept(spur,i,1,2.7);put('Course stake',mark,p)
for u in [-1,1]:
 for j in [-23,-16,-9,14,21]:
  p=here(j,-44+u*4.17,-.15)
  put('Sail %d'%int(j<0) if j in [-9,14] else 'Course stake',mark,p,u*1.28,1.09)
for a0,v0 in [(-31,-6.5),(-25,48)]:
 for sign in [-1,1]:
  put('Sail 2',mark,here(a0+sign*5.5,v0,-.14),0 if sign>0 else pi,.82)
# grid
b=Batch()
for i in range(3):
 for j in range(2):
  p=V((22+i*8,-3+j*8,11.284))
  b.box(p,(7.88,7.88,.08),'4b9170',bev=.025)
  for k in range(4):
   m=Matrix.Rotation(k*pi/2,3,'Z')
   b.box(p+m@V((0,-3.87,.054)),(7.76,.12,.032),milk,m)
   for d,e in [(1.1,.23),(.23,1.1)]:
    b.box(p+m@V((-3.77+d/2,-3.77+e/2,.07)),(d,e,.04),butter,m)
  if (i,j)!=(1,0):
   for dx,dy in [(.28,1.72),(1.72,.28)]:b.box(p+Z*.06,(dx,dy,.03),'bbefcb')
b.save('6 berths • 8 m',paint,hardware)
# Spring above the falls. A low shelf contains the pool.
pond=blend(rgb('139ebd'),rgb('55f5df'),smooth(.18,.95,pool_dist+.18*N))
pond=blend(pond,rgb('e0ffff'),smooth(.76,1.05,pool_dist+.08*Q))
grid(pond,wet,'Blue hole • source',sea,15.96+.064*N+.029*Q,((pool_dist<1.14)&(y>13))|((abs(x-1)<4.6)&(y>=13)&(y<18)))
# cascade and foam
ran.seed(647)
b=Batch()
for j in range(41):
 a=-3.55+j*.222;w0=rand(.19,.61);out=rand(6.62,6.95);z0=rand(15.92,16.12);rows=[];cl=[]
 base=pick(['00b3db','00bfea','08d3e7','78f9ff','02bbd9'])
 for k in range(29):
  t=k/28
  v=13.32-out*t-.08*sin(t*10+j);z0k=z0*(1-t*t);wd=w0*(1+.29*cos(7*t)+.14*sin(11*t+j))
  rows.append([(a+u*wd+.09*sin(t*13+j),v+.22*abs(u),z0k) for u in [-1,0,1]])
  cl.extend([mix(rgb(base),rgb('dfffff'),min(1,max(0,(t-.75)*4+.21*cos(19*t+j)+.11))) for _ in range(3)])
 b.rows(rows,cl)
for i in range(177):
 p=V((rand(-4.3,6.4),rand(3.3,8.6),rand(0,1.4)))
 r=rand(.29,1.19);b.ball(p,(r,r,r*.9),pick(['ecffff','b4ffff','73f3fc']),8,4)
for i in range(280):
 p=V((rand(-4.67,6.7),rand(2.3,7.91),rand(.36,6.6)))
 r=rand(.034,.16);b.ball(p,(r,r,r*rand(1.1,2.3)),'dfffff',6,3)
for i in range(53):
 a=rand(-3.47,5.39);v=rand(13.1,15.5)
 b.ball((a,v,16.015),(rand(.051,.18),rand(.25,.7),rand(.022,.081)),pick(['ecffff','b4ffff','73f3fc']),6,3)
b.save('Bridal falls • plume',spray,sea)
b=Batch()
for j in range(2300):
 a=rand(-164,164);v=rand(-136,119)
 if j<480:a=rand(-12,12);v=rand(-74,7)
 if j<148:a=rand(-72,60);v=rand(-92,-66)
 h=height(a,v)
 if h>.11:continue
 length=rand(.5,5.9);width=rand(.016,.103)
 b.rows([[(a+length*t,v+.079*sin(6*t+j)+u*width*sin(pi*t),.059+.016*cos(5*t+j)) for u in [-1,1]] for t in np.linspace(0,1,7)],pick(['aeffff','80f3fd','ffffff','5cf8f8']))
for i in range(3):
 for k in range(-206,204):
  a=k*.5;v=-105.
  while v<-26 and height(a,v)<0:v+=.22
  if v>=-26:continue
  v-=.23+i*2.29+.35*sin(a*1.38+i)+.21*cos(a*2.41)
  if i and sin(a*.38+i)+rand(-.5,.5)<-.5:continue
  for j in range(5):
   r=rand(.064,.246);b.ball((a+rand(-.4,.41),v+rand(-.51,.5),.042),(r*1.72,r,.22*r),pick(['dbffff','aaffff','ffffff']),6,3)
b.save('Reef breaks',spray,sea)
# light station
b=Batch()
for h,k,r0,r1,c in [(-1,.62,4.85,4.85,navy),(.62,1.14,4.5,4.17,hemp),(1.14,6.1,3.67,3.29,milk),(6.1,10.2,3.29,2.97,coral),(10.2,14.3,2.97,2.68,milk),(14.3,18.4,2.68,2.37,coral),(18.4,20.64,2.37,2.24,milk),(20.64,21.77,2.38,3.63,navy),(21.77,22.04,3.7,3.7,butter),(22,22.59,2.12,2.09,coral),(22.59,25.7,1.98,1.98,'ffd463'),(25.7,25.97,2.46,2.46,navy),(25.97,27.77,2.43,.35,coral),(27.67,29,.14,.12,navy)]:b.pole(Z*h,Z*k,r0,c,r1,32)
for j in range(16):
 d=polar(tau*j/16)
 b.pole(d*3.37+22*Z,d*3.37+23.35*Z,.072,navy)
 if j%2==0:b.pole(d*2+22*Z,d*2+25.76*Z,.111,navy)
for h in [22.55,23.34]:ring(b,Z*h,3.37,.072,navy,X,Y,32)
for h in [4,8.1,12.2,16.44,19.4]:
 for j in [0,1,2,3]:
  d=polar(pi*.5*j);p=d*(3.75-h*.074)+Z*h
  b.pole(p-d*.21,p+d*.12,.52,navy,n=16);b.pole(p+d*.12,p+d*.16,.357,aqua,n=16)
b.ball((0,0,29),.32,butter)
b.save('Sunbreak Light',paint);put('Sunbreak Light',hardware,(77,-55,13.89))
b=Batch()
for h,r,c in [(.5,.49,navy),(.91,.35,mint),(1.06,.083,hemp)]:b.box((0,0,h),(2.43,1.43,r*2),c,bev=.12)
for a in [-.92,.92]:b.box((a,0,.69),(.17,1.51,1.44),butter)
b.box((0,-.76,.93),(.47,.14,.49),milk)
b.save('Salvage • prize',paint);put('Salvage • prize',hardware,here(69,-52),-1.54)
# concentric ledge marker
b=Batch()
for r in [2.3,2.52]:ring(b,(69,-52,14.09),r,.051,butter,X,Y)
b.save('Cache',light,hardware)
# ridge huts
for idx,c in enumerate([aqua,coral,butter]):
 b=Batch()
 for a in [-2.85,2.85]:
  for v in [-2,2,-3.65]:b.pole((a,v,-2),(a,v,1.09),.2,'773c29')
 b.box((0,-.82,1.17),(7.76,6.53,.33),'a86237')
 for j in range(12):b.box((0,0,1.48+j*.25),(6.66,4.55,.25),rgb(c)*rand(.74,1.09))
 for a in [-3.32,3.32]:
  for v in [-2.31,2.31]:b.box((a,v,2.89),(.21,.21,3.26),milk)
  b.box((a,-3.68,2.61),(.21,.21,3.37),milk)
 for a in [-1.91,1.91]:
  b.box((a,-2.34,3),(1.93,.12,1.64),milk);b.box((a,-2.42,3),(1.67,.08,1.43),navy)
  b.box((a,-2.5,3),(.073,.13,1.45),milk)
 b.box((0,-2.35,2.54),(1.41,.11,2.43),'653725')
 for u in [-1,1]:
  rot=Matrix.Rotation(u*.464,3,'Y')
  for j in range(12):b.box((u*1.9,-3.98+j*.6,5.16),(4.39,.608,.227),pick([coral,'fd6526','ef4c24']) if idx!=1 else aqua,rot)
  b.box((u*1.9,-4.34,5.13),(4.46,.18,.32),milk,rot)
  b.add([(0,u*2.26,6.09),(-3.49,u*2.26,4.33),(3.49,u*2.26,4.33)],[(0,1,2)],c)
 for j in range(6):b.box((0,-4.25-j*.39,1.18-j*.232),(2.81,.45,.239),timbers[j%4])
 ring(b,(2.8,-3.89,2.53),.56,.138,[coral,milk])
 b.save('Boathouse %d'%idx,paint)
for i,a,v,t,r in huts:
 put('Boathouse %d'%i,hardware,here(a,v),t,r)
# line the bare faces
for sign in [-1,1]:
 for j in range(51):
  v=rand(-62,11);a=1+sign*rand(6.6,10.9)
  if abs(v+44)<6.5 or abs(v+22)<6:continue
  h=height(a,v);r=rand(1.3,3.6)
  if h<.1:continue
  rockAt((a,v,-1),(r,1.17*r,h+rand(.3,2.1)))
for j in range(32):
 a=rand(11,45);v=rand(-65,-51);r=rand(.42,2)
 if height(a,v)<.33:continue
 if j%3:put('Heliconia %d'%ran.randrange(6),low,here(a,v,-.13),rand(0,tau),r)
 else:rockAt(here(a,v,-.31*r),(r,1.29*r,1.03*r))
# distant stacks
for a,v,h in [(-143,-51,41),(-132,-89,23),(-116,-123,12),(-76,-173,12),(147,-122,26),(141,-107,23),(167,-91,19),(159,43,20),(-131,116,16),(38,161,16)]:
 for j in range(14):
  u=a+rand(-11,11);w=v+rand(-9,9);r=rand(5.5,12);z1=h*rand(.4,1.16)
  rockAt((u,w,-3),(r,r*.88,z1),sky)
  if j%3==0 and z1>.77*h:
   put('Wax myrtle %d'%(j%4),sky,(u,w,z1-4),rand(-2,2),(r*.67,r*.52,r*.38))
   put('Coconut • wind %d'%(j%5),sky,(u,w,z1-4.1),rand(-2,2),r*.089)
# twin prows • landing catamaran
b=Batch()
for u in [-1,1]:
 a=u*4.45
 rows=[]
 for v,r,h in [(-9,.22,3.5),(-7,1.44,2.7),(-4,1.75,2.41),(4,1.75,2.4),(8,1.06,2.94),(10,.09,3.84)]:
  rows.append([(a+dx*r,v,h+z1) for dx,z1 in [(-1,0),(-.95,-.46),(-.8,-1.64),(-.52,-3.6),(.52,-3.6),(.8,-1.64),(.95,-.46),(1,0)]])
 for j in range(7):b.rows([row[j:j+2] for row in rows],[butter,coral,navy,navy,navy,coral,butter][j],False)
 b.rows([[row[0],row[-1]] for row in rows],timbers[1])
 for v in range(-5,6,3):ring(b,(a+u*1.75,v,1.77),.59,.168,[milk,coral],Y)
 for v in [-6,5]:
  b.pole((a,v,1),(a,v,4.25),.12,navy)
  rope(b,(a,v,4.25),(0,0,15.45),.16,.068)
for j in range(32):b.box((0,-6+j*.38,2.52),(10.1,.371,.35),timbers[j%4])
for j in range(24):b.box((0,5.96+j*.46,2.51-j*.124),(5.78,.48,.23),timbers[j%4],Matrix.Rotation(-.26,3,'X'))
b.pole((0,0,2.52),(0,0,17.1),.23,'784326',.12)
b.pole((-6,0,14),(6,0,14),.151,'88492b')
b.pole((-4,0,5),(4,0,5),.112,'88492b')
for j,c in enumerate([coral,milk,aqua,aqua,milk,coral,coral,coral,coral,milk,butter]):
 rows=[]
 for t in np.linspace(j/11,(j+1)/11,5):
  rows.append([(w*(4+t*2),.25+1.7*sin(pi*t)*(1-.33*w*w),5+t*9+.93*(w*w-1)) for w in np.linspace(-1,1,16)])
 b.rows(rows,c)
for u in [-1,1]:bunting(b,(0,0,16.6),(u*6.15,0,10.76),.77,9)
b.add([(0,0,17),(-4,.09,16.76),(0,0,15.33)],[(0,1,2)],coral)
b.save('Reef runner • landing ship',paint)
put('Reef runner • landing ship',hardware,(-45,-93,.04),-.07)
put('Reef runner • landing ship',hardware,(-70,-101,.02),-.54,.73)
# the tide pool
b=Batch()
b.ball((0,0,.254),(.41,.328,.231),coral,20,10);b.ball((0,-.062,.193),(.37,.29,.128),'ffb34d',16,7)
for u in [-1,1]:
 p=V((u*.163,-.148,.569))
 b.pole((u*.14,-.115,.31),p,.057,'ef4b1e',.039)
 b.ball(p,(.113,.107,.132),milk,14,8)
 b.ball(p+V((-.017,-.071,.015)),(.078,.064,.103),navy,12,8)
 b.ball(p+V((.009,-.125,.059)),.024,'ffffff',9,5)
 for j in range(3):
  q=V((u*(.554-.046*j),-.082+j*.162,.226))
  b.pole((u*.26,0,.184),q,.061,'dc3214',.047)
  b.pole(q,q+V((.114*u,.028,-.26)),.061,coral,.012)
 p=V((u*.566,-.32,.431 if u>0 else .29))
 b.pole((u*.288,-.081,.23),p,.091,'ff711e',.062)
 b.ball(p,(.154,.125,.163),coral,12,7)
 for k in [-1,1]:
  q=p+V((k*.072,0,.088))
  b.pole(q,q+V((.058*k,-.046,.189)),.082,coral,.018)
 for j in range(3):b.ball((u*(.234+.042*j),-.252+.043*j,.334),.024,butter,8,4)
for j in range(10):
 def smile(t):return V((.107*t,-.326,.277+.034*t*t))
 b.pole(smile(j*.2-1),smile(j*.2-.8),.012,navy)
b.save('Pincher • shore crab',paint)
for idx,c in enumerate([coral,butter]):
 b=Batch()
 for j in range(5):
  t=j*tau/5
  b.pole(Z*.057,polar(t)*.41,.129,c,.027,7)
  for k in range(5):b.ball(polar(t)*(.074+k*.056)+Z*(.164-.022*k),.024,hemp,6,3)
 b.save('Ochre star %d'%idx,paint)
for idx,c in enumerate([mint,coral,butter]):
 b=Batch()
 b.pole((0,0,-.28),(0,0,3.16),.065,milk)
 for j in range(12):
  t=j*pi/6
  b.rows([[polar(t+u*pi/6)*r+Z*(h+sin(pi*u)*d) for u in np.linspace(0,1,6)] for r,h,d in [(.06,3.14,0),(.97,2.96,.079),(1.83,2.47,.11),(1.87,2.29,-.062)]],milk if j%2==0 else c)
  b.pole(Z*2.22,polar(t)*1.59+Z*2.56,.023,'ab5930')
 b.ball(Z*3.14,.106,butter);b.save('Parasol %d'%idx,paint)
for a,v in [(-53,-73),(-59,-74),(-32,-69),(-30,-72),(31,-69),(39,-69),(-19,-70)]:
 put('Parasol %d'%ran.randrange(3),hardware,here(a,v))
for j in range(43):
 a=rand(-67,-19);v=rand(-78,-69)
 if abs(a+43)<6:continue
 put('Ochre star %d'%(j%2),low,here(a,v),rand(0,tau),rand(.36,1.14))
put('Pincher • shore crab',low,here(-25.5,-75.48),1.16,.94)
put('Ochre star 0',low,here(-25.8,-76.59),-.23,.88)
put('Ochre star 1',low,here(-26.11,-76.76),-.48,.78)
for j in range(18):
 a,v=rand(-27,-24),rand(-76.95,-74.5)
 put('Shingle %02d'%ran.randrange(5),low,here(a,v,-.016),rand(0,tau),rand(.22,.6))
for a,v,r,t in [(-28,-71,1.16,2.38),(-55,-74,1,-.39),(-51,-67,.87,.09),(-16,-68,.92,1.72),(42,-50,.91,2.4),(26,-52,1.1,1.02),(58,-28,1.32,1.4)]:
 palm(a,v,r,t)
exec(open('source/polish.py').read())
exec(open('source/coast.py').read())
