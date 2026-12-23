# The twins are at work, their father is very proud, and half the crowd has forgotten why it came
# PLACE 1 230
W=weapon('roof-tower');surfers([('Surfer_Aww',f) for f in(6,13,30,42)]+[('Surfer_Swatted',f) for f in(1,9)]+[('Surfer_Blasted',f) for f in(1,7)],big=(1,15));breakers([('Breaker_Coochie',3),('Breaker_Coochie',20)])
TB='Riptide'
def twin(clip_,f):
 no=[o for o in W if o.startswith('Baby_') and o!='Baby_'+TB and not o.endswith('Rig')]
 for k in no:W[k].hide_render=True
 return piece(W['BabySeat'],clip_,f)
p,d,n=road(PL[0],PL[1]);bp=p+d*3.0-n*.6;s_=spot(SPOTS_['BabySeat'][0]);BM=buggy(bp,yaw(-d)+8,0,-1,[(twin('Baby_Fire',7),s_@T((-.235,0,0))),(twin('Baby_Suck',30),s_@T((.235,0,0)))])
cam=on(p+d*9.3+n*1.7,3.5)
# the proud father at the side of the road
with D.libraries.load(ART+'/water-cannon/water-cannon.blend') as (a,b):b.objects=a.objects
A_=on(p-d*27+n*9.0);DAD=[x for x in b.objects if x];[ACT.objects.link(x) for x in DAD];bpy.context.view_layer.update();M=Matrix.Translation(A_)@T(r=(0,0,yaw(bp-A_)+4))
for x in DAD:
 if x.parent is None:x.matrix_world=M@x.matrix_world
sh=BM@s_@T((-.235,0,0));o=sh@V((0,-.25,.60));BQ=on(p+d*3.9-n*3.7);t0=BQ+Z*2.05+V(((o-BQ).x,(o-BQ).y,0)).normalized()*.95
for i,u in enumerate((.40,.78)):q=o.lerp(t0,u)+Z*.8*u*(1-u);put(still([W['Shot_'+TB]],'Shot_Fly',1+4*i,W['Shot']),Matrix.Translation(q)@T(r=(-14+30*u,0,yaw(t0-o)),s=.75+.15*i))
F1=V(((o-BQ).x,(o-BQ).y,0)).normalized();S1=V((F1.y,-F1.x,0));b=B();b.mat='glow';[b.tube([t0,t0+(S1*cos(a)+Z*sin(a))*.32+F1*.10,t0+(S1*cos(a)+Z*sin(a))*(.62+.14*(k%2))+F1*.34],[.10,.065,.015],'aqua',7,sm=2,ends=True) for k,a in enumerate(tau*j/10 for j in range(10))];b.ball(t0,(.2,.2,.2),'aqua',10,6);b.make('Splash')
for q,k,f,r in((p+d*2.0+n*3.6,'Surfer_Aww',13,-30),(p+d*1.4+n*4.4,'Surfer_Aww',6,-30),(p+d*1.2-n*5.4,'Surfer_Aww',42,30),(p+d*6.6+n*2.0-n*6.4,'Surfer_Aww',18,30)):
 if (k,f) not in ACTS:f=30
 q=on(q);put(ACTS[k,f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+r)))
put(ACTS['Breaker_Coochie',20],Matrix.Translation(BQ)@T(r=(0,0,yaw(o-BQ))))
crowd(p-d*7,-d,34,7,12,keep=lambda q:(q-A_).xy.length>5.2,look=tuple(p),bigs=.07)
camera(cam,on(p+d*1.4-n*.75,2.75),25);render()
