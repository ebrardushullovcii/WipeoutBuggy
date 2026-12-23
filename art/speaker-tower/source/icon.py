"""The sticker, with the light, camera and edge of art/icons.   python icon.py shot   then   python icon.py"""
import os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I = os.path.dirname(R) + '/icons/source'; sys.dont_write_bytecode = True
if 'shot' in sys.argv:
    import bpy; os.environ.setdefault('DEV', 'CPU'); bpy.ops.wm.read_factory_settings(use_empty=True)
    g = {'__name__': 'common', '__file__': I + '/common.py'}; exec(compile(open(I + '/common.py').read(), 'common.py', 'exec'), g); globals().update({k: v for k, v in g.items() if not k.startswith('__')})
    g['OUT'] = R + '/source/work'; begin(); stage()
    with bpy.data.libraries.load(R + '/speaker-tower.blend') as (a, b): b.objects = [n for n in a.objects if n.startswith('MV_') and '_Col_' not in n and 'LOD' not in n]
    O = {o.name: o for o in b.objects}; s = bpy.context.scene
    for o in O.values(): s.collection.objects.link(o); o.hide_viewport = o.hide_render = False
    keep = ('MV_Head', 'MV_Hair', 'MV_Eye', 'MV_Lid', 'MV_Brow', 'MV_Cone', 'MV_Chest', 'MV_Tie', 'MV_Jacket', 'MV_UpArm', 'MV_Forearm_R', 'MV_Hand_R_Thumb', 'MV_Torso', 'MV_Knobs')
    for n in O: O[n].hide_render = not n.startswith(keep)
    import json, importlib.util; J = json.load(open(R + '/moves.json'))['moves']['idle']['parts']
    def at(k, t): return min(k, key=lambda q: abs(q[0] - t))[1:]
    for n, c in J.items():
        if n in O and n.startswith('MV_') and 'Head' not in n:
            if 'position' in c: O[n].location = at(c['position'], 4.55)
            if 'rotation_wxyz' in c: O[n].rotation_mode = 'QUATERNION'; O[n].rotation_quaternion = at(c['rotation_wxyz'], 4.55)
    O['MV_Head'].rotation_quaternion = Euler((radians(2), 0, radians(-14))).to_quaternion(); O['MV_Torso'].rotation_quaternion = Euler((radians(3), 0, radians(4))).to_quaternion()
    bpy.context.view_layer.update(); snap('icon', view(-14, 3), points([O[n] for n in O if n.startswith(('MV_Head', 'MV_Hair', 'MV_Tie', 'MV_Hand_R_Thumb', 'MV_UpArm_L'))], 4), pad=1.04); print('OUT icon')
else:
    sys.path.insert(0, I)
    from finish import finish, bust
    from PIL import Image
    im = Image.open(R + '/source/work/icon.png').convert('RGBA'); out = finish(bust(im, (.47, .40, .50, .585))); out.save(R + '/icon.png'); out.resize((58, 58), Image.LANCZOS).save(R + '/source/work/icon58.png')
