"""Pictures of the finished look, with the same views as source/render.py.   python look/photo.py [view ...]     OUT=renders PCT=100 SPP=24"""
import sys
from pathlib import Path
import bpy
sys.path[:0] = [str(Path('look').resolve()), str(Path('source').resolve())]
def sky(s):
    """The evening sky, only for pictures. The game's own comes from Game/Tools/races/BlackRun.json."""
    from place import hexa
    t = s.world.node_tree; e = next(n for n in t.nodes if n.type == 'VALTORGB').color_ramp.elements
    while len(e) > 2: e.remove(e[-1])
    e[0].position, e[1].position = 0, .7; e[0].color = (*hexa('ffbe9a') ** 2.2, 1); e[1].color = (*hexa('2c2f70') ** 2.2, 1)
    for p, c in ((.10, 'f0a0b4'), (.26, 'a583cf'), (.45, '5a55a8')): k = e.new(p); k.color = (*hexa(c) ** 2.2, 1)
    t.nodes['Background'].inputs[1].default_value = 1.25; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = .25
if __name__ == '__main__':
    text = Path('source/render.py').read_text(encoding='utf8').replace("s = bpy.context.scene;", "s = bpy.context.scene; import place, photo; place.place(); photo.sky(s);", 1); sys.argv[0] = 'source/render.py'; exec(compile(text, 'source/render.py', 'exec'), {'__name__': '__main__', '__file__': 'source/render.py'})
