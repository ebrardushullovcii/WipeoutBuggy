"""Rigid pieces for the new maps. Blender metres, Z up, -Y front, 30 Hz."""

import sys, math, os, json
from math import sin, cos, pi, tau, radians
from pathlib import Path
from contextlib import contextmanager
import bpy, bmesh
import numpy as np
from mathutils import Vector as V, Matrix as M, Euler

sys.dont_write_bytecode = True
HOME = Path(__file__).resolve().parents[1]
ART = HOME.parents[1]
I = M.Identity(4)
T = M.Translation
X, Y, Z = (V(v) for v in [(1, 0, 0), (0, 1, 0), (0, 0, 1)])


def R(a):
    return a if isinstance(a, M) else Euler(a).to_matrix().to_4x4()


def scale(k):
    return M.Diagonal((*([k] * 3 if isinstance(k, (float, int)) else k), 1))


FRONT = (pi / 2, 0, 0)
ivory, white, dark, ink = "fff4da", "fffdf6", "282440", "101934"
red, orange, gold, honey = "eb3538", "ff721c", "ffbd16", "ffda54"
teal, mint, ice, sea = "00889c", "27ddc4", "a3f6ff", "145da2"
pink, rose, blush = "ff7996", "e53769", "ffb7aa"
both = (-1, 1)


def clamp(x):
    return max(0, min(x, 1))


def ease(x):
    t = clamp(x)
    return t * t * (3 - 2 * t)


class Shape:
    """Each solid is an island. Keep UVs inside its padded paint swatch across LODs."""

    def __init__(self, lod):
        self.lod, self.m, self.key = lod, I, "root"
        self.verts, self.faces, self.shade, self.uv = [], [], [], []
        self.joints = {"root": (0, 0, 0)}
        self.weights = {}

    @contextmanager
    def group(self, p=(0, 0, 0), a=I, k=1):
        old = self.m
        self.m = old @ T(p) @ R(a) @ scale(k)
        yield
        self.m = old

    def part(self, name, p=(0, 0, 0)):
        self.key = name
        self.joints[name] = tuple(self.m @ V(p))

    def n(self, high, minimum=5):
        return max(minimum, round(high * (1, 0.68, 0.42)[self.lod]))

    def add(self, verts, faces, paint, smooth=True):
        start = len(self.verts)
        coords = [self.m @ V(p) for p in verts]
        self.verts.extend(coords)
        self.weights.setdefault(self.key, []).extend(range(start, len(self.verts)))
        lo = min(p.z for p in coords)
        span = max(0.001, max(p.z for p in coords) - lo)
        for i, p in enumerate(coords):
            self.uv.append((paint, 0.5 + 0.32 * sin(p.x * 4 + p.y * 2), 0.18 + 0.64 * (p.z - lo) / span))
        for j, face in enumerate(faces):
            self.faces.append([start + i for i in face])
            self.shade.append(smooth if isinstance(smooth, bool) else smooth[j])

    def bands(self, rows, h, closed=False, smooth=True):
        v, f, sh = [], [], []
        ids = []
        for row in rows:
            ids.append(list(range(len(v), len(v) + len(row))))
            v.extend(row)
        for a, b in zip(ids, ids[1:] + ids[:1] if closed else ids[1:]):
            for j in range(max(len(a), len(b))):
                points = (a[j % len(a)], a[(j + 1) % len(a)], b[(j + 1) % len(b)], b[j % len(b)])
                f.append(list(dict.fromkeys(points)))
                sh.append(smooth)
        if not closed:
            for row in (ids[0][::-1], ids[-1]):
                if len(row) > 2:
                    f.append(row)
                    sh.append(False)
        self.add(v, f, h, sh)

    def lathe(self, p, profile, h, N=16, a=I, k=1, smooth=True):
        N = self.n(N)
        with self.group(p, a, k):
            self.bands(
                [
                    [(rad * cos(tau * i / N), rad * sin(tau * i / N), z) for i in range(N)]
                    if rad
                    else [(0, 0, z)]
                    for rad, z in profile
                ],
                h,
                smooth=smooth,
            )

    def ball(self, p, size, h, a=I, N=12):
        q = self.n(round(N * 0.6), 3)
        self.lathe(
            p,
            [(0, -1)] + [(sin(pi * j / q), -cos(pi * j / q)) for j in range(1, q)] + [(0, 1)],
            h,
            N,
            a,
            size,
        )

    def cyl(self, p, r, height, h, a=I, t=1, N=16):
        self.lathe(p, [(r, -height / 2), (r * t, height / 2)], h, N, a)

    def rod(self, p, q, r, h, t=1, N=9):
        u = V(q) - V(p)
        self.cyl(V(p) + u / 2, r, u.length, h, u.to_track_quat("Z", "Y").to_matrix().to_4x4(), t, N)

    def box(self, p, size, h, b=0, a=I):
        x, y, z = (q / 2 for q in size)
        b = min(x * 0.88, y * 0.88, z * 0.88, b) if self.lod < 2 else 0
        with self.group(p, a):

            def corners(x, y, z, k):
                return (
                    [(u * x, v * y, z) for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                    if not k
                    else [
                        (-x + k, -y, z),
                        (x - k, -y, z),
                        (x, -y + k, z),
                        (x, y - k, z),
                        (x - k, y, z),
                        (-x + k, y, z),
                        (-x, y - k, z),
                        (-x, -y + k, z),
                    ]
                )

            self.bands(
                [
                    corners(x - d, y - d, z0, b - d * 0.7)
                    for d, z0 in ([(b, -z), (0, b - z), (0, z - b), (b, z)] if b else [(0, -z), (0, z)])
                ],
                h,
                smooth=False,
            )

    def ring(self, p, r, b, h, a=I, N=24, lo=0, hi=tau):
        n = self.n(N, 8)
        k = self.n(7, 4)
        full = abs(hi - lo - tau) < 0.00001
        with self.group(p, a):
            rows = []
            for j in range(n if full else n + 1):
                A = lo + (hi - lo) * j / n
                rows.append(
                    [
                        (
                            (r + b * cos(tau * i / k)) * cos(A),
                            (r + b * cos(tau * i / k)) * sin(A),
                            -b * sin(tau * i / k),
                        )
                        for i in range(k)
                    ]
                )
            self.bands(rows, h, full)

    def tube(self, points, r, h, N=8):
        pts = list(map(V, points))
        rows = []
        n = self.n(N, 4)
        last = None
        for i, p in enumerate(pts):
            axis = (pts[min(i + 1, len(pts) - 1)] - pts[max(0, i - 1)]).normalized()
            u = (
                axis.orthogonal().normalized()
                if last is None
                else (last - axis * last.dot(axis)).normalized()
            )
            last = u
            v = axis.cross(u)
            radius = r[i] if isinstance(r, (list, tuple)) else r
            rows.append([p + radius * (u * cos(j * tau / n) + v * sin(j * tau / n)) for j in range(n)])
        self.bands(rows, h)

    def eyes(self, x, y, z, k=1):
        for j in both:
            self.ball((x + j * 0.25 * k, y, z), (0.17 * k, 0.113 * k, 0.226 * k), ink, N=12)
            if self.lod < 2:
                self.ball((x + (j * 0.25 - 0.045) * k, y - 0.095 * k, z + 0.08 * k), 0.055 * k, white, N=8)


def atlas(slug, colors, out):
    # A soft painted falloff within each tile. Leave a wide margin for the mips.
    assert len(colors) <= 64
    a = np.ones((512, 512, 4), np.float32)
    y, x = np.mgrid[:64, :64] / 63
    value = 0.816 + 0.245 * y + 0.031 * np.sin(x * pi) + 0.006 * np.cos(x * 120) * np.sin(y * 120)
    for i, key in enumerate(colors):
        tile = a[i // 8 * 64 : i // 8 * 64 + 64, i % 8 * 64 : i % 8 * 64 + 64, :3]
        tile[:] = np.minimum(1, (np.array(list(bytes.fromhex(key))) / 255) * value[:, :, None])
    image = bpy.data.images.new(slug + "-paint", 512, 512, alpha=False)
    image.pixels.foreach_set(a.ravel())
    file = out / (slug + "-paint.png")
    image.filepath_raw = str(file)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)
    image = bpy.data.images.load(str(file))
    image.pack()
    image.filepath_raw = "//" + file.name
    for f in image.packed_files:
        f.filepath = image.filepath_raw
    m = bpy.data.materials.new("M_" + "".join(q.title() for q in slug.split("-")))
    m.use_nodes = True
    tree = m.node_tree
    img = tree.nodes.new("ShaderNodeTexImage")
    img.image = image
    img.location = (-540, 280)
    shader = tree.nodes.get("Principled BSDF")
    tree.links.new(img.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.46
    return m


def skeleton(name, joints, clips):
    d = bpy.data.armatures.new(name + "Rig")
    a = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.mode_set(mode="EDIT")
    for key, p in joints.items():
        bone = d.edit_bones.new(key)
        bone.head = p
        bone.tail = V(p) + Y * 0.12
        if key != "root":
            bone.parent = d.edit_bones["root"]
    bpy.ops.object.mode_set(mode="OBJECT")
    d.display_type = "STICK"
    a.animation_data_create()
    for label, seconds, loop, pose in clips:
        act = bpy.data.actions.new(label)
        a.animation_data.action = act
        frames = round(30 * seconds)
        for i in range(frames + 1):
            q = pose((0 if loop and i == frames else i) / frames)
            for bone in a.pose.bones:
                loc, rot, k = q.get(bone.name, ((0, 0, 0), (0, 0, 0), 1))
                bone.location = loc
                bone.rotation_mode = "QUATERNION"
                bone.rotation_quaternion = Euler(rot).to_quaternion()
                bone.scale = (k, k, k) if isinstance(k, (float, int)) else k
                for attr in ("location", "rotation_quaternion", "scale"):
                    bone.keyframe_insert(attr, frame=1 + i, group=bone.name)
        act.use_frame_range = True
        act.frame_start, act.frame_end = 1, frames + 1
        act.use_cyclic = loop
        a.animation_data.action = None
        track = a.animation_data.nla_tracks.new()
        track.name = label
        track.strips.new(label, 1, act)
        track.mute = True
        for bone in a.pose.bones:
            bone.matrix_basis = I
    return a


def pose(t=(0, 0, 0), r=(0, 0, 0), s=1):
    return t, r, s


def build(slug, pieces, levels=3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out = HOME / slug
    out.mkdir(exist_ok=True)
    s = bpy.context.scene
    s.render.fps = 30
    s.render.image_settings.color_mode = "RGB"
    s.frame_start, s.frame_end = 1, 61
    models = {}
    for name, (draw, clips) in pieces.items():
        models[name] = []
        for lod in range(levels):
            shape = Shape(lod)
            draw(shape)
            models[name].append(shape)
    colors = sorted({h for variants in models.values() for item in variants for h, _, _ in item.uv})
    mat = atlas(slug, colors, out)
    for name, variants in models.items():
        clips = pieces[name][1]
        rig = skeleton(name, variants[0].joints, clips) if clips else None
        counts = []
        for i, item in enumerate(variants):
            label = name + "_LOD" + str(i)
            data = bpy.data.meshes.new(label)
            data.from_pydata(item.verts, [], item.faces)
            data.update()
            assert not data.validate(), label
            for face, smooth in zip(data.polygons, item.shade):
                face.use_smooth = smooth
            uv = data.uv_layers.new(name="UVMap")
            for loop in data.loops:
                h, u, v = item.uv[loop.vertex_index]
                tile = colors.index(h)
                uv.data[loop.index].uv = ((tile % 8 + u) / 8, (tile // 8 + v) / 8)
            obj = bpy.data.objects.new(label, data)
            s.collection.objects.link(obj)
            data.materials.append(mat)
            if rig:
                obj.parent = rig
                obj.modifiers.new("rig", "ARMATURE").object = rig
                for j, ids in item.weights.items():
                    obj.vertex_groups.new(name=j).add(ids, 1, "REPLACE")
            bm = bmesh.new()
            bm.from_mesh(data)
            assert all(e.is_manifold for e in bm.edges), label
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bmesh.ops.triangulate(bm, faces=list(bm.faces))
            assert min(f.calc_area() for f in bm.faces) > 1e-10, label
            bm.to_mesh(data)
            bm.free()
            counts.append(len(data.polygons))
            if not i:
                points = np.array(item.verts)
                print("BOUNDS", name, points.min(0).round(3), points.max(0).round(3))
            obj.hide_set(i != 0)
            obj.hide_render = i != 0
        print("TRIANGLES", name, counts, flush=True)
        assert all(a > b for a, b in zip(counts, counts[1:])), counts
    s.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (slug + ".blend")), compress=True)
    for o in s.objects:
        o.hide_set(False)
        o.hide_render = False
        if o.animation_data:
            for track in o.animation_data.nla_tracks:
                track.mute = False
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(
        filepath=str(out / (slug + ".glb")),
        export_format="GLB",
        export_yup=True,
        export_animation_mode="NLA_TRACKS",
        export_force_sampling=True,
        export_optimize_animation_size=False,
        export_optimize_animation_keep_anim_object=True,
        export_optimize_animation_keep_anim_armature=True,
        export_morph=False,
        export_image_format="AUTO",
    )
    # Blender can retain the last absolute location of a packed texture.
    sys.path.insert(0, str(ART))
    import privacy

    privacy.main("clean", [str(out / (slug + ".blend"))])
