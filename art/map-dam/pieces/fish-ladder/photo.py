"""Pictures on the map: python photo.py [queue] [steps]      PCT, SPP and OUT are optional"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('OUT',HERE);sys.path.insert(0,os.path.join(HERE,'..'))
from scene import *
q=Scene();X,Y_,TURN=192.,110.,-130.;Z=15.                                # the full lake is at 20 m, so the old water line is right
q.level(X,Y_,Z,(12,28),12,TURN);q.clear(X,Y_,30)
o=q.put('fish-ladder/fish-ladder.blend','Fish Ladder',X,Y_,Z,TURN);bpy.context.view_layer.update();W=lambda x,y,z=0:o.matrix_world@V((x,y,z));want=sys.argv[1:] or ['queue','steps'];q.stage(3)
if 'queue' in want:                                                    # just off the top
 c=W(-1.5,-9.4);q.drive(c.x,c.y,TURN-90);q.car.location.z=Z+5.6;q.car.rotation_euler.x-=radians(-9);q.look(W(-6.6,-21.5,2.),W(.1,-8,4.1),25);q.shoot('queue')
if 'steps' in want:c=W(-1.4,1.4);q.drive(c.x,c.y,TURN-90,True);q.look(W(-9.5,20,6.2),W(-.2,.5,2.7),27);q.shoot('steps')
