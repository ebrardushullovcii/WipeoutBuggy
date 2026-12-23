# What stands near a stretch of road on the coast map: look_place.py <path> <point>. Prints towers, big things and the road itself
import bpy,sys
from mathutils import Vector as V
A=[int(a) for a in sys.argv[sys.argv.index('--')+1:]];bpy.ops.wm.open_mainfile(filepath=__file__.rsplit('/',2)[0]+'/work/place_%d_%d.blend'%tuple(A),load_ui=False);D=bpy.data
P=[p.co.to_3d() for p in D.objects['SurferPath_0%d'%A[0]].data.splines[0].points];q=P[A[1]];print('RESULT here',[round(x,1) for x in q],'ahead',[[round(x,1) for x in P[min(len(P)-1,A[1]+k)]] for k in(-20,-10,10,20)])
for c in D.collections:print('RESULT coll',c.name,len(c.objects))
for o in D.objects:
 if any(k in o.name for k in('Tower','tower','Square','square','Pad','Slot','Site')):print('RESULT',o.type,o.name,[round(x,1) for x in o.matrix_world.translation],round((o.matrix_world.translation-q).xy.length,1))
