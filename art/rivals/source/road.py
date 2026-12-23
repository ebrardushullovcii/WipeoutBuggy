import numpy as np
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('../map-coast/map-coast.blend'))
sc=bpy.context.scene;sc.cycles.device='CPU'
sc.world.mist_settings.start=12;sc.world.mist_settings.depth=269
actor=next(c for c in bpy.data.collections if c.name.startswith('08 |'))
actor.hide_render=True
car=bpy.data.objects['05 • bridge'].copy();sc.collection.objects.link(car);car.hide_render=False
sc.camera=bpy.data.objects['drive-road']
H=np.load('../map-coast/work/elevation.npy')
def height(x,y):
 if -13.51<x<16.51 and abs(y+22)<5:return 12.056
 i,j=2*(x+108),2*(y+108);u,v=int(i),int(j)
 return sum(H[v+n,u+m]*abs(1-m-i+u)*abs(1-n-j+v) for n in (0,1) for m in (0,1))+.013
def place(k,j,x,y,t,frame=1,dz=0,rz=0,rx=0):
 c=add(k,j,(0,0,0),0,frame)[0] if k>=0 else car
 w=[.441,.81,1.15,1][k];l=[.82,.75,.93,1.04][k];ct,st=cos(t),sin(t)
 def h(u,v):return height(x+u*ct-v*st,y+u*st+v*ct)
 a,b,e,f=[h(u,v) for u in [-l,l] for v in [-w,w]]
 c.location=(x,y,(a+b+e+f)*.25+dz)
 c.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(atan((a+b-e-f)/(4*l))+rx,3,'X')@Matrix.Rotation(atan((a+e-b-f)/(4*w))+rz,3,'Y')).to_euler()
 return c
if view=='behind':
 place(-1,0,-18.06,-24.32,.381)
 for i,p in enumerate([(2,0,-13.76,-20.17,.254),(0,0,-12.58,-24.82,.2),(1,0,-9.863,-22.34,-.036),(0,1,-6.94,-19.106,.08),(2,1,-4.421,-24.04,-.018),(0,2,-1.84,-21.447,.126),(1,1,1.804,-19.95,.041)]):
  place(*p,frame=7*i+1)
 shoot(view,(-25.726,-26.867,15.71),(-10.16,-21.956,12.547),26,0)
else:
 place(-1,0,-4.946,-22.3,pi+.125)
 place(2,0,-4.49,-19.418,pi+.271,15,0,.019)
 place(0,0,-5.82,-24.591,pi-.141,7,.254,.249,.094)
 place(1,0,-1.09,-23.536,pi-.261,4)
 place(0,1,.181,-20.34,pi+.18,22)
 place(2,1,2.636,-21.971,pi-.111,27)
 place(0,2,5.48,-24.744,pi+.162,31)
 place(1,1,6.438,-19.452,pi-.143,15)
 if os.path.exists('source/foam.py'):exec(open('source/foam.py').read())
 shoot(view,(-12.047,-24.655,15.085),(-3.861,-22.042,13.38),29,6)
