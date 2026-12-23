"""Pictures on the coast map, with the stage of the super weapons: same map, light, camera, car and crowd.

python stage.py <finders-keepers|wobbly-tower> [percent] [samples] [folder]     -> <evolution>/<folder>/in-the-game.png
"""
import os
import sys
import types

TOOLS = os.path.dirname(os.path.abspath(__file__)); EVOLUTIONS = os.path.normpath(os.path.join(TOOLS, '..', '..'))
SUPER = os.path.normpath(os.path.join(EVOLUTIONS, '..', 'super-weapons', 'source'))
name, percent, samples, folder = (sys.argv[1:] + ['50', '16', 'work'][len(sys.argv) - 2:])[:4]
sys.dont_write_bytecode = True; HOME = os.path.join(EVOLUTIONS, name); os.makedirs(os.path.join(HOME, folder), exist_ok=True)
try:
    import openvdb
except ImportError:                 # only the bosses' own modelling needs it, and Blender as a Python module comes without it
    sys.modules['openvdb'] = types.ModuleType('openvdb')
script = open(os.path.join(SUPER, 'shot.py'), encoding='utf8').read()
script = script[:script.index("exec(open(ROOT_+'/source/scene_%s.py'")]
if not os.getenv('GPU'):            # a cloud machine has no graphics card
    script = script.replace("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'").replace("cycles.device='GPU'", "cycles.device='CPU'")
script = script.replace("S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n)", "S.render.filepath='%s/%s/%s.png'%(HOME,WH,n)")
script = script.replace("SS=ROOT_+'/surfer-super.blend'", "SS=ROOT_+'/../evolutions/finders-keepers/surfer-robbed.blend'")
__file__ = os.path.join(SUPER, 'shot.py'); sys.argv = ['blender', '--', name, percent, samples, folder]
exec(script)
exec(open(os.path.join(HOME, 'source', 'scene.py'), encoding='utf8').read())
