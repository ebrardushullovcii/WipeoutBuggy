"""Puts standing lifeguards, a surfer and the buggy beside the tower for pictures. crew('guard:x,y,turn;...')"""
def crew(spec):
 s=bpy.context.scene
 for t in spec.split(';'):
  k,p=t.split(':');x,y,a=map(float,p.split(','))
  if k=='surfer':
   with bpy.data.libraries.load(D+'/../surfers/surfer.blend') as (q,b):b.objects=q.objects
   s.frame_set(1);r=bpy.data.objects.new('r',None);s.collection.objects.link(r)
   for o in b.objects:s.collection.objects.link(o)
   bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   for o in b.objects:
    if o.type=='MESH':c=bpy.data.objects.new('S',bpy.data.meshes.new_from_object(o.evaluated_get(dg)));s.collection.objects.link(c);c.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(radians(a),4,'Z')@o.matrix_world
    o.hide_render=True
   continue
  start();mv=k.split('@');cap='+' in mv[0];kd=mv[0].rstrip('+');posed(kd,O,0,cap=cap,flt=kd=='guard',clip=mv[1] if len(mv)>1 else None,t=float(mv[2]) if len(mv)>2 else 0,fine=1.);o=done('Crew_%s_%s'%(k,p),O);P.pop(o.name,None);o.location=(x,y,0);o.rotation_euler.z=radians(a);print('OUT',k,tris(o),'triangles')
