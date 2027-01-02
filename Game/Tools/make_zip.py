"""Makes the one zip that friends get, out of the finished Shipping build. Needs only Python 3.9, and starts nothing.

    python make_zip.py                          Game/Packaged becomes Game/ForFriends/Wipeout Buggy <date>.zip
    python make_zip.py --build ../PackagedNew   the version that still waits
    python make_zip.py --engine D:/UE_5.9       if Unreal isn't found by itself

The same build, texts and engine always give the same zip, byte for byte. It changes nothing in the build.
It stops when something is missing, or when the name of this computer or its user is in one of the files. docs/for-friends.md explains it.
"""
import argparse, getpass, hashlib, json, os, re, socket, sys, zipfile
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
TOP = "Wipeout Buggy"
TEXTS = {"friends": ("How to start.txt", "Credits.txt"), "store": ("Credits.txt", "License agreement.txt")}
FONTS = {"Bowlby One.txt": "OFL-BowlbyOne.txt", "Barlow.txt": "OFL-Barlow.txt"}
ACL = "Plugins/Animation/ACLPlugin/Source/ThirdParty/acl"
ACL_FILES = ("LICENSE", "external/rtm/LICENSE", "external/sjson-cpp/LICENSE")
# In the game, but without a file in Unreal's folder of licenses: their text is only at the top of these files. Found on 2 January 2027 in the list of what 13.10 was linked from.
IN_SOURCE = {"AMD GPU Services (AGS)": "AMD/AMD_AGS/inc/amd_ags.h", "Intel Extensions Framework": "Intel/ExtensionsFramework/**/igdext.h", "libpas": "libpas/**/bmalloc_heap_ue.h",
    "OpenJPH": "openexr/Deploy/*/include/openjph/ojph_arch.h", "Speex resampler": "libOpus/opus-1.1/include/speex_resampler.h"}
PACKED = (".ucas", ".pak", ".png", ".jpg", ".mp4", ".bk2")  # already small, so only stored
SEARCHED = (".exe", ".dll", ".txt", ".json", ".ini", ".xml", ".config", ".csv", ".uproject", ".uplugin", ".modules", ".target")
BIGGEST_PATH = 180  # Windows allows 260 for all of it, and the friend's own folder comes in front


class Wrong(Exception):
    pass


def left_out(rel):
    """Why a file of the build stays here, or nothing if it goes along."""
    name, parts = rel.name.lower(), [p.lower() for p in rel.parts]
    if name.endswith((".pdb", ".debug", ".map")): return "debug symbols"
    if name.startswith("manifest_") and name.endswith(".txt"): return "lists from packaging"
    if "saved" in parts[:2]: return "what somebody played on this computer"
    if name.endswith((".log", ".dmp")): return "logs and crash files"
    return None


def find_engine(given):
    # The same places as in Common.ps1.
    places = [given] if given else [os.environ.get("UE_ROOT", ""), "D:/Epic Games/UE_5.9", "C:/Program Files/Epic Games/UE_5.9"]
    for p in places:
        for e in (Path(p) / "Engine", Path(p)):
            if p and (e / "Source/ThirdParty/Licenses").is_dir():
                return e
    raise Wrong("Unreal wasn't found, and the licenses of its parts come from there. Give its folder with --engine.")


def text_of(file):
    raw = file.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"): return raw.decode("utf-16")
    try: return raw.decode("utf-8-sig")
    except UnicodeDecodeError: return raw.decode("cp1252", "replace")


def windows_text(text):
    return re.sub(r"\r\n|\r|\n", "\r\n", text).encode("utf-8")


def friends_text(name, repo=GAME.parent, folder="Friends"):
    """A paragraph that starts with [needs <file in the repo>] only goes along once that file exists, so nobody reads about something their copy hasn't got."""
    text = (GAME / folder / name).read_text(encoding="utf-8")
    return re.sub(r"^\[needs ([^\]\n]+)\]\s*(.+?\n)(\n|\Z)", lambda m: m[2] + m[3] if (repo / m[1]).is_file() else "", text, flags=re.M | re.S)


def in_source(engine):
    """{name: text} of IN_SOURCE: the first comment of each file."""
    out = {}
    for name, where in IN_SOURCE.items():
        file = next(iter(sorted((engine / "Source/ThirdParty").glob(where))), None)
        if not file: raise Wrong(f"The license of {name} is missing: no {where} in {engine / 'Source/ThirdParty'}.")
        text = text_of(file).lstrip()
        top = re.match(r"/\*.*?\*/", text, re.S) or re.match(r"(?://[^\n]*\n\s*)+", text)
        if not top or "copyright" not in top[0].lower(): raise Wrong(f"The license of {name} isn't at the top of {file} any more.")
        lines = [re.sub(r"^\s*(/\*+|\*+/|\*(?!/)|//)[ \t]?|\s*\*+/\s*$", "", line).rstrip() for line in top[0].splitlines()]
        out[name] = "\n".join("" if re.fullmatch(r"[*/ ]*", line) else line for line in lines).strip()
    return out


def licenses(engine):
    """{name in the folder Licenses: bytes}. Nothing of this is in Git, because Unreal's files don't belong there."""
    out = {}
    for name, source in FONTS.items():
        places = GAME.parent / "art/screens/fonts" / source, GAME / "Content/UI/Fonts" / source  # a checkout without the art has them beside the imported fonts
        file = next((p for p in places if p.is_file()), places[0])
        if not file.is_file(): raise Wrong(f"The license {file} is missing.")
        out[name] = windows_text(text_of(file))
    folder = engine / "Source/ThirdParty/Licenses"
    files = sorted((f for f in folder.rglob("*") if f.is_file()), key=lambda f: f.relative_to(folder).as_posix().lower())
    parts = []
    for f in files:
        rel = f.relative_to(folder).as_posix()
        if f.suffix.lower() in (".pdf", ".docx", ".doc", ".rtf", ".png", ".jpg"):
            out["Parts of Unreal Engine/" + rel] = f.read_bytes()
        else:
            parts.append(f"{'=' * 80}\n{rel}\n{'=' * 80}\n\n{text_of(f).strip()}\n\n")
    for name, text in in_source(engine).items(): parts.append(f"{'=' * 80}\n{name}\n{'=' * 80}\n\n{text}\n\n")
    if len(parts) < 100: raise Wrong(f"Only {len(parts)} licenses are in {folder}. That can't be all of them.")
    out["Parts of Unreal Engine.txt"] = windows_text("Licenses of the parts by others that come with Unreal Engine 5.9, copied from the engine itself.\nThe game may not use all of them.\n\n" + "".join(parts))
    acl = []
    for name in ACL_FILES:
        f = engine / ACL / name
        if not f.is_file(): raise Wrong(f"The license {f} is missing.")
        acl.append(f"{'=' * 80}\n{Path(name).parent.name or 'acl'}\n{'=' * 80}\n\n{text_of(f).strip()}\n\n")
    out["Animation Compression Library.txt"] = windows_text("".join(acl))
    return out


def own_words(more):
    """What must not be in the files: the user's own folder, and how this computer and its user are called. A name that the credits say anyway is no secret."""
    home, told = Path.home(), text_of(GAME / "Friends/Credits.txt").lower()
    words = {str(home), *more}
    for name in (home.name, getpass.getuser(), socket.gethostname()):
        if name.lower() not in ("admin", "administrator", "default", "public", "runner", "root"): words.add(f"/{name}/")  # as a folder, however short it is
        if len(name) >= 5 and name.lower() not in told and name.lower() not in ("admin", "administrator", "default", "public", "runner"): words.add(name)
    return sorted(w for w in words if len(w) > 3)


def search(words):
    """One pattern for all spellings: both slashes, doubled ones, and the two bytes per letter that Windows programs use."""
    each = []
    for w in words:
        for coded in ("utf-8", "utf-16-le"):
            slash = b"(?:" + b"|".join(re.escape(s.encode(coded)) for s in ("\\\\", "\\", "/")) + b")"
            each.append(slash.join(re.escape(p.encode(coded)) for p in re.split(r"[\\/]+", w)))
    return re.compile(b"|".join(each), re.I)


def collect(build, engine, extra_words=(), anyway=False, kind="friends"):
    """Everything that goes along, as {path: file or bytes}, with what stays here and the stamp of the build. make_store.py uses it too, with kind="store"."""
    windows = build / "Windows"
    if not (windows / "WipeoutBuggy.exe").is_file(): raise Wrong(f"There is no finished game in {windows}.")
    try: stamp = json.loads(text_of(build / "version.json"))
    except (OSError, ValueError): raise Wrong(f"{build / 'version.json'} is missing, so nobody could say later which version a friend has.")
    if stamp.get("config") != "Shipping": raise Wrong(f"This is a {stamp.get('config')} build. Friends get a Shipping build: .\\Build.ps1 -Package -Shipping")
    if stamp.get(f"separate_{kind}") is not True:
        raise Wrong(f"This package predates separate saves for {kind}. Rebuild it first.")
    doubts = []
    if stamp.get("uncommitted_changes"): doubts.append("The build has changes that aren't committed, so nobody could rebuild it.")
    check = build / "check.json"
    if not check.is_file(): doubts.append("The build was never checked to the end.")
    elif not json.loads(text_of(check)).get("passed"): doubts.append("The build failed its check.")

    files, stays = {}, {}
    for f in windows.rglob("*"):
        if not f.is_file(): continue
        rel = f.relative_to(windows)
        if why := left_out(rel):
            n, size = stays.get(why, (0, 0)); stays[why] = n + 1, size + f.stat().st_size
        else: files[rel.as_posix()] = f
    for must in ("WipeoutBuggy/Binaries/Win64/WipeoutBuggy-Win64-Shipping.exe", "Engine/Extras/Redist/en-us/vc_redist.x64.exe"):
        if must not in files: raise Wrong(f"{must} isn't in the build.")
    if not any(f.startswith("WipeoutBuggy/Content/Paks/") for f in files): raise Wrong("The build has no Content/Paks, so it's only half a game.")
    folder = {"friends": "Friends", "store": "Store"}[kind]
    for text in TEXTS[kind]: files[text] = windows_text(friends_text(text, folder=folder))
    # The engine chooses its config folder before the game opens its profile.
    files[f"WipeoutBuggy/Binaries/Win64/WipeoutBuggy.{kind}"] = f"Separate {kind} profile\r\n".encode()
    # for_friends and for_store make F3 put its zip on the desktop.
    public_stamp = {k: stamp.get(k) for k in ("version", "commit", "config")}
    if "displayVersion" in stamp:
        public_stamp["displayVersion"] = stamp["displayVersion"]
    files["version.json"] = windows_text(json.dumps({**public_stamp, f"for_{kind}": True}, indent=2) + "\n")
    for name, data in licenses(engine).items(): files["Licenses/" + name] = data

    secret, project, found = search(own_words(extra_words)), search([str(GAME.parent)]), []
    for name, f in files.items():
        if isinstance(f, bytes) or not name.lower().endswith(SEARCHED): continue
        data = f.read_bytes()
        if project.search(data): print(f"Only so you know: {name} says where the project lies on this computer.")
        if hit := secret.search(data): found.append(f"{name}: {hit.group().replace(bytes(1), b'').decode('utf-8', 'replace')}")
    if found: doubts.append("A name from this computer is in these files:\n  " + "\n  ".join(found[:20]))
    if doubts and not anyway: raise Wrong("\n".join(doubts) + "\nWith --anyway it is made all the same.")
    for d in doubts: print("Taken anyway:", d)
    longest = max(files, key=len)
    if len(TOP) + 1 + len(longest) > BIGGEST_PATH: print(f"Careful, {len(longest)} letters are a lot for a path in Windows: {longest}")
    return files, stays, stamp


def make(build, engine, out, extra_words=(), anyway=False):
    files, stays, stamp = collect(build, engine, extra_words, anyway)
    # The time of the build, so the same build gives the same zip. A zip's clock starts in 1980.
    clock = re.match(r"(\d{4})-(\d\d)-(\d\d)_(\d\d)(\d\d)(\d\d)", str(stamp.get("version")))
    if not clock: raise Wrong(f"The version \"{stamp.get('version')}\" has no date in it.")
    when = tuple(map(int, clock.groups()))
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{TOP} {when[0]:04d}-{when[1]:02d}-{when[2]:02d}.zip"
    half = target.with_name(target.name + ".part")
    try:
        with zipfile.ZipFile(half, "w", allowZip64=True) as z:
            for name in sorted(files, key=lambda n: ("/" in n, n.lower(), n)):
                f = files[name]
                info = zipfile.ZipInfo(f"{TOP}/{name}", when)
                info.create_system, info.external_attr = 0, 0x20
                info.compress_type = zipfile.ZIP_STORED if name.lower().endswith(PACKED) else zipfile.ZIP_DEFLATED
                info.file_size = len(f) if isinstance(f, bytes) else f.stat().st_size
                with z.open(info, "w") as to:
                    if isinstance(f, bytes): to.write(f); continue
                    with open(f, "rb") as source:
                        while piece := source.read(1 << 22): to.write(piece)
        with zipfile.ZipFile(half) as z:  # reads everything once more
            if bad := z.testzip(): raise Wrong(f"{bad} in the zip is broken.")
            if len(z.namelist()) != len(files): raise Wrong("The zip hasn't got all the files.")
        os.replace(half, target)
    finally:
        half.unlink(missing_ok=True)
    with open(target, "rb") as f:
        whole = hashlib.sha256()
        while piece := f.read(1 << 22): whole.update(piece)
    print(f"{target}\n{target.stat().st_size / 1e6:,.0f} MB, {len(files)} files, version {stamp['version']}\nSHA-256 {whole.hexdigest()}")
    for why, (n, size) in sorted(stays.items()): print(f"Left out: {n} x {why}, {size / 1e6:,.0f} MB")
    print("Nobody can look into the packed game content (.pak, .ucas) for names. Everything else was searched.")
    return target


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--build", type=Path, default=GAME / "Packaged", help="the folder with version.json and Windows in it")
    a.add_argument("--engine", help="where Unreal 5.9 is")
    a.add_argument("--out", type=Path, default=GAME / "ForFriends")
    a.add_argument("--word", action="append", default=[], help="another word that must not be in the files")
    a.add_argument("--anyway", action="store_true", help="also when the build wasn't checked, has changes, or has a name in it")
    o = a.parse_args()
    try: make(o.build.resolve(), find_engine(o.engine), o.out.resolve(), o.word, o.anyway)
    except Wrong as e: sys.exit(f"No zip was made.\n{e}")
