# Checks enemy-karts.blend: loops close, tyres stand on the sand, hands and feet stay at their wheels, and no outfit changes a skeleton.  python source/verify_karts.py
import os,sys
S=os.path.dirname(os.path.abspath(__file__));sys.argv=['x'];g={'__name__':'k','__file__':S+'/karts.py'};exec(compile(open(S+'/karts.py',encoding='utf8').read(),S+'/karts.py','exec'),g);globals().update(g)
OUT={'tower-breaker':['more-enemies-desert/tower-breaker-desert','more-enemies-dam/tower-breaker-dam'],'car-hunter':['car-hunters/car-hunter-desert','car-hunters/car-hunter-dam'],'kite-surfer':['more-enemies-desert/kite-surfer-desert','more-enemies-dam/kite-surfer-dam'],'small-surfer':['more-enemies-desert/small-surfer-desert','more-enemies-dam/small-surfer-dam'],'crowd-carrier':['more-enemies-desert/crowd-carrier-desert','more-enemies-dam/crowd-carrier-dam']}
LIMB={'tower-breaker':[('forearm.L','wheel_FL'),('forearm.R','wheel_FR'),('calf.L','wheel_RL'),('calf.R','wheel_RR')],'car-hunter':[('shin.L','wheel_RL'),('shin.R','wheel_RR')],'small-surfer':[('arm.L','wheel_FL'),('arm.R','wheel_FR'),('leg.L','wheel_RL'),('leg.R','wheel_RR')],'crowd-carrier':[('cuff.L','steer_L'),('cuff.R','steer_R')],'kite-surfer':[]}
bpy.ops.wm.open_mainfile(filepath=ROOT+'/enemy-karts.blend');sc=bpy.context.scene;bad=0
def say(ok,*t):
 global bad;bad+=not ok;print('OUT','ok  ' if ok else 'BAD ',*t)
for w in LIMB:
 dr,rg=bpy.data.objects[w],bpy.data.objects['KartRig_'+w];me=bpy.data.objects['Kart_'+w]
 for c,n in CLIPS.items():
  for o in(dr,rg):
   for t in o.animation_data.nla_tracks:t.mute=t.name!=c
  P={};far=0;low=9
  for f in(1,n//4+1,n//2+1,3*n//4+1,n+1):
   sc.frame_set(f);bpy.context.view_layer.update();P[f]={(o.name,b.name):b.matrix.copy() for o in(dr,rg) for b in o.pose.bones}
   for a,b in LIMB[w]:far=max(far,(dr.pose.bones[a].tail-rg.pose.bones[b].matrix.translation).length)
   if c!='KartPitStop':
    e=me.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();low=min(low,min(v.co.z for v in m.vertices));e.to_mesh_clear()
  gap=max(abs(P[1][k][i][j]-P[n+1][k][i][j]) for k in P[1] for i in range(4) for j in range(4))
  say(gap<.002,w,c,'loop gap %.4f'%gap);say(far<.75,w,c,'limb end to hub at most %.2f m'%far)
  if low<9:say(-.16<low<.12,w,c,'lowest point %.3f m'%low)
def bones(path,like):
 with bpy.data.libraries.load(path) as (a,b):b.objects=[n for n in a.objects]
 r=max((o for o in b.objects if o and o.type=='ARMATURE'),key=lambda o:len(set(o.data.bones.keys())&like));return {q.name:q.head_local.copy() for q in r.data.bones}
for w,L in OUT.items():
 A={q.name:q.head_local.copy() for q in bpy.data.objects[w].data.bones}
 for p in L:
  if not os.path.exists(ART+'/'+p+'.blend'):say(False,p,'missing');continue
  B_=bones(ART+'/'+p+'.blend',set(A));miss=set(A)-set(B_);d=max((A[k]-B_[k]).length for k in A if k in B_);say(not miss and d<.006,p,'same bones, off by %.4f'%d,sorted(miss)[:4])
# the GLBs again, bone by bone
def play(name,clips):
 a=bpy.data.objects[name];d={}
 for c in clips:
  for t in a.animation_data.nla_tracks:t.mute=t.name!=c
  for f in(1,CLIPS[c]//3+1,CLIPS[c]//2+1):
   sc=bpy.context.scene;sc.frame_set(f);bpy.context.view_layer.update();i=a.matrix_world.inverted();d.update({(c,f,b.name):(b.matrix.translation.copy()) for b in a.pose.bones})
 return d
bpy.ops.wm.open_mainfile(filepath=ROOT+'/enemy-karts.blend');X_={n:play(n,CLIPS) for w in LIMB for n in(w,'KartRig_'+w)}
for w in LIMB:
 for n,file in((w,'driver-'+w),('KartRig_'+w,'kart-'+w)):
  bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=ROOT+'/glb/%s.glb'%file);a=next(o for o in bpy.data.objects if o.type=='ARMATURE');a.animation_data.action=None;a.animation_data.use_nla=True
  off=round(min(t.strips[0].frame_start for t in a.animation_data.nla_tracks)-1);Y_={}
  for t in a.animation_data.nla_tracks:t.strips[0].frame_start-=off
  Y_=play(a.name,CLIPS);d=max((X_[n][k]-Y_[k]).length for k in X_[n]);say(d<.01,file+'.glb','differs by %.4f m'%d)
print('OUT','all good' if not bad else '%d BAD'%bad)
