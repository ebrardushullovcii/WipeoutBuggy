# VIEWS=hero PCT=100 SPP=64 OUT=renders blender -b -t 4 -P shoot.py      one view per run keeps memory low
import os,sys
exec(open(os.path.dirname(os.path.abspath(__file__))+'/build.py').read())
exec(open(SRC+'/stage.py').read())
VIEW=os.getenv('VIEWS','hero')
def look(yaw):gog.rotation_euler.z=radians(yaw)
if VIEW=='hero':
 show(0);look(-9);baylights()
 CAMS+=[(-27,-84,8,0,22),(-27,-84,42,0,14)];plant(1500,(-10,-55,75))
 cannon(28.5,-14,-24,3,-4);buggy(5.2,-37,-24,.02)
 camera((-24,-80,5.6),(6.6,0,13.8),45)
if VIEW=='garage':
 show(0);baylights(k=1.3);CAMS+=[(0,-40,0,0,16)];plant(900,(0,-40,60))
 for (t,u,f,w),s in zip(ARMS,(-1,1)):u.rotation_euler.y=radians(-s*6);f.rotation_euler.y=radians(-s*84);w.rotation_euler.y=radians(-s*30)
 for e in [o for o in OBJ if o.name.startswith('HT_S0_Eye')]:e.rotation_euler.x=radians(17)
 buggy(.1,-19.6,178,.03,1.2,0)
 camera((1.7,-30.6,4.7),(.15,-12,7.05),17.5)
if VIEW=='damage':
 for k,(x,y) in enumerate(((-62,0),(-23,0),(17.5,0),(61,0))):clone(k,V((x,y,0)));baylights(x,y,.7)
 hide_master();CAMS+=[(0,-150,0,0,70)];plant(1800,(0,-20,130))
 S.world.mist_settings.start=190;[buggy(x,-33,a,.02) for x,a in((-42,25),(-2,-30))];camera((3.4,-172,29),(3.5,0,17),35.8)
if VIEW=='top':
 show(0);look(0);baylights();CAMS+=[(0,0,1,0,30),(27,-21,16,-60,11)];plant(1300,(0,0,60));cannon(26.5,-19,-35,2,0);buggy(-.6,-26.5,176)
 camera((8,-52,74),(4.3,-2.6,5),33.5)
if VIEW=='attack':exec(open(SRC+'/attack.py').read())
if VIEW.startswith('state'):
 k=int(VIEW[-1]);show(k);baylights();CAMS+=[(-22,-70,0,0,24)];plant(1200,(-10,-45,70));camera((-22,-66,11),(0,0,12.8),37)
if VIEW=='bay':
 show(0);baylights(k=1.2);buggy(0,-.1,180,.09)
 for (t,u,f,w),s in zip(ARMS,(-1,1)):t.rotation_euler.z=radians(s*(24 if s<0 else 30));u.rotation_euler.y=radians(-s*38);f.rotation_euler.y=radians(-s*88);w.rotation_euler.y=radians(-s*25)
 camera((-3.5,-8.6,3.5),(.5,1.6,2.0),20)
if VIEW=='back':
 show(1);baylights();CAMS+=[(42,60,0,0,24)];plant(1200,(20,40,70));camera((42,56,13),(0,0,13),37)
render(VIEW)
