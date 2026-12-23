# The buggy has turned round and meets its own ghosts: the good sheet, grandma's roses, and the picnic cloth
# PLACE 2 262
W=weapon('ghost-cars');surfers([('Surfer_Spooked',f) for f in(1,8,11,20,25)]+[('Surfer_Dropped',f) for f in(1,7)],big=(1,15));breakers([('Breaker_CantSeeMe',3),('Breaker_CantSeeMe',22)])
p,d,n=road(PL[0],PL[1]);cam=on(p+d*13.4-n*.8,4.3)
bp=p+d*4.6-n*3.0;ba=yaw(-d)+10
IR=[m for m in piece(W['IroningBoard'],'Ironing_Loop',34)];BM=buggy(bp,ba,0,-2,[(IR,spot(SPOTS_['IroningBoard'][0]))])
with D.libraries.load(ART+'/hero-buggy/buggy.blend') as (a,b):b.objects=[x for x in a.objects if x.startswith('Wheel_')]
WH=[x for x in b.objects if x];[ACT.objects.link(x) for x in WH];bpy.context.view_layer.update()
def cloth(k):
 m=next(m for m in D.materials if 'Sheet_White' in m.name)
 if k=='White':return m
 c=m.copy();im=D.images.load(SRC+'/maps/Sheet_%s.png'%k);[setattr(x,'image',im) for x in c.node_tree.nodes if x.type=='TEX_IMAGE'];return c
def ghost(q,a,k,clip_,f):
 M=Matrix.Translation(on(q,.10))@tilt(q.x,q.y)@T(r=(0,0,a));ms=[]
 for m in piece(W['Ghost_Buggy'],clip_,f):
  if 'Sheet' in m.name or any(s and 'Sheet' in s.name for s in m.materials):m=m.copy();m.materials.clear();m.materials.append(cloth(k))
  ms.append(m)
 put(ms,M);[put([x.data],M@x.matrix_world) for x in WH0]
WH0=[type('w',(),dict(data=x.data,matrix_world=x.matrix_world.copy())) for x in WH]
for x in WH:x.hide_render=True
G_=[(p+d*3.8+n*3.0,yaw(d)-20,'White','Ghost_Boo',6),(p-d*3.6-n*.5,yaw(d)-10,'Roses','Ghost_Drift',14),(p-d*9.0-n*5.0,yaw(d)-24,'Picnic','Ghost_Drift',34)]
for g in G_:ghost(*g)
put([m for m in piece(W['Boo'],'Boo_Pop',5) if 'Word' in m.name],Matrix.Translation(on(G_[0][0],3.25)+d*.6+n*1.7)@T(r=(0,0,yaw(cam-G_[0][0])),s=.72))
# baby ghosts out of the first one's exhaust are behind it, so a few fly beside the last one
for q,z,s in((G_[1][0]+n*2.0-d*2.4,1.9,1.7),(G_[1][0]+n*1.3-d*3.2,2.9,1.4),(G_[2][0]+n*2.2-d*2.2,2.2,1.7)):put(piece(W['Ghost_Puff'],'Puff_Rise',2)and still([W['Puff_Mesh']],'Puff_Rise',9,W['Puff_Mesh']),Matrix.Translation(on(q,z))@T(r=(0,0,yaw(cam-q)),s=s))
free=lambda q:all((q-g[0]).xy.length>3.0 for g in G_) and (q-bp).xy.length>3.2
for q,k,f,r in((p+d*7.2+n*4.7,'Surfer_Spooked',11,-10),(p+d*7.0+n*.7,'Surfer_Spooked',20,20),(p+d*5.6+n*6.4,'Surfer_Spooked',1,-30),(p-d*4.4+n*3.6,'Surfer_Spooked',8,10),(p-d*7.0+n*1.8,'Surfer_Spooked',25,-15),(p+d*8.4-n*5.0,'Surfer_Spooked',25,30),(p+d*1.0+n*7.4,'Surfer_Dropped',1,-30)):q=on(q);put(ACTS[k,f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+r)))
for q,f,r in((p+d*1.2-n*7.0,3,20),(p+d*3.0+n*7.6,22,-15)):q=on(q);put(ACTS['Breaker_CantSeeMe',f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+r)))
crowd(p-d*15,-d,44,8,13,keep=free,look=tuple(p),bigs=.07)
camera(cam,on(p+d*1.5+n*.2,1.35),26);render()
