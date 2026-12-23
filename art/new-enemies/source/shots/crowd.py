# Can you see who is special? 80 surfers from where the game's camera sits, the new ones between 12 and 60 m away, one of each at exactly 50 m. Rubber surfer and tough ones are 10% bigger, like in the game. Everybody in the version the game shows at that distance
# PLACE 1 230
FR=(1,5,10,14);CR=ART+'/surfers/crowd';LV=(1,2,3);names=lambda f:[f%l for l in LV]
def lod(t):return 1 if t<30 else 2 if t<60 else 3
KD=cast('surfer-crowd',['surfer-%s_LOD%d'%(k,l) for k in LOOKS for l in LV],'Run',FR,CR);GEAR=cast('tough-coast',['tough1_LOD%d'%l for l in LV]+['tough2-%s_LOD%d'%(k,l) for k in LOOKS for l in LV],'Run',FR)
RU=cast('rubber',names('surfer-rubber_LOD%d'),'Rubber_Run',(1,6,12));LE=cast('leader',names('surfer-leader_LOD%d'),'Leader_March',(5,14));CB=chest_('Chest_Ride',57)
p,d,n=road(PL[0],PL[1]);cam=on(p+d*13,4.6);P_=[]
def at(t,s):return p+d*7-d*t+n*s
for w,t,s in(('r',13,-2.6),('L',20,2.4),('1',12,1.9),('2',15,-.2),('r',31,-3.4),('2',30,-6.4),('1',36,3.6),('L',46,-1.8),('r',50,4.4),('2',50,-4.6),('1',50,.4),('r',60,2.6),('1',60,-3.2),('2',60,-7.2)):
 q=at(t,s);P_.append((q,1.9 if t<45 else 1.0));a=yaw(d)+U(-8,8);M=Matrix.Translation(on(q))@T(r=(0,0,a),s=1 if w=='L' else 1.1);l=lod(t);fr=ran.randrange(4);k=ran.choice(LOOKS)
 if w=='L':e=LE[t>30];put([e[0]['surfer-leader_LOD%d'%l]],M);put(CB,M@e[1]@Matrix.Translation(CH_AT))
 elif w=='r':put([RU[int(t)%3][0]['surfer-rubber_LOD%d'%l]],M)
 else:put([KD[fr][0]['surfer-%s_LOD%d'%(k,l)],GEAR[fr][0][('tough1_LOD%d'%l) if w=='1' else 'tough2-%s_LOD%d'%(k,l)]],M)
N=0
for i in range(9000):
 if N>=68:break
 t=10+54*U(0,1);s=U(-1,1)*(3.2+t*.07);q=at(t,s)
 if any((q-z).xy.length<(1.0+k)*.5 for z,k in P_):continue
 P_.append((q,1.0));N+=1;put([KD[ran.randrange(4)][0]['surfer-%s_LOD%d'%(ran.choice(LOOKS),lod(t))]],Matrix.Translation(on(q))@T(r=(0,0,yaw(d)+U(-14,14))))
print('RESULT crowd',N+14);camera(cam,on(p-d*15,1.9),34);render()
