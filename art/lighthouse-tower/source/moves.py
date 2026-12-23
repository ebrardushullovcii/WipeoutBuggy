import tiers
# How Glare acts. Angles in degrees, distances in metres, in Blender's axes (front is -Y). Positive X = looking down.
CHANNELS={ # part: what turns or slides, and how far it may go
'GL_Yaw':'Head and everything on it, Z, all the way around',
'GL_Pitch':'Head, X, -10 (up) to +15 (down). The eyeball does the rest',
'GL_Eye':'Eyeball inside the head, X and Z, -28 to +28 each. With Searchlight 3 to 5: X -10 to +23, and Z within 6, so the beam meets the glass',
'GL_Pupil':'Pupil, scale X and Z, 0.4 (burning) to 1.4 (delighted, so never)',
'*_LidTop':'Upper eyelid, X, -24 (shocked) to +40 (shut). GL_, S4_ or S6_, whichever is visible',
'*_LidBottom':'Lower eyelid, X, +16 (open) to -22 (shut). Add 0.8 times the downward angle of GL_Eye, so it never covers the pupil',
'GL_Brow_L':'Eyebrow, Y, +14 (angry) to -12 (worried), and up to 0.35 m up',
'GL_Brow_R':'Eyebrow, Y, -14 (angry) to +12 (worried), and up to 0.35 m up',
'GL_Crane':'Neck: slides up on Z on top of the tier lift, 0 to +1.0, and leans on X, -4 to +6',
'GL_Sway':'The striped shaft leans on X and Y, up to 3. Keep it at 0 from Lookout 3 on, the steel frame does not bend',
'GL_Vane':'Weather vane, Z, turns with the wind',
'S2_Flap_T':'Lamp flap, X, 0 to +30 closes it','S2_Flap_B':'Lamp flap, X, 0 to -30 closes it','S2_Flap_L':'Lamp flap, Z, 0 to +30 closes it','S2_Flap_R':'Lamp flap, Z, 0 to -30 closes it',
'S3_Glass':'Magnifying glass on its arm, X, always the same X as GL_Eye',
'S5_Eye':'Second eye, Z all the way around, X -25 to +25. It looks where the big one does not',
'S6_Flames':'Crown of flames, Y, rocks -6 to +6. Scale 0.95 to 1.05 to flicker','S6_SmallEye':'Eye on the hat, Z, all the way around',
'L4_Lamp_L':'Earring, X, swings -12 to +12','L4_Lamp_R':'Earring, X, swings -12 to +12',
'L5_Horn':'Horn, slides back up to 0.35 on Y and swells to 1.08 with every honk',
'L6_Ring_A':'Inner ring, its own Z, continuous spin','L6_Ring_B':'Outer ring, its own Z, continuous spin the other way','L6_Moons':'Small eyes, their own Z, continuous slow spin','L6_Glow':'Light that carries the eye. Scale X and Y 0.9 to 1.1 to pulse',
}
def face(top=0,bottom=0,brow=0,up=0,pupil=1,**k):
 'brow: + angry, - worried. up: how high the brows go'
 return {'*_LidTop':{'rot':[top,0,0]},'*_LidBottom':{'rot':[bottom,0,0]},'GL_Brow_L':{'rot':[0,brow,0],'move':[0,0,up]},'GL_Brow_R':{'rot':[0,-brow,0],'move':[0,0,up]},'GL_Pupil':{'scale':[pupil,1,pupil]},'S5_Eye':{'rot':[4,0,128]},**k}
r=lambda x=0,y=0,z=0:{'rot':[x,y,z]}
POSES={
'rest':face(GL_Pitch=r(4)),
'watching':face(7,0,6,0,.9,GL_Pitch=r(9),GL_Yaw=r(0,0,18),GL_Eye=r(3,0,16)),
'burning':face(14,-9,14,-.08,.5,GL_Pitch=r(12),GL_Crane={'rot':[5,0,0],'move':[0,0,.2]}),
'saw_that':face(-22,5,-3,.32,.72,GL_Pitch=r(6),GL_Crane={'rot':[3,0,0],'move':[0,0,.9]}),
'unimpressed':face(19,-4,0,-.05,1,GL_Pitch=r(-5),GL_Eye=r(12,0,-20)),
'honk':face(24,-15,10,.1,.6,GL_Pitch=r(2),GL_Crane={'rot':[-3,0,0],'move':[0,0,.1]},L5_Horn={'scale':[1.08,1.08,1.08],'move':[0,.3,0]}),
'knocked_out':face(40,-22,-12,.12,1,GL_Pitch=r(15),GL_Crane=r(6),GL_Sway=r(2.5,2.5,0),GL_Vane=r(0,0,75)),
}
SWAP={'knocked_out':('GL_Counter','GL_KO_Counter')}   # the first blink since 1887
MOVES={ # seconds, pose. Ease in and out between them. Nothing about her is quick except being knocked out
'idle':dict(loop=True,keys=[[0,'rest'],[2.5,'rest'],[4.5,'unimpressed'],[7.0,'unimpressed'],[9.0,'rest']]),
'follow_car':dict(loop=False,note='GL_Yaw turns to the car at up to 70 degrees a second, GL_Eye leads by up to 16 degrees',keys=[[0,'rest'],[.8,'watching']]),
'burn':dict(loop=False,note='Hold for as long as the beam is on. The beam fades in at 0.35 s',keys=[[0,'watching'],[.35,'burning']]),
'spot':dict(loop=False,note='A new surfer comes into reach. I SAW THAT.',keys=[[0,'rest'],[.25,'saw_that'],[1.1,'saw_that'],[1.9,'watching']]),
'honk':dict(loop=False,note='The honk is at 0.30 s. L5_FX_Honk grows from 0.6 to 3 and fades until 1.0 s',keys=[[0,'watching'],[.24,'unimpressed'],[.30,'honk'],[.70,'honk'],[1.3,'watching']]),
'knocked_out':dict(loop=False,note='Beam and lamps go off at 0.2 s. At 0.9 s the eye shuts and GL_KO_Counter takes the place of GL_Counter. To wake up, play it backwards at half speed',keys=[[0,'watching'],[.2,'saw_that'],[.9,'knocked_out']]),
}
def expand(key,names):return [n for n in names if n.endswith(key[1:])] if key[0]=='*' else [key] if key in names else []
def shown(m,name='rest'):
 on=tiers.visible(*m);a,b=SWAP.get(name,(0,0));return [b if n==a else n for n in on]
def pose(P,m,name='rest'):
 """works on Blender objects, and on the stand-ins of look.py"""
 from math import radians
 bl=hasattr(P['GL_Root'],'matrix_basis');q=POSES[name]
 for n,o in P.items():
  if n.split('_')[0] not in('GL','S1','S2','S3','S4','S5','S6','L1','L2','L3','L4','L5','L6'):continue
  if bl:
   if 'home' not in o:o['home']=[*o.location,*o.rotation_euler]
   h=o['home'];o.location=h[:3];o.rotation_euler=h[3:];o.scale=(1,1,1)
  else:o.rot=(0,0,0);o.move=(0,0,0);o.scale=(1,1,1)
 todo={k:dict(v) for k,v in q.items()};c=todo.setdefault('GL_Crane',{});mv=c.get('move',[0,0,0]);c['move']=[mv[0],mv[1],mv[2]+tiers.lift(*m)]
 if m[1]>=3:todo.pop('GL_Sway',None)
 for key,v in todo.items():
  for n in expand(key,list(P)):
   o=P[n]
   if not bl:o.rot=v.get('rot',o.rot);o.move=v.get('move',o.move);o.scale=v.get('scale',o.scale)
   else:
    if 'rot' in v:o.rotation_euler=[radians(a) for a in v['rot']]
    if 'move' in v:o.location=[a+b for a,b in zip(o['home'][:3],v['move'])]
    if 'scale' in v:o.scale=v['scale']
