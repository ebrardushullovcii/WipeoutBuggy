"""Pictures on the coast map, with the stage of the super weapons: same map, light, camera, car and crowd.

python stage.py <folder> <scene> [percent] [samples] [output folder]     runs <folder>/source/scene_<scene>.py
"""
import os, math
import sys
import types

ACTS = os.path.dirname(os.path.abspath(__file__))
folder, scene, percent, samples, out = (sys.argv[1:] + ['', '', '50', '16', 'work'][len(sys.argv) - 1:])[:5]
EVO = os.path.normpath(os.path.join(ACTS, '..', '..')); HOME = os.path.join(EVO, folder)
SUPER = os.path.normpath(os.path.join(EVO, '..', 'super-weapons', 'source'))
sys.dont_write_bytecode = True
os.makedirs(os.path.join(HOME, out), exist_ok=True)
try:
    import openvdb
except ImportError:                 # only the bosses' own modelling needs it
    sys.modules['openvdb'] = types.ModuleType('openvdb')
script = open(os.path.join(SUPER, 'shot.py'), encoding='utf8').read()
script = script[:script.index("exec(open(ROOT_+'/source/scene_%s.py'")]
if not os.getenv('GPU'):            # a cloud machine has no graphics card
    script = script.replace("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'").replace("cycles.device='GPU'", "cycles.device='CPU'")
script = script.replace("S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n)", "S.render.filepath='%s/%s/%s.png'%(HOME,WH,n)")
# the new surfer clips join the ones of the finished weapons
mine = [os.path.join(EVO, p) for p in ('juggling-act/surfer-juggled.blend', 'gift-wrap/surfer-wrapped.blend', 'synchronised-sharks/surfer-huddled.blend')]
script = script.replace("for f in(CROWD,SS,", "for f in(CROWD,SS,*[p for p in %r if os.path.exists(p)]," % mine)
__file__ = os.path.join(SUPER, 'shot.py')
sys.argv = ['blender', '--', scene, percent, samples, out]
exec(script)
exec(open(os.path.join(HOME, 'source', 'scene_%s.py' % scene.replace('-', '_')), encoding='utf8').read())
