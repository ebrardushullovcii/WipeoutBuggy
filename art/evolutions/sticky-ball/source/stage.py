"""Pictures on the coast map, with the stage of the other super weapons: same map, light, camera, car and crowd.

python stage.py <scene> [percent] [samples] [folder]     scene: sticky-ball, with -above for the building view, or -all for both
"""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
SUPER = os.path.join(HOME, '..', '..', 'super-weapons', 'source'); SUPER = os.path.normpath(SUPER)
name, percent, samples, folder = (sys.argv[1:] + ['50', '16', 'work'][len(sys.argv) - 2:])[:4]
sys.dont_write_bytecode = True
os.makedirs(os.path.join(HOME, folder), exist_ok=True)
try:
    import openvdb
except ImportError:                 # only the bosses' own modelling needs it, and Blender as a Python module comes without it
    sys.modules['openvdb'] = types.ModuleType('openvdb')

script = open(os.path.join(SUPER, 'shot.py'), encoding='utf8').read()
script = script[:script.index("exec(open(ROOT_+'/source/scene_%s.py'")]
if not os.getenv('GPU'):            # a cloud machine has no graphics card
    script = script.replace("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'").replace("cycles.device='GPU'", "cycles.device='CPU'")
# pictures land in this folder, everything else is read from super-weapons
script = script.replace("S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n)", "S.render.filepath='%s/%s/%s.png'%(HOME,WH,n)")
OWN = [os.path.join(HOME, f) for f in sorted(os.listdir(HOME)) if f.startswith('surfer-') and f.endswith('.blend')]
assert 'for f in(CROWD,SS,' in script
script = script.replace('for f in(CROWD,SS,', 'for f in(CROWD,SS,*OWN,')      # the new clips for surfers join the ones of the other weapons
__file__ = os.path.join(SUPER, 'shot.py')
sys.argv = ['blender', '--', name, percent, samples, folder]
exec(script)
scene = name.removesuffix('-all').removesuffix('-above').replace('-', '_')
own = os.path.join(HERE, 'scene_%s.py' % scene)
exec(open(own if os.path.exists(own) else os.path.join(SUPER, 'scene_%s.py' % scene), encoding='utf8').read())
