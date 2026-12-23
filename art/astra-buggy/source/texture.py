from PIL import Image,ImageFilter,ImageDraw
import numpy as np
import random,math
rng=np.random.default_rng(2026);random.seed(778)
def noise(f):
 return np.array(Image.fromarray(rng.standard_normal((max(2,h//f),max(2,w//f))).astype('float32')).resize((w,h),Image.Resampling.BICUBIC))
def smooth(n,a,b):
 t=np.clip((n-a)/(b-a),0,1)
 return t*t*(3-2*t)
def write(n,img):
 Image.fromarray(np.clip(img,0,255).astype('uint8')).save('maps/'+n+'.png',compress_level=3)
for name,rough,metal,strength in [('mango',.295,.22,.057),('bonnet',.27,.18,.048),('flanks',.34,.18,.067),('rubber',.76,0,.27),('tyre',.72,0,.23),('alloy',.31,.81,.082),('tube',.35,.49,.078),('seat',.78,0,.21),('carib',.31,.24,.065),('harness',.71,0,.17)]:
 a=np.array(Image.open('maps/'+name+'.png')).astype('float32');h,w=a.shape[:2]
 y,x=np.mgrid[:h,:w].astype('float32');y/=h;x/=w
 small=noise(1);fine=noise(3);roughness=noise(21);broad=noise(54)
 relief=small*.49+fine*.44
 abrasion=Image.new('L',(w,h));d=ImageDraw.Draw(abrasion)
 for i in range(int(w*h/2700)):
  xx=random.randrange(w);yy=random.randrange(h)
  theta=random.uniform(-.3,.3) if name!='tyre' else random.random()*6.28
  L=2+random.random()**4*w*.104
  d.line((xx,yy,xx+L*math.cos(theta),yy+L*math.sin(theta)),random.randint(60,255),random.choice([1,1,1,2]))
 scratches=np.array(abrasion).astype('float32')/255*smooth(fine+roughness*.46,-1,.68)
 grit=smooth(noise(2)+small*.33+roughness*.59+broad*.45,2.6,3.51)
 patina=noise(11)*.4+small*.31+fine*.3+roughness*.4+broad*.43
 scuff=scratches*.9+grit
 mud=np.zeros_like(grit)
 if name in ('mango','flanks','bonnet','carib'):
  if name=='flanks':mud=smooth(y+patina*.14,.762,1.16)*.92+grit*y*.76
  if name=='mango':mud=smooth(y+patina*.181,.902,1.38)*.63+grit*y*.73
  if name=='bonnet':mud=smooth(y+patina*.155,1.016,1.5)*.72+grit*y*.45
  a+=(np.array([94,66,41])-a)*np.clip(scuff*.82,0,1)[:,:,None]
  a+=(np.array([226,180,118])-a)*np.clip(mud,0,1)[:,:,None]
  relief-=scuff*3
  a+=patina[:,:,None]*1.6
 if name in ('rubber','tyre'):
  mud=smooth(patina+.6*noise(6),.79,2.99)**1.42*.79
  if name=='tyre':
   r=np.sqrt((x-.5)**2+(y-.5)**2)
   mud*=smooth(r,.285,.486)
   relief+=smooth(np.mean(a,axis=2),82,134)*3
  a+=(np.array([182,138,85])-a)*np.clip(mud+grit*.89+scratches*.24,0,1)[:,:,None]
  relief-=scuff*1.8
  a+=patina[:,:,None]*5
 if name in ['tube','alloy']:
  a+=(np.array([194,175,137] if name=='tube' else [81,56,33])-a)*(scuff*.61)[:,:,None]
  a+=patina[:,:,None]*3.8
  relief-=scuff*3.6
 if name in ['seat','harness']:
  relief+=np.cos(x*w*1.57)*np.cos(y*h*1.57)
  a+=patina[:,:,None]*5
 write(name,a)
 orm=np.ones_like(a)*255;orm[:,:,1]=255*(rough+patina*.043+scuff*.23+mud*.4);orm[:,:,2]=255*(metal*(1-scuff*.82-mud))
 write(name+'_mr',orm)
 ny,nx=np.gradient(relief)
 n=np.stack([-nx*strength,ny*strength,np.ones_like(nx)],axis=2);n/=np.linalg.norm(n,axis=2)[:,:,None]
 write(name+'_n',127.5+n*127.5)
