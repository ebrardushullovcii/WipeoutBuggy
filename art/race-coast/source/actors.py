# Use the same mesh evaluation and original pose as Sunbreak Cay.
exec('def loadasset'+part('finish.py','def loadasset','for o in loadasset'))
exec('with bpy.data.libraries.load(os.path.abspath(\'../hero'+part('finish.py',"with bpy.data.libraries.load(os.path.abspath('../hero",'def chase'))
exec(read('crowd.py').split('kids=')[0])
kids=poses('surfer',[1,5,13]);boss=poses('tower-breaker',[1,12])
s.frame_set(1)
def buggy(tag,d,u=0,p=None,pitch=None,roll=None,turn=0):
 o=obj('Nana • '+tag,None,actor,at(d,u,.025) if p is None else p)
 o.instance_type='COLLECTION';o.instance_collection=car
 orient(o,d,-slope(d) if pitch is None else pitch,bank(d) if roll is None else roll,pi+turn)
 return o.location.copy()
def rider(d,u,big=False,p=None,rot=0,lean=0,tilt=0):
 meshes=pick(boss if big else kids)
 for me in meshes:
  o=obj('Rival • breaker' if big else 'Rival • surfer',me,actor,at(d,u,.018) if p is None else p)
  orient(o,d,-slope(d)+tilt,bank(d)+lean,pi+rot)
for j in range(7):rider(-3-j//2*7,[-3.5,3.5][j%2],j in [1,4],rot=rand(-.18,.23))
startcar=buggy('gate',-24,3.5)
# At 24 m/s, daydreaming just after the crest
def flight(l,u):
 return at(382,u)+fwd(382)*l+Z*(.323*l-4.905*(1+.323**2)*l*l/24**2)
air=buggy('Glass Falls',399,0,flight(17,0),-.118,.103,-.119)
rider(395,3,True,flight(12.3,2.37),-.52,-.42,-.27)
rider(389,-2.62,False,flight(6.5,-3.5),.17,.34,-.33)
rider(419,-4.4);rider(423,1.4,True)
pier=buggy('the fork',126,0,V(short(0,38,0))+Z*.04,0,0,0)
orient(data.objects['Nana • the fork'],88,0,0,pi)
for d,u in [(122,2),(132,-4),(147,2),(155,-2.5),(168,-1)]:rider(d,u,d==132)
rider(88,-1,False,V(short(0,59,-.51))+Z*.03)
crash=buggy('close call',1475.3,2.14,turn=.22)
for d,u,big,roll,lift in [(1467,1,True,-.36,.08),(1470,-4,False,.85,1.3),(1471,.44,False,-.65,.75),(1472,-2.77,True,.08,0),(1461,3,False,.32,0),(1463,-2,False,-.2,0)]:
 rider(d,u,big,at(d,u,lift),rand(-.4,.4),roll,-.26 if lift else 0)
endcar=buggy('Redwater',L-35,-2.82,turn=-.071)
rider(L-30,3,True);rider(L-19,-4.6);rider(L-23,1.52)
# Hand-placed spray and debris for the staged shots only.
b=Batch()
for i in range(172):
 pos=at(1470+rand(-2.86,3.81),rand(-6.4,6.4),rand(.16,4.86))
 b.box(pos,(rand(.024,.15),rand(.074,.66),.056),pick(timbers+[milk,butter]),Euler([rand(-3,3) for _ in range(3)]).to_matrix())
b.save('Stunt • splinters',wood,actor)
for d,u in [(1475.3,2.14),(L-35,-2.82)]:
 b=Batch()
 for i in range(285):
  t=rand(1.15,6.68);r=rand(.009,.053)
  q=at(d-t,u+pick([-1,1])*(1.03+rand(-.28,.37)*t),rand(.03,.18*t))
  b.ball(q,(r*1.61,r,r),pick(['f9ae49','ffce68','cf5d2b','ffdd98']),5,3)
 b.save('Stunt • sand',soil,actor)
