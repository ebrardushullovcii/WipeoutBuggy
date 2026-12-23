# Luggage racks for the motorcycle: a wooden tray with a steel rail, on tubes that go to the frame. racks.py -> ../motorcycle-racks.blend + .glb, and ../work/rack_<name>.npz for the test
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read())
import numpy as np
# name: middle of the tray, half width and half depth, and where its tubes hold on to the bike
RACKS={'Tail':((0,1.74,1.30),(.27,.25),[(.09,1.30,1.20),(-.09,1.30,1.20),(.07,1.22,1.10)]),'Low':((0,1.76,.50),(.27,.24),[(.13,1.18,.62),(-.13,1.18,.62),(.13,1.10,.90),(-.13,1.10,.90)]),'Shelf':((0,1.92,2.02),(.27,.25),[(.20,1.52,1.28),(-.20,1.52,1.28)]),
 'Front_L':((.80,-.42,.52),(.21,.22),[(.22,-.42,.50),(.24,-.30,.42)]),'Front_R':((-.80,-.42,.52),(.21,.22),[(-.22,-.42,.50),(-.24,-.30,.42)]),'Side_L':((1.00,.62,.86),(.25,.24),[(.34,.42,.70),(.34,.60,.56),(.34,.16,.62)]),'Side_R':((-1.00,.62,.86),(.25,.24),[(-.34,.42,.70),(-.34,.60,.56),(-.34,.16,.62)]),
 'Rear_L':((1.00,1.26,.86),(.25,.24),[(1.00,.86,.84),(.84,.86,.84),(.36,.70,.62)]),'Rear_R':((-1.00,1.26,.86),(.25,.24),[(-1.00,.86,.84),(-.84,.86,.84),(-.36,.70,.62)])}
if __name__=='__main__' and 'bpy' in globals():
 begin();collection('Motorcycle racks');root=empty('Racks')
 for n,(c,(w,h),L) in RACKS.items():
  b=B();c=V(c)
  for i in range(4):b.box((w*2-.02,h*.44,.020),'wood',.005,T(c+V((0,h*(-.75+.5*i),-.012))),1)
  for y in(-h*.62,h*.62):b.box((w*2+.02,.030,.022),'dark',.004,T(c+V((0,y,-.034))),1)
  q=[(w,-h),(w,h),(-w,h),(-w,-h)];b.tube([c+V((x*1.03,y*1.03,.032)) for x,y in q],.011,'steel',6,sm=3,closed=True,up=Z)
  for x,y in q:b.tube([c+V((x*.98,y*.98,-.03)),c+V((x*1.02,y*1.02,.032))],.009,'steel',5)
  for i,a in enumerate(L):
   a=V(a);e=c+V((max(-w*.7,min(w*.7,a.x-c.x)),max(-h*.7,min(h*.7,a.y-c.y)),-.045));m=(a+e)/2+V((0,0,-.05*(abs(a.x-e.x)>.2)));b.tube([a,m,e],.017,'orange' if i%2 else 'steel',7,sm=3,ends=True);b.ball(a,(.028,.028,.028),'dark',7,5)
  o=b.make('Rack_'+n,root,sharp=50);print('RESULT',o.name,tris(o));o.data.calc_loop_triangles();np.savez_compressed(WORK+'/rack_%s.npz'%n,v=np.array([v.co[:] for v in o.data.vertices],np.float32),f=np.array([t.vertices[:] for t in o.data.loop_triangles],np.int32))
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/motorcycle-racks.blend',compress=True)
 for o in bpy.data.objects:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=ROOT+'/motorcycle-racks.glb',export_format='GLB',use_selection=True);print('RESULT saved racks')
