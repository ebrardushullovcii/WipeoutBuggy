"""Pipe Dream in metres: the driving line, heights, jumps, shortcuts and widths. Same function names as race-coast/source/route.py,
so the game's race export reads both tracks. u is metres to the right of the middle line."""
import numpy as np
from math import *
# radius and turn, or length and 0. Turns to the left are positive. Each shortcut is the straight line across a left-right-left or right-left-right bend.
course=[(95,0),(50,62),(58,-124),(50,62),(20,0),(70,-45),(110,0),(60,100),(40,0),(60,-95),(202,0),(55,270),(95,0),(60,100),(15,0),(56,-66),(60,132),(56,-66),(116,0),(60,75),(30,0),(55,-75),(80,30),(209,0)]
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
cuts=[(at(1),at(4)),(at(15),at(18))]
cut_names=['Pool Roofs','Open Pipe']
town=(71.5,143.5)                                                      # Pool Roofs: six houses of 12 m. They begin where the floor has left the road and is up
cut_lip=[town[1],None]                                                   # Pool Roofs ends here, at the edge of its last roof. None: planks all the way to the road
J=[at(6)+42,at(10)+46,at(18)+44,at(23)+44]                             # the four lips
# lip station, floor before the kick, slope at the lip, height where the landing ends, open gap
KICK=20.
# first drop below the lip, landing slope, how long that slope lasts, end of the landing
fall=[(2.2,.13,22.,62.),(1.6,.25,52.,102.),(2.2,.12,20.,58.),(1.6,.26,54.,106.)]
_f=[(16.,.34,18.),(28.,.26,18.),(30.5,.32,16.),(52.4,.24,20.)]
jumps=[(p,g,m,g+m*KICK/2-(d+s*a+s*(b-a)/2),gap) for p,(g,m,gap),(d,s,a,b) in zip(J,_f,fall)]
FINISH=34.                                                             # height of the finish; the dam's ground is matched to it
keys=[(-90,12.4),(40,12.4),(95,13.6),(150,12.6),(212,14.6),(280,12.6),(329,13.6),(375,14),(J[0]-20,16),(J[0]+62,jumps[0][3]),
 (560,12.4),(612,17),(650,16),(712,22),(757,26.5),(J[1]-20,28),(J[1]+102,jumps[1][3]),(at(11)-30,11.2),(at(11)+20,11.6),(1090,17.6),(at(12),24.),(at(12)+40,26.),(at(13)-6,26.),(1372,23.4),(at(15),26),
 (1480,25),(1530,29),(1590,26.5),(1640,30.5),(at(18),30),(J[2]-20,30.5),(J[2]+58,jumps[2][3]),(at(19)+30,34),(at(20),40),(at(21),41),(at(22),48),(at(23),50.6),(J[3]-20,52.4),(J[3]+106,jumps[3][3]),(L-20,FINISH),(L+200,FINISH)]
# Crests between the big jumps: station and height. High ones on straights, low rollers in bends, clear of forks, bridges, lips and landings.
crests=[(58,1.9),(150,.9),(212,1.),(275,.9),(378,.9),(536,.9),(604,.9),(640,1.9),(690,.9),(735,.9),(990,.9),(1035,.9),(1165,.9),(1212,.9),(1330,.9),(1385,.9),(1490,.9),(1566,1.),(1640,.9),(1838,.9),(1950,.9),(2005,.9),(L-33,1.9)]
CREST_L=17.
bridges=[572.,1100.,at(20)+16]                                          # stations of the pipe sections you can drop
_d,_h=np.array(keys).T;assert np.all(np.diff(_d)>0),_d
def grade(a):
 a=np.asarray(a,float);i=np.clip(np.searchsorted(_d,a)-1,0,len(_d)-2)
 z=_h[i]+(_h[i+1]-_h[i])*ease(_d[i],_d[i+1],a)
 for p,q in crests:z=z+q*np.clip(1-np.abs(a-p)/CREST_L,0,1)**1.35
 for (p,g,m,shelf,gap),(d,s,u1,run) in zip(jumps,fall):
  u=a-p
  z=np.where((u>=-KICK)&(u<=0),g+m/(2*KICK)*(KICK+u)**2,z)
  z=np.where((u>0)&(u<run),g+m*KICK/2-d-s*u+s*np.maximum(u-u1,0)**2/(2*(run-u1)),z)
 return z
# ---- The arch: the road loops round and crosses over itself
def _cross():
 a=np.arange(at(10)+60,at(11),.25);b=np.arange(at(12),at(13),.25);xa,ya,_=line(a);xb,yb,_=line(b);d=np.hypot(xa[:,None]-xb,ya[:,None]-yb);i,j=np.unravel_index(d.argmin(),d.shape);return float(a[i]),float(b[j])
under,over=_cross();ARCH=46.                                           # stations below and on top; half the length of the rock bridge
def racing(a):
 a=np.asarray(a,float)
 w=10+1.6*ease(.07,.36,abs(line(a+10)[2]-line(a-10)[2]))
 for p,*_ in jumps:w=np.maximum(w,10+5*window(p-20,p,a,24))
 return w
def width(a):
 w=racing(a)
 for (p,g,m,h,gap),(_,_,_,run) in zip(jumps,fall):w=np.maximum(w,10+24*window(p+gap+3,min(p+run,under-62) if p<under else p+run,a,28)*ease(p,p+gap,a))
 return w
def shoulder(a):
 a=np.asarray(a,float)
 w=15.+1.5*window(-50,41,a,20)+1.5*window(L-60,L+80,a,36)
 for c in cuts:
  for p in c:w=np.maximum(w,15+3.5*window(p-14,p+14,a,22))
 for (p,g,m,h,gap),(_,_,_,run) in zip(jumps,fall):
  w=np.maximum(w,15+5*window(p-20,p+12,a,24))
  w=np.maximum(w,15+19*window(p+gap+3,p+run,a,24))
 for i,last,more in ((0,96,20),(1,72,27),(2,96,20)):                    # room for a car that lands far off line at full boost
  p,*_,gap=jumps[i];w=np.maximum(w,15+more*window(p+gap+14,p+last,a,26))
 return w
def cutlen(i):
 a,b=cuts[i];return hypot(*(np.array(line(a))-np.array(line(b)))[:2])
def shortcut_width(i,l):
 return 6.5+5.5*ease(56,20,np.minimum(l,cutlen(i)-l))
def bank(a):
 a=np.asarray(a,float)
 b=(line(a+12)[2]-line(a-12)[2])*.235
 for entry,exit_ in cuts:b=b*ease(26,49,abs(a-entry))*ease(26,49,abs(a-exit_))
 return b
def surface(a,u):
 v=np.minimum(np.abs(u),6.)
 crown=.095*(v/10.)**2+.011*np.maximum(np.abs(u)-6,0)
 # the rock bridge has a raised rim on both sides
 return grade(a)+u*bank(a)-crown+window(over-ARCH+10,over+ARCH-10,np.asarray(a,float),12)*.2*np.clip(np.abs(u)-7.6,0,3.)**2
def ramp_z(i,a,u):
 p=jumps[i][0]
 return surface(a,u)-ease(20,27,np.abs(u))*.8*(np.clip((a-p+20)/20,0,1)**2)
def cross(a,u=0):
 x,y,t=line(a)
 return x+np.sin(t)*u,y-np.cos(t)*u,surface(a,u)
def cut_end(i):return cut_lip[i] or cutlen(i)
def landing(l,u=0):
 """Where the first shortcut's jump comes down: level with the main road, and beyond its kerb as high as its edge."""
 r,turn=course[3];m=np.maximum(cutlen(0)-l,0.);v=r+np.asarray(u,float);a=cuts[0][1]-r*np.arctan2(m,v)
 return surface(a,np.clip(np.hypot(m,v)-r,-11.,11.))
# ---- Forks. Nothing of a shortcut hangs over the main road. On the road its floor runs DIP metres under it, out of sight. It comes up through the road's edge,
# is level with it at the kerb line, stays so for ROOM metres and has its own height RISE metres farther out. So a shortcut leaves and joins the road like a slip road.
# IN and OUT are how much later each shortcut's own shape begins and how much earlier it ends.
ROOM,RISE,DIP=2.,[8.,22.],.25
IN,OUT=[24.,0.],[0.,0.]
HOP=[24.,6.]   # Pool Roofs: how much later its hop comes, and how much later the roofs begin to step down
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
 """Height of a shortcut away from the forks: roofs with a hop that end in a jump, or a pipe with round sides."""
 a,b=cuts[i];d=cutlen(i);l=np.asarray(l,float);z=grade(a)+(grade(b)-grade(a))*ease(0,d,l)+.018
 if i==0:
  z=z+6.*ease(16+IN[0],58+IN[0],l)+1.1*np.clip(1-np.abs(l-72-HOP[0])/15.,0,1)**1.35-2.2*ease(92+HOP[1],136,l)   # from the hop on, the roofs step down gently to the jump
  return np.where(l<=cut_lip[0],z,landing(l,u))
 return z+2.2*np.sin(pi*l/d)**2*ease(16+IN[1],44+IN[1],l)*ease(d-16-OUT[1],d-44-OUT[1],l)+.11*np.maximum(np.abs(u)-3.,0)**2*window(62,d-62,l,24)
def deck(i,l,u=0,sides=1.):
 """Height of a shortcut. At the forks it is level with the main road beside it, and hidden under it. sides=0: without a pipe's round sides, which is what the ground under it follows."""
 z=own(i,l,0*np.asarray(u,float));z=z+sides*(own(i,l,u)-z);s,v,c=beside(i,l,u);r=racing(s)+ROOM;road=surface(s,np.clip(v,-r,r))+.018   # beside the road the ground keeps the height of the road's edge
 new=road-DIP*ease(1,-1,c)+(z-road)*ease(ROOM,ROOM+RISE[i],c)
 return np.where((i==0)&(np.asarray(l,float)>cutlen(0)/2),z,new)   # Pool Roofs ends in a jump onto the road: its far half stays as it was
def short(i,l,u=0):
 a,b=cuts[i];x,y,t=line(a)
 return x+l*np.cos(t)+u*np.sin(t),y+l*np.sin(t)-u*np.cos(t),deck(i,l,u)
# Stretches of packed sand between the wooden kicks and the gaps
sand=[(-60.,J[0]-20)]+[(J[k]+jumps[k][4],J[k+1]-20) for k in range(3)]+[(J[3]+jumps[3][4],L+60)]
cut_solid=[(1.5,min(cut_end(i),cutlen(i)-1.5)) for i in (0,1)]          # the shortcuts are drivable over their full width between these lengths
# ---- Where the neighbours' maps lie: add this to their coordinates to get race coordinates
RED=(-62-224.,0-14.,3.7)                                               # Redwater's gate stands 62 m behind the start line
_gx,_gy,_=line(L+40.);DAM=(float(_gx)+345.,float(_gy)+250.,FINISH-25.4)     # the dam's gate stands 40 m past the finish
if __name__=='__main__':
 print('finish',round(L,1),'heading',round(degrees(A0),2),'end',round(X0,1),round(Y0,1));aa=np.linspace(0,L,20000);xyz=np.array(cross(aa));print('road',round(np.linalg.norm(np.diff(xyz,axis=1),axis=0).sum(),1))
 for i,(a,b) in enumerate(cuts):print('cut',cut_names[i],round(a,1),round(b,1),'length',round(cutlen(i),1),'saves',round(b-a-cutlen(i),1))
 print('arch',under,over,'height difference',round(float(grade(over)-grade(under)),2));print('jumps',[tuple(round(float(q),2) for q in j) for j in jumps]);print('segments',[round(float(q),1) for q in segs[:,0]])
 g=np.gradient(grade(aa),aa);ok=np.ones(len(aa),bool)
 for p,*_ in jumps:ok&=(aa<p-21)|(aa>p+20)
 k=np.where(ok,abs(g),0);print('steepest',round(float(k.max()),2),'at',round(float(aa[k.argmax()])))
 s=np.arange(-24,L+60,2.);x,y,_=line(s);d=np.hypot(x[:,None]-x,y[:,None]-y)
 far=abs(s[:,None]-s)>110
 for c in ((under,over),):far&=~((abs(s[:,None]-c[0])<75)&(abs(s-c[1])<75))&~((abs(s[:,None]-c[1])<75)&(abs(s-c[0])<75))
 d[~far]=999;q=[(round(float(d[i].min())),round(float(s[i])),round(float(s[d[i].argmin()]))) for i in range(0,len(s),12) if d[i].min()<85];print('close',q)
 from PIL import Image,ImageDraw
 im=Image.new('RGB',(1500,1000),'white');dr=ImageDraw.Draw(im);sc=min(1400/(x.max()-x.min()),850/(y.max()-y.min()));P=lambda a,b:(50+(a-x.min())*sc,950-(b-y.min())*sc);print('extent',x.min(),x.max(),y.min(),y.max())
 dr.line([P(a,b) for a,b in zip(x,y)],fill='#b06030',width=int(22*sc))
 for i in (0,1):
  l=np.arange(0,cutlen(i),4.);xx,yy,_=short(i,l);dr.line([P(a,b) for a,b in zip(xx,yy)],fill='#2090c0',width=int(13*sc))
 for v in range(0,int(L),100):a,b,_=line(v);dr.text(P(float(a),float(b)),'%d/%d'%(v,grade(v)),fill='black')
 for p,*_ in jumps:a,b,_=line(p);u=P(float(a),float(b));dr.ellipse([u[0]-8,u[1]-8,u[0]+8,u[1]+8],fill='red')
 for p in bridges:a,b,_=line(p);u=P(float(a),float(b));dr.ellipse([u[0]-8,u[1]-8,u[0]+8,u[1]+8],fill='purple')
 z=grade(s);q=[(50+(t+24)*1400/(L+84),190-h*2.6) for t,h in zip(s,z)];dr.line(q,fill='navy',width=2);im.save('work/route.png')
