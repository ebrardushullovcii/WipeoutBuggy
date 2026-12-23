"""Pictures on the coast map, with the stage of the super weapons: same map, light, camera, car and crowd.

python stage.py joyride|walkabout [percent] [samples]     -> <weapon>/work/coast.png. The scene is <weapon>/source/scene.py
"""
import os
import sys
import types

WEAPON, percent, samples = (sys.argv[1:] + ['50', '16'][len(sys.argv) - 2:])[:3]
EVOLUTIONS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); HOME = os.path.join(EVOLUTIONS, WEAPON)
SUPER = os.path.normpath(os.path.join(EVOLUTIONS, '..', 'super-weapons', 'source'))
sys.dont_write_bytecode = True
os.makedirs(HOME + '/work', exist_ok=True)
try:
    import openvdb
except ImportError:                 # only the bosses' own modelling needs it, and Blender as a Python module comes without it
    sys.modules['openvdb'] = types.ModuleType('openvdb')
script = open(os.path.join(SUPER, 'shot.py'), encoding='utf8').read()
script = script[:script.index("exec(open(ROOT_+'/source/scene_%s.py'")]
if not os.getenv('GPU'):            # a cloud machine has no graphics card
    script = script.replace("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'").replace("cycles.device='GPU'", "cycles.device='CPU'")
script = script.replace("S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n)", "S.render.filepath='%s/%s/%s.png'%(HOME,WH,n)")
__file__ = os.path.join(SUPER, 'shot.py')
sys.argv = ['blender', '--', 'coast', percent, samples, 'work']
exec(script)


def more_clips(path):
    """Adds the surfer clips of another file to the ones look() knows."""
    look('kip', 'Run', 1)
    with D.libraries.load(path) as (x, y): y.actions = x.actions
    for a in y.actions: _ac.setdefault(a.name.split('.')[0], a)


exec(open(HOME + '/source/scene.py', encoding='utf8').read())
