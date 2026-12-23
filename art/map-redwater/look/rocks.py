"""Layered red rock: boulders, ledges, balanced rocks and the big buttes on the horizon. The same layers as in ground.py."""
from brush import *
from ground import LAYERS
def stack(b,rings,n,seed,x=0,y=0,z=0,lean=(0,0),oval=1.,start=0,turn=0.,rough=.1):
 """Slabs on top of each other. rings: (radius, thickness) from the bottom up. Each slab has a chamfered top and bottom edge and a dark joint below."""
 r=Random(seed);wob=[1+r.uniform(-rough,rough) for _ in range(n)];ang=[tau*(i+r.uniform(-.24,.24))/n+turn for i in range(n)];h=z;H=sum(t for _,t in rings)
 for k,(rad,t) in enumerate(rings):
  c=mix(LAYERS[(start+k)%len(LAYERS)][1],'d8683f',.3);w=[q*(1+r.uniform(-.045,.045)) for q in wob];e=min(.28*t,.09*rad+.05);nxt=rings[k+1][0] if k+1<len(rings) else rad*.72
  rows=[(rad*.965-e,0.),(rad,e),(rad*(.985),t-e),(rad*.985-e*1.25,t)];pts=[]
  for a,u in rows:
   f=(h+u-z)/H
   for i in range(n):pts.append((x+lean[0]*f+cos(ang[i])*a*w[i],y+lean[1]*f+sin(ang[i])*a*w[i]*oval,h+u+(r.uniform(-.04,.04)*t if 0<u<t else 0)))
  low,hi=mix(c,'4f1f33',.42),mix(c,'ffe2ae',.4);F=[];C=[]
  for m,col in enumerate((low,c,hi)):
   for i in range(n):
    j=(i+1)%n;F.append([m*n+i,m*n+j,m*n+n+j,m*n+n+i]);C.append(rgb(col)*(1+r.uniform(-.05,.05)) if m==1 else col)
  F+=[list(range(3*n,4*n)),list(range(n))[::-1]];C+=[mix(c,'ffd79c',.55),low];b.add(pts,F,C,False,None,.02);h+=t
 return h
def boulders(k):
 b=Batch(k);r=Random(40+k)
 for i,(x,y,s) in enumerate([[(0,0,2.),(2.7,.9,1.25),(-1.9,1.6,.9)],[(0,0,2.5),(-2.8,-.7,1.35)],[(0,0,1.7),(2.2,-1,1.5),(.9,2.1,1.),(-1.8,-.9,.75)]][k]):
  m=5 if s>1.6 else 3;stack(b,[(s*q,s*1.5/m*(1+r.uniform(-.3,.3))) for q in ([1,1.07,1.02,.88,.64] if m==5 else [1,1.04,.76])],9 if s>1 else 7,r.random(),x,y,-.5,(r.uniform(-.2,.2)*s,r.uniform(-.2,.2)*s),r.uniform(.78,1),r.randrange(9),r.random()*6)
 b.shade(-.5,1.6,.74);return b
def hoodoo(k):
 """A balanced rock: a slim neck under a heavy hat."""
 b=Batch(k);P=[[(3.1,1.),(2.6,1.2),(2.2,.6),(1.95,1.5),(1.6,1.3),(1.45,.5),(1.7,.7),(2.9,1.1),(3.2,1.2),(2.5,.8)],[(2.5,1.2),(2.2,.9),(1.7,1.6),(1.35,1.3),(1.2,.6),(1.95,.9),(2.3,1.),(1.6,.7)],[(3.6,1.3),(3.3,.8),(2.5,1.7),(2.1,.5),(2.,1.8),(1.6,1.6),(1.5,.5),(2.4,.9),(3.5,1.),(3.7,1.5),(2.9,.6),(1.4,.9)]][k]
 h=stack(b,P,11,70+k,0,0,-1.,((.7,.3),(-.5,.4),(.4,-.8))[k],.9,k*3)
 if k==2:stack(b,[(1.5,.7),(1.35,.8),(.9,.5)],9,5,3.7,-1.,-.6,(0,0),.9,4)
 b.shade(-1,2.5,.7);return b
def ledge(k):
 """A low broken wall of slabs to set against a slope or a house."""
 b=Batch(k);r=Random(90+k)
 for i in range((4,3)[k]):s=(1.9,2.3)[k]*r.uniform(.8,1.15);stack(b,[(s*1.1,.7),(s*1.15,.5),(s*.95,.8),(s*.7,.5)][:4-(i%2)],8,r.random(),(i-1.3)*2.9,r.uniform(-.7,.7),-.5,(0,0),.72,(2,2,3,2)[i],r.random())
 b.shade(-.5,1.2,.76);return b
def butte(k):
 """The horizon: sheer towers with fluted walls on a skirt of rubble, faded by the haze. Only to look at."""
 b=Batch(k);r=Random(k+3);W=(40,27,17)[k];H=(62,78,92)[k];n=40;oval=(.62,.8,.95)[k];haze='f0b090'
 flute=[1+.075*sin(i*tau*(9,7,5)[k]/n+k)+.05*sin(i*tau*(4,3,2)[k]/n+2*k)+r.uniform(-.025,.025) for i in range(n)]
 rows=[(1.9,-.1,'d9704a'),(1.55,.06,'e07c50'),(1.22,.2,'d2633f'),(1.05,.3,'c4553a'),(1.03,.31,'eaa06c'),(1.02,.37,'eaa06c'),(.99,.38,'c9573b'),(.97,.6,'d3633f'),(.965,.61,'9c4040'),(.955,.65,'9c4040'),(.94,.66,'dd7348'),(.92,.86,'e58352'),(.95,.87,'f3b87e'),(.94,.94,'f3b87e'),(.86,.95,'d9704a'),(.8,1.,'e58a58')]
 P=[(cos(tau*i/n)*W*q*(1+(flute[i]-1)*(1 if j>2 else .4)),sin(tau*i/n)*W*q*oval*(1+(flute[i]-1)*(1 if j>2 else .4)),H*u+(H*.012*sin(i*1.7+j) if j not in (0,15) else 0)) for j,(q,u,_) in enumerate(rows) for i in range(n)];F=[];C=[]
 for j in range(len(rows)-1):
  for i in range(n):m=(i+1)%n;F.append([j*n+i,j*n+m,j*n+n+m,j*n+n+i]);C.append(mix(rows[j+1][2],haze,.42-.12*(rows[j][1]>.3))*(.93+.1*(flute[i]>1)))
 F.append(list(range((len(rows)-1)*n,len(rows)*n)));C.append(mix('f3b87e',haze,.35));b.add(P,F,C,False,None,.02);return b
def make(stone):
 out={}
 for name,f,n in (('Red rock • boulders',boulders,3),('Red rock • balanced',hoodoo,3),('Red rock • ledge',ledge,2),('Red butte',butte,3)):
  for k in range(n):q='%s %d'%(name,k);out[q]=f(k).save(q,stone)
 return out
