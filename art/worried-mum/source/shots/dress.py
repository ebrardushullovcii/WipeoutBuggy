# PLACE 1 230
# In the middle of the attack: she claps a pot onto Finn. Those behind her have had their turn
CR=ART+'/surfers/crowd';p,d,n=road(PL[0],PL[1]);E_=1.25
def man(look,clip_,f,gear=(),k=1.0):
 m=list(cast('surfer-crowd',['surfer-%s_LOD0'%look],clip_,f,CR)[0].values())
 for file,name,w in gear:m+=gearon(file,name,w,clip_,f)
 return m
def gearon(file,name,w,clip_,f):
 # gear follows the clip of the one who wears it
 with D.libraries.load(CR+'/surfer-crowd.blend') as (a,b):b.actions=[clip_]
 global RUN_
 keep=RUN_;RUN_=b.actions[0];r=list(cast(file,[name],'nothing',f,w)[0].values());RUN_=keep;return r
W_=('worried-mum','gear-wings_LOD0',ROOT);P_=('worried-mum','gear-pot_LOD0',ROOT);T1=('tough-coast','tough1_LOD0',NEW);T2=lambda k:('tough-coast','tough2-%s_LOD0'%k,NEW)
f_=(d*.62+n*.78).normalized();o=p+d*1.0-n*.9;A_=yaw(f_)
put(mums('Mum_Dress',34,0,('mum-stuff','mum-holds-pot')),Matrix.Translation(on(o))@T(r=(0,0,A_),s=E_))
s=V((-f_.y,f_.x,0));F_=yaw((d*.2+n*.98).normalized());q=o+f_*1.56-s*.66;put(man('finn','Idle',12,(W_,)),Matrix.Translation(on(q))@T(r=(0,0,F_+180-38),s=1.0))
def st(t,x,ang,m,k=1.0):put(m,Matrix.Translation(on(p-d*t+n*x))@T(r=(0,0,yaw(d)+ang),s=k))
st(2.6,-3.2,8,man('june','Run',5,(T1,)),1.1);st(4.4,1.9,-6,man('bo','Run',10,(T2('bo'),)),1.1);st(3.2,2.9,-4,man('luna','Run',14,(W_,P_)),1.05);st(6.2,.2,-8,man('kip','Run',2,(T1,)),1.1);st(6.4,-4.4,10,man('coco','Run',8,(W_,)))
for i,(t,x) in enumerate(((8.5,-2.4),(9.0,1.2),(10.5,3.8),(11.5,-.8),(12.5,-4.6),(13.5,2.2),(15,-2.6),(16,4.4),(17,.4))):st(t,x,U(-10,10),man(LOOKS[(i*5+2)%6],'Run',1+(i*7)%18,((T1,),(),())[i%3]),1.0)
cam=on(p+d*6.6-n*.2,1.75);camera(cam,on(p-d*.2+n*.05,1.22),38,None);render()
