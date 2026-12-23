# PLACE 1 230
# Can you spot him? About 80 surfers from where the game's camera sits, three sneaks at 23, 38 and 50 m, and one far off at 61. Everybody in the version for that distance
FR=(1,5,10,14);CR=ART+'/surfers/crowd';LV=(1,2,3)
def lod(t):return 1 if t<30 else 2 if t<60 else 3
KD=cast('surfer-crowd',['surfer-%s_LOD%d'%(k,l) for k in LOOKS for l in LV],'Run',FR,CR);GEAR=cast('tough-coast',['tough1_LOD%d'%l for l in LV]+['tough2-%s_LOD%d'%(k,l) for k in LOOKS for l in LV],'Run',FR,NEW)
p,d,n=road(PL[0],PL[1]);cam=on(p+d*13,4.6);P_=[]
def at(t,s):return p+d*7-d*t+n*s
for w,t,s in(('m',23,-2.4),('m',38,2.6),('m',50,-3.4),('m',61,1.6),('1',21,-.2),('1',25,-4.6),('1',20,2.2),('2',36,.2),('1',40,4.6),('1',49,-1.0),('2',52,-5.4),('1',59,-.6)):
 q=at(t,s);P_.append((q,2.0 if w=='m' else 1.0));a=yaw(d)+U(-8,8);l=lod(t);fr=ran.randrange(4);k=ran.choice(LOOKS)
 if w=='m':put(sneaks('Sneak_Run',(2,14,8,18)[int(t)%4],l),Matrix.Translation(on(q))@T(r=(0,0,a),s=1.1))
 else:put([KD[fr][0]['surfer-%s_LOD%d'%(k,l)],GEAR[fr][0][('tough1_LOD%d'%l) if w=='1' else 'tough2-%s_LOD%d'%(k,l)]],Matrix.Translation(on(q))@T(r=(0,0,a),s=1.1))
N=0
for i in range(9000):
 if N>=68:break
 t=10+54*U(0,1);s=U(-1,1)*(3.2+t*.07);q=at(t,s)
 if any((q-z).xy.length<(1.0+k)*.5 for z,k in P_):continue
 P_.append((q,1.0));N+=1;put([KD[ran.randrange(4)][0]['surfer-%s_LOD%d'%(ran.choice(LOOKS),lod(t))]],Matrix.Translation(on(q))@T(r=(0,0,yaw(d)+U(-14,14))))
print('RESULT crowd',N+12);camera(cam,on(p-d*15,1.9),34);render()
