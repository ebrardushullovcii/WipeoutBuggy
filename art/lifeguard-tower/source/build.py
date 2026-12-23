"""Builds every part of the tower. blender -b --factory-startup -P build.py -- count   lists the triangles"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True;os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
import kit
bpy.context.scene.unit_settings.system='METRIC';materials();start()
exec(compile(open('guard.py').read(),'guard.py','exec'))
for f in(os.getenv('ONLY','whistler patrol rescue solid').split()):
 if f!='none' and os.path.exists(f+'.py'):exec(compile(open(f+'.py').read(),f+'.py','exec'))
bpy.context.view_layer.update()
if os.path.exists('moves.py'):
 import moves;moves.setup(globals());moves.rests()
if __name__=='__main__' and 'count' in sys.argv:
 import tiers
 for n,o in P.items():print('%-22s %6d'%(n,tris(o)))
 L={(a,b):sum(tris(P[n]) for n in tiers.visible(a,b) if n in P) for a in range(7) for b in range(7) if tiers.legal(a,b)};print('missing in table',set(P)-{n for n,_ in tiers.PARTS}-{n for n in P if '_Col_' in n},'missing parts',{n for n,_ in tiers.PARTS}-set(P));print({k:L[k] for k in((0,0),(3,0),(0,3),(6,0),(0,6),(6,2),(2,6))},'heaviest',max(L.items(),key=lambda q:q[1]))
