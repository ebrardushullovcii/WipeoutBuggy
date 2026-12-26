"""The cruise ship's hats with the tools of art/tank-hats, which are only read: python tank.py fit | icons | pair [hat ...]

fit    does anything touch on the finished tank? Prints a table like the one of the nine other hats
icons  icons/<name>.png, 512 x 512
pair   on the healthy and on the badly hurt tank -> work/. PCT=50 SPP=16 for a quick look
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HATS_AT = os.path.normpath(HERE + "/../../tank-hats/source"); ICONS = os.path.normpath(HERE + "/../../icons/source")
sys.dont_write_bytecode = True
HATS = ["CocktailGlass", "Cloche", "SleepyPenguin"]
job, want = sys.argv[1], sys.argv[2:] or HATS
read = lambda p: open(p, encoding="utf8").read()


def kit(space):
    """Their helpers, but with these hats."""
    import bpy

    space.update(__file__=HATS_AT + "/kit.py", HATS=dict.fromkeys(want), mesh_of=mesh_of)
    exec(read(HATS_AT + "/kit.py"), space)
    return space


def mesh_of(name, level=0):
    import bpy

    with bpy.data.libraries.load(HERE + "/ship-hats.blend") as (a, b):
        b.meshes = [f"Hat_{name}_LOD0"]
    return b.meshes[0]


if job == "fit":
    exec(compile(read(HATS_AT + "/fit.py").replace("open(HOME + '/places.json', 'w')", "open(os.devnull, 'w')"), "fit", "exec"), {**kit({}), "__file__": HATS_AT + "/fit.py", "__name__": "__main__"})
elif job == "pair":
    t = read(HATS_AT + "/pictures.py").replace("mine = {", "mine = {**KIT, ").replace("HERE + '/../work", "OWN + '/work")
    sys.argv = ["x", "pair", *want]
    exec(compile(t, "pictures", "exec"), {"KIT": kit({}), "OWN": HERE, "__file__": HATS_AT + "/pictures.py", "__name__": "__main__"})
else:
    raw = HERE + "/work/raw"; os.makedirs(raw, exist_ok=True); os.makedirs(HERE + "/icons", exist_ok=True); os.environ["DEV"] = "CPU"; os.environ.setdefault("PX", "900")
    C = {"__file__": ICONS + "/common.py", "__name__": "common"}; exec(read(ICONS + "/common.py").replace("OUT=os.path.dirname(HERE)+'/work/raw'", "OUT=%r" % raw), C)
    F = {"__file__": ICONS + "/finish.py", "__name__": "finish"}; exec(read(ICONS + "/finish.py"), F)
    from math import radians

    import bpy
    from mathutils import Matrix
    from PIL import Image

    # turned round Z, leaned over, and from how high it is seen
    view = {"CocktailGlass": (-14, 8, 8), "Cloche": (-24, 6, 12), "SleepyPenguin": (-32, 4, 16)}
    for name in want:
        bpy.ops.wm.read_factory_settings(use_empty=True); C["stage"](); az, lean, el = view[name]
        o = bpy.data.objects.new(name, mesh_of(name)); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Rotation(radians(lean), 4, "Y") @ Matrix.Rotation(radians(az), 4, "Z")
        file = re.sub(r"(?<!^)([A-Z])", r"-\1", name).lower(); C["snap"](file, C["view"](0, el), C["points"]([o], 1))
        F["finish"](Image.open(f"{raw}/{file}.png").convert("RGBA")).save(f"{HERE}/icons/{file}.png"); print("OUT", file, flush=True)
