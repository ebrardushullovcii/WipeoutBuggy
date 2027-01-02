"""Finished pictures on the beach. blender -b --factory-startup -P shots.py -- hero|superstar|stuntman|moves|distance [width] [samples]
Borrows the beach, palms and light of the lightning tower's stage, so all towers stand in the same place."""
import sys,os,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));A_=sys.argv[sys.argv.index('--')+1:];NAME=A_[0];WID=int(A_[1]) if len(A_)>1 else 800;SPP=int(A_[2]) if len(A_)>2 else 16
import stage as st,moves
from kit import *
OUT=st.HERE+('/../renders/' if WID>=1600 else '/../work/')
t=open(ART_:=st.ART+'/lightning-tower/source/stage.py').read();ART=st.ART
t=t[t.index('with bpy.data.libraries.load(ART+'):t.index('def tower(')];a=t.index("p=bpy.context.preferences");b=t.index("s.cycles.device='GPU'");t=t[:a]+t[b:].split('\n',1)[1]
exec(compile(t,'beach','exec'));g=st.model();st.gpu(s,SPP);random.seed(43)
def num(x,y,txt,size=2.3):
 c=bpy.data.curves.new('n','FONT');c.body=txt;c.font=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','screens','fonts','ArchivoBlack-Regular.ttf'),check_existing=True);c.size=size;c.extrude=.12;c.bevel_depth=.05;c.align_x='CENTER';o=bpy.data.objects.new('n',c);s.collection.objects.link(o);o.location=(x,y,.04);o.rotation_euler=(radians(80),0,0);c.materials.append(bpy.data.materials.get('Navy') or bpy.data.materials[col('Navy','203648')])
def cam(name,loc,tgt,lens,h,follow=False):
 if follow:stage.rotation_euler.z=atan2(loc[0],-loc[1])
 st.shoot(OUT+name+'.png',loc,tgt,lens,(WID,int(WID*h)),s)
root.location=(0,-400,0)
def wide():
 ribbon('Strand2',[((x,-170,-.013),(x,-59.5,-.013)) for x in range(-80,81,4)],sand,stage);lights((.80,-.34,.62),((-22,-34,32),5200,16),((14,18,30),5200,12));s.view_settings.exposure=-.36
def car(x,y,a):root.location=(x,y,0);root.rotation_euler.z=radians(a)
if NAME=='hero':
 bloom();beach();lights();backdrop();palm(-14.5,6.4,10.34,2.74);palm(15,6.0,8.2,-1.8);rocks(-14.5,7);rocks(15,6.5)
 p,sh,hi=moves.pose(g,'Wave',.62);p['BP_Eye_L']=p['BP_Eye_L'];st.tower(g,0,0,(0,0,0),-6,p,sh,hi);car(-7.0,-4.6,22)
 cam('hero',(-11.5,-25,2.6),(-.9,-.3,6.55),36,.625,True)
if NAME in('superstar','stuntman'):
 gap=16.6;bloom();beach(26,95,500,(44,-22,8),200,70);backdrop(150,75,(13,1,9),125,28,(7,1,6));wide()
 clip=[('Wave',.62),('Idle',.2),('Wave',.2),('Idle',3.9),('Wave',.62),('Trophy',.3)] if NAME=='superstar' else [('Punch',.2),('Wave',.62),('Topple',2.45),('Topple',2.62),('Idle',3.9),('BlastLaunch',.95)]
 for i in range(6):
  x=(i-2.5)*gap;a,q=(i+1,0) if NAME=='superstar' else(0,i+1);c,tt=clip[i];p,sh,hi=moves.pose(g,c,tt,90 if i%2 else -90,q>=3);st.tower(g,a,q,(x,0,0),-x*.30,p,sh,hi);num(x*.90,-14.5,str(i+1),2.8)
 car(-1.5*gap-8.6,-10.5,30)
 for x,y,h,l in((-60,20,15,3),(60,21,14,-3),(-26,30,11,1.5),(25,32,11,-1.5)):palm(x,y,h,l)
 cam('path-'+NAME,(0,-150,7.5),(0,0,12.6 if NAME=='superstar' else 11.4),50.5,.375 if NAME=='superstar' else .35)
if NAME=='moves':
 bloom();beach(26,95,500,(44,-22,8),200,70);backdrop(150,75,(13,1,9),125,28,(7,1,6));wide()
 L=[(0,0,'Wave',.2,0),(0,0,'Throw',.62,0),(0,0,'Sweat',.12,0),(0,0,'KnockedOut',3.1,0),(0,0,'Topple',.62,-90),(0,3,'Topple',1.3,90)]
 for i,(a,q,c,tt,ph) in enumerate(L):
  x=(i-2.5)*16.6;p,sh,hi=moves.pose(g,c,tt,ph,q>=3);st.tower(g,a,q,(x+(3 if c=='Topple' and ph<0 else -7 if ph>0 else 0),0,0),-x*.2,p,sh,hi)
  if c=='Throw':
   W={};m=Matrix.Translation((x,0,0))@Matrix.Rotation(radians(-x*.2),4,'Z')@p['BP_Body']@p['BP_Upper_R']@p['BP_Fore_R']@p['BP_Hand_R'];o=bpy.data.objects.new('tom',g['P']['X_Tomato'].data);s.collection.objects.link(o);o.location=m@V((0,-.75,-1.3));o.scale=(1.6,)*3
 cam('moves',(1.5,-150,7),(1.5,0,7.6),49.5,.26)
if NAME=='distance':                                                  # full, lighter, lightest at the distances they are for
 import json
 bloom();beach(26,95,500,(44,-22,8),200,70);backdrop(150,75,(13,1,9),125,28,(7,1,6));wide()
 for i,k in enumerate(('','-lod1','-lod2')):
  if k:
   with bpy.data.libraries.load(D+'/decoy-tower%s.blend'%k) as(x,y):y.objects=x.objects
   P2={o.name.split('.')[0]:o for o in y.objects}
   for n,o in P2.items():g['P'][n]=o
  for j,(a,q) in enumerate(((0,0),(6,2))):st.tower(g,a,q,((i-1)*18+(j-.5)*56,0,0),0)
 cam('distance',(0,-170,9),(0,0,12),53,.28)
