# Rough look at Slip and slide: a bob run of frozen sunscreen, coffins as bobsleighs, two judges who can't stand the sun
RO=ROOT_+'/work/rough.blend';stretch(3,450,back=11.0,side=3.2,up=7.0,look=(14,1.0,2.4));q=random.Random(4);HERO=[];HOLES=[]
way=lambda m:-6.2+4.2*sin((m-6)/13)          # the run snakes over the road where the car has been
PT=[road(m,way(m))[0] for m in range(-6,64,2)]
for i in range(len(PT)-1):
 a,b=PT[i],PT[i+1];d=b-a;M=lay((a+b)/2,d,3.);place(still(RO,'IceRun'),M@Matrix.Diagonal((.9,d.length/2*1.16,.9,1)));HOLES.append((-5+2*i,way(-5+2*i),5.0))
for m,o,yw,z,rl in((11.5,-.8,0,.2,0),(20,2.2,14,.5,-16),(29,-1.8,-10,.2,8),(40,1.0,8,.6,-10),(16,6.4,30,2.8,24)):
 p,p2=road(m,way(m)+o)[0],road(m-2,way(m-2)+o)[0];M=facing(p+Z*z,p2+Z*z,yaw=yw,roll=rl)@Matrix.Scale(1.25,4);place(still(RO,'CoffinBob'),M);HERO.append((p+Z*1.4,2.2))
 for k in range(3):kid(M@Matrix.Translation((0,-1.05+.95*k,.78))@Matrix.Scale(.8,4),'Surfer_DogRide',1+(k*5+int(m))%14)
for k in range(14):
 m=q.uniform(12,50);p=road(m,way(m)+q.uniform(-3,3))[0]+Z*.35
 if not hides(p+Z,HERO,0):kid(facing(p,CAM,yaw=q.uniform(-180,180),pitch=q.choice((0,0,-70))),q.choice(('Surfer_Flamenco','Surfer_Blasted')),1+q.randrange(20))
LW=AR+'/last-weapons/sunscreen-slick.blend';FE=AR+'/more-weapons/frost-exhaust.blend';J=CM@Matrix.Translation((0,1.55,1.5))@Matrix.Rotation(pi,4,'Z')
place(still(RO,'JudgeDesk'),J@Matrix.Scale(1.05,4))
for f,key,x,k in((LW,('Count_Mesh',),-.45,1.),(FE,('Snowman_Mesh',),.45,1.)):
 for n,o in lib(f).items():
  if o.type=='MESH' and n in key and 'LOD' not in n and 'lod' not in n:print('OUT judge',n,[round(v,2) for v in o.dimensions]);place(still(f,n),J@Matrix.Translation((x,.35,.45))@Matrix.Scale(k,4))
crowd(170,HOLES,HERO,near=9,far=62);views('rough-slide',ex=-.32)
