exec(open('source/stage.py').read())
import struct,json
s=stage();s.render.fps=24
for name,x in [('surfer',-1.28),('tower-breaker',.938)]:
 raw=open(name+'.glb','rb').read();g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 print(name,len(g['skins']),len(g['materials']),len(g['images']),len(g['animations']),len(g['skins'][0]['joints']),sum(g['accessors'][p['indices']]['count'] for m in g['meshes'] for p in m['primitives'])//3)
 assert all('bufferView' in a for a in g['images'])
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(name+'.glb'))
 obs=bpy.context.selected_objects[:]
 arm=next(o for o in obs if o.type=='ARMATURE')
 a,b=map(int,arm.animation_data.action.frame_range)
 print('frames',a,b)
 def pose(frame):
  s.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
  return [o.matrix_world@v.co for o in obs if o.type=='MESH' for v in o.evaluated_get(dg).data.vertices]
 t=pose(a);q=pose(b)
 print('closure',max((v-w).length for v,w in zip(t,q)))
 for fr in range(a,b+1,2):
  q=pose(fr)
  print(fr,round(min(v.z for v in q),5),round(max(v.z for v in q),4),round(max((v-w).length for v,w in zip(t,q)),4))
 arm.location.x=x
s.frame_set(7)
shoot("check",(-.41,-7.08,2.36),(0,-.283,1.363),46,5)
