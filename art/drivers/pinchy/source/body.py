# In millimetres. Shape helpers carry non-uniform scaling on the last joint only.
offset=Z*H;bind={};shapes=set()
def bone(key,p,axis,parent='head',fit=False):
 global bn
 bn=key;bind[key]=(offset+V(p),offset+V(p)+axis,parent)
 if fit:shapes.add(key)
bone('root',-Z*H,Z*100,None)
group='Belly'
bone('pelvis',-Z*270,Z*149,'root',True)
body([(-326,71,61),(-318,123,89),(-287,165,113),(-251,177,129),(-206,186,142),(-164,203,149),(-113,182,121)],'belly',18)
for i in range(3):
 z=-284+48*i
 ball((0,-88-i*17,z),(146+18*i,43,37),'belly',14,6)
ball((0,-156,-194),(167,20,17),'orange',14,5)
group='Shell'
bone('head',Z*0,Z*157,'pelvis',True)
def dimples(v,t,i):
 if abs(t)<1.48:
  v.y-=19*exp(-((abs(v.x)-196)/64)**2-((v.z-10)/52)**2)
 return v
body(profile,'face',48,vs=[(r[0]+205)/393 for r in profile],extra=dimples)
for d in (-1,1):
 for j in range(3):
  h=-78+j*56;r=274+18*j
  tube([(d*(r-29),-4,h-7),(d*r,0,h),(d*(r+40),0,h+9),(d*(r+73),9,h+37)],[35,41,25,0],'shell',9,Y)
 for j in range(4):
  ball((d*(246+14*j),-127+14*j,41-12*j),[8,12,8,5][j],'gum',7,4)
# Striped terry headband
group='Band'
def tilt(v,t,i):
 v.z+=10*sin(t)+5*cos(3*t)
 return v
body([(45,329,203),(50,340,216),(61,341,217),(69,338,216),(111,319,208),(120,313,201),(129,306,194),(133,295,184),(133,253,156)],['deep','teal','mint','band','mint','teal','deep','teal'],48,extra=tilt,cap=False)
ball((0,-215,95),(45,13,42),'deep',14,7)
disc((0,-229,95),X*34,Z*34,2,'gold',22)
disc((0,-232,95),X*28,Z*28,1,'deep',20)
flash((0,-235,95),X*27,Z*31,'lemon')
ball((-313,31,84),(48,47,50),'band',12,7)
group='Streamers'
tailstart=offset+V((-329,33,88));signals=[]
for i in range(5):
 k='streamer'+str(i)
 bone(k,tailstart-offset-X*116*i,-X*116,signals[-1] if i else 'head');signals.append(k)
for d in [-1,1]:
 last=[]
 for i in range(21):
  u=i/20;j=min(i//4,4)
  w=mix(signals[j-1],signals[j]) if i and j and i%4==0 and i<20 else signals[j]
  row=[]
  for v in [0,.25,.5,.75,1]:
   x=-u*(580 if d>0 else 497)+45*(1-abs(v*2-1))*max(0,(u-.8)/.2)
   p=tailstart-offset+V((x,18*sin(u*8+v+d)+d*12,d*(90*sin(u*1.43)+8)+(v-.5)*(45+83*sin(u*1.62))))
   row.append(vert(p,w))
  if last:
   for h in range(4):
    face([last[h],row[h],row[h+1],last[h+1]],'flag',[((i-1)/20,h/4),(u,h/4),(u,(h+1)/4),((i-1)/20,(h+1)/4)])
  last=row
group='Eyestalks'
for d,sd in [(-1,'.R'),(1,'.L')]:
 st=V((108*d,-47,132));c=V((153*d,-65,340))
 bn='head'
 ball(st,(79,73,55),'red',14,7)
 bone('stalk'+sd,st,c-st,'head',True)
 tube([st.lerp(c,f) for f in [-.01,.16,.21,.34,.55,.76,.85]], [49,49,42,33,31,46,37],['red','gum','shell','shell','red','red'],12)
 bone('eye'+sd,c,Z*90,'stalk'+sd,True)
 ball(c,(111,91,118),'red',20,11)
 ball(c-Y*35,(105,92,111),'wine',26,13)
 ball(c-Y*51+Z*3,(99,94,105),'white',28,16)
 # Conformal iris and glints
 bone('iris'+sd,c,Z*45,'eye'+sd,True)
 prev=[]
 for rr in [0,.42,.75,1]:
  row=[]
  for j in range(24):
   a=j*tau/24;u=rr*cos(a);v=rr*sin(a);x=u*65-18*d;z=v*72+4
   row.append((vert(c+V((x,-56-94*sqrt(max(.01,1-(x/99)**2-(z/105)**2)),z+3))),(.5+.5*u,.5+.5*v)))
   if rr==0:break
  if prev:
   for j in range(24):
    ix=dict([prev[(j-1)%len(prev)],row[j-1],row[j],prev[j%len(prev)]])
    face(list(ix),'iris',list(ix.values()))
  prev=row
 bone('brow'+sd,c+Z*101,Z*42,'eye'+sd,True)
 tube([c+V((d*x,y,z)) for x,y,z in [(-85,-68,54),(-66,-77,77),(-33,-77,93),(8,-72,106),(48,-59,100),(89,-34,84)]],[3,14,17,18,13,0],'ink',9,Y)
 bn='eye'+sd
 for j in range(3):
  ball(c+V((d*(52+13*j),68-10*j,45-j*25)),[12,9,6][j],'orange',8,5)
offset=Z*0
