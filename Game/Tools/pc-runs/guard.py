"""Looks at the owner's own files before and after a test, and says whether one of them changed. Never writes to them.

  guard.py look <out.json> [the folder "Windows" of the copy the owner plays]
  guard.py compare <before.json> <after.json>     exit code 1 when anything differs

What it looks at:
  - his save folder, %LOCALAPPDATA%/WipeoutBuggy, every file, byte for byte (SHA-256). A Shipping build keeps its settings and crashes there too
  - the picture settings of the copy he plays, WipeoutBuggy/Saved/Config in it
  - his desktop: only the names of what lies there, because a problem report could land on it

The lists hold names inside those folders and checksums, never the folders' own paths.
"""
import hashlib, json, os, sys


def files(root):
    out = {}
    if not root or not os.path.isdir(root):
        return None
    for folder, _, names in os.walk(root):
        for n in names:
            p = os.path.join(folder, n)
            try:
                h = hashlib.sha256()
                with open(p, 'rb') as f:
                    for block in iter(lambda: f.read(1 << 20), b''):
                        h.update(block)
                out[os.path.relpath(p, root).replace('\\', '/')] = h.hexdigest()
            except OSError as e:
                out[os.path.relpath(p, root).replace('\\', '/')] = f'unreadable: {type(e).__name__}'
    return out


def desktops():
    seen, home = {}, os.environ.get('USERPROFILE', '')
    for d in {os.path.join(home, 'Desktop'), os.path.join(os.environ.get('OneDrive', home), 'Desktop'), os.path.join(os.environ.get('PUBLIC', ''), 'Desktop')}:
        if d and os.path.isdir(d):
            for n in os.listdir(d):
                seen[n] = 'there'
    return seen


def look(out, owner_game):
    local = os.environ.get('LOCALAPPDATA', '')
    parts = {
        'save folder': files(os.path.join(local, 'WipeoutBuggy')) if local else None,
        'picture settings of the copy he plays': files(os.path.join(owner_game, 'WipeoutBuggy', 'Saved', 'Config')) if owner_game else None,
        'desktop': desktops(),
    }
    json.dump(parts, open(out, 'w', encoding='utf-8'), indent=0, sort_keys=True)
    for name, part in parts.items():
        print(f"the owner's {name}: " + ('not there, so not watched' if part is None else f'{len(part)} files watched'))
    # Without the save folder there is nothing to protect by comparing, and that should stop a test rather than pass it.
    return 0 if parts['save folder'] is not None else 1


def compare(a, b):
    before, after = (json.load(open(f, encoding='utf-8')) for f in (a, b))
    changed = 0
    for name in before:
        x, y = before[name] or {}, after.get(name) or {}
        for f in sorted(set(x) | set(y)):
            if x.get(f) != y.get(f):
                changed += 1
                print(f"THE OWNER'S {name.upper()} CHANGED: {f} " + ('is new' if f not in x else 'is gone' if f not in y else 'has other content'))
    if not changed:
        print("the owner's files: every one the same as before, byte for byte (" + ', '.join(f'{len(v or {})} in his {k}' for k, v in before.items()) + ')')
    return 1 if changed else 0


if __name__ == '__main__':
    if sys.argv[1] == 'look':
        sys.exit(look(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ''))
    sys.exit(compare(sys.argv[2], sys.argv[3]))
