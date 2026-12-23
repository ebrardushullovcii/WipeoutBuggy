"""Pictures on the map: python photo.py [empty] [full]      PCT, SPP and OUT are optional"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('OUT',HERE);sys.path.insert(0,os.path.join(HERE,'..'))
from scene import *
q=Scene();X,Y,TURN=30.,240.,-45;q.clear(X,Y,5);F='lake-gauge/lake-gauge.blend';q.put(F,'Lake Gauge',X,Y,3.,TURN);duck=q.put(F,'Lake Gauge Duck',X,Y,3.,TURN)
want=sys.argv[1:] or ['empty','full']                                  # turned towards the morning sun
if 'empty' in want:q.stage(5);duck.location.z=3+1.8;q.drive(27.5,223.5,80);q.look((19.5,213.5,9.6),(30.5,238,12.6),19.5);q.shoot('empty-lake')
if 'full' in want:q.stage(1);duck.location.z=20.;q.car.location=(0,0,-900);q.look((19.5,230,21.6),(31.3,239.3,22.1),26);q.shoot('full-lake')
