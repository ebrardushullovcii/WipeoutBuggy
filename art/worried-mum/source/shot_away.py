# shot_away.py dam|desert [percent] [samples]: she runs through a wave on the dam or on Redwater, with that map's crowd and gear.
# The stage is the crowd's own ../../surfers/crowd-dam (or -desert)/source/shots.py. DAM=path names the dam's map
import os,sys
HOME_=os.path.dirname(os.path.abspath(__file__));OURS=os.path.dirname(HOME_);a=sys.argv[sys.argv.index('--')+1:];WH=a[0];CROWD=os.path.join(os.path.dirname(OURS),'surfers','crowd-'+WH,'source');os.makedirs(OURS+'/work',exist_ok=True)
sys.path.insert(0,CROWD);a[0]='lineup';sys.argv=[sys.argv[0],'--']+a;__file__=os.path.join(CROWD,'shots.py');t=open(__file__,encoding='utf8').read();os.environ.setdefault('DAM',os.path.join(os.path.dirname(OURS),'map-dam','map-dam.blend'))
def swap(old,new,n=1):
 global t
 assert t.count(old)==n,(old,t.count(old));t=t.replace(old,new)
FILE=OURS+'/worried-mum-%s.blend'%WH;STORE={}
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
 M=('surfer-mum_LOD0','mum-stuff_LOD0')
 def st(ms,f,l,turn):
  for m in ms:put(m,ground(f,l),face+turn)
 st(fig(M,'Mum_Run',4,1.25),11.4,.15,.16)
 st(fig(M,'Mum_Run',10,1.25),50,-9.5,0)      # one more, 46 m from the camera
 W=('gear-wings_LOD0',);P=W+('gear-pot_LOD0',)
 for k,f,l,fr,tw,g in(('june',13.6,2.5,6,.15,P),('bo',13.2,-2.4,12,-.10,W),('finn',16.0,1.0,3,.05,()),('luna',16.4,-3.9,15,-.15,P),('kip',17.2,4.6,9,.2,W),('coco',18.4,-1.3,1,.0,P),('bo',20,2.6,8,.1,()),('june',21.5,-5.4,4,-.1,W),('finn',23,-2.8,14,0,P),('luna',22.5,6.4,11,.1,()),('kip',25,.4,17,0,()),('coco',26.5,4.4,6,0,W)):
  put(frozen(k,0,'Run',fr),ground(f,l),face+tw)
  if g:st(fig(g,'Run',fr,1.0),f,l,tw)
i=t.index("    for i, (k, f, turn) in enumerate(zip(('june'");j=t.index("    b = at(15.5, 0).z");t=t[:i]+"    scene()\n"+t[j:]
if WH=='dam':swap("DEST = ROOT + ('/renders/' if PCT >= 100 else '/work/')","DEST = OURS + '/work/'");swap("GROUND = S.objects['Dam • ground']","GROUND = S.objects['Dam • ground']; [setattr(o, 'hide_render', True) for o in S.objects if o.name.startswith(('Lake • jade preview', 'Ultimate wave'))]");swap("DEST + NAME + '.png', e, t, 49.5, (1600, 720)","DEST + 'dam.png', e, t, 38, (1600, 1000)")
else:
 q=t.index('DEST = ');k=t.index('\n',q);t=t[:q]+"DEST = OURS + '/work/'"+t[k:];swap("DEST + 'desert.png', e, t, 49.5, (1600, 620)","DEST + 'desert.png', e, t, 38, (1600, 1000)")
swap("+ F * 15.5; final","+ F * 13 + V((0,0,.28)); final");swap("e = V((x0, y0, b + 1.75))","e = V((x0, y0, b + 2.45)) + F * 3.6");os.environ['DEV']='CPU'
exec(compile(t,'shots','exec'))
