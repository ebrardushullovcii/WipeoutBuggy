# Six haunted baby buggies, each at another moment of BOO... HOO! Run by shot.py
GA=ROOT_+'/ghost-army.blend';RT=AR+'/last-weapons/roof-tower.blend';stretch(3,450,back=11.0,side=3.2,up=7.0,look=(14,1.0,3.2));q=random.Random(4);HERO=[];HOLES=[]
place(still(GA,'NightShift_Mesh','NightShift_Panic',12),CM@Matrix.Translation((0,.30,2.18))@Matrix.Rotation(pi,4,'Z'))
#    ahead, side, turned away from the camera, clip and frame, baby
PR=[(10,-9.0,30,'Ghost_BooHoo',13,'Baby_Riptide'),(12,11.0,-35,'Ghost_BooHoo',2,'Baby_BrainFreeze'),(18.5,-4.4,18,'Ghost_BooHoo',6,'Baby_Gusto'),(21.5,7.6,-20,'Ghost_BooHoo',12,'Baby_Livewire'),(32,-9.5,25,'Ghost_March',5,'Baby_BigPhony'),(36,5.5,-12,'Ghost_BooHoo',14,'Baby_Kicker')]
for i,(m,s_,yw,cl,f,by) in enumerate(PR):
 p=road(m,s_)[0];d=CAM-p;d.z=0;M=lay(p,Matrix.Rotation(radians(yw),3,'Z')@d,2.5)
 for n in('Pram_Mesh','GhostFace_Mesh','Blankie_%d'%(i+1)):place(still(GA,n,cl,f),M)
 B_,h=bone_at(GA,'GhostPram_Rig',cl,f,'seat');place(still(RT,by,'Baby_Suck',1+i*7),M@B_@Matrix.Translation(h)@Matrix.Scale(7.3,4));HERO.append((p+Z*3.4,3.7));HOLES.append((m,s_,3.4))
 if i in(0,2,3,5):place(still(GA,'Pacifier_Shot','Pacifier_Fly',1+2*i),M@Matrix.Translation((.8*(-1)**i,-6.2-.7*i,3.0)))
 if i in(2,3):place(still(GA,'BooHoo_Mesh','BooHoo_Pop',8 if i==2 else 13),facing(p-n2*(2.2 if i==2 else .5),CAM))
 for g in range(6):
  a=radians(60*g+20);w=p+V((cos(a),sin(a),0))*q.uniform(4.2,5.8);w=on(w.x,w.y,q.uniform(.2,2.6))
  if (w-CAM).length>12 and (w-CM.translation).length>4.5:kid(facing(w,CAM,yaw=q.uniform(-70,70),pitch=q.uniform(-40,40)),'Surfer_Blasted',1+q.randrange(12))
crowd(175,HOLES,HERO,near=9,far=62);views('ghost-army',ex=-.32)
