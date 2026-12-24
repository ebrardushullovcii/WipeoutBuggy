"""Pictures of the finished look, with the same views as source/render.py.   python look/photo.py [view ...]     OUT=renders PCT=100 SPP=24"""
import sys
from pathlib import Path
import bpy
sys.path[:0] = [str(Path('look').resolve()), str(Path('source').resolve())]
def sky(s):
    """The afternoon sky and a blue sea, only for pictures. The game's own come from Game/Tools/races/AbandonShip.json."""
    from place import hexa
    w = s.world; w.node_tree.nodes.clear(); new = w.node_tree.nodes.new; link = w.node_tree.links.new; at, xyz, ramp, back, out = (new('ShaderNode' + n) for n in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'Background', 'OutputWorld')); link(at.outputs['Generated'], xyz.inputs[0]); link(xyz.outputs[2], ramp.inputs[0]); link(ramp.outputs[0], back.inputs[0]); link(back.outputs[0], out.inputs[0])
    e = ramp.color_ramp.elements; e[0].position, e[1].position = 0, .75; e[0].color = (*hexa('ffe3b8') ** 2.2, 1); e[1].color = (*hexa('1f5fc0') ** 2.2, 1)
    for p, c in ((.07, 'd8ecec'), (.2, '8fd0ee'), (.42, '4a9be0')): q = e.new(p); q.color = (*hexa(c) ** 2.2, 1)
    back.inputs[1].default_value = 1.; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = 0.; m = bpy.data.materials['Lagoon • ripples'].node_tree; b = m.nodes['Principled BSDF']; [m.links.remove(l) for l in b.inputs['Base Color'].links]; b.inputs['Base Color'].default_value = (*hexa('2f93c4') ** 2.2, 1); b.inputs['Roughness'].default_value = .25
if __name__ == '__main__':
    text = Path('source/render.py').read_text(encoding='utf8').replace("s = bpy.context.scene;", "s = bpy.context.scene; import place, photo; place.place(True); photo.sky(s);", 1); sys.argv[0] = 'source/render.py'; exec(compile(text, 'source/render.py', 'exec'), {'__name__': '__main__', '__file__': 'source/render.py'})
