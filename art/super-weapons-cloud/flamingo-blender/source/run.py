# Runs a job of this folder or of the super weapons next door, on Blender or on the bpy module: python run.py package.py [args]
# The shared scripts then read and write here, render on the processor when there is no graphics card, and stay untouched.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(HERE, '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source'); sys.dont_write_bytecode = True
os.makedirs(os.path.join(HERE, '..', 'work'), exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
name, own = args[0], os.path.join(HERE, args[0]); path = own if os.path.exists(own) and not os.environ.get('NEXT_DOOR') else os.path.join(SUPER, name); text = open(path, encoding='utf8').read()
if os.environ.get('NEXT_DOOR'): own = path; os.makedirs(os.path.join(SUPER, '..', 'work'), exist_ok=True)     # a finished super weapon, for comparisons
elif path != own:
    for a, b in (("os.path.join(ROOT,'source','tidy.py')", repr(os.path.join(SUPER, 'tidy.py'))), ("ART=os.path.dirname(ROOT)", "ART=%r" % ART), ("{'pinball':('beach-ball'", "{'flamingo-blender':('inflatable-flamingo','saw-wheels'),'pinball':('beach-ball'"), ("R+'/../%s/icons/%s.png'", "%r+'/%%s/icons/%%s.png'" % ART), ("R+'/surfer-super.", "R+'/surfer-ballet."), ("(.028 if n==1 else .075)", "(.028 if n==1 else .05)"), ("ob.vertex_groups.remove(ob.vertex_groups['thin'])", "ob.vertex_groups.remove(ob.vertex_groups['thin']);len(ob.vertex_groups)>3 and (bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=3), bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False))"), ("AR=os.path.dirname(ROOT_)", "AR=%r" % ART), ("'news2') if k in REG", "'news2','brand') if k in REG"),     # the brand plate stays readable
                 ("ROOT_+'/surfer-dance.blend'):", "AR+'/super-weapons/surfer-dance.blend',ROOT_+'/surfer-ballet.blend'):"), ("SS=ROOT_+'/surfer-super.blend'", "SS=AR+'/super-weapons/surfer-super.blend'"),
                 ("for f in(CROWD,SS,AR+'/more-weapons/surfer-actions.blend'):", "for f in(CROWD,SS,AR+'/more-weapons/surfer-actions.blend',ROOT_+'/surfer-ballet.blend'):")): text = text.replace(a, b)
if os.environ.get('CPU', '1') == '1':
    for a, b in (("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"), ("cycles.device='GPU'", "cycles.device='CPU';bpy.context.scene.render.compositor_device='CPU'"), ("'BLENDER_EEVEE'", "'CYCLES'"), ("s.eevee.taa_render_samples=4", "s.cycles.samples=6;s.cycles.use_denoising=True;s.cycles.max_bounces=2")): text = text.replace(a, b)
import bpy, glob; sys.path += glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'python', 'lib', '*', 'site-packages'))     # OpenVDB, for the scenes
sys.argv = ['python' if name in ('finish_icon.py', 'sheet.py') else 'blender'] + ([] if name in ('finish_icon.py', 'sheet.py') else ['--']) + args[1:]; sys.path.insert(0, os.path.dirname(own))
exec(compile(text, own, 'exec'), {'__name__': '__main__', '__file__': own})
