# Runs a job of this folder or of the super weapons next door, on Blender or on the bpy module: python run.py package.py [args]
# The shared scripts then read and write here, render on the processor when there is no graphics card, and stay untouched.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(HERE, '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source'); sys.dont_write_bytecode = True
os.makedirs(os.path.join(HERE, '..', 'work'), exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
name, own = args[0], os.path.join(HERE, args[0]); path = own if os.path.exists(own) and not os.environ.get('NEXT_DOOR') else os.path.join(SUPER, name); text = open(path, encoding='utf8').read()
if os.environ.get('NEXT_DOOR'): own = path; os.makedirs(os.path.join(SUPER, '..', 'work'), exist_ok=True)     # a finished super weapon, for comparisons
elif path != own:
    for a, b in (("os.path.join(ROOT,'source','tidy.py')", repr(os.path.join(SUPER, 'tidy.py'))), ("ART=os.path.dirname(ROOT)", "ART=%r" % ART), ("{'pinball':('beach-ball'", "{'slip-and-slide':('sunscreen-slick','frost-exhaust'),'pinball':('beach-ball'"), ("R+'/../%s/icons/%s.png'", "%r+'/%%s/icons/%%s.png'" % ART), ("for d_ in('weapons-and-items','more-weapons')", "for d_ in('weapons-and-items','more-weapons','last-weapons')"), ("R+'/surfer-super.", "R+'/surfer-bob."), ("(.028 if n==1 else .075)", "(.028 if n==1 else .05)"), ("AR=os.path.dirname(ROOT_)", "AR=%r" % ART), ("'news2') if k in REG", "'news2','buried','games','n13','c13','c10','c99','c1','spf5','eyevamp','sick') if k in REG"),
                 ("\nfull=[o for c in DEL", "\n_thin=lighter\ndef lighter(o,n,share):h=globals().get('HAND',{}).get(o.name);return h(o,n) if h else _thin(o,n,share)\nfull=[o for c in DEL"), ("ONCE=('Appear',", "ONCE=('Crash','Freeze','Melt','Appear',"),     # signs and score cards stay readable
                 ("SS=ROOT_+'/surfer-super.blend'", "SS=AR+'/super-weapons/surfer-super.blend'"),
                 ("for f in(CROWD,SS,AR+'/more-weapons/surfer-actions.blend'):", "for f in(CROWD,SS,AR+'/more-weapons/surfer-actions.blend',ROOT_+'/surfer-bob.blend',AR+'/last-weapons/surfer-last.blend'):")): text = text.replace(a, b)
if os.environ.get('CPU', '1') == '1':
    for a, b in (("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"), ("cycles.device='GPU'", "cycles.device='CPU';bpy.context.scene.render.compositor_device='CPU'"), ("'BLENDER_EEVEE'", "'CYCLES'"), ("s.eevee.taa_render_samples=4", "s.cycles.samples=6;s.cycles.use_denoising=True;s.cycles.max_bounces=2")): text = text.replace(a, b)
import bpy, glob; sys.path += glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'python', 'lib', '*', 'site-packages'))     # OpenVDB, for the scenes
sys.argv = ['python' if name in ('finish_icon.py', 'sheet.py') else 'blender'] + ([] if name in ('finish_icon.py', 'sheet.py') else ['--']) + args[1:]; sys.path.insert(0, os.path.dirname(own))
exec(compile(text, own, 'exec'), {'__name__': '__main__', '__file__': own})
