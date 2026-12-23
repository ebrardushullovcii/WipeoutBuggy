"""Pictures on the coast map, with the stage of the super weapons: same map, light, camera, car and crowd.

python stage.py nest-egg|bubble-wrap <scene> [percent] [samples] [folder]     runs source/scene_<scene>.py of that evolution. WEAPON5=1 shows level 5 instead
"""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(HERE, '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source'); sys.dont_write_bytecode = True
SET, name = sys.argv[1:3]; percent, samples, folder = (sys.argv[3:] + ['40', '8', 'work'][len(sys.argv) - 3:])[:3]; EVO = os.path.join(ART, 'evolutions', SET); L5 = bool(os.getenv('WEAPON5'))
os.makedirs(os.path.join(EVO, folder), exist_ok=True)
try:
    import openvdb
except ImportError:                 # only the bosses' own modelling needs it, and Blender as a Python module comes without it
    sys.modules['openvdb'] = types.ModuleType('openvdb')
script = open(os.path.join(SUPER, 'shot.py'), encoding='utf8').read(); script = script[:script.index("exec(open(ROOT_+'/source/scene_%s.py'")]
for a, b in ((("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"), ("cycles.device='GPU'", "cycles.device='CPU'")) if not os.getenv('GPU') else ()) + (
        ("S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n)", "S.render.filepath='%s/%s/%s.png'%(EVO,WH,n)"), ("AR+'/more-weapons/surfer-actions.blend'):", "AR+'/more-weapons/surfer-actions.blend',AR+'/evolutions/bubble-wrap/surfer-boing.blend'):")):
    assert a in script, a
    script = script.replace(a, b)
__file__ = os.path.join(SUPER, 'shot.py'); sys.argv = ['blender', '--', name, percent, samples, folder]; exec(script); exec(open(os.path.join(EVO, 'source', 'scene_%s.py' % name.replace('-', '_')), encoding='utf8').read())
