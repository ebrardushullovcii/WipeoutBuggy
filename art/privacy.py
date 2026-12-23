"""Keeps private folder paths, font files and working notes out of this public repo. Blender writes paths and fonts into its files.

  privacy.py staged          checks what is about to be committed (the pre-commit hook runs this)
  privacy.py clean <files>   removes the paths from .blend and .png files; models and pictures stay the same

Run it with Blender's own Python, which has zstandard. Reads .blend files in small pieces, so it needs little memory."""
import io, json, os, re, struct, subprocess, sys, tempfile
import zstandard

ROOT = rb'(?:/Users/[^/\0]+/[^\0]{0,200}?/|[A-Za-z]:[\\/][^\0]{0,200}?[\\/])WipeoutBuggy(?:-art|[\\/]art)[\\/]'
PROJECT = re.compile(ROOT + rb'([^\0]{0,900})\0')
HOME = re.compile(rb'(?:/Users/[A-Za-z][A-Za-z0-9._-]*|[A-Za-z]:[\\/]Users[\\/][A-Za-z][A-Za-z0-9._-]*)[^\0\x01-\x1f]{0,900}\0')
# Blender leaves the end of an old, longer path behind a new, shorter one: "//maps/a.png\\0me/Projects/...".
SCRAP = re.compile(rb'(?<=\0)[\x20-\x7e]{0,200}(?:Projects/Personal|Projects-Personal|WipeoutBuggy-art)[\x20-\x7e]{0,900}\0')
HALF = rb'(?<=\0)(?:Users|sers|ers)[\\/][A-Za-z][A-Za-z0-9._-]+(?:[\\/][\x20-\x7e]{0,900})?\0'   # the end of "/Users/me" behind a new "//"
SCRAPS = [(b'WipeoutBuggy-art', SCRAP), (b'Projects', SCRAP), (b'ers/', re.compile(HALF)), (b'ers\\', re.compile(HALF))]
# A plain word that must be there, then the exact pattern. Looking for the word first keeps this fast on gigabytes of models.
LEAKS = [(w, re.compile(p)) for w, p in (
    (b'Users', rb'/Users/[A-Za-z][A-Za-z0-9._-]+|[A-Za-z]:[\\/]{1,2}Users[\\/]{1,2}[A-Za-z][A-Za-z0-9._-]+'),
    (b'Projects-Personal', rb'[A-Za-z]:[\\/]{1,2}Projects-Personal'), (b'Projects/Personal', rb'[\x20-\x7e]{0,12}Projects/Personal/'), (b'WipeoutBuggy-art', rb'[\x20-\x7e]{0,12}WipeoutBuggy-art[\\/]'),
    (b'ers/', HALF), (b'ers\\', HALF), (b'github_pat_', rb'github_pat_[A-Za-z0-9_]{40}'),
    (b'sk-ant-', rb'sk-ant-[A-Za-z0-9_-]{20,}'), (b'sk-proj-', rb'sk-proj-[A-Za-z0-9_-]{20,}'), (b'AKIA', rb'AKIA[0-9A-Z]{16}'),
    (b'AIza', rb'AIza[0-9A-Za-z_-]{35}'), (b'PRIVATE KEY-----', rb'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    *((b'gh' + c + b'_', b'gh' + c + rb'_[A-Za-z0-9]{36}') for c in (b'p', b'o', b'u', b's', b'r')),
    *((b'@' + m + b'.', rb'[A-Za-z0-9._%+-]{2,40}@' + m + rb'\.[a-z]+') for m in (b'gmail', b'outlook', b'hotmail', b'icloud', b'yahoo', b'proton')))]
ZSTD, PNG, KEEP, STEP, LIMIT = b'\x28\xb5\x2f\xfd', b'\x89PNG\r\n\x1a\n', 4096, 4 << 20, 95 << 20
FONT_FOLDER = 'art/screens/fonts/'
SELF = ('privacy.py', 'merge_repos.py')
NOTES = ('notes.md', 'design.md')   # and every folder called notes, the same rule as in .gitignore


def is_note(path):
    *folders, name = path.lower().split('/')
    return name in NOTES or 'notes' in folders


def is_blend(b): return b[:4] == ZSTD or b[:7] == b'BLENDER'
def is_png(b): return b[:8] == PNG
def reader(b): return zstandard.ZstdDecompressor().stream_reader(io.BytesIO(b), read_across_frames=True) if b[:4] == ZSTD else io.BytesIO(b)


def scrub(buf, folder):
    """Same length in and out. Paths into the art become relative to the .blend, other personal paths become empty."""
    up = b'//' + b'../' * (folder.count('/') + 1 if folder else 0)
    def project(m):
        new, n = up + m.group(1).replace(b'\\', b'/'), len(m.group(0))
        return (new if len(new) < n else b'//').ljust(n, b'\0')
    if b'Users' in buf or b'WipeoutBuggy' in buf: buf = HOME.sub(lambda m: b'//'.ljust(len(m.group(0)), b'\0'), PROJECT.sub(project, buf))
    for word, scrap in SCRAPS:
        if word in buf: buf = scrap.sub(lambda m: bytes(len(m.group(0))), buf)
    return buf


def contents(b, folder=None):
    """The unpacked .blend in pieces, scrubbed when a folder is given."""
    r, carry = reader(b), b''
    while True:
        d = r.read(STEP); buf = carry + d
        if folder is not None: buf = scrub(buf, folder)
        if not d: yield buf; return
        yield buf[:-KEEP]; carry = buf[-KEEP:]


def png(b, drop=True):
    out, p = [b[:8]], 8
    while p < len(b):
        n = struct.unpack('>I', b[p:p + 4])[0]; c = b[p:p + 12 + n]
        if not (drop and c[4:13] == b'tEXtFile\0'): out.append(c)
        p += 12 + n
    return b''.join(out)


def leaks(b):
    found, tail = set(), b''
    for part in contents(b) if is_blend(b) else [b]:
        part = tail + part; tail = part[-300:]
        for word, p in LEAKS:
            if word in part: found.update(p.findall(part))
    return sorted(x.decode('latin1') for x in found)


def fonts(b):
    """Sizes of font files packed into a .blend."""
    s = io.BufferedReader(reader(b), 1 << 20); h = s.read(12); big = h[7:9].isdigit(); hits = []
    if big: s.read(int(h[7:9]) - 12)
    while True:
        bh = s.read(32 if big else 24)
        if len(bh) < 24 or bh[:4] == b'ENDB': return hits
        n = struct.unpack('<q', bh[16:24])[0] if big else struct.unpack('<i', bh[4:8])[0]
        d = s.read(min(n, 1024)); left = n - len(d)
        if n > 2000 and (d[:4] in (b'OTTO', b'ttcf', b'wOFF', b'wOF2') or d[:4] in (b'\0\1\0\0', b'true') and (b'glyf' in d or b'cmap' in d)): hits.append(n)
        while left > 0:
            k = len(s.read(min(left, STEP)))
            if not k: raise ValueError('damaged .blend')
            left -= k


def clean(b, folder):
    """folder is where the file lives, counted from art/."""
    if is_png(b): return png(b)
    if not is_blend(b): return b
    out = io.BytesIO(); c = zstandard.ZstdCompressor(level=6).stream_writer(out, closefd=False)
    for part in contents(b, folder): c.write(part)
    c.close(); return out.getvalue()


def problems(path, b):
    out = []
    if path.rsplit('/', 1)[-1] in SELF: return out
    if is_note(path): out.append(f'working note: {path}')
    if len(b) > LIMIT: out.append(f'too big, GitHub stops at 100 MB: {path} ({len(b) >> 20} MB)')
    l = leaks(b)
    if l: out.append(f'private: {path}: {", ".join(l[:3])}')
    if is_blend(b) and fonts(b): out.append(f'font packed inside: {path}')
    if b[:4] in (b'\0\1\0\0', b'OTTO', b'ttcf', b'wOFF', b'wOF2') and not path.startswith(FONT_FOLDER): out.append(f'font file: {path}')
    return out


def main(mode, files):
    if mode == 'clean':
        for f in files:
            b = open(f, 'rb').read(); rel = os.path.abspath(f).replace('\\', '/').rpartition('/art/')[2]
            new = clean(b, os.path.dirname(rel))
            if new != b and leaks(b):
                with tempfile.NamedTemporaryFile(delete=False, dir=os.path.dirname(os.path.abspath(f))) as t: t.write(new)
                os.replace(t.name, f); print('cleaned', f)
        return 0
    names = subprocess.run(['git', 'diff', '--cached', '--name-only', '--diff-filter=ACMR', '-z'], check=True, stdout=subprocess.PIPE).stdout.split(b'\0')
    bad = []
    for n in filter(None, names):
        p = n.decode(); bad += problems(p, subprocess.run(['git', 'cat-file', 'blob', ':' + p], check=True, stdout=subprocess.PIPE).stdout)
    if bad: print('This repo is public. Not committed:\n  ' + '\n  '.join(bad) + '\nFor paths in .blend and .png files run: privacy.py clean <files>, then add them again.')
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1], sys.argv[2:]))
