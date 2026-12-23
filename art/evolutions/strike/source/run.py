# Runs a job of this folder or of the super weapons next door, on Blender or on the bpy module: python run.py package.py strike
# Tools that aren't here come from super-weapons/source and stay untouched. They read and write in this folder. It's Catching uses this file too.
import glob, os, sys
HERE = globals().get('HERE') or os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
ART = os.path.normpath(os.path.join(HERE, '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source'); FILES = {'strike': 'surfer-strike', 'its-catching': 'surfer-achoo'}; SET = os.path.basename(os.path.dirname(HERE))
os.makedirs(os.path.join(HERE, '..', 'work'), exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
name, own = args[0], os.path.join(HERE, args[0]); path = next(p for p in (own, os.path.join(TOOLS, name), os.path.join(SUPER, name)) if os.path.exists(p)); text = open(path, encoding='utf8').read()
def swap(*pairs):
    global text
    for a, b in pairs:
        if a not in text: raise SystemExit('the shared tool %s has changed: %s' % (name, a))
        text = text.replace(a, b)
if path.startswith(SUPER):
    LAST = "AR+'/last-weapons/surfer-last.blend'"
    swap(*{'package.py': (("os.path.join(ROOT,'source','tidy.py')", repr(os.path.join(SUPER, 'tidy.py'))), ("'news2') if k in REG", "'eyevamp','eyegerm','eyebig') if k in REG"), ('*4096', '*2048'),
                          ("\nfull=[o for c in DEL", "\n_thin=lighter\ndef lighter(o,n,share):h=globals().get('HAND',{}).get(o.name);return h(o,n) if h else _thin(o,n,share)\nfull=[o for c in DEL")),
           'verify.py': (("ONCE=('Appear',", "ONCE=('_Land','_Dry','_Pop','_Strike','_Leap','_Nose','_Melt','_Sneeze','Appear',"), ('render.fps=30', 'render.fps=24')),
           'shot.py': (("AR=os.path.dirname(ROOT_)", "AR=%r" % ART), ("SS=ROOT_+'/surfer-super.blend'", "SS=AR+'/super-weapons/surfer-super.blend'"), ("AR+'/more-weapons/surfer-actions.blend'):", "AR+'/more-weapons/surfer-actions.blend',ROOT_+'/%s.blend',%s):" % (FILES[SET], LAST))),
           'film.py': (("R=30//step", "R=24//step"),)}.get(name, ()))
if os.environ.get('CPU', '1') == '1':      # no graphics card. CPU=0 uses it
    for a, b in (("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"), ("cycles.device='GPU'", "cycles.device='CPU'"), ("'BLENDER_EEVEE'", "'CYCLES'"), ("s.eevee.taa_render_samples=4", "s.cycles.samples=6;s.cycles.use_denoising=True;s.cycles.max_bounces=2")): text = text.replace(a, b)
import bpy; sys.path += glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'python', 'lib', '*', 'site-packages'))     # OpenVDB, for the scenes
sys.argv = ['blender', '--'] + args[1:]; sys.path.insert(0, HERE)
exec(compile(text, own, 'exec'), {'__name__': '__main__', '__file__': own})
