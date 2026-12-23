"""The shape the wheels touch, shared by the model and the driving test. Metres, cars drive along Y, crest at y=0."""
from math import *
HALF=7.0      # half length
DECK=3.5      # half width of the flat deck, also the inner face of the guides
SIDE=.58      # slope of the crash mats beside the deck, 30 degrees
STAND=.70     # height of the step the sneakers stand on
STAND_X,STAND_Y=5.2,3.3
# launch angle in degrees, crest radius, entry radius
SHAPES={'base':(26.,4.,9.),'springy':(30.,4.,8.)}
def curve(kind='base'):
 a,rc,re=SHAPES[kind];a=radians(a);ls=(HALF-(rc+re)*sin(a))/cos(a)
 assert ls>0,kind
 return a,rc,re,ls
def crest(kind='base'):
 a,rc,re,ls=curve(kind);return (re+rc)*(1-cos(a))+ls*sin(a)
def profile(y,kind='base'):
 "height of the deck's middle line"
 a,rc,re,ls=curve(kind);d=abs(y);h=crest(kind);c=rc*sin(a)
 if d>=HALF:return 0.
 if d<=c:return h-rc+sqrt(rc*rc-d*d)
 if d<=c+ls*cos(a):return h-rc*(1-cos(a))-(d-c)*tan(a)
 e=HALF-d;return re-sqrt(re*re-e*e)
def smax(a,b,k):
 h=max(k-abs(a-b),0)/k;return max(a,b)+h*h*k*.25
def height(x,y,kind='base'):
 "deck, mats at the four corners and the step under the sneakers, one surface without edges"
 p=profile(y,kind);o=abs(x)-DECK;k=.35
 q=-log(exp(-p/k*4)+exp(-(p-SIDE*o)/k*4))*k/4+k/4*log(2)*exp(-abs(o)*3) if o>-1.5 else p   # rounded shoulder
 s=min(STAND,STAND-(abs(x)-STAND_X)*1.0,STAND-(abs(y)-STAND_Y)*1.0)
 return max(0.,smax(q,s,.25) if s>-.3 else q)
# Guides: her sneaker in the middle, with a soft bumper flaring out from each end of it. Together a funnel, seen from above:
# a car always meets it at a flat angle, and the tips are far outside
TIP_X,TIP_Y,MID=5.5,5.5,1.0
def guide(n=8):
 "outline of the right-hand guide (+X), counter-clockwise and convex"
 a=atan2(TIP_X-DECK,TIP_Y-MID-1.0);R=4.;e=[]                     # straight flank, rounded into the sneaker's side
 t=R*tan(a/2);y1=MID+t
 for i in range(n+1):q=a*i/n;e.append((DECK+R*(1-cos(q)),MID+R*sin(q)))
 x,y=e[-1];e.append((TIP_X-.15,y+(TIP_X-.15-x)/tan(a)));e.append((TIP_X+.1,e[-1][1]-.1))
 return ([(x,-y) for x,y in e[::-1]][1:]+[(x,y) for x,y in e]+[(TIP_X+.1,-e[-1][1])])[::-1]
if __name__=='__main__':
 for k in SHAPES:print(k,'crest %.2f m, launch %.0f deg, launch point %.2f m before the crest'%(crest(k),SHAPES[k][0],SHAPES[k][1]*sin(radians(SHAPES[k][0]))),[round(profile(y/2,k),2) for y in range(15)])
