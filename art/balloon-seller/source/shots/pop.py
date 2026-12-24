# PLACE 1 230
# In a fight: the third balloon just burst, he sinks and looks up to count. Two more come behind, one of them has only one balloon left
CR=ART+'/surfers/crowd';p,d,n=road(PL[0],PL[1])
def man(look,clip_,f,gear=()):
 m=list(cast('surfer-crowd',['surfer-%s_LOD0'%look],clip_,f,CR)[0].values())
 for g in gear:m+=list(cast('tough-coast',[g],'nothing',f,NEW)[0].values())
 return m
def st(t,x,ang,m,k=1.1,h=0):put(m,Matrix.Translation(on(p-d*t+n*x,h))@T(r=(0,0,yaw(d)+ang),s=k))
st(2.4,.9,8,sellers('Float_Pop',5,0,5,3),1.1,3.15);st(13,-5.6,-14,sellers('Float_Fly',30,0,8),1.1,3.7);st(10,5.6,8,sellers('Float_One',18,0,1),1.1,1.5)
M=buggy(p+d*7.2-n*2.1,yaw(-d)+8)
for i,(t,x) in enumerate(((1.2,-1.9),(2.6,-4.2),(3.0,3.4),(4.8,-1.0),(5.2,1.8),(6.6,-3.2),(7.4,4.4),(8.0,.4),(9.6,-2.0),(10.4,-5.6),(11.0,2.6),(12.6,.6),(13.8,-2.8),(14.5,4.2),(16,1.6),(17.5,-.8))):k=LOOKS[(i*5+2)%6];st(t,x,U(-10,10),man(k,'Run',1+(i*7)%18,(('tough1_LOD0',),(),('tough2-%s_LOD0'%k,),())[i%4]))
cam=on(p+d*13.2+n*.9,2.0);camera(cam,on(p-d*1.5+n*.05,3.75),30,None);render()
