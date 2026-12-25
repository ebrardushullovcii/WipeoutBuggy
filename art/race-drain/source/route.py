"""Down the Drain in metres: the driving line, heights, jumps, shortcuts, widths and the flood. Same function names as race-canyon/source/route.py,
so the game's race export reads this track, too. u is metres to the right of the middle line. python source/route.py prints and checks it."""
import numpy as np
from math import *
# radius and turn, or length and 0. Turns to the left are positive. Each shortcut is the straight line across a left-right-left or right-left-right bend.
course=[(100,0),(80,-40),(35,0),(75,46),(118,0),(58,-62),(66,124),(58,-62),(30,0),(80,40),(284,0),(60,270),(92,0),(75,50),(126,0),(56,62),(64,-124),(56,62),(20,0),(80,-34),(262,0)]
def ease(a,b,x):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)
def window(a,b,x,f=8):return ease(a-f,a,x)*ease(b+f,b,x)
X0=Y0=A0=L=0
segs=[]
for r,d in course:
 length=abs(r*radians(d)) if d else r
 k=radians(d)/length
 segs.append((L,X0,Y0,A0,k))
 if d:
  X0+=(sin(A0+radians(d))-sin(A0))/k
  Y0+=(cos(A0)-cos(A0+radians(d)))/k
 else:X0+=r*cos(A0);Y0+=r*sin(A0)
 A0+=radians(d);L+=length
segs=np.array(segs)
def line(a):
 i=np.maximum(0,np.searchsorted(segs[:,0],a,side='right')-1)
 d,x,y,h,k=segs.T[:,i]
 u=a-d;t=h+k*u;den=np.where(k==0,1,k)
 return x+np.where(k==0,np.cos(h)*u,(np.sin(t)-np.sin(h))/den),y+np.where(k==0,np.sin(h)*u,(np.cos(h)-np.cos(t))/den),t
at=lambda i:float(segs[i,0])                                            # station where a piece of the course begins
cuts=[(at(5),at(8)),(at(15),at(18))]
cut_names=['Carpool Lane','Express Shipping']
J=[at(4)+42,at(10)+46,at(14)+44,at(20)+70]                              # the four lips
KICK=20.
# floor before the kick, slope at the lip, open gap; then: first drop below the lip, landing slope, how long that slope lasts, end of the landing
_f=[(69.5,.32,18.),(61.,.26,24.),(15.5,.32,16.),(17.4,.3,18.)]
fall=[(2.2,.13,22.,62.),(1.6,.25,52.,102.),(2.6,.16,24.,66.),(3.2,.1,22.,60.)]
jumps=[(p,g,m,g+m*KICK/2-(d+s*a+s*(b-a)/2),gap) for p,(g,m,gap),(d,s,a,b) in zip(J,_f,fall)]
# ---- The loop round the drain: in over the aqueduct, once round, and out below it
def _cross():
 a=np.arange(at(10)+60,at(11),.25);b=np.arange(at(12),at(13),.25);xa,ya,_=line(a);xb,yb,_=line(b);d=np.hypot(xa[:,None]-xb,ya[:,None]-yb);i,j=np.unravel_index(d.argmin(),d.shape);return float(a[i]),float(b[j])
over,under=_cross();ARCH=52.                                           # stations on top and below; half the length of the aqueduct
_r,_t=course[11];_x,_y,_h=line(at(11));DRAIN=(float(_x)-_r*sin(_h),float(_y)+_r*cos(_h),_r)      # middle and radius of the loop
DECK=jumps[3][3]                                                       # the ship's deck, where the last landing levels out
keys=[(-110,78),(60,78),(at(1)+30,75.6),(at(3),72.6),(at(4),69.5),(J[0]-20,69.5),(J[0]+62,jumps[0][3]),
 (at(5)+60,64.4),(at(8),61.6),(at(9),60.4),(at(10),60.2),(J[1]-20,61),(J[1]+102,jumps[1][3]),(over-30,41.6),(over+30,40.6),(under-40,24.),(under+30,22.),(at(13)+30,18.4),(J[2]-20,15.5),(J[2]+66,jumps[2][3]),
 (at(15),7.6),(at(16),7.6),(at(18),8.),(at(19)+30,9.4),(J[3]-20,17.4),(J[3]+60,DECK),(L+200,DECK)]
# Crests between the big jumps: station and height. On the flood they're standing waves. Clear of forks, bridges, lips and landings
crests=[(62,1.9),(150,.9),(196,.9),(at(5)+48,.55),(at(5)+92,.9),(at(5)+138,.9),(at(5)+186,.9),(at(8)+42,.55),(over+62,.4),(over+112,.6),(over+162,.8),(over+212,.8),(over+262,.8),(under+58,.9),(under+98,.9),(at(15)+62,.9),(at(15)+104,.9),(at(15)+150,.9),(at(15)+196,.9),(at(19)+22,.9),(L-34,1.4)]
CREST_L=17.
bridges=[232.,at(9)+34,at(18)+26]                                       # stations of the loads you can drop
# ---- The flood: from the landing of jump 1 to the lip of jump 3 you drive on water
FLOOD=(J[0]+18.,J[2])
_d,_h_=np.array(keys).T;assert np.all(np.diff(_d)>0),_d
def grade(a):
 a=np.asarray(a,float);i=np.clip(np.searchsorted(_d,a)-1,0,len(_d)-2)
 z=_h_[i]+(_h_[i+1]-_h_[i])*ease(_d[i],_d[i+1],a)
 for p,q in crests:z=z+q*np.clip(1-np.abs(a-p)/CREST_L,0,1)**1.35
 for (p,g,m,shelf,gap),(d,s,u1,run) in zip(jumps,fall):
  u=a-p
  z=np.where((u>=-KICK)&(u<=0),g+m/(2*KICK)*(KICK+u)**2,z)
  z=np.where((u>0)&(u<run),g+m*KICK/2-d-s*u+s*np.maximum(u-u1,0)**2/(2*(run-u1)),z)
 return z
def flow(a):
 """How many m/s the flood adds to a car here. Less in bends, nothing on land."""
 a=np.asarray(a,float);bend=np.abs(line(a+14)[2]-line(a-14)[2])/28.
 return (5.5-2.5*ease(.004,.016,bend))*window(FLOOD[0]+16,FLOOD[1]-24,a,16)
def racing(a):
 a=np.asarray(a,float)
 w=10+1.6*ease(.07,.36,abs(line(a+10)[2]-line(a-10)[2]))
 for p,*_ in jumps:w=np.maximum(w,10+5*window(p-20,p,a,24))
 return w
def width(a):
 w=racing(a)
 for (p,g,m,h,gap),(_,_,_,run) in zip(jumps,fall):w=np.maximum(w,10+24*window(p+gap+3,min(p+run,over-ARCH-34) if p<over else p+run,a,28)*ease(p,p+gap,a))
 return w
def shoulder(a):
 a=np.asarray(a,float)
 w=15.+1.5*window(-50,41,a,20)+6*window(L-60,L+80,a,36)
 for c in cuts:
  for p in c:w=np.maximum(w,15+3.5*window(p-14,p+14,a,22))
 for i,((p,g,m,h,gap),(_,_,_,run)) in enumerate(zip(jumps,fall)):
  w=np.maximum(w,15+5*window(p-20,p+12,a,24))
  w=np.maximum(w,15+19*window(p+gap+3,min(p+run,over-ARCH-34) if p<over else p+run,a,24))
 for i,last,more in ((0,88,20),(1,70,27),(2,60,20)):                    # room for a car that lands far off line at full boost
  p,*_,gap=jumps[i];w=np.maximum(w,15+more*window(p+gap+14,p+last,a,26))
 return w
def cutlen(i):
 a,b=cuts[i];return hypot(*(np.array(line(a))-np.array(line(b)))[:2])
def shortcut_width(i,l):
 return 6.5+5.5*ease(56,20,np.minimum(l,cutlen(i)-l))
def bank(a):
 a=np.asarray(a,float)
 k=.235+.2*window(at(11)+10,at(12)-10,a,24)                             # the loop round the drain leans in more, like the side of a basin
 b=(line(a+12)[2]-line(a-12)[2])*k
 for entry,exit_ in cuts:b=b*ease(26,49,abs(a-entry))*ease(26,49,abs(a-exit_))
 return b
def surface(a,u):
 v=np.minimum(np.abs(u),6.)
 crown=.095*(v/10.)**2+.011*np.maximum(np.abs(u)-6,0)
 # the aqueduct has a raised rim on both sides
 return grade(a)+u*bank(a)-crown+window(over-ARCH+8,over+ARCH-8,np.asarray(a,float),12)*.2*np.clip(np.abs(u)-7.6,0,3.)**2
def ramp_z(i,a,u):
 p=jumps[i][0]
 return surface(a,u)-ease(20,27,np.abs(u))*.8*(np.clip((a-p+20)/20,0,1)**2)
def cross(a,u=0):
 x,y,t=line(a)
 return x+np.sin(t)*u,y-np.cos(t)*u,surface(a,u)
# ---- Forks. Nothing of a shortcut hangs over the main road. On the road its floor runs DIP metres under it, out of sight. It comes up through the road's edge,
# is level with it at the kerb line, stays so for ROOM metres and has its own height RISE metres farther out. So a shortcut leaves and joins the road like a slip road.
# IN and OUT are how much later each shortcut's own shape begins and how much earlier it ends.
ROOM,RISE,DIP=2.,[8.,8.],.25
IN,OUT=[24.,24.],[24.,24.]
HOP=[12.,12.]   # how much nearer to the middle the two hops of Express Shipping are, so they stay clear of its ramps
def beside(i,l,u=0):
 """For a point of shortcut i: its station on the main road at the nearer fork, metres to the right of the middle line there, and metres beyond the kerb line (below 0: on the road)."""
 a,b=cuts[i];d=cutlen(i);l,u=np.broadcast_arrays(np.asarray(l,float),np.asarray(u,float));x0,y0,t0=line(a)
 x=x0+l*np.cos(t0)+u*np.sin(t0);y=y0+l*np.sin(t0)-u*np.cos(t0);far=l>d/2
 lo,hi=np.where(far,b-140.,a-40.),np.where(far,b+40.,a+140.);s=np.clip(np.where(far,b-(d-l),a+l),lo,hi)
 for _ in range(12):
  X,Y,T=line(s);s=np.clip(s+(x-X)*np.cos(T)+(y-Y)*np.sin(T),lo,hi)
 X,Y,T=line(s);v=(x-X)*np.sin(T)-(y-Y)*np.cos(T)
 return s,v,np.hypot(x-X,y-Y)-racing(s)
def own(i,l,u=0):
 """Height of a shortcut away from the forks: a piece of old highway over the water, or a row of containers with two hops."""
 a,b=cuts[i];d=cutlen(i);l=np.asarray(l,float);z=grade(a)+(grade(b)-grade(a))*ease(0,d,l)+.018
 if i==0:
  z=z+5.*ease(16+IN[0],66+IN[0],l)*ease(d-16-OUT[0],d-66-OUT[0],l)
  for p in (d/2,):z=z+1.*np.clip(1-np.abs(l-p)/16.,0,1)**1.35
  return z+.05*np.maximum(np.abs(u)-4.6,0)**2*window(62,d-62,l,24)
 z=z+4.6*ease(16+IN[1],58+IN[1],l)*ease(d-16-OUT[1],d-58-OUT[1],l)
 for p in (76.+HOP[0],d-76.-HOP[1]):z=z+1.1*np.clip(1-np.abs(l-p)/15.,0,1)**1.35
 return z+0*u
def deck(i,l,u=0,sides=1.):
 """Height of a shortcut. At the forks it is level with the main road beside it, and hidden under it. sides=0: without a pipe's round sides, which is what the ground under it follows."""
 z=own(i,l,0*np.asarray(u,float));z=z+sides*(own(i,l,u)-z);s,v,c=beside(i,l,u);r=racing(s)+ROOM;road=surface(s,np.clip(v,-r,r))+.018   # beside the road the ground keeps the height of the road's edge
 return road-DIP*ease(1,-1,c)+(z-road)*ease(ROOM,ROOM+RISE[i],c)
def short(i,l,u=0):
 a,b=cuts[i];x,y,t=line(a)
 return x+l*np.cos(t)+u*np.sin(t),y+l*np.sin(t)-u*np.cos(t),deck(i,l,u)
# Stretches of road between the kicks and the gaps
sand=[(-60.,J[0]-20)]+[(J[k]+jumps[k][4],J[k+1]-20) for k in range(3)]+[(J[3]+jumps[3][4],L+60)]
# Roofs of drowned houses in the water, to drive over: station, metres to the right. 10 m long, 8 m wide, all four sides are ramps
ROOF=(10.,8.,1.3)
roofs=[(J[0]+96,-6.),(at(8)+16,6.5),(J[1]+124,-6.),(over+88,-5.5),(over+188,-5.5),(under+78,5.5)]
# ---- Where the dam lies. Its gate stands 45 m behind the start line and looks down the valley, so the dam's map is turned.
GATE=(354.,-254.,-107.);TURN=radians(-GATE[2]);DAM_Z=78.-22.6                       # x, y, heading on the dam's map; how far it's turned and raised
def from_dam(x,y):
 x,y=np.asarray(x,float)-GATE[0],np.asarray(y,float)-GATE[1];c,s=cos(TURN),sin(TURN);return x*c-y*s-45.,x*s+y*c
def to_dam(x,y):
 x=np.asarray(x,float)+45.;y=np.asarray(y,float);c,s=cos(TURN),sin(TURN);return x*c+y*s+GATE[0],-x*s+y*c+GATE[1]
# ---- The ship: the back edge of its deck is the end of the last gap, its bow points along the road
STERN=J[3]+jumps[3][4]-1.5
MOOR=over-ARCH-14                                                      # the first FINISH is moored here, in view when you go over the waterfall. It floats away
if __name__=='__main__':
 from pathlib import Path
 Path('work').mkdir(exist_ok=True)
 print('finish',round(L,1),'heading',round(degrees(A0),2),'end',round(X0,1),round(Y0,1));aa=np.linspace(0,L,20000);xyz=np.array(cross(aa));print('road',round(np.linalg.norm(np.diff(xyz,axis=1),axis=0).sum(),1))
 for i,(a,b) in enumerate(cuts):print('cut',cut_names[i],round(a,1),round(b,1),'length',round(cutlen(i),1),'saves',round(b-a-cutlen(i),1))
 print('aqueduct at',over,'and below it at',under,'height between',round(float(grade(over)-grade(under)),2));print('jumps',[tuple(round(float(q),2) for q in j) for j in jumps]);print('segments',[round(float(q),1) for q in segs[:,0]])
 wet=FLOOD[1]-FLOOD[0];print('on the flood',round(wet),'m,',round(100*wet/L),'%');print('bridges',[round(b) for b in bridges])
 g=np.gradient(grade(aa),aa);ok=np.ones(len(aa),bool)
 for p,*_ in jumps:ok&=(aa<p-21)|(aa>p+20)
 k=np.where(ok,abs(g),0);print('steepest',round(float(k.max()),2),'at',round(float(aa[k.argmax()])))
 for p,q in crests:
  near=min([abs(p-c) for t in cuts for c in t]+[abs(p-b) for b in bridges]+[(j[0]-20-p) if p<j[0] else p-j[0]-f[3] for j,f in zip(jumps,fall)])
  if near<16:print('crest',round(p),'is',round(near),'m from something')
 s=np.arange(-24,L+60,2.);x,y,_=line(s);d=np.hypot(x[:,None]-x,y[:,None]-y);far=abs(s[:,None]-s)>110
 far&=~((abs(s[:,None]-under)<75)&(abs(s-over)<75))&~((abs(s[:,None]-over)<75)&(abs(s-under)<75))
 d[~far]=999;q=[(round(float(d[i].min())),round(float(s[i])),round(float(s[d[i].argmin()]))) for i in range(0,len(s),12) if d[i].min()<85];print('close',q)
 from PIL import Image,ImageDraw
 im=Image.new('RGB',(1500,1000),'white');dr=ImageDraw.Draw(im);sc=min(1400/(x.max()-x.min()),750/(y.max()-y.min()));P=lambda a,b:(50+(a-x.min())*sc,950-(b-y.min())*sc);print('extent',x.min(),x.max(),y.min(),y.max())
 for a,b,v in zip(x,y,s):dr.ellipse([P(a,b)[0]-11*sc,P(a,b)[1]-11*sc,P(a,b)[0]+11*sc,P(a,b)[1]+11*sc],fill='#3090c0' if FLOOD[0]<v<FLOOD[1] else '#b06030')
 for i in (0,1):
  l=np.arange(0,cutlen(i),4.);xx,yy,_=short(i,l);dr.line([P(a,b) for a,b in zip(xx,yy)],fill='#20c060',width=int(13*sc))
 for v in range(0,int(L),100):a,b,_=line(v);dr.text(P(float(a),float(b)),'%d/%d'%(v,grade(v)),fill='black')
 for w_,c in ((J,'red'),(bridges,'purple')):
  for p in w_:a,b,_=line(p);u=P(float(a),float(b));dr.ellipse([u[0]-8,u[1]-8,u[0]+8,u[1]+8],fill=c)
 z=grade(s);q=[(50+(t+24)*1400/(L+84),190-h*2) for t,h in zip(s,z)];dr.line(q,fill='navy',width=2);im.save('work/route.png')
