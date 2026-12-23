# Pose in armature coordinates. Two-link IK baked to rotations keeps wrists and ankles planted.
def set_world(tag,rotation):
 p=arm.pose.bones[tag];m=p.bone.matrix_local.to_3x3()
 par=p.parent
 rp=par.matrix.to_3x3()@par.bone.matrix_local.to_3x3().transposed() if par else Matrix.Identity(3)
 p.rotation_quaternion=(m.transposed()@rp.transposed()@rotation@m).to_quaternion()
def solve(tags):
 pa,pb,pc=tags
 a,b,c=[bones[t][0] for t in tags]
 u,v=b-a,c-b;l=u.length;r=v.length
 P=arm.pose.bones;origin=P[pa].head.copy();axis=(c-origin).normalized()
 delta=min((c-origin).length,l+r-.00001)
 d=(delta**2+l*l-r*r)/(2*delta);bend=(b-origin)-axis*axis.dot(b-origin)
 elbow=origin+axis*d+bend.normalized()*sqrt(max(0,l*l-d*d))
 set_world(pa,u.rotation_difference(elbow-origin).to_matrix());bpy.context.view_layer.update()
 set_world(pb,v.rotation_difference(c-elbow).to_matrix());bpy.context.view_layer.update()
 set_world(pc,Matrix.Identity(3))
def animate():
 P=arm.pose.bones;ad=arm.animation_data_create()
 for wipe in [False,True]:
  act=bpy.data.actions.new(name+('_Wipeout' if wipe else '_RideLoop'));ad.action=act
  for f in ([1,9] if wipe else range(1,50,2)):
   for p in P:p.matrix_basis=Matrix.Identity(4)
   a=tau*(f-1)/48;lean=sin(a);shudder=sin(2*a);c=cos(a)
   if wipe:
    spin('spine',-21,0,12);spin('chest',-12,10,-17);spin('head',23,-11,18)
    for s,t in [(-1,'.R'),(1,'.L')]:
     for tag,vec in [('upperarm',(s*.707,.111,.70 if s>0 else .48)),('forearm',(s*.33,-.404,.82)),('thigh',(s*.617,-.749,-.11 if s>0 else .229)),('calf',(s*.692,.20,-.744 if s>0 else -.45))]:
      tag+=t;bpy.context.view_layer.update()
      p,q,_=bones[tag];set_world(tag,(q-p).rotation_difference(V(vec)).to_matrix())
     spin('foot'+t,-31,12*s,0);spin('hand'+t,23,s*28,-11)
   else:
    move=V((lean*[.052,.024,.029][K],.01*c,(1-cos(2*a))*[.019,.008,.011][K]))
    P['pelvis'].location=P['pelvis'].bone.matrix_local.to_3x3().transposed()@move
    spin('spine',2*shudder,lean*[6,4,3][K],-3*lean)
    spin('chest',-1+2*c,2*lean,[-6,0,0][K]+sin(a+.64)*[7,5,4][K])
    spin('neck',-2*c,-2.2*lean,4*c)
    spin('head',-3+2*shudder,[-4,4,0][K]+4*sin(a+.6),[7,-5,4][K]+[10,15,11][K]*sin(a+.42))
    for s,t in [(-1,'.R'),(1,'.L')]:
     bpy.context.view_layer.update()
     solve(['thigh'+t,'calf'+t,'foot'+t])
     if K:
      bpy.context.view_layer.update();solve(['upperarm'+t,'forearm'+t,'hand'+t])
     else:
      spin('upperarm'+t,6*c,10*lean,6*shudder);spin('forearm'+t,6*shudder,2,3*c);spin('hand'+t,7*c,11*lean,0)
   for p in P:
    if p.name!='root':p.keyframe_insert('rotation_quaternion',frame=f)
   P['pelvis'].keyframe_insert('location',frame=f)
  ad.action=None
  tr=ad.nla_tracks.new();tr.name=act.name;strip=tr.strips.new(act.name,1,act);tr.mute=wipe
  if wipe:strip.extrapolation='HOLD'
  else:tr.mute=True
 ad.nla_tracks[0].mute=False
