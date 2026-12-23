"""Quick looks at the figure while modelling: view.py out.png <where> <columns> parts|parts:LOD@clip:frame@az:el:x,y,z:size ...   parts are letters: b body, k basket, m melons, h melon in the hand, w wink, o flying melon, s splat, f melons that fall
CLEAN=1 leaves out the pink that marks faces the game doesn't draw, and makes the background transparent"""
import os,sys,time;T0=time.time();WANT=sys.argv[1:];sys.argv=[sys.argv[0]]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py')).read())
OUT,WHERE_,N=WANT[0],WANT[1],int(WANT[2]);S=start(WHERE_,'surfers/crowd/surfer-crowd.blend');WHERE=WHERE_;D=bpy.data
if os.path.exists(SRC+'/steps.py'):exec(open(SRC+'/steps.py').read());exec(open(SRC+'/melons.py').read())
base(ARM,'Run',1);ARM.animation_data.use_nla=False;ARM.animation_data.action=None
made={};out=[];RIGS={}
if any('s' in q.split('@')[0] or 'f' in q.split('@')[0] for q in WANT[3:]):RIGS['s']=splat_rig();RIGS['f']=fall_rig();wedge_points()
WAY=None
def get(k,d):
 if (k,d) not in made:made[k,d]=dict(S=lambda d:(lambda b:(shirt(b,d),b.make('shirt',None,rig=ARM,sharp=50))[1])(B()),K=skin_,b=dad,k=basket,m=pile,h=melon_hand,w=wink,o=fly,s=lambda d:splat(d,RIGS['s']),f=lambda d:fall(d,RIGS['f']))[k](d);made[k,d].hide_render=True
 return made[k,d]
for i,q in enumerate(WANT[3:]):
 p,c,v=q.split('@');p,_,d=p.partition(':');az,el,t,sz=v.split(':');obs=[get(k,int(d or 0)) for k in p]
 for x in ARM.pose.bones:x.matrix_basis=I4.copy()
 if c!='rest':
  n,f=c.split(':')
  if n=='Splat':d_splat(RIGS['s'],int(f));upd()
  elif n in globals().get('DAD',{}):DAD[n][1](ARM,int(f))
  else:base(ARM,n,int(f))
 if 'f' in p:
  if WAY is None:WAY=simulate(ARM,DAD['Dad_Down'][0])
  d_fall(RIGS['f'],int(f),WAY);DAD[n][1](ARM,int(f));'s' in p and int(f)>=BURST and (d_splat(RIGS['s'],min(25,int(f)-BURST+1)),setattr(RIGS['s'],'location',SEAT),setattr(RIGS['s'],'scale',(1/1.1,)*3))
 upd();dg=bpy.context.evaluated_depsgraph_get();M=T(r=(float(el),0,0))@T(r=(0,0,-float(az)))@Matrix.Translation(-V([float(x) for x in t.split(',')]));L=[]
 for o in obs:m=D.meshes.new_from_object(o.evaluated_get(dg));m.transform(M);L.append(m)
 out.append((float(sz),L))
for (k,d),o in sorted(made.items()):print('RESULT',k,d,tris(o))
for o in list(D.objects):o.hide_render=True
collection('view');VW=[[D.objects.new('v',m) for m in L] for _,L in out];[COL.objects.link(o) for L in VW for o in L];[setattr(o,'hide_render',True) for L in VW for o in L]
S.world=D.worlds.new('w');S.world.use_nodes=True;g=S.world.node_tree.nodes['Background'];g.inputs[0].default_value=(.72,.84,1,1);g.inputs[1].default_value=.7
for r,e,c in(((.75,.05,-.5),3.4,(1,.95,.87)),((.6,0,2.6),1.6,(.85,.95,1))):l=D.lights.new('s','SUN');l.energy=e;l.color=c;l.angle=.15;o=D.objects.new('s',l);COL.objects.link(o);o.rotation_euler=r
CLEAN=os.getenv('CLEAN');S.render.film_transparent=bool(CLEAN);S.render.image_settings.color_mode='RGBA' if CLEAN else 'RGB'
for m in D.materials:       # faces seen from behind are pink, because the game doesn't draw them
 if m.name.startswith('M_Melon') and not CLEAN:
  nt=m.node_tree;o=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL');s=o.inputs[0].links[0].from_socket;x=nt.nodes.new('ShaderNodeMixShader');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,0,1,1);nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'],x.inputs[0]);nt.links.new(s,x.inputs[1]);nt.links.new(e.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0])
c=D.cameras.new('c');c.type='ORTHO';o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.location=(0,-60,0);o.rotation_euler=(pi/2,0,0);c.clip_end=200;px=int(os.getenv('PX','500'))
S.render.resolution_x=S.render.resolution_y=px;S.render.resolution_percentage=100;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=int(os.getenv('SPP','6'));S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.max_bounces=4 if CLEAN else 2;S.view_settings.view_transform='Standard'
from PIL import Image
n=len(VW);MODE='RGBA' if CLEAN else 'RGB';W=Image.new(MODE,(px*N,px*((n-1)//N+1)))
for i,L in enumerate(VW):
 for q in L:q.hide_render=False
 c.ortho_scale=out[i][0];S.render.filepath=OUT+'.part.png';bpy.ops.render.render(write_still=True);W.paste(Image.open(OUT+'.part.png').convert(MODE),(px*(i%N),px*(i//N)))
 for q in L:q.hide_render=True
os.remove(OUT+'.part.png');W.save(OUT);print('RESULT %.0f s'%(time.time()-T0))
