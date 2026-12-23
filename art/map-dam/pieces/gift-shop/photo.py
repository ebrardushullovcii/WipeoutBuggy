"""Pictures on the map: python photo.py [arrival] [shop]      PCT, SPP and OUT are optional"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('OUT',HERE);sys.path.insert(0,os.path.join(HERE,'..'))
from scene import *
q=Scene();X,Y_,TURN=-262.,-226.,-60.;Z=q.ground(X,Y_);q.level(X,Y_,Z,(9,9),9,TURN);q.clear(X,Y_,12)              # beside the road that leads to the dam
o=q.put('gift-shop/gift-shop.blend','Gift Shop',X,Y_,Z,TURN);bpy.context.view_layer.update();W=lambda x,y,z=0:o.matrix_world@V((x,y,z));want=sys.argv[1:] or ['arrival','shop'];q.stage(3)
if 'arrival' in want:q.drive(-279,-242.5,5);q.look((-292,-250.5,Z+4.),(-264,-231.5,Z+2.7),32);q.shoot('arrival')
if 'shop' in want:c=W(-6.9,-6.);q.drive(c.x,c.y,TURN-52);q.look(W(2.6,-17.,2.3),W(-1.3,-1.5,2.7),27);q.shoot('shop')
