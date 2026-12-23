"""The mesh, rig, cloth and clip helpers of last-weapons, with three more cars. Every other script starts with this one."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); ART = os.path.dirname(HOME); LAST = ART + '/last-weapons'
sys.dont_write_bytecode = True
__file__ = LAST + '/source/kit.py'        # so SRC and ROOT are last-weapons: its maps and its layout, nothing is written there
exec(compile(open(__file__, encoding='utf8').read(), 'kit.py', 'exec')); __file__ = HERE + '/start.py'
WORK = HOME + '/work'; os.makedirs(WORK, exist_ok=True); ARGS = [a for a in sys.argv[1:] if a != '--']


def gpu():
    """Graphics card if GPU=1 is set, otherwise the processor."""
    s = bpy.context.scene; s.cycles.device = 'CPU'; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    if os.getenv('GPU'):
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL' if sys.platform == 'darwin' else 'OPTIX'; p.get_devices(); s.cycles.device = 'GPU'
        for d in p.devices: d.use = d.type == p.compute_device_type
