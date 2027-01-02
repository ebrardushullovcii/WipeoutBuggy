# Beach pictures: blender -b -P shots.py -- hero,searchlight,lookout,moods [percent] [samples] [folder]
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:]
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.environ['PCT']=A[1] if len(A)>1 else '40';os.environ['SPP']=A[2] if len(A)>2 else '16';os.environ['OUT']=A[3] if len(A)>3 else 'work'
ONE=A[0].split(',')
if len(ONE)>1:
 import subprocess,bpy
 for n in ONE:print('RESULT',n,subprocess.run([bpy.app.binary_path,'-b','--factory-startup','-noaudio','-t','6','--python-exit-code','1','-P','shots.py','--',n,*A[1:]],stdout=open(f'work/shot-{n}.log','w'),stderr=subprocess.STDOUT).returncode,flush=True)
 sys.exit()
from kit import *
import tiers,moves,towers
bpy.ops.wm.read_factory_settings(use_empty=True);exec(open('stage.py',encoding='utf8').read())
def tower(mix,x=0,y=0,yaw=0,pose='rest',**k):return towers.tower(s.collection,mix,Matrix.Translation((x,y,0))@Matrix.Rotation(radians(yaw),4,'Z'),pose,**k)
def label(t,x,y,size=2.3):
 c=bpy.data.curves.new('Number','FONT');c.body=t;c.font=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','screens','fonts','ArchivoBlack-Regular.ttf'),check_existing=True);c.size=size;c.extrude=.12;c.bevel_depth=.05;c.align_x='CENTER';o=B.new('Number',c);s.collection.objects.link(o);o.location=(x,y,.04);o.rotation_euler=(radians(80),0,0);c.materials.append(bpy.data.materials.get('Navy') or bpy.data.materials[col('Navy','203648')])
W_=ONE[0]
if W_=='hero':
 bloom();beach();lights();backdrop();palm(-14.6,4.93,10.34,2.74);palm(14.6,4.93,8.169,-1.771);rocks(-14.5);rocks(14.6)
 root.location=(-6.9,-4.4,0);root.rotation_euler.z=radians(24);tower((0,0),target=(-9.5,-17,3.2),pose='watching')
 s.view_settings.exposure=-.62;shoot('hero',(-11.2,-27.5,2.6),(-1.2,-.3,8.45),31.5)
if W_ in('searchlight','lookout'):
 S_=W_=='searchlight';gap=13.6 if S_ else 14.6;bloom();beach(26,85,500,(42,-20,8),200,60);backdrop(120,60,(9,1,8),100,22,(5,1,5));lights((.70,-.34,.5),((-16,-26,26),4200,14),((10,16,26),7000,12))
 for i in range(6):
  x=(i-2.5)*gap;t=i+1;tower((t,0) if S_ else (0,t),x,0,-x*.32-(5 if S_ else 3),'burning' if S_ and t in(3,) else 'rest',turn={'L6_Moons':(0,0,38)});label(str(t),x*.93,-7.8)
 root.location=(-2.0*gap,-5.2,0);root.rotation_euler.z=radians(26)
 for x,y,h,l in((-49,16,13,3),(49,17,12,-3),(-20,24,9,1.5),(24,25,9,-1.5)):palm(x,y,h,l)
 s.render.resolution_x=2000;s.render.resolution_y=720;s.view_settings.exposure=-.78;shoot('path-'+W_,(0,-110,7),(0,0,11.3),36*110/(6*gap+2.5),False,0)
if W_=='moods':
 bloom();beach(20,60,300,(24,-16,8),160,50);backdrop(100,60,(9,1,8),84,20,(5,1,5));lights((.70,-.34,.5),((-10,-22,26),3600,12),((10,16,26),6000,12))
 for i,p in enumerate(('rest','unimpressed','saw_that','watching','burning','knocked_out')):tower((0,0),(i-2.5)*8.3,0,-(i-2.5)*4.5,p)
 s.render.resolution_x=2000;s.render.resolution_y=700;s.view_settings.exposure=-.78;shoot('moods',(0,-62,15.5),(0,0,14.0),43.5,False,0)
