"""What an imported file looked like when the import last saw it. Kept in ArtCache/round.json, beside what the import remembers of the art it was made from.

The import skips a model or picture whose art didn't change. That is only right while the file in Content is still the one it made. Put an older file back by hand,
and the import went on skipping it, because its memory only knew the art. So the memory now also holds each file's size, time and checksum, under 'file ' and its place.
A file that no longer matches is imported again. A memory from before takes every file as it is, the first time it sees it.

Whatever saves an imported file on purpose has to say so, or the next import undoes it:
  the import itself     build_round.py does it after every stage and when the editor closes
  another editor tool   import import_memory at its top and call import_memory.after_tool() at its end, like lighten_models.py
  files put in by hand  python import_memory.py adopt [files]     for example what came from the cloud. Without files: all of them
  to look only          python import_memory.py check             lists the files that aren't the ones the import saw last

Nothing in here needs Unreal: test_import_memory.py runs anywhere.
"""
import hashlib, json, os, sys, time

MARK = 'file '
START = time.time_ns()  # files written from here on were written by this run


def look(path):
    """Size, time and checksum of a file, as one text."""
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''): h.update(block)
    st = os.stat(path)
    return f'{st.st_size} {st.st_mtime_ns} {h.hexdigest()}'


def same(old, path):
    """Whether the file is still the one written down, and what to write down now if only its time changed. Size and time are enough to say yes, so nearly every file is never read.
    A folder that was copied has new times and the same files: those are read once."""
    size, when, mark = old.split(' '); st = os.stat(path)
    if int(size) != st.st_size: return False, None
    if int(when) == st.st_mtime_ns: return True, None
    new = look(path)
    return (True, new) if new.endswith(' ' + mark) else (False, None)


def file_of(content, key): return os.path.join(content, *key[len('/Game/'):].split('/')) + '.uasset'


def read(memo):
    if not os.path.exists(memo): return {}
    with open(memo) as f: return json.load(f)


def write(memo, new):
    """Adds to the list. First beside it, so that a crash never leaves half of one. Another tool may have written in the meantime, so it reads the list again."""
    all_of_it = read(memo); all_of_it.update(new)
    with open(memo + '.new', 'w') as f: json.dump(all_of_it, f, indent=0)
    os.replace(memo + '.new', memo)


def settle(memo, content, seen=None, since=START, only=None):
    """Writes down what the remembered files look like now. since: only those written from then on, which is what this run saved itself. None takes every file.
    seen: what the caller found out already. only: just these places. Returns what it wrote down."""
    known = read(memo); new = dict(seen or {})
    for key in known:
        if key.startswith(MARK) or not key.startswith('/Game/') or (only is not None and key not in only): continue
        path = file_of(content, key)
        try: st = os.stat(path)
        except OSError: continue
        if since is not None and st.st_mtime_ns < since: continue
        if (known.get(MARK + key) or '').startswith(f'{st.st_size} {st.st_mtime_ns} '): continue
        new[MARK + key] = look(path)
    if new: write(memo, new)
    return new


def differing(memo, content):
    """The places whose file is not the one written down, and those whose file is gone. Reads only."""
    known = read(memo); out = []
    for key in sorted(known):
        if key.startswith(MARK) or not known.get(MARK + key): continue
        path = file_of(content, key)
        if not os.path.exists(path): out.append((key, 'is gone'))
        elif not same(known[MARK + key], path)[0]: out.append((key, 'is another file'))
    return out


def after_tool():
    """For a tool that changes imported files in the editor by itself: what it saved since it started counts as the import's own."""
    import unreal
    root = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    return settle(os.path.join(root, 'ArtCache', 'round.json'), os.path.join(root, 'Content'))


def main(args):
    game = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    memo, content = os.path.join(game, 'ArtCache', 'round.json'), os.path.join(game, 'Content')
    if args[:1] == ['check']:
        found = differing(memo, content)
        for key, why in found: print(key, why)
        print(len(found), 'of', sum(1 for k in read(memo) if k.startswith(MARK)), 'files differ from what the import saw last')
        return 0
    if args[:1] == ['adopt']:
        only = None
        if args[1:]:
            only = set()
            for f in args[1:]:
                rel = os.path.relpath(os.path.abspath(f), content).replace(os.sep, '/')
                if rel.startswith('..'): print(f, 'is not in', content); return 1
                only.add('/Game/' + os.path.splitext(rel)[0])
        new = settle(memo, content, since=None, only=only)
        print(len(new), 'files taken as they are now')
        return 0
    print(__doc__); return 1


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
