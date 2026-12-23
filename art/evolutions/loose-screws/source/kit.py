"""The modelling kit of more-weapons, with its fourth atlas (flamingo, saws) and this evolution's own small one as a fourth material, 'extra'.

Only reads more-weapons/source. Metres, Z up, fronts face -Y, 24 fps.
"""
import glob
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
PARENT = os.path.join(ART, 'more-weapons', 'source')
sys.dont_write_bytecode = True


def _load(folder, name):
    spec = importlib.util.spec_from_file_location('evo_' + name, os.path.join(folder, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_text = open(os.path.join(PARENT, 'kit.py'), encoding='utf8').read()
for _a, _b in (("from regions import R as REG", "REG={}"), ("WORK=ROOT+'/work'", "ROOT=HOME;WORK=ROOT+'/work'"), ("ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []", "ARGS=sys.argv[1:]")):
    assert _a in _text, 'the shared kit has changed: ' + _a
    _text = _text.replace(_a, _b)
__file__ = os.path.join(PARENT, 'kit.py')
exec(_text)
ROOT, SRC = HOME, HERE
MATS = ['paint', 'glow', 'glass', 'extra']
OWN = _load(HERE, 'regions')
REG = {**_load(PARENT, 'regions5').R, **OWN.R}


def materials():
    """M_Weapons5_* are the parents' own materials, so the game loads them once. The extra one is new."""
    def image(folder, name, space='sRGB'):
        i = bpy.data.images.load(os.path.join(folder, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space
        i.pack()
        return i
    maps = {k: (image(PARENT, 'Weapons5_Paint'), image(PARENT, 'Weapons5_ORM', 'Non-Color')) for k in MATS[:3]}
    maps['extra'] = image(HERE, OWN.NAME + '_Paint'), image(HERE, OWN.NAME + '_ORM', 'Non-Color')
    for key, name in zip(MATS, ('M_Weapons5_Paint', 'M_Weapons5_Glow', 'M_Weapons5_Glass', 'M_%s_Paint' % OWN.NAME)):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        t = m.node_tree
        s = t.nodes['Principled BSDF']
        a = t.nodes.new('ShaderNodeTexImage'); a.image = maps[key][0]; a.location = (-700, 300)
        o = t.nodes.new('ShaderNodeTexImage'); o.image = maps[key][1]; o.location = (-700, -50)
        q = t.nodes.new('ShaderNodeSeparateColor'); q.location = (-380, -50)
        t.links.new(a.outputs[0], s.inputs['Base Color']); t.links.new(o.outputs[0], q.inputs[0])
        t.links.new(q.outputs[1], s.inputs['Roughness']); t.links.new(q.outputs[2], s.inputs['Metallic'])
        if key == 'glow':
            t.links.new(a.outputs[0], s.inputs['Emission Color']); s.inputs['Emission Strength'].default_value = .55
        if key == 'glass':
            s.inputs['Alpha'].default_value = .2; m.surface_render_method = 'BLENDED'
        MAT[key] = m


class using:
    """with using(b, 'extra'): the faces made inside get that material"""
    def __init__(s, b, mat): s.b, s.mat = b, mat
    def __enter__(s): s.old, s.b.mat = s.b.mat, s.mat
    def __exit__(s, *a): s.b.mat = s.old


def bones_up(d):
    """name: (place, parent). All bones point up, so squashing one never shears it."""
    return {k: (h, V(h) + Z * .12, p) for k, (h, p) in d.items()}


def rot(ax, deg): return Matrix.Rotation(radians(deg), 4, ax)
def scl(x, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))
def at(p, M): return Matrix.Translation(V(p)) @ M @ Matrix.Translation(-V(p))
def move(v): return Matrix.Translation(V(v))


def look_setup(px=640, spp=12):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 4
    s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    def sun(e, c, r):
        l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .25; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(a) for a in r]
    sun(3.8, (1, .94, .84), (46, 0, -34)); sun(1.2, (.75, .88, 1), (58, 0, 55)); sun(2.2, (.8, .95, 1), (-62, 0, 20))
    s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.6, .78, 1, 1); w.inputs[1].default_value = .7
