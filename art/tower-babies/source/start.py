"""The mesh, rig and clip helpers of last-weapons, with the babies' own map. Every other script starts with this one."""
import os
import sys

SOURCE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(SOURCE); ART = os.path.dirname(HOME); LAST = ART + '/last-weapons'
sys.path.insert(0, SOURCE); sys.dont_write_bytecode = True
exec(compile(open(LAST + '/source/kit.py', encoding='utf8').read(), 'kit.py', 'exec'))      # SRC and ROOT become this folder, so it reads our regions


def materials():
    """The names the kit knows, all on the babies' map: paint, glow (a little light of its own) and hot (a lot)."""
    def image(name, space):
        i = bpy.data.images.load(SOURCE + '/maps/%s.png' % name, check_existing=True); i.colorspace_settings.name = space; i.pack(); return i
    paint, orm = image('Babies_Paint', 'sRGB'), image('Babies_ORM', 'Non-Color')
    for key in ('paint', 'glow', 'hot'):
        m = bpy.data.materials.new('M_Babies_' + key.capitalize()); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; MAT[key] = m
        c = t.nodes.new('ShaderNodeTexImage'); c.image = paint; c.location = (-700, 300); t.links.new(c.outputs[0], p.inputs['Base Color'])
        o = t.nodes.new('ShaderNodeTexImage'); o.image = orm; o.location = (-700, -50); s = t.nodes.new('ShaderNodeSeparateColor'); s.location = (-380, -50)
        t.links.new(o.outputs[0], s.inputs[0]); t.links.new(s.outputs[1], p.inputs['Roughness']); t.links.new(s.outputs[2], p.inputs['Metallic'])
        if key != 'paint': t.links.new(c.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = {'glow': .35, 'hot': 1.7}[key]


def gpu():
    """Graphics card if GPU=1 is set, otherwise the processor."""
    s = bpy.context.scene; s.cycles.device = 'CPU'
    if os.getenv('GPU'):
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL' if sys.platform == 'darwin' else 'OPTIX'; p.get_devices(); s.cycles.device = 'GPU'
        for d in p.devices: d.use = d.type == p.compute_device_type


def bring_seat(collection_name='SEAT from last-weapons, only to look at'):
    """The finished child seat with its level parts, without the first six babies."""
    c = bpy.data.collections.new(collection_name); bpy.context.scene.collection.children.link(c)
    keep = ('BabySeat', 'Seat_', 'Sign', 'Mobile')
    with bpy.data.libraries.load(LAST + '/roof-tower.blend') as (a, b): b.objects = [n for n in a.objects if n.startswith(keep) and '_LOD' not in n]
    for o in b.objects: c.objects.link(o)
    return {o.name: o for o in b.objects}
