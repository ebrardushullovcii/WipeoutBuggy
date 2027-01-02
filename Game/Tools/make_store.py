"""Makes the folder that goes to Steam, out of the finished Shipping build, with the two files SteamPipe reads. Needs only Python 3.9. It uploads nothing and signs in nowhere.

    python make_store.py --build ../PackagedNew   the checked build becomes Game/ForStore/content, app_build.vdf and depot_build.vdf

Steam's own number of the game comes from [Stores] SteamAppId in Game/Config/DefaultGame.ini. Without one the folder is made all the same, to try the copy here.
It stops for the same reasons as make_zip.py. docs/release.md says how the upload goes.
"""
import argparse, re, shutil, sys
from pathlib import Path

import check_songs, make_zip
from make_zip import GAME, Wrong

NEVER = ("steam_appid.txt",)  # makes Steam believe that the game was started by hand
MARK = "made-by-make_store.txt"


def app_id(ini):
    here = False
    for line in ini.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line.startswith("["): here = line == "[Stores]"
        elif here and (m := re.fullmatch(r"SteamAppId\s*=\s*(\d+)", line)): return int(m[1])
    return 0


def quoted(pairs, depth=1):
    tab = "\t" * depth
    return "".join(f'{tab}"{k}"\n{tab}{{\n{quoted(v, depth + 1)}{tab}}}\n' if isinstance(v, list) else f'{tab}"{k}" "{v}"\n' for k, v in pairs)


def scripts(app, words):
    """Steam gives a game's first depot the number after the game's own. SetLive stays empty: what players get is chosen on Steam's website, by hand."""
    depot = app + 1
    return {
        "app_build.vdf": '"AppBuild"\n{\n' + quoted([("AppID", app), ("Desc", words), ("Preview", 0), ("SetLive", ""), ("ContentRoot", "content"), ("BuildOutput", "output"), ("Depots", [(depot, "depot_build.vdf")])]) + "}\n",
        "depot_build.vdf": '"DepotBuild"\n{\n' + quoted([("DepotID", depot), ("FileMapping", [("LocalPath", "*"), ("DepotPath", "."), ("recursive", 1)])]) + "}\n",
    }


def make(build, engine, out, ini, extra_words=(), anyway=False):
    files, stays, stamp = make_zip.collect(build, engine, extra_words, anyway, kind="store")
    for name in [n for n in files if n.rsplit("/", 1)[-1].lower() in NEVER]: del files[name]
    found, seen = check_songs.in_build(files)
    if found: raise Wrong("Songs from Flow Music, their switch or their credit are in this build, and it may not be sold with them. Not even --anyway helps. docs/music-rights.md says how they leave.\n" + check_songs.tell(found))
    if not seen and not anyway: raise Wrong("No song at all could be seen in the packed files, so nobody knows whether one is from Flow Music. With --anyway it is made all the same.")
    if out.exists() and any(out.iterdir()) and not (out / MARK).is_file(): raise Wrong(f"{out} holds something this script didn't make, so it stays as it is.")
    if out.exists(): shutil.rmtree(out)
    for name, f in files.items():
        to = out / "content" / name; to.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(f, bytes): to.write_bytes(f)
        else:
            shutil.copyfile(f, to)
            if to.stat().st_size != f.stat().st_size: raise Wrong(f"{name} did not copy whole.")
    (out / MARK).write_text("The next run of make_store.py empties this folder.\n")
    app = app_id(ini)
    if app:
        for name, text in scripts(app, stamp["version"]).items(): (out / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"Ready for Steam: {out / 'app_build.vdf'}, game {app}, depot {app + 1}")
    else: print("No SteamAppId in DefaultGame.ini yet, so the copy can be tried here but not uploaded.")
    print(f"{out / 'content'}\n{len(files)} files, version {stamp['version']}")
    for why, (n, size) in sorted(stays.items()): print(f"Left out: {n} x {why}, {size / 1e6:,.0f} MB")
    return out


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--build", type=Path, default=GAME / "Packaged", help="the folder with version.json and Windows in it")
    a.add_argument("--engine", help="where Unreal 5.9 is")
    a.add_argument("--out", type=Path, default=GAME / "ForStore")
    a.add_argument("--word", action="append", default=[], help="another word that must not be in the files")
    a.add_argument("--anyway", action="store_true", help="also when the build wasn't checked, has changes, or has a name in it")
    o = a.parse_args()
    try: make(o.build.resolve(), make_zip.find_engine(o.engine), o.out.resolve(), GAME / "Config/DefaultGame.ini", o.word, o.anyway)
    except Wrong as e: sys.exit(f"Nothing was made for the store.\n{e}")
