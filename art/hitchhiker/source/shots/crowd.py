# Can you see him? 80 surfers from where the game's camera sits, hitchhikers between 14 and 60 m away and one at exactly 50 m, next to the special enemies that are already there. Everybody in the version the game shows at that distance
# PLACE 1 230
FR=(1,5,10,14);CR=ART+'/surfers/crowd';NW=ART+'/new-enemies';LV=(1,2,3);names=lambda f:[f%l for l in LV]
def lod(t):return 1 if t<30 else 2 if t<60 else 3
KD=cast('surfer-crowd',['surfer-%s_LOD%d'%(k,l) for k in LOOKS for l in LV],'Run',FR,CR);RU=cast('rubber',names('surfer-rubber_LOD%d'),'Rubber_Run',(1,6,12),NW);HR=cast('hitchhiker-coast',names('surfer-hitchhiker_LOD%d'),'Hitch_Run',(3,8,13));HW=cast('hitchhiker-coast',names('surfer-hitchhiker_LOD%d'),'Hitch_Wave',(7,20))
p,d,n=road(PL[0],PL[1]);cam=on(p+d*13,4.6);P_=[]
def at(t,s):return p+d*7-d*t+n*s
for w,t,s in(('w',14,3.6),('h',22,-3.2),('h',35,2.6),('w',50,-3.4),('h',50,4.6),('h',60,.6),('r',30,.8),('r',44,-.6),('r',56,-6.0)):
 q=at(t,s);P_.append((q,2.2 if t<45 else 1.3));a=yaw(d)+(18 if w=='w' else 0)+U(-6,6);M=Matrix.Translation(on(q))@T(r=(0,0,a),s=1.1);l=lod(t)
 if w=='r':put([RU[int(t)%3][0]['surfer-rubber_LOD%d'%l]],M)
 else:put([(HW[int(t)%2] if w=='w' else HR[int(t)%3])[0]['surfer-hitchhiker_LOD%d'%l]],M)
N=0
for i in range(9000):
 if N>=71:break
 t=10+54*U(0,1);s=U(-1,1)*(3.2+t*.07);q=at(t,s)
 if any((q-z).xy.length<(1.0+k)*.5 for z,k in P_):continue
 P_.append((q,1.0));N+=1;put([KD[ran.randrange(4)][0]['surfer-%s_LOD%d'%(ran.choice(LOOKS),lod(t))]],Matrix.Translation(on(q))@T(r=(0,0,yaw(d)+U(-14,14))))
print('RESULT crowd',N+9);camera(cam,on(p-d*15,1.9),34);render()
