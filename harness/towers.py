#!/usr/bin/env python3
"""Reads out of the art how the towers are put together and how they move, into harness/art. Many of them only shoot when their animation says so.

  towers.py            every tower, needs Blender as a Python module (pip install bpy)
  towers.py RampTower  only this one

In Unreal the art import writes the same two files. Run this again after the art of a tower has changed.
"""
import json, math, os, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("HARNESS_REPO", HERE.parent))
TOOLS, OUT = REPO / "Game/Tools", HERE / "art"
CODE = (TOOLS / "build_round.py").read_text(encoding="utf-8")
TOWERS = eval(re.search(r"^TOWERS = (\{.*\})", CODE, re.M)[1])
FOLDERS = {**TOWERS, "WaterCannon": "water-cannon-upgrades", "Freezer": "freezer", "GiantFan": "giant-fan", "LightningTower": "lightning-tower"}


def parts(tower):
    """The import's own script, but nobody here needs the shapes it would write."""
    import bpy, runpy
    folder = REPO / "art" / FOLDERS[tower]
    with tempfile.TemporaryDirectory() as out:
        bpy.ops.wm.open_mainfile(filepath=str(folder / f"{folder.name}.blend"))
        code = (TOOLS / "export_round.py").read_text(encoding="utf-8")
        code = re.sub(r"^def write\(file, objs, root=None\):", "def write(file, objs, root=None): return\ndef unused(file, objs, root=None):", code, flags=re.M)
        # The ramps are shapes with a hollow, so they come along triangle by triangle.
        code = code.replace("            while o.data.materials and len(o.data.materials) > 1", "            if mesh: o.data.calc_loop_triangles(); pieces[-1]['triangles'] = [[round(k * 100 * (-1 if i == 1 else 1), 1) for i, k in enumerate(pts[v])] for t in o.data.loop_triangles for v in t.vertices]\n            while o.data.materials and len(o.data.materials) > 1")
        script = Path(out) / "export.py"
        script.write_text(code, encoding="utf-8")
        sys.argv = [str(script), "--", f"tower:{tower}", out]
        runpy.run_path(str(script))
        (OUT / f"{tower}.json").write_text((Path(out) / "round" / tower / "pieces.json").read_text(encoding="utf-8"), encoding="utf-8")


def moves():
    found = {}
    space = {"json": json, "os": os, "math": math, "ART": str(REPO / "art"), "TOWERS": TOWERS, "data": lambda name, what: found.update(what), "say": lambda *a: None}
    exec(re.search(r"^def make_moves\(\):.*?(?=^def )", CODE, re.M | re.S)[0], space)
    space["make_moves"]()
    # Only when something happens in a move counts here. Where every part is at that moment only matters to the eye.
    for t in found.values():
        for m in t["moves"].values():
            m.update(parts={}, show={}, hide={})
    (OUT / "tower_moves.json").write_text(json.dumps(found, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) == 3 and sys.argv[1] == "one":
        parts(sys.argv[2])
        sys.exit()
    todo = sys.argv[1:] or list(FOLDERS)
    for i in range(0, len(todo), 3):
        for t, p in [(t, subprocess.Popen([sys.executable, __file__, "one", t], stdout=subprocess.DEVNULL)) for t in todo[i:i + 3]]:
            if p.wait():
                sys.exit(f"{t} didn't work")
    moves()
    whole = json.loads((OUT / "tower_parts.json").read_text(encoding="utf-8")) if (OUT / "tower_parts.json").exists() else {}
    for f in OUT.glob("[A-Z]*.json"):
        whole[f.stem] = json.loads(f.read_text(encoding="utf-8"))["pieces"]
        f.unlink()
    (OUT / "tower_parts.json").write_text(json.dumps(whole, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(", ".join(f"{k} {len(v)}" for k, v in whole.items()))
