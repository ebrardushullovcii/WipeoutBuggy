"""Turns an exported race (layout.json and .glb files) into what the harness drives on, without Blender.

    python3 harness/race_track.py <race_Track folder> <Track> <maps folder>

It does what the second half of sim/drive/export_world.py does, but takes the triangles from the .glb files, so it also works for a track that
Game/Tools/stretch_race.py made longer. Plants aren't in those files. The shapes of their trunks are in race-trunks.json, written by --trunks:

    python3 harness/race_track.py --trunks <out.json> <maps folder> <Track>=<race_Track folder> ...      from tracks that export_world.py made
"""
import json, re, struct, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "Game" / "Tools"
SURFACES = ["Dirt", "Grass", "Sand", "Mud", "Wood"]
STOPS = ("ground", "solid", "track_solid")
KINDS = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32}


def surface(paint):
    """As in export_world.py: the painted ground by its name, cedar is wood, everything else is dirt."""
    s = paint.split("_")[1].split(".")[0] if re.match("(Ground|Solid)_", paint) else "Wood" if "cedar" in paint.lower() else "Dirt"
    return SURFACES.index(s) if s in SURFACES else 0


def triangles(path):
    """Every triangle of a .glb in Blender's axes, and the kind of ground of each."""
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + n]), raw[28 + n:]
    for node in doc["nodes"]:
        if any(k in node for k in ("matrix", "rotation", "scale", "translation")):
            sys.exit(f"{path.name} has a moved node, which this doesn't know")

    def read(i, kind, wide):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        if v.get("byteStride"):
            sys.exit(f"{path.name} has mixed buffers, which this doesn't know")
        return np.frombuffer(data, kind, a["count"] * wide, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide)

    tris, kinds = [], []
    for mesh in doc["meshes"]:
        for q in mesh["primitives"]:
            p = read(q["attributes"]["POSITION"], np.float32, 3).astype(float)
            p = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)  # a .glb has Y up, Blender Z
            t = p[read(q["indices"], KINDS[doc["accessors"][q["indices"]]["componentType"]], 1).reshape(-1, 3)]
            tris.append(t)
            kinds.append(np.full(len(t), surface(doc["materials"][q["material"]]["name"] if "material" in q else ""), np.int32))
    return np.concatenate(tris), np.concatenate(kinds)


def moved(t, m):
    t = t @ m[:3, :3].T + m[:3, 3]
    return t[:, ::-1] if np.linalg.det(m[:3, :3]) < 0 else t


def convert(folder, name, out):
    layout = json.loads((folder / "layout.json").read_text(encoding="utf-8"))
    base = name[:-4] if name.endswith("Long") else name
    own = TOOLS / "races" / f"{base}.json"
    rules = json.loads((TOOLS / "map_settings.json").read_text(encoding="utf-8")) | (json.loads(own.read_text(encoding="utf-8")) if own.exists() else {})
    trunks = json.loads((HERE / "race-trunks.json").read_text(encoding="utf-8"))[base]
    info = {m["file"]: m for m in layout["meshes"].values()}
    pieces, tris, which, surf, known, bare = [], [], [], [], {}, set()

    def add(t, kinds, mesh, role, m):
        t = moved(t, m)
        ok = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-7
        tris.append(t[ok].astype(np.float32))
        surf.append(kinds[ok])
        which.append(np.full(ok.sum(), len(pieces), np.int32))
        pieces.append(dict(name=mesh, role=role, at=[round(float(v), 2) for v in m[:3, 3]]))

    for p in layout["places"]:
        role, mesh, m = p["role"], p["mesh"], np.array(p["matrix"], float)
        if role in STOPS:
            if mesh not in known:
                known[mesh] = triangles(folder / f"{mesh}.glb")
            add(*known[mesh], mesh, role, m)
        elif role in ("plant", "palm"):
            if mesh not in trunks:
                bare.add(mesh)
            for t in trunks.get(mesh, []):
                t = np.array(t, float).reshape(-1, 3, 3)
                add(t, np.zeros(len(t), np.int32), mesh, "trunk", m)
    T, W, S = np.concatenate(tris), np.concatenate(which), np.concatenate(surf)
    # The border the game sets in build_race.py: 150 m around the road. Whoever leaves it is put back.
    line = np.array(layout["route"]["points"])
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{name}.bin", "wb") as f:
        for part in (np.array([len(T)], np.int32), T, W, S.astype(np.int32)):
            f.write(part.tobytes())
    (out / f"{name}.json").write_text(json.dumps(dict(
        name=name, race=True, blend=folder.name, water=float(rules["water_level_m"]), pieces=pieces,
        markers=layout["markers"], route=layout["route"], geysers=[], launch=rules["geyser_launch_mps"], cannon=None,
        low=[*(line[:, :2].min(0) - 150).tolist(), -15.], high=[*(line[:, :2].max(0) + 150).tolist(), 200.])), encoding="utf-8")
    roles = {}
    for p, n in zip(pieces, np.bincount(W, minlength=len(pieces))):
        r = roles.setdefault(p["role"], [0, 0])
        r[0] += 1
        r[1] += int(n)
    print(f"{name}: {len(T)} triangles, {layout['route']['length']:.0f} m, {roles}, plants without a trunk: {len(bare)}")


def keep_trunks(target, maps, tracks):
    """The trunk of every plant, seen from the plant itself, out of tracks that export_world.py made with Blender."""
    out = {}
    for pair in tracks:
        name, folder = pair.split("=", 1)
        d = json.loads((maps / f"{name}.json").read_text(encoding="utf-8"))
        raw = (maps / f"{name}.bin").read_bytes()
        n = int(np.frombuffer(raw, np.int32, 1)[0])
        T, W = np.frombuffer(raw, np.float32, n * 9, 4).reshape(-1, 3, 3), np.frombuffer(raw, np.int32, n, 4 + n * 36)
        left = [(i, p) for i, p in enumerate(d["pieces"]) if p["role"] == "trunk"]
        mine = out[name] = {}
        places = [p for p in json.loads((Path(folder) / "layout.json").read_text(encoding="utf-8"))["places"] if p["role"] in ("plant", "palm")]
        for p in places:
            m = np.array(p["matrix"], float)
            at = [round(float(v), 2) for v in m[:3, 3]]
            found = []
            while left and left[0][1]["name"] == p["mesh"] and np.allclose(left[0][1]["at"], at, atol=.011):
                found.append(left.pop(0)[0])
            if found and p["mesh"] not in mine:
                mine[p["mesh"]] = [np.round(moved(T[W == i].astype(float), np.linalg.inv(m)), 4).reshape(-1).tolist() for i in found]
        if left:
            sys.exit(f"{name}: {len(left)} trunks belong to no plant, so the two exports aren't of the same track")
        print(name, len(places), "plants,", len(mine), "kinds with a trunk")
    Path(target).write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--trunks"]:
        keep_trunks(sys.argv[2], Path(sys.argv[3]), sys.argv[4:])
    elif len(sys.argv) == 4:
        convert(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
    else:
        sys.exit(__doc__)
