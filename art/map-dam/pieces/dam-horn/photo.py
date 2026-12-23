"""Pictures on the map: python photo.py [road] [lake]      PCT, SPP and OUT are optional"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('OUT',HERE);sys.path.insert(0,os.path.join(HERE,'..'))
from scene import *
q=Scene();DEG=20.;t=radians(DEG);er,et=V((sin(t),-cos(t),0)),V((cos(t),sin(t),0));P=lambda v,s,z:V((0,260,z))+er*(460+s)+et*v      # v along the dam, s away from the lake
o=q.put('dam-horn/dam-horn.blend','Dam Horn',*P(0,-13.14,44.35),DEG+180);want=sys.argv[1:] or ['road','lake'];q.stage(3)
if 'lake' in want:c=P(-1.5,-37,0);q.drive(c.x,c.y,DEG-90-4);q.look(P(-7,-50,28.6),P(-.2,-20,36.6),19);q.shoot('from-below')
if 'road' in want:c=P(-9.5,-6,0);q.drive(c.x,c.y,DEG+14,True);q.look(P(-17.5,-2.5,50.),P(2,-17,45.8),24);q.shoot('from-the-road')
