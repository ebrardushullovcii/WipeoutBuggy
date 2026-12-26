"""Brings the songs made with Google's Flow Music into art/sound/music, under names of their own, so the map's earlier piece stays.

  python bring_song.py ship-new-layers-2.zip     music_ship_1_groove.wav in the zip becomes music/music_ship_new_1_groove.wav
  python bring_song.py --add ship-new-layers-2.zip     the same for a song that music/new-songs.sha256 doesn't know yet, and adds it there

A zip with music_title.wav brings the menus' song in the same way, as music/music_title_new.wav.

It changes no sound. It only refuses files that wouldn't fit: the five layers have to be 72 seconds long, 48 kHz, 16 bit and stereo
(the menus' song may have any length), and be the ones that new-songs.sha256 names. Needs nothing but Python."""
import hashlib, io, os, re, sys, wave, zipfile

MUSIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "music")
SUMS = os.path.join(MUSIC, "new-songs.sha256")
LAYERS = ("1_groove", "2_drive", "3_tune", "4_wild", "5_boss")
SHAPE = (2, 2, 48000, 72 * 48000)                                  # channels, bytes, rate, frames


def known():
    if not os.path.exists(SUMS): return {}
    with open(SUMS, encoding="utf-8") as f:
        return {name: s for s, name in (l.split() for l in f if l.strip())}


def songs(path):
    """The files of a zip by piece and layer, already checked."""
    found = {}
    with zipfile.ZipFile(path) as z:
        for entry in z.namelist():
            title = os.path.basename(entry) == "music_title.wav"
            m = title or re.fullmatch(r"music_(\w+?)_(\d_[a-z]+)\.wav", os.path.basename(entry))
            if not title and (not m or m[2] not in LAYERS): continue
            data = z.read(entry)
            with wave.open(io.BytesIO(data)) as w:
                shape = (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes())
            if shape != SHAPE and not (title and shape[:3] == SHAPE[:3]): sys.exit(f"{entry} doesn't fit: channels, bytes, rate and frames are {shape}, and have to be {SHAPE}")
            if title: found["title"] = {"": data}
            else: found.setdefault(m[1], {})[m[2]] = data
    if not found: sys.exit(f"{path} has no layers called music_<piece>_1_groove.wav and so on, and no music_title.wav")
    for piece, layers in found.items():
        if piece != "title" and len(layers) < len(LAYERS): sys.exit(f"{piece} has only {', '.join(sorted(layers))}")
    return found


def main(args):
    add, paths = "--add" in args, [a for a in args if a != "--add"]
    if not paths: sys.exit(__doc__)
    sums, todo = known(), []
    for path in paths:
        for piece, layers in songs(path).items():
            for layer in layers:
                name, s = f"music_{piece}_new_{layer}".rstrip("_") + ".wav", hashlib.sha256(layers[layer]).hexdigest()
                if add: sums[name] = s
                elif sums.get(name) != s: sys.exit(f"{name} isn't the file that new-songs.sha256 names. Is it an older or a newer song? With --add it's taken as the new one.")
                todo.append((name, layers[layer]))
    for name, data in todo:                                        # only now, so a zip that doesn't fit leaves nothing behind
        with open(os.path.join(MUSIC, name), "wb") as f: f.write(data)
        print("ok", name)
    if add:
        with open(SUMS, "w", encoding="utf-8", newline="\n") as f:
            f.writelines(f"{s}  {name}\n" for name, s in sorted(sums.items()))


if __name__ == "__main__":
    main(sys.argv[1:])
