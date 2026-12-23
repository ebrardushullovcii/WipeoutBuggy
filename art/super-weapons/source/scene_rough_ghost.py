# Rough look at Ghost army: BOO... HOO!
RO=ROOT_+'/work/rough.blend';stretch(3,450,back=11.0,side=3.2,up=7.0,look=(14,1.0,3.2));q=random.Random(4);HERO=[];HOLES=[];RT=AR+'/last-weapons/roof-tower.blend'
PR=[(9.5,-9.0,CAM,30,1.25),(11,11.5,CAM,-35,1.25),(18,-4.2,CAM,18,1.3),(21,8.0,CAM,-20,1.3),(31,-9.5,CAM,25,1.35),(35,5.5,CAM,-12,1.35)]
for i,(m,s_,to,yw,k) in enumerate(PR):
 p=road(m,s_)[0];M=facing(p,to,yaw=yw)@Matrix.Rotation(radians((-6,5,-9,4,7,-5)[i]),4,'X')@Matrix.Scale(k,4)
 for n in('GhostPram','Blankie'):place(still(RO,n),M)
 place(still(RT,('Baby_Riptide','Baby_BrainFreeze','Baby_Gusto','Baby_Livewire','Baby_BigPhony','Baby_Kicker')[i],'Baby_Suck',9),M@Matrix.Translation((0,.15,1.55))@Matrix.Scale(5.6,4))
 HERO.append((p+Z*3,3.6));HOLES.append((m,s_,3.4))
 if i in(0,2,3,4):place(still(RO,'Pacifier'),M@Matrix.Translation((0,-5.2-.8*i,2.4))@Matrix.Scale(1.3,4))
 if i==2:place(still(RO,'Word_Boo'),facing(p+Z*7.0-n2*2.2,CAM)@Matrix.Rotation(radians(-9),4,'Y'))
 if i==3:place(still(RO,'Word_Hoo'),facing(p+Z*7.6-n2*.5,CAM)@Matrix.Rotation(radians(8),4,'Y')@Matrix.Scale(.9,4))
 for g in range(6):
  a=radians(60*g+20);w=p+V((cos(a),sin(a),0))*q.uniform(4.0,5.6);w=on(w.x,w.y,q.uniform(.2,2.6))
  if (w-CAM).length>12 and (w-CM.translation).length>4.5:kid(facing(w,CAM,yaw=q.uniform(-70,70),pitch=q.uniform(-40,40)),'Surfer_Blasted',1+q.randrange(12))
crowd(170,HOLES,HERO,near=9,far=62);views('rough-ghost',ex=-.32)
