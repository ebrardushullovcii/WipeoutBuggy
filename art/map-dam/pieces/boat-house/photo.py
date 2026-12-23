"""Pictures on the map: python photo.py [jump] [ramp]      PCT, SPP and OUT are optional"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('OUT',HERE);sys.path.insert(0,os.path.join(HERE,'..'))
from scene import *
q=Scene();X,Y_,TURN=-214.,92.,-62.;Z=q.ground(X,Y_);q.level(X,Y_,Z,(13,24),12,TURN);q.clear(X,Y_,26)
o=q.put('boat-house/boat-house.blend','Boat House',X,Y_,Z,TURN);bpy.context.view_layer.update();W=lambda x,y,z=0:o.matrix_world@V((x,y,z));want=sys.argv[1:] or ['jump','ramp'];q.stage(3)
if 'jump' in want:                                                     # just off the edge of the roof
 c=W(.6,-8.6);q.drive(c.x,c.y,TURN-90);q.car.location.z=Z+4.6;q.car.rotation_euler.x-=radians(-7);q.look(W(-8.5,-19.5,2.3),W(-.3,-4,3.1),26);q.shoot('jump')
if 'ramp' in want:c=W(-.9,-1.6);q.drive(c.x,c.y,TURN-90,True);q.look(W(6.5,18.5,6.4),W(-.3,0,2.4),27);q.shoot('ramp')
