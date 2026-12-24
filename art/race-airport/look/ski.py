"""The ski valley's pieces, for the winter at the end of the race: chalets, church, hotel, chairs, jokes in the snow and its firs.

They come from art/map-ski/look, the ski valley's finished look. Until that is in the repo, SKI_LOOK names the folder. Only look.py needs it: look.blend has everything in it."""
import importlib, os, sys
from pathlib import Path
from course import RACE, HERE, material, bpy, np
FOLDER = Path(os.getenv('SKI_LOOK', str(RACE.parent / 'map-ski/look')))
# its materials, and which of the airport's take their place, so the race doesn't load two sets
M = {k: material(v) for k, v in dict(timber='paint', enamel='paint', steel='paint', snow='floor', glaze='glass', cloth='paint', stone='floor', lamp='lamp', cloud='cloud').items()}
_names = ('kit', 'small', 'sights', 'far', 'lifts'); _mine = {k: sys.modules.pop(k) for k in _names if k in sys.modules}; sys.path.insert(0, str(FOLDER))
small, sights, far, lifts = (importlib.import_module(k) for k in _names[1:])                 # both kits are called kit.py
for k in _names: sys.modules.pop(k, None)
sys.modules.update(_mine); sys.path.remove(str(FOLDER))


def firs():
    """The valley's trees without their hidden trunks, see firs.py."""
    with bpy.data.libraries.load(str(RACE / "plants/Snow.blend")) as (a, b): b.meshes = sorted(m for m in a.meshes if m.endswith('_LOD0'))
    return sorted((m for m in b.meshes), key=lambda m: m.name)
