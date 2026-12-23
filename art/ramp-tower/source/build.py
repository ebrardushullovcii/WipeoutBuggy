"""Builds every part. blender -b --factory-startup -P build.py -- save   writes the .blend, the three .glb and parts.json"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True;os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
import kit
bpy.context.scene.unit_settings.system='METRIC';materials();start()
for f in('kicker','stunt','kickboxer','solid'):
 if os.path.exists(f+'.py'):exec(compile(open(f+'.py').read(),f+'.py','exec'))
bpy.context.view_layer.update()
import moves;moves.setup(globals());moves.rests()
if __name__=='__main__' and 'count' in sys.argv:
 t=0
 for n,o in P.items():t+=tris(o);print('%-22s %6d'%(n,tris(o)))
 print('all',t,'base',sum(tris(o) for n,o in P.items() if n.startswith('KK_') and '_Col_' not in n and not n.startswith('KK_Card')))
 import tiers;L={(a,b):sum(tris(P[n]) for n in tiers.visible(a,b)) for a in range(7) for b in range(7) if tiers.legal(a,b)};print('missing in table',set(P)-{n for n,_ in tiers.PARTS}-set(tiers.CARDS)-{n for n in P if '_Col_' in n});print({k:L[k] for k in((0,0),(6,0),(0,6),(6,2),(2,6))},'heaviest',max(L.items(),key=lambda q:q[1]))
