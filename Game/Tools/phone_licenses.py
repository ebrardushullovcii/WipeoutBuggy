"""Puts every license text into the game's own data, so the app can show them under Credits. A phone has no folder "Licenses" next to the game.

    python phone_licenses.py                    writes Content/Data/Licenses, which goes into every package
    python phone_licenses.py --engine D:/UE_5.9 if Unreal isn't found by itself
    python phone_licenses.py --check <package>  whether they really are in a finished .ipa, .app or .xcarchive, whole

They are the same ones as in make_zip.py, and come from there. Nothing of this is in Git, because Unreal's files don't belong there.
texts.txt has all of them, one after the other. list.tsv says for each: where it belongs (0: first page, 1: parts of Unreal), its name, a line about it, and where it begins and how long it is, in bytes.
"""
import argparse, re, sys, xml.etree.ElementTree as xml, zipfile
from pathlib import Path

import make_zip
from make_zip import GAME, Wrong

OUT = GAME / "Content/Data/Licenses"
FILES = ("list.tsv", "texts.txt")
UNREAL = "Source/ThirdParty/Licenses"


def plain(text):
    """Every line ends the same way, and nothing invisible is left."""
    text = re.sub(r"\r\n|\r|\f|\v", "\n", text).expandtabs(4)
    return "".join(c for c in text if c == "\n" or c.isprintable()).strip() + "\n"


def title_of(rel):
    name = rel.rsplit("/", 1)[-1]
    name = re.sub(r"\.(txt|license|tps|doc|docx|pdf)$", "", name, flags=re.I)
    short = re.sub(r"[ ._-]*(license|licence)$", "", name, flags=re.I)
    return " ".join((short or name).replace("_", " ").split())


def word_text(file):
    """Some .doc files are plain text, and a .docx is a zip with the words in it."""
    if not zipfile.is_zipfile(file): return make_zip.text_of(file)
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(file) as z: body = xml.fromstring(z.read("word/document.xml"))
    return "\n\n".join("".join(t.text or "" for t in p.iter(w + "t")) for p in body.iter(w + "p"))


def collect(engine):
    """[(where, name, line about it, text)]"""
    all_of_them = make_zip.licenses(engine)  # stops when one is missing
    text = lambda name: plain(all_of_them[name].decode("utf-8"))
    folder, parts, pictures = engine / UNREAL, [], []
    for f in sorted((f for f in folder.rglob("*") if f.is_file()), key=lambda f: title_of(f.relative_to(folder).as_posix()).lower()):
        rel = f.relative_to(folder).as_posix()
        if f.suffix.lower() in (".pdf", ".rtf", ".png", ".jpg"): pictures.append(title_of(rel)); continue
        body = plain(word_text(f) if f.suffix.lower() in (".doc", ".docx") else make_zip.text_of(f))
        if body.strip(): parts.append((1, title_of(rel), rel.rsplit("/", 1)[0] if "/" in rel else "", body))
    about = "These are the licenses of the parts by others that come with Unreal Engine 5.9, copied from the engine itself.\nThe game may not use all of them.\n"
    if pictures: about += "\nThese come with the engine only as PDF, so they can't be shown here:\n" + "".join(f"    {p}\n" for p in sorted(set(pictures), key=str.lower))
    return [(0, "Bowlby One", "The big letters on signs. SIL Open Font License", text("Bowlby One.txt")), (0, "Barlow", "All other letters. SIL Open Font License", text("Barlow.txt")),
        (0, "Animation Compression Library", "Makes animations small. MIT License", text("Animation Compression Library.txt")), (1, "About these licenses", "", about), *parts]


def write(engine, out=OUT):
    body, rows, known = bytearray(), [], {}
    for where, name, about, text in collect(engine):
        data = text.encode("utf-8")
        if data not in known: known[data] = len(body); body += data  # many parts share one text
        rows.append(f"{where}\t{name}\t{about}\t{known[data]}\t{len(data)}\n")
    out.mkdir(parents=True, exist_ok=True)
    for name, data in zip(FILES, ("".join(rows).encode("utf-8"), bytes(body))): (out / name).write_bytes(data)
    print(f"{len(rows)} licenses, {len(body) / 1e6:.1f} MB, in {out}")


def check(package, out=OUT):
    """The package has to have exactly what was written here. A phone's files may be in small letters."""
    want = {name: (out / name).stat().st_size for name in FILES}
    if zipfile.is_zipfile(package):
        with zipfile.ZipFile(package) as z: there = {i.filename.lower(): i.file_size for i in z.infolist()}
    else: there = {f.as_posix().lower(): f.stat().st_size for f in package.rglob("*") if f.is_file()}
    for name, size in want.items():
        if size not in [s for n, s in there.items() if n.endswith("data/licenses/" + name)]: raise Wrong(f"The licenses aren't in {package}, or not whole: {name}. The App Store version needs them.")
    print(f"The licenses are in {package}.")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--engine", help="where Unreal 5.9 is")
    a.add_argument("--check", type=Path, help="a finished package to look into")
    o = a.parse_args()
    try: check(o.check) if o.check else write(make_zip.find_engine(o.engine))
    except Wrong as e: sys.exit(str(e))
