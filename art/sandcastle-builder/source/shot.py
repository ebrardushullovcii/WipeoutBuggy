# shot.py <scene> [percent] [samples] [out]: action pictures on the real coast map. Works with the stage of ../../new-enemies/source/shot.py, which is only read. The scenes are in shots/
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;MINE=os.path.dirname(HERE);THEIRS=os.path.normpath(HERE+'/../../new-enemies/source');os.makedirs(MINE+'/work',exist_ok=True)
t=open(THEIRS+'/shot.py',encoding='utf8').read()
for a,b in(("open(SRC+'/shots/%s.py'%NAME)","open(HERE+'/shots/%s.py'%NAME)"),("CUT=ROOT+","CUT=MINE+"),("OUT=ROOT+","OUT=MINE+"),("exec(SCENE)","")):assert a in t,a;t=t.replace(a,b)
__file__=THEIRS+'/shot.py';exec(compile(t,'their stage','exec'))
def take(file,meshes,clip_,frames,rig,where=MINE):
 # frozen meshes of one clip, one list for each frame
 with D.libraries.load(where+'/%s.blend'%file) as (a,b):b.objects=[n for n in a.objects if n in meshes or n==rig];b.actions=[n for n in a.actions if n==clip_]
 c=D.collections.new('take');S.collection.children.link(c);o=[x for x in b.objects if x];[c.objects.link(x) for x in o];arm=next(x for x in o if x.type=='ARMATURE');act=b.actions[0];arm.animation_data_create();arm.animation_data.use_nla=False;arm.animation_data.action=act;arm.animation_data.action_slot=act.slots[0];r=[]
 for t in arm.animation_data.nla_tracks:t.mute=True
 for f in frames:
  S.frame_set(int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ms=[]
  for x in o:
   if x.type=='MESH':x.hide_render=False;x.hide_viewport=False;x.hide_set(False);ms.append(D.meshes.new_from_object(x.evaluated_get(dg),depsgraph=dg))
  r.append(ms)
 drop(c);return r
def hotel(clip_,f,stage='open',lod=0,place='coast'):return take('hotel-'+place,['hotel_%s_LOD%d'%(s,lod) for s in stage.split('+')],clip_,[f],'hotel')[0]
def him(clip_,f,lod=0,place='coast'):return take('builder-'+place,['builder_LOD%d'%lod],clip_,[f],'surfer-crowd')[0]
def guests(frames,lod=0):return take('small-surfer',['small-surfer_LOD%d'%lod],'Run',frames,'small-surfer',ART+'/more-enemies')
BIG_=1.1;HIS=Matrix.Translation((1.13,-3.45,0))@T(r=(0,0,180),s=BIG_)      # where he stands for Build_Proud, next to the hotel's little flag
def sandy(o,c=(.78,.56,.33,1)):
 # loose sand, one plain colour
 m=D.materials.new('loose sand');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs[0].default_value=c;q.inputs['Roughness'].default_value=.95;o.data.materials.clear();o.data.materials.append(m)
def flat(p,z=0,k=.8):return Matrix.Translation(on(p,z))@tilt(p[0],p[1],k)
SOFT_=next(k for k in REG)
exec(open(HERE+'/shots/%s.py'%NAME,encoding='utf8').read())
