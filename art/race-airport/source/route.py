"""Final Boarding Call in metres: the driving line, heights, jumps, shortcuts, widths, belts and the plane that rolls away.
Same function names as race-canyon/source/route.py, so the game's race export reads this track too. u is metres to the right of the middle line."""
import numpy as np
from math import *
# radius and turn, or length and 0. Turns to the left are positive. Each shortcut is the straight line across a right-left-right or left-right-left bend.
course=[(110,0),(56,-60),(60,120),(56,-60),(36,0),(70,45),(144,0),(60,-90),(295,0),(50,180),(30,0),(55,-150),(20,0),(55,66),(60,-132),(55,66),(138,0),(60,60),(12,0),(60,-60),(600,0)]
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
cuts=[(at(1),at(4)),(at(13),at(16))]
cut_names=['Duty Free','Jet Bridge']
J=[at(6)+42,at(8)+165,at(16)+44,at(20)+46]                             # the four lips
KICK=20.
# first drop below the lip, landing slope, how long that slope lasts, end of the landing. Then floor before the kick, slope at the lip, open gap.
# The slopes are Pipe Dream's, because those landings are tested. The gaps are short enough for the slowest new car at 10 m/s. Faster cars fly just as far as before and land farther down the same slope.
fall=[(2.2,.13,22.,62.),(1.6,.25,52.,102.),(2.2,.12,20.,58.),(1.6,.26,54.,106.)]
_f=[(18.,.34,9.),(32.,.26,9.),(27.,.32,8.5),(43.,.24,9.)]
jumps=[(p,g,m,g+m*KICK/2-(d+s*a+s*(b-a)/2),gap) for p,(g,m,gap),(d,s,a,b) in zip(J,_f,fall)]
RUNWAY=jumps[3][3]                                                     # height of the runway: flat from the last landing to the end
keys=[(-90,14.),(95,14.),(170,17.),(230,15.),(at(4),16.),(at(5)+20,17.),(J[0]-20,18.),(J[0]+62,jumps[0][3]),(at(7)+20,18.),(at(8)-10,28.),(at(8)+20,31.),(J[1]-20,32.),(J[1]+102,jumps[1][3]),
 (at(9),15.),(at(9)+90,13.),(at(10),14.),(at(11)+20,14.),(at(12)-10,20.),(at(13),21.),(at(13)+90,24.),(at(14)+110,22.),(at(16),26.),(J[2]-20,27.),(J[2]+58,jumps[2][3]),(at(17)+25,31.),(at(19),39.),(at(20),42.),(J[3]-20,43.),(J[3]+106,RUNWAY),(L+300,RUNWAY)]
# ---- The plane. It waits with its tail at PLANE. When the first racer passes CALL it starts to roll. The tail is the finish line.
CALL=J[3]+192.;PLANE=CALL+100.;ROLL=7.;GO=2.5                          # rolling speed in m/s and how fast it gets there
LAST=PLANE+250.;LIFT=4.                                                 # from here on it takes off, m/s2. The door closes
def plane(t):
 """Station of the tail and its speed, t seconds after the first racer passed CALL."""
 t=np.asarray(t,float);t1=ROLL/GO;t2=t1+(LAST-PLANE-ROLL*t1/2)/ROLL;u=np.clip(t,0,t1);w=np.maximum(t-t2,0)
 return PLANE+GO*u*u/2+ROLL*np.maximum(t-t1,0)+LIFT*w*w/2,GO*u+LIFT*w
DOOR=ROLL/GO+(LAST-PLANE-ROLL*ROLL/GO/2)/ROLL                          # seconds from the call until the door closes
# ---- The baggage sorter: flaps that lift only one half of the road, right, left, right. Station and side
FLAP_H,FLAP_L=1.7,17.
flaps=[(at(8)+18+21*k,1 if k%2==0 else -1) for k in range(5)]
# Crests between the big jumps: station and height. High ones on straights, low rollers in bends, clear of forks, lips, landings and DROPs.
crests=[(58,1.9),(150,.9),(205,.9),(262,.9),(384,1.1),(at(5)+30,.9),(at(7)+82,.9),(at(9)+20,1.),(at(9)+58,.9),(at(9)+96,.9),(at(9)+134,.9),(at(11)+40,.9),(at(11)+84,.9),(at(11)+128,.9),
 (at(13)+48,.9),(at(13)+98,.9),(at(13)+150,1.2),(at(13)+205,.9),(at(17)+26,.9),(at(19)+34,.9),(J[3]+122,1.9),(J[3]+146,1.9),(J[3]+170,1.9)]
CREST_L=17.
bridges=[at(7)+42,at(10)+15,at(18)+6]                                   # stations of the containers you can drop
# ---- Belts: name, from, to, left edge, right edge, m/s along the road. Painted flat on the road. The track works with all of them standing still.
belts=[('Check-in',at(4)+10,at(6)-22,-7.,7.,5.),('Carousel, inner lane',at(9)+8,at(10)-6,-10.,-1.,-5.),('Carousel, outer lane',at(9)+8,at(10)-6,1.,10.,5.),('Wrong way',at(11)+24,at(12)-20,-3.5,3.5,-5.)]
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
def racing(a):
 a=np.asarray(a,float)
 w=10+1.6*ease(.07,.36,abs(line(a+10)[2]-line(a-10)[2]))+2*ease(J[3]+60,J[3]+130,a)
 for p,*_ in jumps:w=np.maximum(w,10+5*window(p-20,p,a,24))
 return w
def width(a):
 w=racing(a)
 for (p,g,m,h,gap),(_,_,_,run) in zip(jumps,fall):w=np.maximum(w,10+24*window(p+gap+3,p+run,a,28)*ease(p,p+gap,a))
 return w
def shoulder(a):
 a=np.asarray(a,float)
 w=15.+1.5*window(-50,41,a,20)+4*ease(J[3]+100,J[3]+160,a)
 for c in cuts:
  for p in c:w=np.maximum(w,15+3.5*window(p-14,p+14,a,22))
 for (p,g,m,h,gap),(_,_,_,run) in zip(jumps,fall):
  w=np.maximum(w,15+5*window(p-20,p+12,a,24))
  w=np.maximum(w,15+19*window(p+gap+3,p+run,a,24))
 for i,last,more in ((0,72,20),(1,100,27),(2,66,20),(3,110,27)):        # room for a car that lands far off line at full boost
  p,*_,gap=jumps[i];w=np.maximum(w,15+more*window(p+gap+14,p+last,a,26))
 return w
def cutlen(i):
 a,b=cuts[i];return hypot(*(np.array(line(a))-np.array(line(b)))[:2])
def shortcut_width(i,l):
 return 6.5+5.5*ease(56,20,np.minimum(l,cutlen(i)-l))
def bank(a):
 a=np.asarray(a,float)
 b=(line(a+12)[2]-line(a-12)[2])*.235*(1+.4*window(at(9)+14,at(10)-14,a,16))   # the carousel leans in a bit more
 for entry,exit_ in cuts:b=b*ease(26,49,abs(a-entry))*ease(26,49,abs(a-exit_))
 return b
def flap(a,u):
 z=0*np.asarray(a,float)*u
 for p,side in flaps:z=z+FLAP_H*np.clip(1-np.abs(a-p)/FLAP_L,0,1)**1.35*ease(-2.5,4.,side*u)*ease(17,11.5,side*u)
 return z
def surface(a,u):
 v=np.minimum(np.abs(u),6.)
 crown=.095*(v/10.)**2+.011*np.maximum(np.abs(u)-6,0)
 return grade(a)+u*bank(a)-crown+flap(a,u)
def ramp_z(i,a,u):
 p=jumps[i][0]
 return surface(a,u)-ease(20,27,np.abs(u))*.8*(np.clip((a-p+20)/20,0,1)**2)
def cross(a,u=0):
 x,y,t=line(a)
 return x+np.sin(t)*u,y-np.cos(t)*u,surface(a,u)
# ---- Forks. Nothing of a shortcut hangs over the main road. On the road its floor runs DIP metres under it, out of sight. It comes up through the road's edge,
# is level with it at the kerb line, stays so for ROOM metres and has its own height RISE metres farther out. So a shortcut leaves and joins the road like a slip road.
# IN and OUT are how much later each shortcut's own shape begins and how much earlier it ends.
ROOM,RISE,DIP=2.,[14.,18.],.25
IN,OUT=[0.,0.],[16.,24.]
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
 """Height of a shortcut away from the forks: a shop floor with two hops, or a jet bridge with round sides."""
 a,b=cuts[i];d=cutlen(i);l=np.asarray(l,float);z=grade(a)+(grade(b)-grade(a))*ease(0,d,l)+.018
 if i==0:
  z=z+3.*ease(16+IN[0],58+IN[0],l)*ease(d-16-OUT[0],d-58-OUT[0],l)
  for p in (d/2-24,d/2+22):z=z+1.1*np.clip(1-np.abs(l-p)/15.,0,1)**1.35
  return z+0*u
 return z+2.6*np.sin(pi*l/d)**2*ease(16+IN[1],44+IN[1],l)*ease(d-16-OUT[1],d-44-OUT[1],l)+.11*np.maximum(np.abs(u)-3.,0)**2*window(62,d-62,l,24)
def deck(i,l,u=0,sides=1.):
 """Height of a shortcut. At the forks it is level with the main road beside it, and hidden under it. sides=0: without the jet bridge's round sides, which is what the ground under it follows."""
 z=own(i,l,0*np.asarray(u,float));z=z+sides*(own(i,l,u)-z);s,v,c=beside(i,l,u);road=surface(s,v)+.018
 return road-DIP*ease(1,-1,c)+(z-road)*ease(ROOM,ROOM+RISE[i],c)
def short(i,l,u=0):
 a,b=cuts[i];x,y,t=line(a)
 return x+l*np.cos(t)+u*np.sin(t),y+l*np.sin(t)-u*np.cos(t),deck(i,l,u)
# Stretches of road between the kicks and the gaps
sand=[(-60.,J[0]-20)]+[(J[k]+jumps[k][4],J[k+1]-20) for k in range(3)]+[(J[3]+jumps[3][4],L+80)]
if __name__=='__main__':
 import os;os.makedirs('work',exist_ok=True)
 print('finish',round(L,1),'heading',round(degrees(A0),2),'end',round(X0,1),round(Y0,1));aa=np.linspace(0,L,20000);xyz=np.array(cross(aa));print('road',round(np.linalg.norm(np.diff(xyz,axis=1),axis=0).sum(),1))
 for i,(a,b) in enumerate(cuts):print('cut',cut_names[i],round(a,1),round(b,1),'length',round(cutlen(i),1),'saves',round(b-a-cutlen(i),1))
 print('jumps',[tuple(round(float(q),2) for q in j) for j in jumps]);print('segments',[round(float(q),1) for q in segs[:,0]]);print('DROPs',[round(b) for b in bridges],'flaps',[round(p) for p,_ in flaps])
 print('call',round(CALL),'plane',round(PLANE),'last call',round(LAST),'door closes after',round(DOOR,1),'s | belts',[(n,round(p),round(q)) for n,p,q,*_ in belts])
 for v in (11,14.8,17.2,21.1,26.4,29):
  t=np.linspace(0,60,60001);k=np.flatnonzero(CALL+v*t>=plane(t)[0]);print('  first at the call with',round(v*3.6),'km/h:','reaches the tail after %.1f s at station %d, may be %.1f s late'%(t[k[0]],CALL+v*t[k[0]],t[np.flatnonzero(CALL+v*(DOOR-t)<LAST)[0]] if len(k) else 0) if len(k) else 'never')
 g=np.gradient(grade(aa),aa);ok=np.ones(len(aa),bool)
 for p,*_ in jumps:ok&=(aa<p-21)|(aa>p+20)
 k=np.where(ok,abs(g),0);print('steepest',round(float(k.max()),2),'at',round(float(aa[k.argmax()])))
 s=np.arange(-24,L+60,2.);x,y,_=line(s);d=np.hypot(x[:,None]-x,y[:,None]-y);d[abs(s[:,None]-s)<=130]=999
 print('close',[(round(float(d[i].min())),round(float(s[i])),round(float(s[d[i].argmin()]))) for i in range(0,len(s),12) if d[i].min()<95],'extent',[round(float(q)) for q in (x.min(),x.max(),y.min(),y.max())])
 from PIL import Image,ImageDraw
 im=Image.new('RGB',(1500,1000),'white');dr=ImageDraw.Draw(im);sc=min(1400/(x.max()-x.min()),720/(y.max()-y.min()));P=lambda a,b:(50+(a-x.min())*sc,950-(b-y.min())*sc)
 dr.line([P(a,b) for a,b in zip(x,y)],fill='#b06030',width=int(22*sc))
 for i in (0,1):l=np.arange(0,cutlen(i),4.);xx,yy,_=short(i,l);dr.line([P(a,b) for a,b in zip(xx,yy)],fill='#2090c0',width=int(13*sc))
 for v in range(0,int(L),100):a,b,_=line(v);dr.text(P(float(a),float(b)),'%d/%d'%(v,grade(v)),fill='black')
 for Q,c in ((J,'red'),(bridges,'purple'),([CALL,PLANE,LAST],'green'),([p for p,_ in crests],'yellow')):
  for p in Q:a,b,_=line(p);u=P(float(a),float(b));dr.ellipse([u[0]-6,u[1]-6,u[0]+6,u[1]+6],fill=c)
 dr.line([(50+(t+24)*1400/(L+84),190-h*2.6) for t,h in zip(s,grade(s))],fill='navy',width=2);im.save('work/route.png')
