"""The railing on the aqueduct and along the landing before it. It shows where the invisible walls of data/map_guards.csv stop a car, so it stands exactly in them:
each wall begins at its line and is 80 cm deep, and all of the railing is inside. check.py compares the two. It has no collision of its own."""
from drain_kit import *
# The front of the walls, from the landing to the far end. The wall lies behind it, seen from the road
LINES={1:((766.5,77.3),(773.4,119.3),(848.4,197.0)),-1:((717.6,124.5),(759.3,132.9),(834.3,210.6))}
BACK,TOP,LOW=.22,1.16,.58                                                 # middle of the tubes behind the line, and their heights above the ground
SIGNS={1:('HOLD THE RAIL','IT IS HOLDING YOU'),-1:('NO DIVING','DEEP END: 18 METRES')}
_s=np.arange(840,1020,.25);_x,_y,_t=R.line(_s)
def foot(x,y):
 """Height of the road's own surface under a place."""
 i=int(np.argmin((_x-x)**2+(_y-y)**2));return float(R.surface(_s[i],(x-_x[i])*sin(_t[i])-(y-_y[i])*cos(_t[i])))
def run(side,back,step=4.5):
 """Places along one side, `back` metres behind the line: [(point, direction, number of the wall)]. The corner in the middle is always one of them."""
 a,b,c=(V((*q,0)) for q in LINES[side]);d=[(b-a).normalized(),(c-b).normalized()];n=[side*q.cross(Z) for q in d];m=(n[0]+n[1])/(1+n[0].dot(n[1]));out=[];a,c=a+d[0]*.3,c-d[1]*.3      # m: where the two lines meet, moved back. The posts at the ends are 30 cm thick on each side
 for j,(p,q) in enumerate(((a+n[0]*back,b+m*back),(b+m*back,c+n[1]*back))):
  k=round((q-p).length/step)
  for i in range(j,k+1):w=p.lerp(q,i/k);w.z=foot(w.x,w.y);out.append((w,d[j],j))
 return out
def turned(p,d):return Matrix.Translation(p)@rot('Z',degrees(atan2(d.y,d.x)))
@piece('Aqueduct • railing')
def railing():
 b=Batch(431)
 for s in (1,-1):
  P=run(s,BACK);Q=run(s,BACK+.22);n=len(P)
  for h,r,cols in ((TOP,.17,(CORAL,CREAM)),(LOW,.12,(SEA,SEA))):b.tube([p+Z*h for p,_,_ in P],r,8,[cols[i%2] for i in range(n-1)],None,True,True)      # a thick tube in the colours of the buoys, and a thin one under it
  for i,((p,d,j),(q,_,_)) in enumerate(zip(P,Q)):
   M=turned(q,d)
   if i in (0,n-1):b.lathe([(.3,-.7),(.3,.25),(.22,.3),(.22,1.42),(.3,1.47),(.3,1.62),(.02,1.8)],10,[NAVY,NAVY,CREAM,GOLD,GOLD,GOLD],M)
   else:b.box((0,0,.32),(.24,.24,2.04),NAVY,M,.04);b.box((0,0,1.36),(.3,.3,.12),GOLD,M,.03)
   if j and i%4==2:ring(b,turned(p+Z*.84,d)@rot('X',90),.36,.10)
 return {'paint':b}
def board(s):
 """The rules of the pool, on the landing. Each board is a piece of its own: letters in a piece 140 m long are the first thing a lighter version of it loses."""
 def f():
  b=Batch(432);Q=[q for q in run(s,BACK+.22) if not q[2]];q,d,_=Q[len(Q)//3];M=face(q+Z*2.65,Z.cross(-s*d.cross(Z)),Z)
  for u in (-2.2,2.2):b.box((u,-1.2,-.06),(.2,2.6,.12),NAVY,M,.03)
  T=panel(b,M,7.,2.1,.14,NAVY,GOLD,.12);words(b,flat(T),SIGNS[s][0],6.3,.98,'fff6e2',0,.3,.03,tol=.02);words(b,flat(T),SIGNS[s][1],6.1,.46,YELLOW,0,-.6,.03,tol=.02)
  return {'paint':b}
 return f
for s in (1,-1):piece('Aqueduct • railing board %s'%('right' if s>0 else 'left'))(board(s))
def ring(b,M,R_,r):b.torus(R_,r,16,7,[CORAL,CORAL,CREAM,CREAM]*4,M)
