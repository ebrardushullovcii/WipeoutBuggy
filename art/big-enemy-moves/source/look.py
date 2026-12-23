"""Light, camera and finished characters in the saved clips, for pictures.py and film.py."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from rigs import *
from PIL import Image


def light(s, ground=True, size=60, samples=8, sand=(.80, .62, .40)):
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.7, .85, 1, 1); b.inputs[1].default_value = .8
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 3.5; l.angle = .05; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.8, 0, -.5)
    if ground:
        g = bpy.data.meshes.new('g'); g.from_pydata([(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [], [(0, 1, 2, 3)])
        m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*sand, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; g.materials.append(m)
        s.collection.objects.link(bpy.data.objects.new('g', g))
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 3
    s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.resolution_percentage = 100


def camera(s, at, size, az=-28, up=.18, lens=60, w=360, h=420):
    c = s.camera or bpy.data.objects.new('c', bpy.data.cameras.new('c'))
    if not s.camera: s.collection.objects.link(c); s.camera = c
    c.data.lens = lens; c.data.clip_end = 500
    s.render.resolution_x, s.render.resolution_y = w, h
    d = size / (2 * (18 * min(1, h / w) / lens))
    a = radians(az); c.location = V(at) + V((sin(a), -cos(a), up)).normalized() * d
    c.rotation_euler = (V(at) - c.location).to_track_quat('-Z', 'Y').to_euler()


def shot(s, path=None):
    path = '/tmp/shot-%d.png' % __import__('os').getpid()      # own file, because several run at once
    s.render.filepath = path; bpy.ops.render.render(write_still=True); return Image.open(path).convert('RGB')


def sheet(images, cols, path):
    w, h = images[0].size; r = (len(images) + cols - 1) // cols; o = Image.new('RGB', (w * cols, h * r))
    for i, m in enumerate(images): o.paste(m, (i % cols * w, i // cols * h))
    o.save(path); print('OUT', path, o.size)


class Actor(Rig):
    """A finished character who plays the clips of guilty.blend, carry-off.blend and wrestling.blend, or his own old ones."""
    def __init__(self, who, at=(0, 0, 0), turned=0):
        super().__init__(who)
        for f in ('guilty', 'carry-off', 'wrestling'):
            with bpy.data.libraries.load('%s/%s.blend' % (HOME, f)) as (src, dst): dst.actions = [a for a in src.actions if a.startswith(who + '_')]
            self.actions.update({a.name.split('.')[0][len(who) + 1:]: a for a in dst.actions})
        self.stand(at, turned)

    def stand(self, at, turned=None):
        self.arm.location = at
        if turned is not None: self.arm.rotation_mode, self.arm.rotation_euler = 'XYZ', (0, 0, radians(turned))

    def play(self, clip, t):
        """The scene's frame moves along, so everybody else has to be given his moment in the same call: see moment()."""
        for q in self.arm.pose.bones: q.matrix_basis = Matrix.Identity(4)
        d = self.arm.animation_data
        d.action = self.actions[clip]
        d.action_slot = d.action.slots[0]
        bpy.context.scene.frame_set(int(t) + 1)
        self.keep = {q.name: q.matrix_basis.copy() for q in self.arm.pose.bones}
        d.action = None


def moment(*who):
    """(actor, clip, t) for everybody. Each can be at a different moment."""
    for a, clip, t in who: a.play(clip, t)
    for a, _, _ in who: a.put(a.keep)
