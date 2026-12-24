# The shape of the cardboard on each map, in metres: x to his left, z up. The painter and the builder both read it, so the paint always ends where the scissors went.
# Every map has the same two eye holes and the same two holes for the hands, and is narrow beside his eyes on his right, because there he looks around the edge.
from math import *
import numpy as np
from PIL import Image,ImageDraw
X0,X1,Z0,Z1=-1.06,1.14,.36,2.62       # what the pictures 'front' and 'back' show
PLANE,THICK,BOTTOM=-.530,.046,.40     # how far in front of him it is, its thickness, its lowest edge
EYE,EYER=(.105,1.588),(.098,.118);GRIP=(.325,1.0);GRIPR=(.040,.125)
WORD={'coast':'TREE','desert':'ROCK','dam':'BUSH'}
SIGN={'coast':(.815,1.20,.64,.40,-5),'desert':(.09,.655,.74,.40,3),'dam':(-.01,.655,.74,.40,-3)}     # middle x,z, width, height, turn
NAIL={'coast':((.80,1.645),),'desert':((-.10,1.17),(.23,1.18)),'dam':((-.20,1.18),(.15,1.17))}
def bez(p,n=14):
 o=[]
 for i in range(n+1):
  t=i/n;q=[np.array(a,float) for a in p]
  while len(q)>1:q=[a*(1-t)+b*t for a,b in zip(q,q[1:])]
  o.append(q[0])
 return o
def frond(a,c,t,w,cuts=3,side=1):
 # a palm leaf along a curve. side: on which edge the cuts are
 C=bez((a,c,t),18);up=[];dn=[]
 for i,p in enumerate(C):
  u=i/18;d=C[min(18,i+1)]-C[max(0,i-1)];d/=np.hypot(*d);n=np.array((-d[1],d[0]));r=w*(sin(pi*min(1,u*.93+.07))**.62)*(1-.25*u) if u<1 else 0
  up.append(p+n*r*side);k=(u*cuts+.35)%1;q=1-.62*max(0,1-abs(k-.5)/.17) if .18<u<.93 else 1;dn.append(p-n*r*side*q)
 return [tuple(p) for p in up+dn[::-1]]
def circle(x,z,r,n=22,ph=0,wob=.03):return [(x+r*(1+wob*sin(3*tau*i/n+ph))*cos(tau*i/n),z+r*(1+wob*cos(2*tau*i/n+ph))*sin(tau*i/n)) for i in range(n)]
def shapes(where):
 # what he painted, from back to front: (name, outline)
 if where=='coast':
  O=(0,1.98);L=[]
  for c,t,w,s in(((-.30,2.42),(-.60,2.54),.150,-1),((.24,2.46),(.52,2.57),.150,1),((-.50,2.28),(-.985,2.02),.150,-1),((.54,2.34),(1.02,2.16),.155,1),((-.46,2.06),(-.86,1.765),.118,-1),((.52,2.10),(.99,1.66),.140,1)):L.append(('frond',frond(O,c,t,w,3,s)))
  tr=[(-.505,.43),(-.492,.72),(-.462,1.05),(-.415,1.38),(-.355,1.68),(-.285,1.98)];L.append(('trunk',tr+[(-x,z) for x,z in tr[::-1]]));L+=[('nut',circle(-.115,1.985,.135)),('nut',circle(.135,1.945,.125,ph=1))];return L
 if where=='desert':return [('rock',[(-.90,.43),(-.955,.66),(-.80,.93),(-.565,1.15),(-.405,1.39),(-.375,1.70),(-.31,2.06),(-.12,2.36),(.17,2.43),(.44,2.24),(.56,1.98),(.80,1.72),(.90,1.36),(1.04,.92),(1.00,.43)])]
 return [('bush',circle(x,z,r,ph=i*1.3,wob=.035)) for i,(x,z,r) in enumerate(((.10,2.08,.31),(-.03,1.95,.29),(.52,1.80,.31),(.13,1.61,.43),(.66,1.32,.36),(-.60,1.00,.30),(.07,1.14,.45),(-.68,.74,.31),(.76,.76,.34),(-.25,.72,.34),(.30,.72,.34)))]
MARGIN=.032;S_=260
def px(p,w,h):return ((p[0]-X0)/(X1-X0)*w,(1-(p[1]-Z0)/(Z1-Z0))*h)      # metres to pixels of a picture w x h
def outline(where,tol):
 # joins everything, leaves a rim of bare cardboard, and cuts it out with straight snips of the scissors no further than tol from the line
 w,h=round((X1-X0)*S_),round((Z1-Z0)*S_);m=Image.new('L',(w,h),0);d=ImageDraw.Draw(m);r=MARGIN*S_
 for _,p in shapes(where):
  q=[px(a,w,h) for a in p];d.polygon(q,255);d.line(q+q[:2],255,round(2*r))
  for x,y in q:d.ellipse((x-r,y-r,x+r,y+r),255)
 a=np.asarray(m)>127;a=a.copy();a[int(px((0,BOTTOM),w,h)[1]):]=False;a[0]=a[-1]=False;a[:,0]=a[:,-1]=False;nx={}
 for y,x in zip(*np.nonzero(a)):          # edges of the pixels, walked around in one direction
  if not a[y-1,x]:nx.setdefault((x,y),[]).append((x+1,y))
  if not a[y,x+1]:nx.setdefault((x+1,y),[]).append((x+1,y+1))
  if not a[y+1,x]:nx.setdefault((x+1,y+1),[]).append((x,y+1))
  if not a[y,x-1]:nx.setdefault((x,y+1),[]).append((x,y))
 best=[]
 while nx:
  s=next(iter(nx));o=[s];c=s
  while c in nx:
   n=nx[c].pop();n_=nx[c];
   if not n_:del nx[c]
   c=n
   if c==s:break
   o.append(c)
  if len(o)>len(best):best=o
 P=np.array(best,float);i0=int(np.argmax(P[:,1]*2-P[:,0]*.01));P=np.roll(P,-i0,0)
 def dp(i,j):
  if j<=i+1:return []
  A,B=P[i],P[j%len(P)];d_=B-A;L=np.hypot(*d_);q=P[i+1:j];e=np.abs(d_[0]*(q[:,1]-A[1])-d_[1]*(q[:,0]-A[0]))/L if L>1e-6 else np.hypot(*(q-A).T);k=int(np.argmax(e))
  return [] if e[k]<tol*S_ else dp(i,i+1+k)+[i+1+k]+dp(i+1+k,j)
 far=int(np.argmax(np.hypot(*(P-P[0]).T)));I=[0]+dp(0,far)+[far]+dp(far,len(P));q=P[I];return [(X0+x/w*(X1-X0),Z1-y/h*(Z1-Z0)) for x,y in q][::-1]      # against the clock, seen from the front
def hole(x,z,rx,rz,n,k=1,ph=.3):return [(x+rx*copysign(abs(cos(a))**k,cos(a))*(1+.05*sin(3*a+x*9)),z+rz*copysign(abs(sin(a))**k,sin(a))*(1+.05*cos(2*a+x*7))) for a in(-tau*(i+ph)/n for i in range(n))]
def holes(d):
 if d>1:return []
 n=(14,8)[d];m=(8,4)[d];return [hole(s*EYE[0],EYE[1],*EYER,n) for s in(-1,1)]+[hole(s*GRIP[0],GRIP[1],*GRIPR,m,.5,.5) for s in(-1,1)]
