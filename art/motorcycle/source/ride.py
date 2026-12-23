"""Create four standalone actions on unmodified copies of the released rigs."""
import bpy,os
from math import *
from mathutils import Vector as V,Matrix as M
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.frame_end=48;s.render.fps=24
X,Y,Z=[V(v)for v in [(1,0,0),(0,1,0),(0,0,1)]]
I=M.Identity(3)
def R(a,t):return M.Rotation(radians(t),3,a)
def tr(p):return M.Translation(p*.001)
def frame(n,ref):
 a=n.normalized();b=a.cross(ref).normalized()
 return M((a,b.cross(a),b)).transposed()
def pose(t):
 out={}
 def put(k,p,r=I,scale=None):
  out[k]=tr(p)@r.to_4x4()@tr(-head[k])
  for pref in ['fit_','fit_front_','shape_']:
   if pref+k in head:
    out[pref+k]=tr(p)@(r@M.Diagonal(V(scale)) if scale else r).to_4x4()@tr(-head[k])
 def aim(k,p,q,ref=Y,up=Y,scale=None):
  put(k,p,frame(q-p,up)@frame(tail[k]-head[k],ref).transposed(),scale)
 def carry(k,base,r=I):
  out[k]=out[base]@tr(head[k])@r.to_4x4()@tr(-head[k])
 def pt(k,p):return (out[k]@(p*.001))*1000
 def wavechain(names,start,orient):
  p=pt(start,head[names[0]])
  for i,n in enumerate(names):
   r=orient(i);put(n,p,r);p+=r@(tail[n]-head[n])
 put('root',Z*0)
 bob=sin(3*t)+.28*sin(6*t+.42)
 bend=R('Y',3.6*sin(t))@R('X',16+2*bob)
 gaze=R('Z',6*sin(t+.4)+2*sin(2*t))@R('Y',5*sin(t-.4))@R('X',3+2.2*sin(3*t-.52))
 P=V((0,142,969 if nana else 967))
 def torso(p):return P+bend@(p-head['pelvis'])
 for k in (['pelvis','spine','chest','neck'] if nana else ['pelvis','breast','waist','keel','chest','neck','saddle','bib']):
  put(k,torso(head[k]),bend)
 C=torso(Z*(931 if nana else 811))+Z*(8*bob)
 put('head',C+gaze@(head['head']-Z*(929 if nana else 813)),gaze)
 if nana:
  carry('chignon','head',R('X',-5+4*sin(3*t-.5))@R('Y',-6+3*sin(2*t)))
  wavechain(['curl_%02d'%i for i in range(1,5)],'head',lambda i:R('Z',-18+6*i+11*sin(t*2-.75*i))@R('X',4+2*i+11*sin(3*t-.88*i))@R('Y',4*sin(2*t-i)))
 else:
  put('tail',torso(head['tail']),R('X',21+5*sin(t*3)))
  blink=exp(-((t-4.07)/.197)**2)
  carry('jaw','head')
  carry('cap','head',R('X',2+1.5*sin(3*t-.7)))
  carry('fry','head',R('Y',6*sin(t*3-.41)))
  wavechain(['pennant_%02d'%i for i in range(1,6)],'cap',lambda i:R('Z',[-82,-124,-143,-133,-122][i]+11*sin(2*t-i*.64))@R('Y',13+15*sin(3*t-.78*i))@R('X',-12+8*sin(2*t-i))*1.20)
 for d,sd in [(-1,'.R'),(1,'.L')]:
  ax=d*X
  g=V((d*290,-232,1160))
  if nana:
   th,sh,ft,cl,ua,fa,ha=[k+sd for k in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
   j=V((d*115,133,971));k=V((d*242,-102,889));l=V((d*260,8,697))
   aim(th,j,k,Y,Z,(.94,.9,1.61));aim(sh,k,l,X,X,(1,1,1.22))
   put(ft,l,R('Z',d*8))
   u=torso(head[ua]);f=V((d*297,-1,1097+9*bob+d*7*sin(t)))
   aim(cl,torso(head[cl]),u)
   hand=R('X',-9)@R('Y',-90*d)
   w=g+hand@Y*57
   aim(ua,u,f,Y,Y,(1,1,1.08));aim(fa,f,w,X,X,(1,1,1.14))
   put(ha,w,hand)
   for k in ['thumb_01','thumb_02']:out[k+sd]=out[ha]
  else:
   carry('tie'+sd,'bib',R('Y',6*sin(3*t+d*.5)))
   out['shape_tie'+sd]=out['tie'+sd]
   for k in ['eye','orbit']:carry(k+sd,'head',M.Diagonal(V((1,1,1-.26*blink))))
   out['brow'+sd]=tr(Z*(d*4*sin(2*t)-13*blink))@out['head']
   th,sh,ft,u,f,p,b=[k+sd for k in ['thigh','hock','web','wing','forewing','primaries','tip']]
   j=V((d*131,145,967));k=V((d*239,-86,879));l=V((d*251,16,656))
   aim(th,j,k,Y,Z,(.96,.95,1.89));aim(sh,k,l,X,X,(1,1,1.97));put(ft,l,R('Z',d*10))
   S=torso(head[u]);E=V((d*308,8,1118+10*bob+d*8*sin(t)))
   W=g+V((0,67,36));ref=ax
   aim(u,S,E,Z,Y,(1.21,.97,.92))
   aim(f,E,W,Z,ref,((W-E).length/133,.92,.94))
   q=frame(V((0,-1,-.125)),ref)@frame(ax,Z).transposed()
   put(p,W,q,(.93,.85,.94))
   q2=frame(V((0,-.35,-1)),ref)@frame(ax,Z).transposed()
   put(b,W+q@ax*72,q2,(1,.8,.94))
 return out
def animate(name,count):
 act=bpy.data.actions.new(name);act.use_fake_user=True
 rig.animation_data_create();rig.animation_data.action=act
 prev={}
 for f in range(count+1):
  trf=pose(tau*f/48 if count>1 else 0)
  for bone in rig.pose.bones:
   rest=bone.bone.matrix_local
   result=trf[bone.name]
   if bone.parent:result=trf[bone.parent.name].inverted()@result
   bone.matrix_basis=rest.inverted()@result@rest
   if f and prev[bone.name].dot(bone.rotation_quaternion)<0:bone.rotation_quaternion.negate()
   prev[bone.name]=bone.rotation_quaternion.copy()
   for attr in ['location','rotation_quaternion','scale']:bone.keyframe_insert(attr,frame=f+1,group=bone.name)
 return act
actions=set()
for nana,name in [(True,'nana-nitro'),(False,'captain-crumbs')]:
 with bpy.data.libraries.load(os.path.abspath('../drivers/'+name+'/'+name+'.blend')) as (src,dst):dst.objects=list(src.objects)
 for ob in dst.objects:s.collection.objects.link(ob)
 rig=next(o for o in dst.objects if o.type=='ARMATURE')
 head={b.name:b.head_local*1000 for b in rig.data.bones}
 tail={b.name:b.tail_local*1000 for b in rig.data.bones}
 for act,count in [('Saddle',1),('Ride',48)]:
  actions.add(animate(('Nana' if nana else 'Crumbs')+'_'+act,count))
bpy.data.libraries.write(os.path.abspath('riding-actions.blend'),actions,fake_user=True,compress=True)
