"""The finished colours of the ground: golden autumn meadows, wet moss in the shade, a jade lake floor with pale tide rings, blue-grey concrete.
python source/paint.py, after land.py. Writes work/paint.npz."""
import json,numpy as np
from math import *
from pathlib import Path
from scipy.ndimage import gaussian_filter,zoom
from scipy.spatial import cKDTree
import design as d
Z=np.load('work/map.npz')['z'].astype(float);plan=json.loads(Path('work/map.json').read_text());X0,X1,Y0,Y1=plan['extent'];Y,X=np.mgrid[Y0:Y1+1,X0:X1+1].astype(float);rng=np.random.default_rng(4)
def noise(size,seed):
 r=np.random.default_rng(seed);n=gaussian_filter(r.normal(size=Z.shape),size,mode='wrap');return n/n.std()
def ease(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
A,B_,C_,D_=noise(16,1),noise(6,2),noise(2.2,3),noise(.8,4);fine=.55*C_+.45*D_
gy,gx=np.gradient(gaussian_filter(Z,1.2));slope=np.hypot(gx,gy);shade=ease(-.05,.35,gx*-.35+gy*.75);hollow=ease(.2,2.2,gaussian_filter(Z,9)-Z);crest=ease(.2,1.8,Z-gaussian_filter(Z,9))
near=lambda q:cKDTree(np.asarray(q)[:,:2]).query(np.stack((X,Y),-1),workers=2)[0]
road=near(np.vstack(d.paths));arrive=near(d.arrival);lane=near(np.linspace((0,-62),(0,56),240));rad=np.hypot(X-d.OX,Y-d.OY);S=np.where(Y<d.OY+60,rad-d.RAD,-200.);down=S>0
C=np.zeros((*Z.shape,3));h=lambda c:np.array(list(bytes.fromhex(c)))/255.
def dye(c,w=1):C[:]+=np.clip(np.asarray(w,float),0,1)[...,None]*(h(c)-C)
# ---- Meadows: gold in the sun, emerald moss where it stays wet, rusty bracken in drifts
dye('d6b04a');dye('f0cf66',.85*ease(.0,1.2,crest+.4*A+.25*fine));dye('a9b04a',.55*ease(.1,1.4,-A+.3*fine));dye('3f9a57',.92*ease(.15,.75,.8*shade+.5*hollow+.18*A+.1*C_));dye('1f7f5a',.55*ease(.6,1.2,shade+.6*hollow+.15*fine))
dye('dd7a42',.75*ease(1.15,1.9,.8*C_+.7*B_+.3*A+.2*fine)*ease(.55,.2,slope));dye('a98a5a',.35*ease(1.2,2.,D_)*ease(.25,.5,slope))
# ---- The lake floor: algae, blue mud in the deep, pale mineral rings where the water stood, dark mussel beds
bed=ease(20.7,20.1,Z+.12*fine)*(~down)*(S<-40)
dye('4f9f7d',bed);dye('2f8a80',.8*bed*ease(-.4,1.,A+.3*fine));dye('7fb58a',.6*bed*ease(.3,1.3,crest+.3*B_));dye('5b8794',.8*bed*ease(13,4,Z+1.2*A));dye('3d6478',.55*bed*ease(9,3,Z+B_)*ease(-.2,1,hollow+.3*C_))
ripple=np.sin((Y+.3*X+5*A)*1.55);dye('3a7f78',.35*bed*ease(.2,.9,ripple)*ease(.3,.1,slope))
for k,L in enumerate(d.LEVELS[:4]):
 for off,w,a in ((-.25,.22,.95),(-.95,.12,.6),(-1.6,.1,.45)):dye('f0e7cb',a*np.exp(-((Z-L-off+.10*C_)/w)**2)*(~down)*(S<-52)*ease(-1.6,.2,B_+.8))
dye('3a5273',.6*bed*ease(1.9,2.5,C_+.5*B_+.3*D_)*ease(18.5,17.,Z))
# ---- Concrete under the panels, and the roads
wall=d.CREST-.5*np.maximum(0,-S-d.HALF)-.53*np.maximum(0,S-d.HALF);dam=ease(3.6,2.6,Z-wall+.35*C_*(abs(S)>14))*(abs(S)<80)*(wall>24.5);ang=np.degrees(np.arctan2(X-d.OX,d.OY-Y))
for g in d.gates:v=abs(np.radians(ang-g)*rad);dam=np.maximum(dam,(v<d.GATE_W/2+1)*(abs(S)<48)*ease(50,40,abs(S)+3*C_))
dye('a3b4bb',dam);dye('7f939c',.7*dam*ease(.1,1.2,B_+.4*C_));dye('5f9a45',.85*dam*ease(33,25,Z+1.5*A+.8*C_)*ease(-.6,.6,C_))
ruts=np.minimum(abs(road-1.3),abs(road+1.3))
dye('c9a268',ease(8.6,6.4,road+.5*C_));dye('eccb93',ease(6.7,5.,road+.45*C_));dye('c8a878',.55*ease(.75,.1,ruts+.12*C_));dye('f4ead0',.8*ease(.7,.1,abs(road-5.9+.35*C_))*bed)
o=np.minimum(arrive,lane);dye('c9a268',ease(8,6,o+.5*C_)*(road>6)*.8*(1-dam*.6));dye('dcb57c',ease(6,4,o+.5*C_)*(road>6)*(1-dam*.75));dye('eccb93',ease(23,17,np.hypot(X,Y)+1.2*C_))
tb=d.town_box;town=np.maximum(np.maximum(tb[0]-X,X-tb[1]),np.maximum(tb[2]-Y,Y-tb[3]));t=ease(3,-1,town+.8*C_)*(Z<18);dye('93a9a5',t);dye('c9c3a2',.7*t*ease(0,1.2,B_+.5*C_));dye('5f8f7a',.6*t*ease(.4,1.4,-B_+.4*D_))
for x,y,R in d.rounds:                                                    # every hump wears an orange and cream ring, so you see it coming
 q=np.hypot(X-x,Y-y)/R;t=np.arctan2(Y-y,X-x);w=ease(.80,.72,q)*ease(.42,.50,q);dye('ff8a3c',w*(np.sin(t*8)>0));dye('fff1d8',w*(np.sin(t*8)<=0));dye('e6c98a',.8*ease(.42,.34,q))
bar=ease(1.2,.2,abs(Z-20.9)+.4*abs(C_))*(Y>150)*(Y<222)*(X>-82)*(X<-30);dye('f3e2b0',.85*bar)                      # the sandbar
x,y,r,*_=d.plug;q=np.hypot(X-x,Y-y);dye('a3b4bb',ease(r+5,r+3.5,q));dye('24465a',ease(r,4,q));dye('ff5aa8',ease(2.,1.2,abs(q-r-2)))
C*=(1+.045*fine)[...,None];np.savez('work/paint.npz',rgb=np.clip(C,0,1).astype('f'))
if __name__=='__main__':
 sun=np.array([.55,-.35,.62]);sun/=np.linalg.norm(sun);G=np.gradient(Z);N=np.stack([-G[1],-G[0],np.ones_like(Z)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);from PIL import Image
 Image.fromarray((np.clip(C*(.45+.75*np.clip(N@sun,0,1))[...,None],0,1)[::-1]*255).astype('u1')).save('work/paint.png')
