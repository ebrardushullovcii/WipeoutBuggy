# He has just let go of one, a few others are on their way, and one has arrived. The buggy comes for him
# PLACE 1 230
CR=ART+'/surfers/crowd';NE=ART+'/new-enemies'
p,d,n=road(PL[0],PL[1]);face=yaw(d)
def at(t,s):return p-d*t+n*s
G=lambda q,a,k=1.1:Matrix.Translation(on(q))@T(r=(0,0,a),s=k)
TH=dads('Dad_Throw',(26,));AI=dads('Dad_Aim',(15,));RD=dads('Dad_Run',(4,))
put(TH[26,0],G(at(0,-1.0),face+16));put(AI[15,0],G(at(6.5,3.4),face-6));put(RD[4,0],G(at(13.5,-3.4),face+4))
KD=cast('surfer-crowd',['surfer-%s_LOD0'%k for k in LOOKS],'Run',(1,5,10,14),CR);RU=cast('rubber',['surfer-rubber_LOD0'],'Rubber_Run',(6,),NE)
put([RU[0][0]['surfer-rubber_LOD0']],G(at(4.4,-4.4),face+10))
for t,s,k,f in((3.0,1.9,'kip',0),(5.6,.6,'luna',2),(8.0,-1.6,'coco',1),(9,1.2,'bo',3),(10.6,-.4,'june',2),(8.4,5.6,'finn',1),(12,3.0,'kip',1),(10.5,-5.4,'luna',3),(13,.9,'coco',2),(16,1.5,'finn',0),(16.5,-1.6,'bo',1),(18,4.6,'june',3)):put([KD[f][0]['surfer-%s_LOD0'%k]],G(at(t,s),face+U(-12,12),1))
q=at(-2.7,2.6);put(rigged('coast','MelonSplatRig','melon_splat_LOD0','Splat',25),Matrix.Translation(on(q,.02))@tilt(*q[:2])@T(r=(0,0,face+200)))
buggy(at(-5.2,-2.5),yaw(-d)-20,-1.5,2)
M_=flying();put(M_,Matrix.Translation(on(at(-3.4,.9),4.1))@T(r=(50,30,20)));put(M_,Matrix.Translation(on(at(3.5,1.7),6.6))@T(r=(20,70,0)))
cam=on(at(-13.2,1.9),2.5);camera(cam,on(at(0,-.75),1.75),38);render()
