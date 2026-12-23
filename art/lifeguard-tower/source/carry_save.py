"""The surfers' side of being carried off, on their own skeletons.   sh run.sh "carry" carry_save.py
Writes ../surfers-carried.blend and ../carry.json. The GLBs come from export.py."""
import sys,os;os.environ['ONLY']='none'
exec(compile(open('build.py').read(),'build.py','exec'))
import json
scn=bpy.context.scene;scn.render.fps=FPS;DATA=dict(rule='Put the surfer on the lifeguard: same position, same turn, scale 1. Start both moves on the same frame. Flying is the exception: there the origin is the middle of the body and the game throws it.',units='metres in the lifeguard\'s own space, Blender axes: he looks to -Y, +X is his left, Z is up. Frames start at 0, 30 a second',lifeguards={},armful=[])
JOBS=dict(surfer=[(c+x,k,c,n) for x,k in(('','guard'),('_Muscle','muscle')) for c,n in(('Grabbed',32),('Carried',72),('Tossed',RELEASE))]+[('Flying','guard','Flying',26)]+[('%s_%d'%(c,i+1),i,c,n) for c,n in(('Scooped',44),('Armful',72),('Flung',ALL_RELEASE)) for i in range(7)],
 breaker=[(c+'_Muscle','muscle',c,n) for c,n in(('Grabbed',32),('Carried',72),('Tossed',RELEASE))]+[('Flying','muscle','Flying',26)])
r3=lambda v:[round(c,3) for c in v]
for who,jobs in JOBS.items():
 f,a=CREW_[who];mesh='surfer-kip_LOD2' if who=='surfer' else 'tower-breaker_LOD2'
 with bpy.data.libraries.load(D+'/../surfers/'+f+'.blend') as (x,y):y.objects=[a,mesh]
 rig,body=y.objects
 for ac in list(bpy.data.actions):
  if not ac.name.startswith('new|'):bpy.data.actions.remove(ac)
 for o in(rig,body):scn.collection.objects.link(o);o.hide_viewport=o.hide_render=False
 body.data.materials.clear();m=bpy.data.materials.new('Preview_'+who);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.9,.55,.35,1) if who=='surfer' else (.75,.12,.10,1);body.data.materials.append(m);[setattr(p,'material_index',0) for p in body.data.polygons]
 J,PAR,ORD,_=skeleton(who);B0={n:rig.data.bones[n].matrix_local.copy() for n in J};rig.animation_data_clear();rig.animation_data_create()
 for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=Matrix.Identity(4)
 for name,k,c,N in jobs:
  ac=bpy.data.actions.new('new|'+who+'|'+name);ac.use_fake_user=True;rig.animation_data.action=ac;last={}
  for t in range(N+1):
   A=armful_move(who,k,c,t) if c in('Scooped','Armful','Flung') else surfer_move(k,who,c,t);M={n:A[n]@B0[n] for n in J}
   for n in['root']+ORD:
    par=PAR.get(n);L=(B0[par].inverted()@B0[n]).inverted()@(M[par].inverted()@M[n]) if par else B0[n].inverted()@M[n];l,q,_s=L.decompose()
    if n in last and q.dot(last[n])<0:q=-q
    last[n]=q.copy();pb=rig.pose.bones[n];pb.location=l;pb.rotation_quaternion=q;pb.keyframe_insert('location',frame=t+1);pb.keyframe_insert('rotation_quaternion',frame=t+1)
   P_=r3(A['pelvis']@J['pelvis'])
   if c=='Carried' and t==0:DATA['lifeguards'].setdefault(k,{}).setdefault(who,{})['pelvis_while_carried']=P_
   if c=='Grabbed' and t==0:DATA['lifeguards'].setdefault(k,{}).setdefault(who,{})['stands_before']=r3(A['root'].translation+V((0,-FAR[who]*(.55+.45*GK[k]['h']),0)))
   if c=='Tossed' and t==N:DATA['lifeguards'][k][who]['release_point']=P_
   if c=='Scooped' and t==0:DATA['armful'].append(dict(place=k+1,stands_before=[P_[0],P_[1],0.]))
   if c=='Armful' and t==0:DATA['armful'][k]['pelvis_while_carried']=P_
   if c=='Flung' and t==N:DATA['armful'][k]['release_point']=P_
  for fc in ac.layers[0].strips[0].channelbags[0].fcurves:
   for q in fc.keyframe_points:q.interpolation='LINEAR'
 rig.name=who+'-carried';body.name=who+'-preview'
A=move('hunk','Wrestle',63);tips=[A['flipper'+n]@(bones('hunk')['flipper'+n]+(bones('hunk')['flipper'+n]-bones('hunk')['forearm'+n]).normalized()*1.9) for n in('.L','.R')];fr=min((A['chest']@V((0,y*.01,bones('hunk')['chest'].z))).y for y in(-130,));DATA['wrestle']=dict(chest_front_y=round(fr,2),flipper_tips=[r3(q) for q in tips]);print('OUT wrestle',DATA['wrestle'])
DATA['frames']=dict(grab=dict(touches=13,on_shoulder=23,end=32),toss=dict(release=RELEASE,looks_left=74,looks_right=84,end=96),scoop=dict(first_lifted=13,all_up=27,end=44),armful_toss=dict(release=ALL_RELEASE,end=66),wrestle=dict(holds_from=18,holds_until=108,pushes_away=116,end=126))
for ac in [q for q in bpy.data.actions if not q.name.startswith('new|')]:bpy.data.actions.remove(ac)
for ac in list(bpy.data.actions):ac.name=ac.name[4:].replace('|','_')
json.dump(DATA,open(D+'/carry.json','w'),indent=1);bpy.data.objects['breaker-carried'].location.x=4;scn.frame_start=1;scn.frame_end=72
for i in list(bpy.data.images):bpy.data.images.remove(i)
for q in list(bpy.data.materials):
 if not q.users:bpy.data.materials.remove(q)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=D+'/surfers-carried.blend',compress=True);print('OUT saved',len(bpy.data.actions),'moves')
