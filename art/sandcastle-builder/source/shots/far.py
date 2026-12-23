# Can you see him? 80 surfers from where the game's camera sits, builders at 12, 20, 36 and 50 m and a hotel at 43 m. Everybody in the version the game shows at that distance
# PLACE 1 230
FR=(1,5,10,14);LV=(1,2,3)
def lod(t):return 1 if t<30 else 2 if t<60 else 3
KD=cast('surfer-crowd',['surfer-%s_LOD%d'%(k,l) for k in LOOKS for l in LV],'Run',FR,ART+'/surfers/crowd')
p,d,n=road(PL[0],PL[1]);cam=on(p+d*13,4.6);P_=[]
def at(t,s):return p+d*7-d*t+n*s
# distance, side, clip, frame
for t,s,c,f in ((13,-2.4,'Build_Run',5),(21,2.6,'Build_Run',12),(36,-3.4,'Build_Run',1),(50,1.0,'Build_Run',8),(50,-5.4,'Build_Dig',20)):
 q=at(t,s);P_.append((q,1.8));put(him(c,f,lod(t)),Matrix.Translation(on(q))@T(r=(0,0,yaw(d)+U(-8,8)),s=BIG_))
h=at(43,8.2);P_.append((h,6.5));put(hotel('Hotel_Open',9,'open',1),flat(h,-.06)@T(r=(0,0,yaw(V(cam)-V(h))-15)))
G=[guests((1,4,7),l) for l in(0,1,2)]
for i in range(14):
 q=h+d*U(3.6,11)+n*U(-3,2);P_.append((q,.6));put(G[1][i%3],Matrix.Translation(on(q))@T(r=(0,0,yaw(d)+U(-20,20))))
N=0
for i in range(9000):
 if N>=75:break
 t=10+54*U(0,1);s=U(-1,1)*(3.2+t*.07);q=at(t,s)
 if any((q-z).xy.length<(1.0+k)*.5 for z,k in P_):continue
 P_.append((q,1.0));N+=1;put([KD[ran.randrange(4)][0]['surfer-%s_LOD%d'%(ran.choice(LOOKS),lod(t))]],Matrix.Translation(on(q))@T(r=(0,0,yaw(d)+U(-14,14))))
print('RESULT crowd',N+5+14);camera(cam,on(p-d*15,1.9),34);render()
