"""Is a song from Google's Flow Music still in the game? It may not be sold with one, see docs/music-rights.md. Needs only Python.

    python check_songs.py                      looks through the code, the tables and the credits of this copy of the project
    python check_songs.py ../PackagedNew       looks into a finished build: its programs, the lists of its packed files, and its texts

It names what it finds and ends with 1. make_store.py asks it about every build and makes nothing for the store while something is found.
The sign is the name: music_..._new_1 to 5 and music_title_new. The switch in F1 between both sets counts too, and so do credits that name Flow Music."""
import mmap, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NAMES = r"music_[a-z_]+_new_[1-5]_[a-z]+|music_title_new"
SWITCH = r"\bb?OwnSongs\b"
CREDIT = r"Flow Music"
LISTS, PROGRAMS, TEXTS = (".utoc", ".pak"), (".exe", ".dll"), (".txt", ".csv")  # a phone's program has no ending


def both(words):
    """The words as Windows programs hold them: a byte or two for each letter."""
    wide = re.sub(r"\[[^\]]+\]|[A-Za-z_0-9 ]", lambda m: f"(?:{m[0]}\\x00)", words.replace("\\b", "").replace("b?", ""))
    return re.compile(f"{words}|{wide}".encode())


def find(data, pattern):
    return {m.group().replace(b"\0", b"").decode() for m in pattern.finditer(data)}


def peek(file, pattern):
    if isinstance(file, bytes): return find(file, pattern)
    if not file.stat().st_size: return set()
    with open(file, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data: return find(data, pattern)


def in_build(files):
    """files: {path: file or bytes}, as make_zip.collect gives them. Returns what is left of Flow Music as {path: names}, and whether the packed songs could be seen at all."""
    found, seen = {}, False
    for name, f in files.items():
        low = name.lower()
        words = NAMES if low.endswith(LISTS) else f"{NAMES}|{SWITCH}|{CREDIT}" if low.endswith(PROGRAMS) or "." not in low.rsplit("/", 1)[-1] else f"{NAMES}|{CREDIT}" if low.endswith(TEXTS) else None
        if not words: continue
        if hit := peek(f, both(words)): found[name] = sorted(hit)
        if low.endswith(LISTS) and not seen: seen = bool(peek(f, both(r"music_[a-z_]+_[1-5]_[a-z]+")))
    return found, seen


def in_project(repo=REPO):
    """The same for the files a build is made from."""
    places = [*repo.glob("Game/Source/**/*.*"), *repo.glob("Game/Store/*.txt"), *repo.glob("Game/Friends/*.txt"), repo / "art/sound/sounds.csv", *repo.glob("data/*.csv")]
    pattern, found = re.compile(f"{NAMES}|{SWITCH}|{CREDIT}".encode()), {}
    for f in places:
        if f.suffix in (".cpp", ".h", ".inl", ".csv", ".txt") and f.is_file() and (hit := find(f.read_bytes(), pattern)): found[f.relative_to(repo).as_posix()] = sorted(hit)
    return found


def tell(found):
    return "\n".join(f"  {name}: {len(hit)} x, {', '.join(hit[:3])}{' and more' if len(hit) > 3 else ''}" for name, hit in sorted(found.items()))


if __name__ == "__main__":
    if len(sys.argv) > 2: sys.exit(__doc__)
    if len(sys.argv) == 2:
        at = Path(sys.argv[1])
        if not at.is_dir(): sys.exit(f"There is no folder {at}.")
        found, seen = in_build({f.relative_to(at).as_posix(): f for f in at.rglob("*") if f.is_file()})
        if not seen and not found: sys.exit("No song at all could be seen in the packed files, so nobody knows whether one is from Flow Music.")
    else: found = in_project()
    if found: sys.exit("Songs from Flow Music, their switch or their credit are still here, so this can't be sold:\n" + tell(found))
    print("Nothing from Flow Music is left.")
