"""Puts the ten new maps and races into the game: checks every tar against SHA256SUMS, then unpacks it into Game/Content.

  python from-cloud/new-maps/unpack.py <the game's repo folder>           only says what it would do
  python from-cloud/new-maps/unpack.py <the game's repo folder> write     does it

All files are new. If one is there already and differs, nothing is written and it says which. Plain Python, nothing to install."""
import hashlib, sys, tarfile
from pathlib import Path, PurePosixPath
HERE = Path(__file__).resolve().parent


def files(tar):
    """Path below Content -> bytes. Some tars start at Content, some below it."""
    with tarfile.open(tar) as t:
        for i in t:
            if not i.isfile(): continue
            p = PurePosixPath(i.name); p = p.relative_to('Content') if p.parts[0] == 'Content' else p
            if p.parts[0] not in ('Art', 'Maps') or '..' in p.parts: sys.exit(f'{tar.name}: {i.name} belongs nowhere')
            yield p, t.extractfile(i).read()


def main(repo, write):
    content = Path(repo) / 'Game' / 'Content'
    if not content.is_dir(): sys.exit(f'No Game/Content in {repo}')
    sums = dict(reversed(l.split()) for l in (HERE / 'SHA256SUMS').read_text().splitlines()); other = []
    for name, want in sums.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != want: sys.exit(f'{name} is damaged or not complete. Fetch it again.')
        n = new = 0
        for p, b in files(HERE / name):
            to = content / p; n += 1; same = to.exists() and to.read_bytes() == b; new += not to.exists()
            if to.exists() and not same: other.append(p)
        print(f'{name}: {n} files, {new} new')
    if other: sys.exit('Nothing written. These are there already, but differ:\n  ' + '\n  '.join(map(str, other)))
    if not write: print('Nothing written. Add "write" to do it.'); return
    for name in sums:
        for p, b in files(HERE / name): to = content / p; to.parent.mkdir(parents=True, exist_ok=True); to.write_bytes(b)
    print('Written.')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], 'write' in sys.argv[2:])
