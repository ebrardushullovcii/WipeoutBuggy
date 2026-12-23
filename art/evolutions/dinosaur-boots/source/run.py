# Runs a job of this folder or of the super weapons, on the bpy module or on Blender: python run.py package.py dinosaur-boots
# The shared scripts then read and write here, render on the processor when there is no graphics card, and stay untouched.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(HERE, '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source'); sys.dont_write_bytecode = True
os.makedirs(os.path.join(HERE, '..', 'work'), exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
name, own = args[0], os.path.join(HERE, args[0]); path = own if os.path.exists(own) else os.path.join(SUPER, name); text = open(path, encoding='utf8').read()
if path != own:
    for a, b in (("os.path.join(ROOT,'source','tidy.py')", repr(os.path.join(SUPER, 'tidy.py'))), ("ART=os.path.dirname(ROOT)", "ART=%r" % ART), ("AR=os.path.dirname(ROOT_)", "AR=%r" % ART), ("4096", "2048"),
                 ("[REG[k] for k in('eye','eyemad','dropit','walkies','news2') if k in REG]", "[REG[k] for k in globals().get('SIGNS',())]"), ("ONCE=('Appear',", "ONCE=('Boots_Drop','Boots_Leave','Palm_Grow','Palm_Leave','Appear',"),
                 ("me=o.data.copy();ob=", "me=globals().get('bare',lambda q:q.data.copy())(o);ob="), ("low[n].append(lighter(o,n,sh))", "low[n].append(globals().get('regrow',lambda q,*_:q)(lighter(o,n,sh),o,n))"),
                 ("SS=ROOT_+'/surfer-super.blend'", "SS=AR+'/super-weapons/surfer-super.blend'")): text = text.replace(a, b)
if os.environ.get('CPU', '1') == '1':
    for a, b in (("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"), ("cycles.device='GPU'", "cycles.device='CPU';bpy.context.scene.render.compositor_device='CPU'"), ("'BLENDER_EEVEE'", "'CYCLES'"), ("s.eevee.taa_render_samples=4", "s.cycles.samples=6;s.cycles.use_denoising=True;s.cycles.max_bounces=2")): text = text.replace(a, b)
import bpy, glob; sys.path += glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'python', 'lib', '*', 'site-packages'))     # OpenVDB, for the scenes
sys.argv = ['blender', '--'] + args[1:]; sys.path.insert(0, os.path.dirname(own))
exec(compile(text, own, 'exec'), {'__name__': '__main__', '__file__': own})
