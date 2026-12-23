def apply(drive,t):
 out=make(drive,t)
 locs={}
 for b in rig.pose.bones:
  rest=b.bone.matrix_local
  locs[b.name]=out[b.name]@rest
  if b.parent:
   local=rest.inverted()@b.parent.bone.matrix_local@locs[b.parent.name].inverted()@locs[b.name]
  else:local=rest.inverted()@locs[b.name]
  b.matrix_basis=local
 bpy.context.view_layer.update()
def action(name,drive,length):
 a=bpy.data.actions.new(name);a.use_fake_user=True;rig.animation_data_create();rig.animation_data.action=a
 prev={}
 for f in range(length+1):
  apply(drive,tau*f/48 if length>2 else 0)
  for b in rig.pose.bones:
   if f and b.rotation_quaternion.dot(prev[b.name])<0:b.rotation_quaternion.negate()
   prev[b.name]=b.rotation_quaternion.copy()
   for p in ['location','rotation_quaternion','scale']:b.keyframe_insert(p,frame=f+1,group=b.name)
 return a
stand=action('Garage',False,1);sit=action('Seated',True,1);looping=action('Drive',True,48)
rig.animation_data.action=stand;s.frame_set(1)
if os.getenv('EXPORT'):exec(open('source/export.py').read())
