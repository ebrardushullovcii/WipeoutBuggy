"""The hole that the monster truck's belly flop leaves: python build.py        Writes belly-flop-crater.blend and belly-flop-crater-lods.blend.

It lies on top of any ground, because the game can't dig: a ring of broken slabs hides that the bowl is only painted deep.
Three crabs judge the flop. They are a model of their own, so they can pop up a moment later."""
import os,sys
OWN=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(OWN,'../../map-dam/pieces'),os.path.join(OWN,'..')]
from kit import *
import kit
from split import split
KINDS.update(earth=('Crater earth',1.1,.85,0,.03),top=('Crater top',1.1,.85,0,.03),crab=('Crater judges',0,.42))
EARTH,DEEP,CLAY,TOP='b0b0b0','4c4a4a','dcdcdc','f4f4f4'                     # greys, coloured by the two tints
TINT=dict(top=('Ground color','e9bd7c'),earth=('Soil color','ed985f'))
paint_=kit.material
def material(k):
 """Tops and earth are painted grey and multiplied by one colour each. The game sets both for the ground it lies on."""
 new=k not in kit._mats;m=paint_(k)
 if k in TINT and new:
  t=m.node_tree;i=t.nodes['Principled BSDF'].inputs['Base Color'];a=i.links[0].from_socket;c=t.nodes.new('ShaderNodeRGB');c.name=c.label=TINT[k][0];c.outputs[0].default_value=(*[x**2.2 for x in rgb(TINT[k][1])],1);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1
  t.links.new(a,x.inputs[6]);t.links.new(c.outputs[0],x.inputs[7]);t.links.new(x.outputs[2],i)
 return m
kit.material=material
R=2.86                                                                   # half the truck's 5.72 m
def ground(p):return mix(mix(DEEP,EARTH,step(.9,2.1,hypot(p[0],p[1])+.35*(noise3(p,1.6)-.5))),CLAY,step(.20,.40,p[2])*.6)
def crater():
 e,t,w_=Batch(3),Batch(4),Batch(5);q=Random(11);n=seg(64,14)
 rad=(0,.55,1.1,1.55,1.85,2.10,2.38,2.62,2.86,3.0) if level()<2 else (0,1.2,1.8,2.2,2.6,3.0);hi=(.12,.12,.12,.13,.17,.27,.27,.15,-.06,-1.0) if level()<2 else (.12,.12,.16,.28,.14,-1.0)
 P=[];wob=lambda a,r:r*(1+.022*sin(5*a+1)+.018*sin(11*a))
 for r,h in list(zip(rad,hi))[1:]:
  for i in range(n):a=tau*i/n;k=wob(a,r);P.append((k*cos(a),k*sin(a),h+(.10*(noise3((k*cos(a),k*sin(a),3),2.4)-.5) if 1.7<r<2.5 else 0)))
 m=len(rad)-1;P.append((0,0,hi[0]));e.add(P,[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(m-1) for i in range(n)]+[[len(P)-1,i,(i+1)%n] for i in range(n)],ground,False,None,0)
 k=13 if level()<3 else 9;a=0.;W=[q.uniform(.75,1.3) for _ in range(k)];s=sum(W)
 for i,w in enumerate(W):                                                # the crust, burst open like a tin. High inside, flat outside
  w=w/s*tau;a0,a1=a+.035,a+w-.035;a+=w;mid=(a0+a1)/2;r0,r1=q.uniform(1.72,1.98),q.uniform(2.84,3.0);tilt=radians(q.uniform(28,41));th=.20;M=rot('Z',degrees(mid))@at(r1-.10,0,.0)@Matrix.Rotation(tilt,4,'Y')@at(-r1,0,0);h=(a1-a0)/2
  E=[(r0*1.02*cos(-h*.8),r0*sin(-h*.8)),(r1*cos(-h),r1*sin(-h)),(r1*1.03*cos(-h*.3),r1*sin(-h*.3)),(r1*cos(h*.5),r1*sin(h*.5)),(r1*.98*cos(h),r1*sin(h)),(r0*cos(h*.9),r0*sin(h*.9)),(r0*q.uniform(.86,.94),r0*h*q.uniform(-.25,.35))]
  if level()>1:E=[E[0],E[1],E[4],E[5]]
  c=len(E);tone=q.uniform(-.10,.10);col=mix(TOP,WHITE if tone>0 else 'b9b0a6',abs(tone)*2);t.add([(x,y,0) for x,y in E],[list(range(c))],col,False,M,0)
  e.add([(x,y,z) for z in (-th,0) for x,y in E],[[j,(j+1)%c,c+(j+1)%c,c+j] for j in range(c)]+[list(range(c))[::-1]],lambda p:mix(EARTH,CLAY,step(.2,.8,p[2])),False,M,0)
 if level()<3:
  for i in range((26,9,4)[level()]):                                     # crumbs
   a,r=q.uniform(0,tau),q.choice((q.uniform(2.2,3.05),q.uniform(1.2,1.9)));z=q.uniform(.07,.17);x=hypot(1,0);h=(.15 if r<1.9 else .10+max(0,(2.86-r))*.55);M=at(r*cos(a),r*sin(a),h)@rot('Z',q.uniform(0,360))@rot('X',q.uniform(0,60));e.box((0,0,0),(z*1.5,z*1.2,z*1.1),mix(EARTH,CLAY,q.random()),M,.03)
 # what is painted under the truck, stamped into the ground, so it is back to front. The paint stayed behind
 if level()<3:mirror(w_,'HEADS',2.25,.72,.36);mirror(w_,'UP!',1.45,.72,-.46)
 if level()<2:k=(.6,.8)[level()];split(e,k);split(t,k)
 return dict(earth=e,top=t,crab=w_)
def mirror(b,text,w,h,v):
 """Letters that read right from the truck's side, so mirrored for everybody else. They look up."""
 q=Batch(1);words(q,lambda u,y,d:V((u,y,d)),text,w,h,'fff1d8',0,0,0,tol=.03);b.add([(p[0],v-p[1],.17) for p in q.v],[list(f)[::-1] for f in q.f],lambda p:mix('fff1d8','8a5a38',.75*step(.52,.80,noise3(p,2.8))),False,None,0)
def crab(b,M,score,mood,col,arm):
 """A judge. It looks along +Y, the way back to the truck's driver. mood: 1 thrilled, -1 not impressed. arm: 1 or -1, the side of the card."""
 lo,hi=dark(col,.3),light(col,.3);b.egg((0,0,.34),(.40,.27,.24),16,9,lambda p:mix(lo,col,step(.12,.45,(M.inverted()@V(p)).z)),M)
 if level()<3:b.egg((0,.12,.27),(.30,.19,.15),12,6,'ffd9a8',M)
 for s in (-1,1):
  if level()<3:b.tube([(s*.13,.10,.50),(s*.15,.13,.70)],.032,6,col,M)
  b.egg((s*.15,.14,.78),(.115,.115,.125),12,8,'ffffff',M)
  if level()>2:continue
  b.egg((s*.15+.012*s,.238,.785 if mood>0 else .765),(.05,.034,.058),8,5,'0e1b28',M)
  if mood<0:b.box((s*.15,.20,.875),(.25,.12,.055),lo,M@at(s*.15,.2,.875)@rot('Y',s*24)@at(-s*.15,-.2,-.875),.01)   # one heavy brow each
  for k in range(3):
   y=.10-.13*k;b.tube([(s*.33,y,.30),(s*.52,y*1.5,.36),(s*.62,y*1.9,.02)],.034,5,lo,M)
 if level()>2:pass
 elif mood>0:b.sheet(lambda u,v:M@V((u,.302-.10*u*u-.02*abs(v),.26+u*u*1.5+v)),[-.13,-.065,0,.065,.13],[-.035,.035],'5a1a1a')
 else:b.sheet(lambda u,v:M@V((u,.302-.10*u*u,.29-u*u*1.8+v)),[-.13,-.065,0,.065,.13],[-.016,.016],'5a1a1a')
 def claw(p,aim,k=1.):
  if level()>2:return
  T=M@at(*p)@V(aim).to_track_quat('Z','Y').to_matrix().to_4x4();b.egg((0,0,.05*k),(.12*k,.085*k,.13*k),10,6,col,T)
  for s in (-1,1):b.tube([(s*.06*k,0,.10*k),(s*.115*k,0,.20*k),(s*.03*k,0,.31*k)],.040*k,5,hi if s>0 else col,T)
 s=arm;b.tube([(s*.34,.05,.38),(s*.56,.10,.50),(s*.52,.14,.80)],.05,6,col,M);claw((s*.52,.14,.80),(0,0,1),1.05)
 o=-arm;b.tube([(o*.34,.06,.38),(o*.55,.12,.40),(o*.62 if mood>0 else o*.40,.16,.74 if mood>0 else .42)],.05,6,col,M);claw((o*.62 if mood>0 else o*.40,.16,.74 if mood>0 else .42),(o*.2,0,1) if mood>0 else (-o,.5,-.2),.95)
 x=s*.52;b.tube([(x,.14,.80),(x,.14,1.42)],.035,6,'c99f6d',M);W,H=1.02,.80;c=M@at(x,.14,1.72)@rot('Z',180)                       # card, both sides
 b.box((0,0,0),(W,.06,H),'fff4d6',c,.02,1.)
 for g in (0,180):
  T=c@rot('Z',g);f=lambda u,v,d:T@V((u,-.031-d,v))
  if level()<2:
   for u0,v0,w,h in ((0,H/2-.045,W-.06,.05),(0,-H/2+.045,W-.06,.05),(-W/2+.05,0,.05,H-.06),(W/2-.05,0,.05,H-.06)):b.add([f(u0+i*w/2,v0+j*h/2,.004) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[[0,1,2,3]],'0e1b28',False,None,0)
  if level()<3:words(b,f,score,W*.74,H*.62,'f24a22' if mood<0 else '0c8784',0,0,.012,tol=.02)
def judges():
 b=Batch(9)
 for (x,y,z),turn,score,mood,col,arm in (((-2.76,-1.42,.12),-18,'10',1,'f24a22',-1),((2.62,-1.72,.12),14,'10',1,'ff8a2f',1),((3.16,.10,.0),38,'2',-1,'c23a5e',1)):crab(b,at(x,y,z)@rot('Z',turn),score,mood,col,arm)
 return dict(crab=b)
MODELS={'Belly Flop Crater':crater,'Belly Flop Judges':judges}
if __name__=='__main__':deliver(OWN,'belly-flop-crater',MODELS,{})
