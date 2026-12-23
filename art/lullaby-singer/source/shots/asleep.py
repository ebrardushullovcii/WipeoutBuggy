# From the driver's seat: he sings, and the towers go to sleep. The near one just now, the ones at the back a while ago. One is still awake
# PLACE 1 64
exec(open(MINE+'/source/stage_sleep.py').read())
p,d,n=road(1,64);cam=on(p-d*2.0,5.0);LU=cast('lullaby-coast',['surfer-lullaby_LOD0'],'Sing_High',(56,),MINE);KD=cast('surfer-crowd',['surfer-%s_LOD1'%k for k in LOOKS],'Run',(1,5,10,14),ART+'/surfers/crowd')
for i,k,m,c,z,off in((8,'lightning-tower',(0,0),('Cap_Sleep',30),22,-14),(6,'freezer',(1,0),('Cap_Sleep',60),50,10),(10,'decoy-tower',(0,0),('Cap_Sleep',10),70,0),(9,'giant-fan',(0,0),None,None,0),(11,'lighthouse-tower',(0,0),('Cap_Sleep',80),5,0),(12,'whirlpool-tower',(0,0),('Cap_Sleep',80),40,0),(14,'water-cannon',(0,0),('Cap_Sleep',80),60,0)):
 tower_at(k,m,facing(i,cam,off),c,z,cam);print('RESULT',k,'at %.0f m'%(square(i)[0]-cam).length)
HOW=-24;q=on(p+d*12.5+n*-1.7);put([LU[0][0]['surfer-lullaby_LOD0']],Matrix.Translation(q)@T(r=(0,0,degrees(atan2(cam.y-q.y,cam.x-q.x))+90+HOW),s=1.1))
P_=[q]
for i in range(900):
 if len(P_)>=26:break
 w=p+d*U(24,66)+n*U(-4.2,4.2)
 if any((w-x).xy.length<(2.4 if x is q else 1.2) for x in P_):continue
 P_.append(w);put([KD[ran.randrange(4)][0]['surfer-%s_LOD1'%ran.choice(LOOKS)]],Matrix.Translation(on(w))@T(r=(0,0,yaw(-d)+U(-14,14))))
buggy(p+d*8.5+n*1.9,yaw(d))
camera(cam,on(p+d*30,7.4)-n*1.6,24);render()
