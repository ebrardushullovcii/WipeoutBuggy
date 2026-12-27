# How the title's car moves, in seconds and metres. TitleCar.cpp in the game has the same numbers for the height.
# One round: lands hard, hops (the top of this hop is the old still picture), lands softly, ducks, jumps high.
from math import sqrt,exp,sin,cos,pi
FPS,N=30,52;P=N/FPS
G_=9.81
HOLD_=.21                                     # the old picture's height, which is the top of the hop
AIR1=2*sqrt(2*HOLD_/G_);UP1=.32;DOWN2=UP1+AIR1;UP2=1.08;AIR2=P-UP2   # leaves, lands, leaves, lands again at P
V1,V2=G_*AIR1/2,G_*AIR2/2
DROOP,TRAVEL,TURNS=.075,.17,3
def herm(u,T,v0,v1):return T*(v0*(u**3-2*u*u+u)+v1*(u**3-u*u))
def height(t):
 t%=P
 if t<UP1:return .8*herm(t/UP1,UP1,-V2,V1)
 if t<DOWN2:q=t-UP1;return V1*q-.5*G_*q*q
 if t<UP2:return .8*herm((t-DOWN2)/(UP2-DOWN2),UP2-DOWN2,-V1,V2)
 q=t-UP2;return V2*q-.5*G_*q*q
# springs feel the car's push: gravity is missing in the air, and there is more of it on the ground
def push(t,h=1/120):return (height(t+h)-2*height(t)+height(t-h))/h/h+G_
_n=520;_dt=P/_n;_F=[push(i*_dt) for i in range(_n)];_mean=sum(_F)/_n
def _spring(freq,damp):
 x=v=0.;w_=2*pi*freq;row=[0.]*_n
 for lap in range(8):
  for i in range(_n):v+=(-(_F[i]-_mean)-w_*w_*x-2*damp*w_*v)*_dt;x+=v*_dt;row[i]=x
 return row
_S={}
def late(t,lag):
 """About -0.1 to 0.1: how far something on a soft spring is behind the car. A longer lag swings slower and later."""
 key=round(lag,3)
 if key not in _S:
  row=_spring(.22/lag,.28);m=max(abs(a) for a in row);_S[key]=[a/m*.1 for a in row]
 return _S[key][int((t%P)/_dt)%_n]
def bump(t,a,b):return sin(pi*(t-a)/(b-a))**2 if a<t<b else 0
def body(t):
 t%=P;one=bump(t,UP1,DOWN2);two=bump(t,UP2,P);dip1=bump(t,0,UP1);dip2=bump(t,DOWN2,UP2)
 big=(t-UP2)/AIR2 if t>UP2 else 0
 return dict(z=height(t),up=max(one,two)**.5,pit=5*one-5*two*cos(pi*big)+2.0*dip1-1.6*dip2,rol=-8*one+6*two,yaw=-27+7*two,late=lambda lag:late(t,lag))
HITS=(-.045,DOWN2-.035)
if __name__=='__main__':print(P,AIR1,UP1,DOWN2,UP2,AIR2,'top',V2*V2/2/G_,[round(height(i/FPS),3) for i in range(N)])
