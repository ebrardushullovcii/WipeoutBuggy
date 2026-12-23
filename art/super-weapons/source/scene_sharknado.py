# Three Sharknados hunting the crowd on road 3. Run by shot.py
SN=ROOT_+'/sharknado.blend';stretch(3,int(os.getenv('I0','430')),look=(15,1.5,3.6),up=6.0)
place(still(SN,'SharkWasher_Mesh','SharkWasher_Spin',1),CM@Matrix.Translation((0,.28,2.18)))
N3=[(17,-4.5,1.0,7,14),(25,7.5,1.0,21,-16),(43,-1.5,1.0,36,0)];HERO=[];FN=[];q=random.Random(3)
for m,s_,k,f,yaw in N3:
 p=road(m,s_)[0];M=facing(p,CAM,yaw=yaw)@Matrix.Scale(k,4);place(still(SN,'Sharknado_Mesh','Sharknado_Loop',f),M);FN.append((m,s_,3.0));HERO.append((p+Z*6,3.4));L=lib(SN);a=L['Sharknado_Rig']
 for t_ in a.animation_data.nla_tracks:t_.mute=t_.name!='Sharknado_Loop'
 LAB.frame_set(f);e=a.evaluated_get(LAB.view_layers[0].depsgraph)
 for c in(1,2,3):   # surfers got the empty seats
  B_=e.pose.bones['catch_%d'%c];r0=e.data.bones['catch_%d'%c].matrix_local;hd=e.data.bones['seat_1'].head_local;W_=M@(B_.matrix@r0.inverted());o=V((B_.matrix.translation.x,B_.matrix.translation.y,0)).normalized();up_=(W_.to_3x3()@V((0,0,1))).normalized()
  ps=M@B_.matrix.translation;fw=(M.to_3x3()@V((o.y,-o.x,0))).normalized();sd=fw.cross(Z).normalized();up_=(Z*.9+(M.to_3x3()@-o)*.45).normalized();x=(-fw).cross(up_).normalized();y=up_.cross(x);kid(Matrix.Translation(ps-up_*.42)@Matrix((x,y,up_)).transposed().to_4x4(),'Surfer_SwingRide',1+(f*3+c*7)%24)
 for i in range(8):   # and some never made it to a seat
  w=q.uniform(0,tau);r_=q.uniform(3.2,5.6);h=q.uniform(1.2,4.2);kid(facing(p+V((cos(w)*r_,sin(w)*r_,h)),CAM,yaw=q.uniform(-90,90),pitch=q.uniform(-70,40),roll=q.uniform(-50,50)),'Surfer_Shampoo' if 0 else 'Surfer_SwingRide',1+q.randrange(24))
crowd(190,FN,HERO,near=8,far=66)
for m,s_,*_ in N3:puffs([road(m+3*cos(t),s_+3*sin(t))[0] for t in np.linspace(0,tau,8)[:-1]],.55)
views('sharknado')
