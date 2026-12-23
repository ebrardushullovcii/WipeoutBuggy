"""Shared start of every script here. The modelling helpers are those of art/last-weapons, which the lightning link was made with.

The first argument of most scripts is the evolution: static-cling or hall-of-mirrors. HOME is its folder.
"""
import os
import sys

SRC_ = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(SRC_, '..', '..', '..'))
LAST, MORE = ART + '/last-weapons', ART + '/more-weapons'
sys.path.insert(0, SRC_); sys.dont_write_bytecode = True
import regions                                          # our own, before the helpers look for the older one
_make = os.makedirs
os.makedirs = lambda p, *a, **k: None if '/last-weapons/' in p.replace(os.sep, '/') else _make(p, *a, **k)
_file = __file__; __file__ = LAST + '/source/kit.py'
exec(open(__file__, encoding='utf8').read())
__file__ = _file; os.makedirs = _make
ARGS = sys.argv[1:]
NAME = ARGS[0] if ARGS and ARGS[0] in ('static-cling', 'hall-of-mirrors') else 'static-cling'
HOME = os.path.join(ART, 'evolutions', NAME); SRC = SRC_; ROOT = HOME; WORK = HOME + '/work'; os.makedirs(WORK, exist_ok=True)
MODEL = HOME + '/source/' + NAME.replace('-', '_') + '.py'
MATS = ['paint', 'glow', 'glass', 'hot']
GLASS = {'static-cling': .2, 'hall-of-mirrors': .60}     # how solid the glass is


def materials():
    """Paint, light that glows a little, light that glows a lot, and glass. All read the same two maps."""
    def image(kind, space):
        i = bpy.data.images.load(f'{SRC_}/maps/Evolutions_Bounce_{kind}.png', check_existing=True); i.colorspace_settings.name = space; i.pack(); return i
    paint, orm = image('Paint', 'sRGB'), image('ORM', 'Non-Color')
    for k in MATS:
        m = bpy.data.materials.new('M_Bounce_' + k.capitalize()); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; MAT[k] = m
        a = t.nodes.new('ShaderNodeTexImage'); a.image = paint; a.location = (-700, 300); t.links.new(a.outputs[0], b.inputs['Base Color'])
        o = t.nodes.new('ShaderNodeTexImage'); o.image = orm; o.location = (-700, -50)
        s = t.nodes.new('ShaderNodeSeparateColor'); s.location = (-380, -50); t.links.new(o.outputs[0], s.inputs[0])
        t.links.new(s.outputs[1], b.inputs['Roughness']); t.links.new(s.outputs[2], b.inputs['Metallic'])
        if k in ('glow', 'hot'): t.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = {'glow': .6, 'hot': 1.7}[k]
        if k == 'glass': b.inputs['Alpha'].default_value = GLASS[NAME]; m.surface_render_method = 'BLENDED'


def load(path):
    """Runs a model file in here and returns nothing: it brings FILE, LOOPS, build() and so on."""
    exec(compile(open(path, encoding='utf8').read(), path, 'exec'), globals())
