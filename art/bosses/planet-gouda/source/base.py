"""Shared set-up for Planet Gouda. Sculpting, paint and unwrapping come from the other bosses (../../source/kit.py and giant.py), poses from ../../../more-enemies/source/kit.py."""
import sys, os, time, random, math, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); GOUDA = os.path.dirname(HERE); BOSS = os.path.join(os.path.dirname(GOUDA), 'source'); ART = os.path.dirname(os.path.dirname(GOUDA)); WORK = os.path.join(GOUDA, 'work'); os.makedirs(WORK, exist_ok=True)
import bpy, glob
for q in glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'python', 'lib', 'python*', 'site-packages')): sys.path.append(q)      # openvdb, when Blender runs as a Python module
def module(name, path):
    q = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(q); sys.modules[name] = m; q.loader.exec_module(m); return m
sys.path.insert(0, BOSS)
import kit
from kit import *
from giant import put, coords, soft, tint, st
import time, random, math
kit.MAPS = os.path.join(HERE, 'maps'); ROOT = GOUDA
my = module('mykit', os.path.join(ART, 'more-enemies', 'source', 'kit.py'))
FINE = float(os.getenv('FINE', '1'))      # below 1 is a quick, coarse build
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
T4 = Matrix.Translation


def cpu(s, samples):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False
kit.gpu = cpu


def solid_(name, prims, tris, mat, h=.06, pad=.15, **k): return solid(name, prims, int(tris), mat, h / FINE, pad, **k)
def save(p, **k): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=p, **k)


def quick(path, loc, target, lens=50, size=(900, 700), samples=20, exposure=0., bg=(.55, .68, .9), floor='d9c08a', world=.7):
    """A small Cycles picture on the processor, for looking while building."""
    s = bpy.context.scene; cpu(s, samples); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = exposure
    if 'QL_cam' not in bpy.data.objects:
        w = bpy.data.worlds.new('QL'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*bg, 1); w.node_tree.nodes['Background'].inputs[1].default_value = world
        l = bpy.data.lights.new('QL_sun', 'SUN'); l.energy = 4; l.angle = .08; l.color = (1, .93, .82); o = bpy.data.objects.new('QL_sun', l); s.collection.objects.link(o); o.rotation_euler = (.95, .1, -.55)
        c = bpy.data.objects.new('QL_cam', bpy.data.cameras.new('QL_cam')); s.collection.objects.link(c)
        me = bpy.data.meshes.new('QL_floor'); me.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('QL_floor', me); s.collection.objects.link(g); m = bpy.data.materials.new('QL_floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = rgb(floor); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m)
    c = bpy.data.objects['QL_cam']; c.location = loc; c.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 900; s.camera = c
    s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
