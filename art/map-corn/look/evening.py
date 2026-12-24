"""Crop Circle County's light: the sun is about to set in the west, the sky goes from peach over pink to violet."""
from kit import *


def evening(s):
    for o in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    l = bpy.data.lights.new('Evening sun', 'SUN'); l.energy = 5.4; l.angle = .03; l.color = (1, .74, .46); o = bpy.data.objects.new('Evening sun', l); next(c for c in s.collection.children if c.name.startswith('10')).objects.link(o); o.location = (-150, -60, 120)
    o.rotation_euler = V((-.78, -.36, .47)).to_track_quat('Z', 'Y').to_euler(); w = s.world = bpy.data.worlds.new('Violet evening'); w.use_nodes = True; E.nt = w.node_tree; b = w.node_tree.nodes['Background']
    up = split(E(E.node('ShaderNodeTexCoord').outputs['Generated']))[2]; sky = ramp(up, [(0., 'ffc48f'), (.07, 'ffa98c'), (.2, 'e58fb4'), (.45, '9a78cc'), (1., '3f3f9a')]); cam = E(E.node('ShaderNodeLightPath').outputs[0])
    E.put(b.inputs[0], lerp('b3a6e6', sky, cam)); E.put(b.inputs[1], .9 + cam * .15); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .1
