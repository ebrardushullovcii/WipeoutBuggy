"""Do lifeguard and surfer still fit after a trip through the GLB files?   sh run.sh "verify carry" verify_carry.py surfer guard|muscle|hunk   or   breaker muscle"""
import bpy,sys,os,json,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));WHO,KIND=sys.argv[-2:];J=json.load(open(D+'/carry.json'));bad=0;S=dict(guard=1.,muscle=1.24,hunk=3.05)[KIND]
def check(ok,t):
 global bad;bad+=not ok;print('OUT','ok  ' if ok else 'FAIL',WHO,KIND,t)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.fps=30
def load(f):
 old=set(bpy.data.objects),set(bpy.data.actions);bpy.ops.import_scene.gltf(filepath=D+'/'+f+'.glb');new=[o for o in bpy.data.objects if o not in old[0]];arm=next(o for o in new if o.type=='ARMATURE');arm.animation_data_create();arm.animation_data.use_nla=False
 return arm,[o for o in new if o.type=='MESH'],{a.name.split('_'+arm.name)[0].split('.')[0]:a for a in bpy.data.actions if a not in old[1]}
g,gm,ga=load(dict(guard='lifeguard',muscle='lifeguard-muscle',hunk='lifeguard-hunk')[KIND]);p,pm,pa=load('surfer-carried' if WHO=='surfer' else 'tower-breaker-carried');body=next(o for o in gm if o.name.endswith('Body_LOD0'))
def use(o,a):o.animation_data.action=a;o.animation_data.action_slot=a.slots[0]
at=lambda o,b:(o.matrix_world@o.pose.bones[b].matrix).translation
def pts(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data;return [e.matrix_world@v.co for v in m.vertices],[f.vertices[:] for f in m.polygons]
x='' if KIND=='guard' else '_Muscle';PAIRS=[('ScoopUp','Scooped_%d'),('ArmfulRun','Armful_%d'),('ArmfulToss','Flung_%d')] if KIND=='hunk' else [('Grab','Grabbed'+x),('CarryRun','Carried'+x),('Toss','Tossed'+x)]
for gc,sc in PAIRS:
 names=[sc%i for i in range(1,8)] if '%' in sc else [sc]
 for n in names:
  if n not in pa:check(False,'missing '+n)
 use(g,ga[gc]);f0=ga[gc].frame_range[0];N=int(round(pa[names[0]].frame_range[1]-pa[names[0]].frame_range[0]));far=0;low=9
 for t in sorted({0,N//3,2*N//3,N}):
  s.frame_set(int(round(f0+t)));T=BVHTree.FromPolygons(*pts(body))
  for n in names:
   use(p,pa[n]);s.frame_set(int(round(pa[n].frame_range[0]+t)));d=T.find_nearest(at(p,'pelvis'))[3];low=min(low,at(p,'pelvis').z)
   if gc in('CarryRun','ArmfulRun') or (gc in('Grab','ScoopUp') and t==N):far=max(far,d)
 check(far<(1.1 if KIND=='hunk' else .75) and low>.2,'%s with %s: %d frames%s'%(gc,sc.replace('%d','1 to 7'),N,', body at most %.2f m from the lifeguard while carried'%far if far else ''))
use(p,pa['Flying']);check('Flying' in pa,'Flying');L=J['lifeguards'].get(KIND,{}).get(WHO)
if L:use(p,pa['Carried'+x]);s.frame_set(int(round(pa['Carried'+x].frame_range[0])));check((at(p,'pelvis')-V(L['pelvis_while_carried'])).length<.02,'hangs where carry.json says: %s'%L['pelvis_while_carried'])
print('OUT',WHO,KIND,'ALL GOOD' if not bad else '%d PROBLEMS'%bad);sys.exit(bad>0)
