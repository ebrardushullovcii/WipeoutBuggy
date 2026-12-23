# shot_away.py dam|desert [percent] [samples]: he sneaks along in a wave on the dam or on Redwater, with that map's crowd and gear.
# The stage is the crowd's own ../../surfers/crowd-dam (or -desert)/source/shots.py. DAM=path names the dam's map
import os,sys
HOME_=os.path.dirname(os.path.abspath(__file__));OURS=os.path.dirname(HOME_);a=sys.argv[sys.argv.index('--')+1:];WH=a[0];CROWD=os.path.join(os.path.dirname(OURS),'surfers','crowd-'+WH,'source');os.makedirs(OURS+'/work',exist_ok=True)
sys.path.insert(0,CROWD);a[0]='lineup';sys.argv=[sys.argv[0],'--']+a;__file__=os.path.join(CROWD,'shots.py');t=open(__file__,encoding='utf8').read();os.environ.setdefault('DAM',os.path.join(os.path.dirname(OURS),'map-dam','map-dam.blend'))
def swap(old,new,n=1):
 global t
 assert t.count(old)==n,(old,t.count(old));t=t.replace(old,new)
FILE=OURS+'/cardboard-sneak-%s.blend'%WH;STORE={}
def fig(names,clip,f,k):
 # my meshes, frozen in a clip of mine or of the crowd, k times as big
 if not STORE:
  with bpy.data.libraries.load(FILE) as (x,y):y.objects=[n for n in x.objects if n.endswith('LOD0') or n=='surfer-crowd'];y.actions=x.actions
  c=bpy.data.collections.new('mine');S.collection.children.link(c)
  for o in y.objects:c.objects.link(o);o.hide_viewport=False;o.hide_set(False);o.hide_render=True;STORE[o.name.split('.')[0]]=o
  STORE['acts']={q.name.split('.')[0]:q for q in y.actions}
 r=STORE['surfer-crowd'];r.animation_data_create();r.animation_data.use_nla=False;x=STORE['acts'].get(clip) or next(q for q in bpy.data.actions if q.name.split('.')[0]==clip);r.animation_data.action=x;r.animation_data.action_slot=x.slots[0];S.frame_set(f);bpy.context.view_layer.update();dg_=bpy.context.evaluated_depsgraph_get();out=[]
 for n in names:m=bpy.data.meshes.new_from_object(STORE[n].evaluated_get(dg_),depsgraph=dg_);m.transform(Matrix.Scale(k,4));out.append(m)
 return out
def scene():
 M=('surfer-sneak_LOD0','sneak-cutout_LOD0')
 def st(ms,f,l,turn):
  for m in ms:put(m,ground(f,l),face+turn)
 a,b=((11.2,1.35),(12.4,-1.9)) if WH=='dam' else ((14.0,1.5),(15.2,-2.1))      # one looks around his cardboard, one is hidden
 st(fig(M,'Sneak_Freeze',48,1.1),*a,.10);st(fig(M,'Sneak_Run',4,1.1),*b,-.10)
 st(fig(M,'Sneak_Run',10,1.1),50,-9.5,0)      # one more, 46 m from the camera
 for k,f,l,fr,tw in(('june',14.6,4.6,6,.15),('bo',14.2,-4.6,12,-.10),('finn',17.0,.0,3,.05),('luna',17.6,-3.6,15,-.15),('kip',18.2,5.6,9,.2),('coco',19.6,-1.5,1,.0),('bo',20,2.6,8,.1),('june',21.5,-5.4,4,-.1),('finn',23,-2.8,14,0),('luna',22.5,6.4,11,.1),('kip',25,.4,17,0),('coco',26.5,4.4,6,0)):
  put(frozen(k,0,'Run',fr),ground(f,l),face+tw)
i=t.index("    for i, (k, f, turn) in enumerate(zip(('june'");j=t.index("    b = at(15.5, 0).z");t=t[:i]+"    scene()\n"+t[j:]
if WH=='dam':swap("DEST = ROOT + ('/renders/' if PCT >= 100 else '/work/')","DEST = OURS + '/work/'");swap("GROUND = S.objects['Dam • ground']","GROUND = S.objects['Dam • ground']; [setattr(o, 'hide_render', True) for o in S.objects if o.name.startswith(('Lake • jade preview', 'Ultimate wave'))]");swap("DEST + NAME + '.png', e, t, 49.5, (1600, 720)","DEST + 'dam.png', e, t, 38, (1600, 1000)")
else:
 q=t.index('DEST = ');k=t.index('\n',q);t=t[:q]+"DEST = OURS + '/work/'"+t[k:];swap("DEST + 'desert.png', e, t, 49.5, (1600, 620)","DEST + 'desert.png', e, t, 38, (1600, 1000)")
swap("+ F * 15.5; final","+ F * 13 + V((0,0,.28)); final");swap("e = V((x0, y0, b + 1.75))","e = V((x0, y0, b + 2.45)) + F * 3.6");os.environ['DEV']='CPU'
exec(compile(t,'shots','exec'))
