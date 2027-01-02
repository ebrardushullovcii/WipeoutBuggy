#!/usr/bin/env python3
"""Counts triangles, materials, textures, GPU VRAM, and bones for Wipeout Buggy models.

Pure Python standard library for .glb files, map export folders, and UI textures.
Optional --blender mode inspects .blend files read-only (never saves any .blend) using
the same selection and tier-visibility rules as Game/Tools/export_*.py and bake_*.py.

Examples:
  # Count any single .glb or folder of .glb files
  python3 Game/Tools/count_models.py path/to/model.glb
  python3 Game/Tools/count_models.py Game/ArtCache/weapons/baked/pieces

  # Count a map export folder containing layout.json + .glb files
  python3 Game/Tools/count_models.py --map Game/ArtCache/map

  # Full project audit across art/ (GLBs + UI screens; add --blender to also inspect .blend-only models)
  python3 Game/Tools/count_models.py --audit --art art
  python3 Game/Tools/count_models.py --audit --art art --blender blender --json report.json
"""
import argparse
import glob
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path


def parse_image_info(raw):
    """Return (width, height, channels, fmt) from PNG or JPEG header bytes."""
    if raw[:8] == b'\x89PNG\r\n\x1a\n' and len(raw) >= 26:
        w, h, _depth, color_type = struct.unpack('>IIBB', raw[16:26])
        ch = {0: 1, 2: 3, 3: 3, 4: 2, 6: 4}.get(color_type, 4)
        return w, h, ch, 'PNG'
    if raw[:2] == b'\xff\xd8':
        i, n = 2, len(raw)
        while i + 4 < n:
            if raw[i] != 0xFF:
                i += 1
                continue
            while i < n and raw[i] == 0xFF:
                i += 1
            if i >= n:
                break
            marker = raw[i]
            i += 1
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                continue
            if marker == 0xDA or i + 2 > n:
                break
            length = struct.unpack('>H', raw[i:i + 2])[0]
            if length < 2:
                break
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w, comp = struct.unpack('>HHB', raw[i + 3:i + 8])
                return w, h, comp, 'JPEG'
            i += length
    return 0, 0, 4, 'UNKNOWN'


def ue_texture_vram_bytes(w, h, channels=3, kind='default'):
    """Estimate Unreal GPU VRAM in bytes (including ~4/3x mipmap chain where mips are generated).

    Kinds match Game/Tools/build_round.py and build_merged.py:
      - default: TC_DEFAULT -> BC1 (0.5 B/px) for RGB, BC3 (1.0 B/px) for RGBA, + mips
      - bc7:     TC_BC7 -> 1.0 B/px + mips
      - ui:      TC_EDITOR_ICON -> uncompressed RGBA8 (4.0 B/px) + mips
      - exr_f16: TC_HDR -> RGBA16F (8.0 B/px), no mips
      - exr_f32: TC_HDR_F32 -> RGBA32F (16.0 B/px), no mips
    """
    px = w * h
    if px <= 0:
        return 0
    if kind == 'exr_f16':
        return px * 8
    if kind == 'exr_f32':
        return px * 16
    if kind == 'ui':
        return int(px * 4.0 * 4 / 3)
    if kind == 'bc7':
        return int(px * 1.0 * 4 / 3)
    bpp = 1.0 if channels == 4 else 0.5
    return int(px * bpp * 4 / 3)


def read_glb(path):
    with open(path, 'rb') as f:
        data = f.read()
    if len(data) < 20 or data[:4] != b'glTF':
        raise ValueError(f'Not a GLB file: {path}')
    json_len = struct.unpack('<I', data[12:16])[0]
    j = json.loads(data[20:20 + json_len])
    bin_off = 20 + json_len
    bin_data = data[bin_off + 8:] if bin_off + 8 <= len(data) else b''
    return j, bin_data


def prim_tris(j, prim):
    mode = prim.get('mode', 4)
    if 'indices' in prim:
        cnt = j['accessors'][prim['indices']]['count']
    else:
        pos = prim.get('attributes', {}).get('POSITION')
        cnt = j['accessors'][pos]['count'] if pos is not None else 0
    if mode == 4:
        return cnt // 3
    if mode in (5, 6):
        return max(0, cnt - 2)
    return 0


def prim_verts(j, prim):
    pos = prim.get('attributes', {}).get('POSITION')
    return j['accessors'][pos]['count'] if pos is not None else 0


def count_glb(path):
    """Count triangles, vertices, materials, embedded textures/VRAM, bones, and clips in a .glb."""
    j, bin_data = read_glb(path)
    nodes = j.get('nodes', [])
    meshes = j.get('meshes', [])
    materials = j.get('materials', [])
    images = j.get('images', [])
    bvs = j.get('bufferViews', [])
    skins = j.get('skins', [])
    anims = j.get('animations', [])

    mesh_tris, mesh_verts, mesh_mats = [], [], []
    for m in meshes:
        prims = m.get('primitives', [])
        mesh_tris.append(sum(prim_tris(j, p) for p in prims))
        mesh_verts.append(sum(prim_verts(j, p) for p in prims))
        mesh_mats.append({p['material'] for p in prims if 'material' in p})

    total_tris = total_verts = 0
    used_mats = set()
    node_rows = []
    for idx, n in enumerate(nodes):
        if 'mesh' not in n:
            continue
        mi = n['mesh']
        t, v, ms = mesh_tris[mi], mesh_verts[mi], mesh_mats[mi]
        total_tris += t
        total_verts += v
        used_mats |= ms
        node_rows.append({
            'name': n.get('name', f'node_{idx}'),
            'tris': t,
            'verts': v,
            'mats': len(ms) or len(meshes[mi].get('primitives', [])),
            'skinned': 'skin' in n,
        })

    img_rows, seen_hashes, total_vram = [], set(), 0
    for idx, im in enumerate(images):
        if 'bufferView' not in im:
            continue
        bv = bvs[im['bufferView']]
        off = bv.get('byteOffset', 0)
        raw = bin_data[off:off + bv['byteLength']]
        h = hashlib.sha1(raw).hexdigest()[:12]
        w, ht, ch, fmt = parse_image_info(raw)
        vram = ue_texture_vram_bytes(w, ht, ch)
        dup = h in seen_hashes
        seen_hashes.add(h)
        if not dup:
            total_vram += vram
        img_rows.append({
            'name': im.get('name', f'img_{idx}'),
            'w': w, 'h': ht, 'ch': ch, 'fmt': fmt,
            'vram_bytes': vram, 'hash': h, 'dup': dup,
        })

    bones = max((len(s.get('joints', [])) for s in skins), default=0)
    anim_frames = 0
    for a in anims:
        t_min, t_max = 1e9, -1e9
        for s in a.get('samplers', []):
            acc = j['accessors'][s['input']]
            if 'min' in acc and 'max' in acc:
                t_min = min(t_min, acc['min'][0])
                t_max = max(t_max, acc['max'][0])
        if t_max >= t_min:
            anim_frames += int(round((t_max - t_min) * 30)) + 1

    return {
        'path': str(path),
        'file': os.path.basename(path),
        'tris': total_tris,
        'verts': total_verts,
        'mesh_nodes': len(node_rows),
        'materials': len(used_mats) if used_mats else len(materials),
        'images': [im for im in img_rows if not im['dup']],
        'vram_mb': round(total_vram / (1024 * 1024), 2),
        'bones': bones,
        'anim_clips': len(anims),
        'anim_frames': anim_frames,
        'nodes': node_rows,
    }


def count_map_export(folder):
    """Count a map export directory containing layout.json and exported .glb files."""
    layout_path = os.path.join(folder, 'layout.json')
    if not os.path.exists(layout_path):
        raise FileNotFoundError(f'No layout.json in {folder}')
    layout = json.load(open(layout_path, encoding='utf8'))
    meshes_meta = {m['file']: m for m in layout['meshes'].values()}
    place_counts = defaultdict(int)
    plant_counts = defaultdict(int)
    for p in layout['places']:
        if p['role'] == 'plant':
            plant_counts[p['mesh']] += 1
        elif p['mesh']:
            place_counts[p['mesh']] += 1

    pieces = []
    tot_placed = tot_nanite = tot_non_nanite = 0
    unique_imgs = {}
    for mf, meta in meshes_meta.items():
        glb = os.path.join(folder, mf + '.glb')
        cnt = place_counts.get(mf, 0)
        role = meta['role']
        if not cnt or not os.path.exists(glb) or (role == 'solid' and mf.endswith('_Solid')):
            continue
        st = count_glb(glb)
        is_nanite = role not in ('pool', 'falls', 'tank_trim')
        placed_tris = st['tris'] * cnt
        tot_placed += placed_tris
        if is_nanite:
            tot_nanite += placed_tris
        else:
            tot_non_nanite += placed_tris
        for im in st['images']:
            unique_imgs[im['hash']] = im['vram_bytes']
        pieces.append({
            'mesh': mf, 'role': role, 'nanite': is_nanite,
            'tris': st['tris'], 'count': cnt, 'placed_tris': placed_tris,
            'materials': st['materials'], 'vram_mb': st['vram_mb'],
        })
    pieces.sort(key=lambda x: -x['placed_tris'])
    return {
        'folder': str(folder),
        'unique_meshes': len(pieces),
        'mesh_placements': sum(place_counts.values()),
        'plant_placements': sum(plant_counts.values()),
        'plant_counts': dict(plant_counts),
        'placed_tris': tot_placed,
        'nanite_tris': tot_nanite,
        'non_nanite_tris': tot_non_nanite,
        'vram_mb': round(sum(unique_imgs.values()) / (1024 * 1024), 2),
        'top_pieces': pieces[:20],
    }


def count_ui_screens(art_dir):
    """Count UI/photo screen textures matching Game/Tools/build_round.py make_screens()."""
    img_root = os.path.join(art_dir, 'screens')
    if not os.path.isdir(img_root):
        return None
    photos, uis = [], []
    for f in ('title', 'overview', 'race-finish', 'race-map', 'race-start', 'attack', 'nana', 'drive-jump', 'drive-open', 'buggy-side', 'garage'):
        p = os.path.join(img_root, 'img', 'bg', f + '.jpg')
        if os.path.exists(p):
            photos.append(p)
    for rel in ('map-redwater/renders/look-harbour.png', 'map-dam/renders/look-01-town-and-dam.jpg', *(f'map-{m}/renders/overview.jpg' for m in ('ship', 'corn', 'airport', 'ski', 'moon')), 'race-canyon/renders/1-start.jpg'):
        p = os.path.join(art_dir, rel)
        if os.path.exists(p):
            photos.append(p)
    for p in sorted(glob.glob(os.path.join(art_dir, 'drivers', '*', 'renders', 'hero.png'))):
        if 'nana-nitro' not in p:
            photos.append(p)
    for car in ('motorcycle', 'monster-truck', 'tow-truck', 'ice-cream-truck', 'lawnmower', 'bumper-car', 'swan-boat', 'dragster', 'stretch-limo', 'snow-cat', 'popcorn-harvester', 'runaway-piano', 'lost-luggage', 'flying-saucer'):
        for shot in ('side', 'hero'):
            p = os.path.join(art_dir, car, 'renders', shot + '.png')
            if os.path.exists(p):
                photos.append(p)
    photos += sorted(glob.glob(os.path.join(art_dir, 'screens', 'ways', '*.jpg')) + glob.glob(os.path.join(art_dir, 'screens', 'islands', '*.jpg')))
    photos += sorted(glob.glob(os.path.join(art_dir, 'road-trip', 'lands', 'trip-*.jpg')))
    title_car = os.path.join(img_root, 'img', 'props', 'title-car.png')
    if os.path.exists(title_car):
        uis.append(title_car)
    patterns = (
        glob.glob(os.path.join(img_root, 'unreal', '*.png'))
        + glob.glob(os.path.join(img_root, 'img', 'icons', '*.png'))
        + glob.glob(os.path.join(img_root, 'unreal', 'towers', '*.png'))
        + [
            os.path.join(img_root, 'img', 'props', 'buggy.png'),
            os.path.join(img_root, 'img', 'props', 'tank-3.png'),
            os.path.join(img_root, 'img', 'props', 'qbox.png'),
            os.path.join(img_root, 'img', 'bg', 'build-clean-5.jpg'),
            os.path.join(img_root, 'img', 'bg', 'late.jpg'),
        ]
    )
    for p in patterns:
        bn = os.path.basename(p)
        if os.path.exists(p) and 'race' not in bn and bn != 'logo.png':
            uis.append(p)

    def measure(files, kind):
        tot = 0
        for p in files:
            with open(p, 'rb') as f:
                w, h, ch, _ = parse_image_info(f.read(65536))
            tot += ue_texture_vram_bytes(w, h, ch, kind)
        return round(tot / (1024 * 1024), 2)

    return {
        'photos_count': len(photos),
        'photos_bc7_mb': measure(photos, 'bc7'),
        'ui_count': len(uis),
        'ui_rgba8_mb': measure(uis, 'ui'),
        'ui_if_bc7_mb': measure(uis, 'bc7'),
    }


BLENDER_SNIPPET = r"""
import bpy, json, os, re, sys

art, out_json, *targets = sys.argv[sys.argv.index('--') + 1:]

def tris(me):
    me.calc_loop_triangles()
    return len(me.loop_triangles)

def used_mats(me):
    if not me.materials: return []
    u = {p.material_index for p in me.polygons}
    return [me.materials[i] for i in sorted(u) if i < len(me.materials) and me.materials[i]]

def textures(mats):
    seen = {}
    for m in mats:
        if not m or not m.node_tree: continue
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                im = n.image
                w, h = int(im.size[0]), int(im.size[1])
                ch = 4 if im.depth == 32 else 3
                seen[(im.name, w, h)] = {'name': im.name, 'w': w, 'h': h, 'ch': ch, 'vram_bytes': int(w * h * (1.0 if ch == 4 else 0.5) * 4 / 3)}
    return list(seen.values())

res = {}
for rel in targets:
    p = rel if os.path.isabs(rel) else os.path.join(art, rel)
    if not os.path.exists(p):
        continue
    bpy.ops.wm.open_mainfile(filepath=p, load_ui=False)
    ms = [o for o in bpy.data.objects if o.type == 'MESH' and '_Col_' not in o.name and not o.get('collision') and not any('Studio' in c.name for c in o.users_collection)]
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and not any('Studio' in c.name for c in o.users_collection)]
    lods = {}
    all_mats = set()
    for lv in range(4):
        lm = [o for o in ms if (('_LOD' not in o.name or '_LOD0' in o.name) if lv == 0 else f'_LOD{lv}' in o.name)]
        if lm:
            lods[f'lod{lv}'] = sum(tris(o.data) for o in lm)
    for o in ms:
        all_mats.update(used_mats(o.data))
    tex = textures(all_mats)
    res[rel] = {
        'lods': lods,
        'mesh_objects': len(ms),
        'materials': len(all_mats),
        'bones': max((len(r.data.bones) for r in rigs), default=0),
        'textures': [(t['w'], t['h'], t['ch']) for t in tex],
        'vram_mb': round(sum(t['vram_bytes'] for t in tex) / (1024 * 1024), 2),
    }

with open(out_json, 'w', encoding='utf8') as f:
    json.dump(res, f, indent=2)
"""


def run_blender_inspect(blender_exe, art_dir, blend_paths):
    """Run one low-priority read-only Blender pass (-t 2, --factory-startup) to count .blend files."""
    if not blend_paths:
        return {}
    with tempfile.TemporaryDirectory() as td:
        script = os.path.join(td, 'inspect.py')
        out_json = os.path.join(td, 'out.json')
        with open(script, 'w', encoding='utf8') as f:
            f.write(BLENDER_SNIPPET)
        cmd = [blender_exe, '-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', script, '--', art_dir, out_json, *blend_paths]
        if os.name == 'posix':
            cmd = ['nice', '-n', '15', *cmd]
        subprocess.run(cmd, check=True)
        return json.load(open(out_json, encoding='utf8'))


def print_glb_table(rows):
    rows = sorted(rows, key=lambda r: -r['tris'])
    print(f"{'File':42} {'Tris':>9} {'Mats':>5} {'Bones':>5} {'Clips':>5} {'VRAM MB':>8}  Textures")
    print('-' * 105)
    for r in rows:
        tex = ', '.join(f"{im['w']}x{im['h']}" for im in r['images'][:4]) or '-'
        print(f"{r['file'][:42]:42} {r['tris']:9,} {r['materials']:5} {r['bones']:5} {r['anim_clips']:5} {r['vram_mb']:8.2f}  {tex}")
    print('-' * 105)
    print(f"Total: {len(rows)} files, {sum(r['tris'] for r in rows):,} tris")


def main():
    repo_root = Path(__file__).resolve().parents[2]
    ap = argparse.ArgumentParser(description='Count triangles, materials, textures, VRAM, and bones for Wipeout Buggy models.')
    ap.add_argument('paths', nargs='*', help='GLB file(s) or folder(s) of GLB files to count.')
    ap.add_argument('--map', metavar='DIR', help='Map export directory containing layout.json and .glb files.')
    ap.add_argument('--audit', action='store_true', help='Audit GLBs and UI textures under --art.')
    ap.add_argument('--art', default=str(repo_root / 'art'), help='Path to the art/ folder (default: <repo>/art).')
    ap.add_argument('--blender', metavar='EXE', help='Optional Blender executable to also count .blend files read-only.')
    ap.add_argument('--blend', nargs='*', default=[], help='Specific .blend file(s) (relative to --art or absolute) to inspect with --blender.')
    ap.add_argument('--json', metavar='OUT', help='Write full machine-readable results to JSON.')
    args = ap.parse_args()

    report = {}

    if args.map:
        m = count_map_export(args.map)
        report['map'] = m
        print(f"Map {m['folder']}: {m['unique_meshes']} meshes, {m['mesh_placements']} mesh placements + {m['plant_placements']} plants")
        print(f"  Placed tris: {m['placed_tris']:,} (Nanite: {m['nanite_tris']:,}, Non-Nanite: {m['non_nanite_tris']:,}), Textures: {m['vram_mb']:.2f} MB")
        print('  Top 15 heaviest placed meshes:')
        for p in m['top_pieces'][:15]:
            print(f"    {p['mesh']:32} role={p['role']:9} nanite={str(p['nanite']):5} {p['tris']:8,} x {p['count']:4} = {p['placed_tris']:10,} tris | mats={p['materials']}")

    glb_files = []
    for p in args.paths:
        if os.path.isdir(p):
            for root, _dirs, files in os.walk(p):
                for fn in sorted(files):
                    if fn.endswith('.glb'):
                        glb_files.append(os.path.join(root, fn))
        elif p.endswith('.glb') and os.path.exists(p):
            glb_files.append(p)

    if args.audit:
        for root, dirs, files in os.walk(args.art):
            dirs[:] = [d for d in dirs if d != 'work']
            for fn in sorted(files):
                if fn.endswith('.glb'):
                    glb_files.append(os.path.join(root, fn))
        ui = count_ui_screens(args.art)
        if ui:
            report['screens'] = ui
            print(f"\nScreens/UI: {ui['photos_count']} photos (TC_BC7) = {ui['photos_bc7_mb']:.1f} MB; "
                  f"{ui['ui_count']} UI assets (TC_EDITOR_ICON RGBA8) = {ui['ui_rgba8_mb']:.1f} MB "
                  f"(would be {ui['ui_if_bc7_mb']:.1f} MB as TC_BC7)")

    if glb_files:
        rows = [count_glb(p) for p in glb_files]
        report['glbs'] = rows
        print()
        print_glb_table(rows)

    if args.blend:
        if not args.blender:
            sys.exit('--blend requires --blender <path-to-blender>')
        bres = run_blender_inspect(args.blender, args.art, args.blend)
        report['blends'] = bres
        print('\nBlend inspection (read-only):')
        for k, v in sorted(bres.items(), key=lambda kv: -kv[1]['lods'].get('lod0', 0)):
            print(f"  {k:48} lods={v['lods']} mats={v['materials']:2} bones={v['bones']:3} vram={v['vram_mb']:5.1f} MB")

    if args.json:
        with open(args.json, 'w', encoding='utf8') as f:
            json.dump(report, f, indent=2)
        print(f'\nWrote {args.json}')


if __name__ == '__main__':
    main()
