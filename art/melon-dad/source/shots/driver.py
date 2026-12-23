# Can you find him? 80 surfers from where the game's camera sits, four melon dads 31, 44, 57 and 69 m away, two of their melons in the air. Everybody in the version the game shows at that distance
# PLACE 1 230
FR=(1,5,10,14);CR=ART+'/surfers/crowd';LV=(1,2,3)
def lod(t):return 1 if t<30 else 2 if t<60 else 3
KD=cast('surfer-crowd',['surfer-%s_LOD%d'%(k,l) for k in LOOKS for l in LV],'Run',FR,CR);RD=dads('Dad_Run',(4,10),lods=LV);AI=dads('Dad_Aim',(15,45),lods=LV);TH=dads('Dad_Throw',(26,31),lods=LV)
p,d,n=road(PL[0],PL[1]);cam=on(p+d*13,4.6);P_=[]
def at(t,s):return p+d*7-d*t+n*s
for ms,t,s in((RD[4,1],24,4.6),(AI[15,2],38,-4.6),(TH[26,2],50,-7.0),(AI[15,3],62,-12.0)):q=at(t,s);print('RESULT dad',t,'%.0f m from the camera'%(on(q)-cam).length);P_.append((q,2.3 if t<45 else 1.6));put(ms,Matrix.Translation(on(q))@T(r=(0,0,yaw(d)),s=1.1))
M_=flying(l=1);[put(M_,Matrix.Translation(on(at(t,s),h))@T(r=(40,a,0))) for t,s,h,a in((38,-1.2,11.0,30),(20,1.6,6.2,80))]
N=0      # the road bends to the right behind 34 m, and the crowd with it
for i in range(9000):
 if N>=76:break
 t=10+54*U(0,1);s=U(-1,1)*(3.2+t*.07)-max(0,t-34)*.30;q=at(t,s)
 if any((q-z).xy.length<(1.0+k)*.5 for z,k in P_):continue
 P_.append((q,1.0));N+=1;put([KD[ran.randrange(4)][0]['surfer-%s_LOD%d'%(ran.choice(LOOKS),lod(t))]],Matrix.Translation(on(q))@T(r=(0,0,yaw(d)+U(-14,14))))
print('RESULT crowd',N+4);camera(cam,on(p-d*15,1.9),34);render()
