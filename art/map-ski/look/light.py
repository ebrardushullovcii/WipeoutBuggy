"""A clear, late afternoon in the Alps: a low, warm sun, long blue shadows, a deep sky. The shadows are what makes white hills readable."""
from brush import *
SUN = V((-.62, -.60, .50)).normalized()
SKY = [(0., 'f6dcc0'), (.05, 'e4e2e0'), (.16, 'a9cdef'), (.42, '4f97de'), (1., '1f5cb8')]


def light(s):
    for o in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    l = bpy.data.lights.new('Afternoon', 'SUN'); l.energy = 4.; l.angle = .03; l.color = (1, .86, .68); o = bpy.data.objects.new('Sun', l); next(c for c in s.collection.children if c.name.startswith('10')).objects.link(o); o.location = SUN * 300; o.rotation_euler = SUN.to_track_quat('Z', 'Y').to_euler()
    w = s.world = bpy.data.worlds.new('Alpine sky'); w.use_nodes = True; E.nt = w.node_tree; b = w.node_tree.nodes['Background']; up = split(E(E.node('ShaderNodeTexCoord').outputs['Generated']))[2]; seen = E(E.node('ShaderNodeLightPath').outputs[0])
    E.put(b.inputs[0], lerp('86aef0', ramp(up, SKY), seen)); E.put(b.inputs[1], .62 + seen * .45); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.1
