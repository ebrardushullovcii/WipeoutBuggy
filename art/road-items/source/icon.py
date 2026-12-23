"""The icons: python icon.py nanas-handbag|grandpas-nap -> icons/<name>.png, with the light and sticker outline of the other icons, without the gold seal of the super weapons."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
SUPER = os.path.normpath(os.path.join(HOME, '..', 'super-weapons')); NAME = sys.argv[-1]
os.makedirs(HOME + '/work', exist_ok=True); sys.dont_write_bytecode = True


def run(script, *swaps):
    """A script of super-weapons that reads and writes in this folder instead."""
    code = open('%s/source/%s' % (SUPER, script), encoding='utf8').read()
    for a, b in swaps:
        assert a in code, a
        code = code.replace(a, b)
    exec(compile(code, script, 'exec'), globals())


def pose():
    global az, el
    if NAME == 'nanas-handbag':
        az, el = 20, 8
        return [still('HandbagBig_Mesh', 'HandbagBig_Idle', 1, I4)]
    az, el = 22, 6
    return [still(n, 'Grandpa_Sleep', 62, I4) for n in ('Grandpa_Mesh', 'Grandpa_Chair', 'Grandpa_Parasol', 'Grandpa_Paper', 'Grandpa_Zzz')]


sys.argv = ['icon.py', NAME]; __file__ = SUPER + '/source/icon.py'
swaps = [("SET=sys.argv[-1]", "ROOT=HOME;SET=NAME"), ("else:exec(open(D_+'/icon_%s.py'%SET.replace('-','_')+'').read())", "else:obs=pose()")]
if not os.getenv('GPU'):
    swaps += [("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"), ("S.cycles.device='GPU'", "S.cycles.device='CPU'")]
run('icon.py', *swaps)
__file__ = SUPER + '/source/finish_icon.py'
run('finish_icon.py', ("R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "R=HOME"), ("{'pinball':", "{NAME:(),'pinball':"),
    ("((253,.86,'fffcf2'),(245,.855,'0b1b30'),(232,.85,'ffc21c'),(214,.85,'0b1b30'),(206,.85,'12a99b'))", "()"), ("ray*.55", "ray*0"))
