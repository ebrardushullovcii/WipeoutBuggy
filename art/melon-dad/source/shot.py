# Pictures on the finished coast map: shot.py <scene of shots/> [percent] [samples]. Borrows ../../new-enemies/source/shot.py. The map is only read, a small copy of the street stays in work/
import os,sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py')).read())
ARGS=[a for a in sys.argv[1:] if a!='--']
def dads(clip_,frames,where='coast',lods=(0,)):
 # him with everything he carries, frozen. {(frame, lod): meshes}
 N=lambda l,w:['surfer-dad_LOD%d'%l,'basket_LOD%d'%l]+(['basket_melons_LOD%d'%l] if clip_!='Dad_Down' else [])+(['melon_hand_LOD%d'%l] if w else [])+(['wink_LOD%d'%l] if w==2 and l<3 else [])
 names=[n for l in lods for n in N(l,2)];R_=cast('melon-dad-'+where,names,clip_,list(frames));out={}
 for f,(ms,_) in zip(frames,R_):
  has=clip_=='Dad_Aim' and (2 if not 36<f<75 else 1) or clip_=='Dad_Throw' and (f<28 or f>=50) or clip_=='Dad_Take' and f>=13
  for l in lods:out[f,l]=[ms[n] for n in N(l,int(has)) if n in ms]
 return out
def rigged(where,rigname,mesh,clip_,f):
 # splat or loose melons on a frame of their clip
 with D.libraries.load(ROOT+'/melons-%s.blend'%where) as (a,b):b.objects=[n for n in a.objects if n in(rigname,mesh)];b.actions=[n for n in a.actions if n==clip_]
 r=next(o for o in b.objects if o.type=='ARMATURE');m=next(o for o in b.objects if o.type=='MESH');[S.collection.objects.link(o) for o in(r,m)];r.animation_data or r.animation_data_create();r.animation_data.use_nla=False;r.animation_data.action=b.actions[0];r.animation_data.action_slot=b.actions[0].slots[0];S.frame_set(f);bpy.context.view_layer.update();q=D.meshes.new_from_object(m.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.batch_remove([r,m]);return [q]
def flying(where='coast',l=0):
 with D.libraries.load(ROOT+'/melons-%s.blend'%where) as (a,b):b.meshes=['melon_LOD%d'%l]
 return [b.meshes[0]]
exec(borrow('shot.py',("import os,time;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())\n","import time\n")))
