group='Arms'
for d,sd in [(-1,'.R'),(1,'.L')]:
 a=V((d*263,-47,498));b=a+Z*171;w=b+Z*170
 shaft('arm'+sd,a,b,'head',51,['wine','red','shell','shell','red','wine'])
 shaft('wrist'+sd,b,w,'arm'+sd,61,['wine','shell','shell','band','mint','deep'])
 offset=w
 group='Chela'
 bone('palm'+sd,Z*0,Z*130,'wrist'+sd,True)
 body([(-25,31,33),(1,69,57),(29,93,74),(72,116,93),(110,119,90),(145,96,74),(164,74,56),(178,39,30)],'shell',18)
 for x,z,r in [(-59,86,10),(-37,63,7),(-67,55,6),(67,81,12),(84,96,7)]:
  ball((x,-92+(x/114)**2*49,z),(r,6,r),'orange',7,4)
 for j,name in [(1,'crusher'),(-1,'nipper')]:
  bone(name+sd,V((j*57,0,117)),Z*176,'palm'+sd,True)
  pts=[(44,84,52,52),(63,126,60,72),(81,165,54,73),(89,201,48,64),(86,248,42,51),(67,285,33,42),(42,310,26,31),(18,325,16,17),(2,331,2,2)]
  def curve(v,t,i):
   v.z-=max(0,i-4)**2*(2.1 if j>0 else 1.4)
   return v
  body([(z,xr*(1 if j==d else .86),yr,0,j*x) for x,z,xr,yr in pts],['red','mitt','mitt','mitt','red','cream','cream','cream'],18,extra=curve)
  for x,z in [(43,203),(40,240),(33,271)]:
   tube([(j*(x+17),0,z-4),(j*x,0,z), (j*(x-14),0,z+2)],[19,16,2],'cream',8,Y)
  for y in [-1,1]:
   for x,z,r in [(85,168,10),(70,186,7),(91,208,6)]:
    ball((j*x,y*(72-(z-168)*.23),z),(r,5,r),'orange',7,4)
  ball((j*99,-62,180),(12,6,24),'orange',8,5)
 offset=Z*0;group='Arms'
