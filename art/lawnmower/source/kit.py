"""The monster truck's modelling kit, with this folder's own maps and work folder. Runs with Blender as a Python module (pip install bpy==5.3.1), or inside Blender."""
import glob, importlib.util, os, sys
sys.dont_write_bytecode = True
import bpy
sys.path += [p for p in glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'python', 'lib', 'python3*', 'site-packages')) + glob.glob(os.path.join(sys.prefix, 'local', 'lib', 'python3*', 'dist-packages', 'bpy', '5.*', 'python', 'lib', 'python3*', 'site-packages')) if p not in sys.path]     # openvdb lives there
HERE = os.path.dirname(os.path.abspath(__file__)); _art = os.path.dirname(os.path.dirname(HERE))
_spec = importlib.util.spec_from_file_location('truck_kit', os.path.join(_art, 'monster-truck', 'source', 'kit.py')); _kit = importlib.util.module_from_spec(_spec); sys.modules['truck_kit'] = _kit; _spec.loader.exec_module(_kit)
_kit.ROOT = os.path.dirname(HERE); _kit.MAPS = os.path.join(HERE, 'maps')


def gpu(s, samples):
    """GPU=1 uses the graphics card, otherwise the processor."""
    s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.device = 'CPU'
    if os.environ.get('GPU'):
        p = bpy.context.preferences.addons['cycles'].preferences; k = 'METAL' if sys.platform == 'darwin' else 'OPTIX'; p.compute_device_type = k; p.get_devices(); s.cycles.device = 'GPU'
        for d in p.devices: d.use = d.type == k


_kit.gpu = gpu
globals().update({k: v for k, v in vars(_kit).items() if not k.startswith('__')})
WORK = os.path.join(ROOT, 'work'); os.makedirs(WORK, exist_ok=True)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
