"""Would every level still find its pieces after a package from the cloud goes in? Changes nothing, and needs no Unreal.

    python check_package.py --desktop <Development> <Shipping> <proof folder>
    python check_package.py --symbols <Shipping package>
    python check_package.py <Content folder> [--del <file, folder or @list.txt>]... [--tar <package.tar>]...

Give it what the package's guide says: what to delete, and what to unpack. It reads all levels and all new pieces, and names what they
point to that wouldn't be there. The usual suspect is a paint outside the map's own folder, like Art/Materials/MI_Moon_paint_Both,
which the import makes for flags and sails. Without it, they'd be plain gray in the game."""
import os, re, struct, sys, tarfile

NUMBER = re.compile(r'_(0|[1-9][0-9]*)$')  # Unreal keeps Barn_roof_3 as the name Barn_roof plus the number 3
inside = lambda p: re.sub(r'^(\./)?(Game/)?(Content/)?', '', p.strip().replace('\\', '/')).rstrip('/')
asset = lambda p: re.sub(r'\.(uasset|umap)$', '', p).lower()
last = lambda p: NUMBER.sub('', p.rsplit('/', 1)[-1])
brothers = lambda names: {NUMBER.sub('', n) for n in names if NUMBER.search(n)}


def main(content, *rest):
    tars, delete = [], []
    for option, value in zip(rest[::2], rest[1::2]):
        if option == '--tar': tars.append(value)
        elif option != '--del': sys.exit(__doc__)
        elif value[0] == '@': delete += [inside(l) for l in open(value[1:], encoding='utf-8') if l.strip()]
        else: delete.append(inside(value))
    there = {os.path.relpath(os.path.join(d, f), content).replace('\\', '/') for d, _, F in os.walk(content) for f in F if f.endswith(('.uasset', '.umap'))}
    gone = {p for p in there if any(p == x or p.startswith(x + '/') for x in delete)}
    new = {}
    for t in tars:
        with tarfile.open(t) as files:
            new.update({inside(m.name): files.extractfile(m).read() for m in files if m.isfile() and m.name.endswith(('.uasset', '.umap'))})
    after = (there - gone) | set(new)
    print(f'{len(there)} files now, {len(gone)} go, {len(new)} come, {len(after)} after that')
    names, old = {asset(p) for p in after}, {asset(p) for p in gone}
    folders = {n[:i] for n in names for i in range(len(n)) if n[i] == '/'}
    known, lost, missing = names | brothers(names) | folders, old | brothers(old), {}
    for p in after:
        if p not in new and not p.startswith(('Maps/', 'Art/Maps/', 'Art/Race/')): continue
        data = new.get(p) or open(os.path.join(content, p), 'rb').read()
        for r in {r.decode().rstrip('/') for r in re.findall(rb'/Game/([A-Za-z0-9_\-/]+)', data)}:
            # A piece also remembers its own name from before the import moved it
            if r.lower() not in known and last(r.lower()) != last(asset(p)): missing.setdefault(r, []).append(p)
    seen = {r: P for r, P in missing.items() if not all(asset(p).endswith('_solid') for p in P)}
    for r, P in sorted(missing.items()):
        print(f'  {"MISSING" if r in seen else "missing, but only on shapes nobody sees"}: {r}{" (deleted)" if r.lower() in lost else ""}, used by {", ".join(P[:3])}{f" and {len(P) - 3} more" if len(P) > 3 else ""}')
    print(f'{len(seen)} thing{"s" if len(seen) > 1 else ""} would be missing in the game' if seen else 'Everything finds its pieces')
    return bool(seen)


if __name__ == '__main__':
    if sys.argv[1:2] in (["--desktop"], ["--symbols"]):
        from pathlib import Path
        import desktop_release
        try:
            if sys.argv[1] == "--symbols" and len(sys.argv) == 3:
                print(desktop_release.symbols(Path(sys.argv[2])))
            elif sys.argv[1] == "--desktop" and len(sys.argv) == 5:
                desktop_release.desktop(*map(Path, sys.argv[2:]))
            else:
                sys.exit("Use --desktop DEVELOPMENT SHIPPING PROOF or --symbols SHIPPING")
        except (ValueError, OSError, KeyError, TypeError, struct.error) as exc:
            sys.exit(f"Desktop check failed: {exc}")
        sys.exit(0)
    if len(sys.argv) < 2 or len(sys.argv) % 2: sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
