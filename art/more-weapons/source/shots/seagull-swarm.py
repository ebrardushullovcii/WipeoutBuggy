# DO NOT FEED THE GULLS. So the buggy feeds the surfers instead
# PLACE 4 200
W=weapon('seagull-swarm');surfers([('Surfer_Pecked',f) for f in(1,4,7,10)],big=(1,15));breakers([('Breaker_Pecked',f) for f in(7,19)])
p,d,n=road(PL[0],PL[1]);bp=on(p+d*3.4+n*2.9);h=yaw(-d);cam=on(p+d*12.0-n*.6,3.5);G_=W['Gull'];FR=piece(W['Fry'],'Fry_Spin',1)
buggy(bp,h-14,0,0,[(piece(W['FryBox'],'FryBox_Toss',9),spot(SPOTS_['FryBox'][0]))])
def bird(q,at_,clipname,f,xp=False,pitch=0,roll=0,s=1.0):v=at_-q;m=piece(G_,clipname,f);put([x for x in m if xp or 'XP' not in x.name],Matrix.Translation(q)@T(r=(0,0,yaw(V((v.x,v.y,0)))))@T(r=(pitch,roll,0),s=s))
VC=[(p-d*.6-n*1.5,'S',4),(p-d*3.4+n*2.2,'S',10),(p-d*2.4-n*5.6,'B',7),(p-d*7.0-n*1.2,'S',1),(p-d*7.4+n*4.6,'S',7),(p+d*3.0-n*3.0,'S',7)]
for i,(c,k,f) in enumerate(VC):
 c=on(c);put(ACTS['Surfer_Pecked' if k=='S' else 'Breaker_Pecked',f],Matrix.Translation(c)@T(r=(0,0,yaw(cam-c)+(-30,24,10,-10,30,40)[i])));top=c+Z*(1.95 if k=='S' else 2.8);put(FR,Matrix.Translation(top+Z*.25)@T(r=(24,(-20,30,14,-25,18,-30)[i],40*i)))
 for j in range(3 if i<3 else 2):
  a=2.1*j+1.3*i+.5;r=1.25+.55*j;q=top+V((cos(a)*r,sin(a)*r,.75+.75*j));bird(q,top,'Gull_Dive' if j else 'Gull_Snatch',(4,7,10)[j] if j else 5,pitch=0 if j else 8,roll=(-12,10,18)[j])
# on the way home with the prize, straight past the camera, and the rest of the squadron
q=on(p+d*6.8-n*.3,4.35);bird(q,cam+n*3.0,'Gull_Fly',3,True,-6,-14)
for a,s_,z,f in((-1,3.6,6.0,2),(-4,.4,6.8,6),(-8,6.4,7.6,9),(-11,-5.4,8.2,4),(-6,-7.4,6.6,11)):q=on(p+d*a+n*s_,z);bird(q,on(p-d*2)+Z*2,'Gull_Fly' if f!=6 else 'Gull_Dive',f,roll=-14)
for a,s_,z in((3.6,.6,3.4),(1.4,-.4,4.0)):put(FR,Matrix.Translation(on(p+d*a+n*s_,z))@T(r=(50,30,20)))
crowd(p-d*9.5,-d,54,6.8,18,keep=lambda q:all((q-on(c)).xy.length>2.0 for c,_,_ in VC),look=tuple(p),bigs=.05);camera(cam,on(p-d*1.0,2.75),25);render()
