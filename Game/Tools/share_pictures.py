"""Finds pictures that were imported several times, keeps one of each and lets every material use that one. Run inside the Unreal editor after an import, by Share-Pictures.ps1.

The towers' own folder, the merged towers and the weapons each bring the same 4K paint, and every wheel of the buggy its own tyre. Each copy costs memory, loading time and room in the package.
Set WB_ONLY_LOOK=1 to only list them. Running it again finds nothing to do.
"""
import os, sys
import unreal as ue
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import import_memory  # Tools isn't on Unreal's list

EAL = ue.EditorAssetLibrary
ROOTS = ['/Game/Art/Crowd', '/Game/Art/Parts', '/Game/Art/Driver', '/Game/Art/Rider', '/Game/Art/Drivers', '/Game/Art/Cars']
SAME = ('srgb', 'compression_settings', 'lod_group', 'filter', 'address_x', 'address_y', 'mip_gen_settings', 'flip_green_channel')
MAGIC = bytes((0xb7, 0x75, 0x63, 0x62))


def file_of(package): return os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_content_dir()), package[len('/Game/'):] + '.uasset')


def fingerprint(path):
    """Unreal keeps the original picture in a compressed block that starts with the hash of what is in it (FCompressedBuffer). Same hash, same picture, to the last pixel."""
    data = open(path, 'rb').read(); best, at = None, data.find(MAGIC)
    while at >= 0:
        if at + 64 <= len(data):
            raw = int.from_bytes(data[at + 16:at + 24], 'big')
            if 0 < int.from_bytes(data[at + 24:at + 32], 'big') <= len(data) - at + 64 and (best is None or raw > best[0]): best = (raw, data[at + 32:at + 64].hex())
        at = data.find(MAGIC, at + 4)
    return best


def pictures():
    registry = ue.AssetRegistryHelpers.get_asset_registry(); registry.scan_paths_synchronous(ROOTS, True)
    for root in ROOTS:
        for a in registry.get_assets_by_path(root, True) or []:
            if str(a.asset_class_path.asset_name) == 'Texture2D': yield str(a.package_name)


def main():
    same = {}
    for p in pictures():
        size = os.path.getsize(file_of(p)); mark = fingerprint(file_of(p)) if size > 60000 else None
        if mark: same.setdefault(mark, []).append((size, p))
    saved = count = 0
    for found in sorted(same.values(), key=lambda f: f[0][1]):
        found.sort(key=lambda f: ('/Crowd/' not in f[1], '/round/' not in f[1], f[1]))  # the surfers' own one stays, because it's always there, then the tower's
        if len(found) > 1:
            g = dict(keep=found[0][1], more=found[1:])
            keep = EAL.load_asset(g['keep']); go = []
            for size, p in g['more']:
                t = EAL.load_asset(p)
                if t is None or t == keep: continue
                other = [s for s in SAME if t.get_editor_property(s) != keep.get_editor_property(s)]
                if other: ue.log(f'WB: {p} has another {", ".join(other)} than {g["keep"]}, so it stays'); continue
                go.append(t); saved += size; count += 1
            if not go: continue
            ue.log(f'WB: {g["keep"]} instead of {", ".join(t.get_path_name().split(".")[0] for t in go)}')
            if os.environ.get('WB_ONLY_LOOK'): continue
            if not EAL.consolidate_assets(keep, go): raise RuntimeError('could not share ' + g['keep'])
    ue.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
    import_memory.after_tool()  # where a copy was, a pointer to the kept picture lies now. The import has to know that this is on purpose, or it imports the copy again
    ue.log(f'WB: OK shared {count} pictures, {saved / 1e6:.0f} MB')


main()
