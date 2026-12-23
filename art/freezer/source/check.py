"""Clearance sweep of every moving part. blender -b -P check.py -- [part 0..3 of the job list]"""
import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
JOB=[a for a in sys.argv[sys.argv.index('--')+1:]] if '--' in sys.argv else []
exec(open('build.py',encoding='utf8').read())
import mathutils.bvhtree as bv
from collections import Counter
from functools import lru_cache
N={o.name:o for k in parts for o in parts[k]}
@lru_cache(None)
def geo(o):return [o.matrix_world@p.co for p in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons]
def tree(o,rot=None):
 v,f=geo(o);return bv.BVHTree.FromPolygons(v if rot is None else [rot@p for p in v],f)
def spin(p,d,a):return Matrix.Translation(p)@Matrix.Rotation(radians(a),4,d)@Matrix.Translation(-p)
def check(name,moving,static,rots,beyond=0):
 'moving/static are name lists. rots: (label, matrix)'
 st={o:tree(N[o]) for o in static};hits={}
 for lab,rot in rots:
  for o in moving:
   tr=tree(N[o],rot)
   for m,t in st.items():
    k=t.overlap(tr)
    if beyond:v,f=geo(N[m]);k=[a for a in k if abs(sum(v[i].x for i in f[a[0]])/len(f[a[0]]))>beyond]
    k=len(k)
    if k:hits.setdefault((o,m),[]).append((lab,k))
 print('CHECK',name,'clear' if not hits else '')
 for (o,m),l in hits.items():print('   ',o,'x',m,'%d poses, max %d faces, at'%(len(l),max(k for _,k in l)),[a for a,_ in l][:12])
 sys.stdout.flush()
yaw=lambda st=15:[(a,spin(O,Z,a)) for a in range(0,360,st)]
low=['B1_Shroud-1','B1_Shroud1','B1_Rotor-1','B1_Rotor1','B2_RoadIcer','B2_Rink','E2_FrozenHourglass']
def j0():
 pitch=[(a,spin(H,X,a)) for a in range(-10,31,5)]
 check('pitch: base bill',['Bill_ChillJet'],['Core_Penguin_Yaw','E1_Spyglass'],pitch)
 check('pitch: ray cannon',['E3_RayCannon'],['Core_Penguin_Yaw','E1_Spyglass','E3_Reactor','E4_DoubleDamage'],pitch)
 check('pitch: lance',['E6_ZeroLance','E6_BeamCage','E6_Crosshair'],['Core_Penguin_Yaw','E1_Spyglass','E4_DoubleDamage'],pitch)
 check('reactor core',['E3_Core_Spin'],['E3_Reactor','E5_IceBombs','Cap_Beanie','Core_Penguin_Yaw'],[(a,spin(J3,Z,a)) for a in range(0,360,10)])
 check('throw',['B3_Flipper_Heave','Load_Snowball'],['Core_Penguin_Yaw','Cap_Beanie','E1_Spyglass','Bill_ChillJet'],[(a,spin(SH,X,a)) for a in range(-35,14,4)],2.75) # the shoulder hubs turn inside the scarf on purpose
def j1():
 py=[((a,k),spin(O,Z,a)@spin(H,X,k)) for a in range(0,360,20) for k in [-10,10,30]]
 check('guns over the base',['E3_RayCannon','E6_ZeroLance','Bill_ChillJet'],['Core_Icebox','B1_Shroud-1','B1_Shroud1','B2_RoadIcer','B2_Rink'],py)
def j2():
 check('yaw: head kit over base kit',['B3_Flipper_Heave','E3_Reactor','E4_DoubleDamage','E1_Spyglass','E6_Dynamo'],['Core_Icebox']+low,yaw())
 check('yaw: arms, scarf, bill over snowball rack',['B3_Flipper_Heave','Core_Penguin_Yaw','Bill_ChillJet'],['B3_Magazine'],yaw())
 check('storm',['B5_Whiteout_Spin'],low+['Core_Icebox','B4_RoadBlock','B3_Magazine'],yaw(10))
 check('storm vs head kit',['B5_Whiteout_Spin'],['Core_Penguin_Yaw','B3_Flipper_Heave','E1_Spyglass'],yaw(10))
def j3():
 check('fans',['B1_Rotor-1'],['B1_Shroud-1','Core_Icebox','E2_FrozenHourglass'],[(a,spin(N['B1_Rotor-1'].location,(F-X*.41).normalized(),a)) for a in range(0,60,6)])
 check('fans R',['B1_Rotor1'],['B1_Shroud1','Core_Icebox','E2_FrozenHourglass'],[(a,spin(N['B1_Rotor1'].location,(F+X*.41).normalized(),a)) for a in range(0,60,6)])
 check('globe',['B6_IceAge_Globe'],['B6_ShoulderSnowmen','B6_GlacierCrown'],[(a,spin(G,Z,a)) for a in range(0,360,30)])
 check('moons',['B6_Moons_Orbit'],['B6_ShoulderSnowmen','B6_GlacierCrown','E1_Spyglass'],[(a,spin(G,n_moon,a)) for a in range(0,360,20)])
 check('wheel',['E6_AbsoluteZero_Spin'],['Core_Penguin_Yaw','Cap_Beanie','E5_IceBombs','E4_DoubleDamage'],[(a,spin(J,Y,a)) for a in range(0,60,6)])
 check('wheel over base',['E6_AbsoluteZero_Spin'],['Core_Icebox']+low,[((a,k),spin(O,Z,a)@spin(J,Y,k)) for a in range(0,360,30) for k in [0,20,40]])
 # static neighbors that can be bought together
 check('static B against E1/E2',['B1_Shroud-1','B1_Shroud1','B2_RoadIcer','B2_Rink','B3_Flipper_Heave','B3_Magazine','B4_RoadBlock','B6_ShoulderSnowmen','B6_GlacierCrown','B6_SnowMortar'],['E1_Spyglass','E2_FrozenHourglass'],[(0,Matrix())])
 check('static E',['E5_IceBombs','E3_Reactor'],['E1_Spyglass','E4_DoubleDamage'],[(0,Matrix())])
 check('static B',['B4_RoadBlock','B3_Magazine'],['B1_Shroud-1','B1_Shroud1','B2_Rink','E2_FrozenHourglass'],[(0,Matrix())])
n_moon=(Z-X*.194-Y*.191).normalized()
for k in JOB or '0123':globals()['j'+k]()
