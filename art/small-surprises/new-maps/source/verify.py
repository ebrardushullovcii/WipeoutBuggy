"""Bake every exported root at all three distances with the project's prop reader."""

import sys
from pathlib import Path
import numpy as np

sys.dont_write_bytecode = True
home = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(home.parents[2] / "Game" / "Tools"))
from bake_props import Glb, bake


def verify(path):
    g = Glb(path)
    assert len(g.j["materials"]) == len(g.j["images"]) == 1
    image = g.view(g.j["images"][0]["bufferView"])[0]
    assert image == path.with_name(path.stem + "-paint.png").read_bytes()
    assert g.j["materials"][0].get("alphaMode", "OPAQUE") == "OPAQUE"
    expected = set()
    for node in g.nodes:
        if not node["name"].endswith("_LOD0"):
            continue
        name = node["name"][:-5]
        counts = []
        for i in range(3):
            root = name if name in g.by else name + "_LOD" + str(i)
            parts, m, clips, _, _ = bake(g, name, dict(root=root, lod=i))
            assert len(parts) == 1 and np.isfinite(m).all()
            p = next(iter(parts.values()))
            v = np.concatenate(p["at"]["POSITION"])
            uv = np.concatenate(p["at"]["TEXCOORD_0"])
            assert np.isfinite(v).all() and uv.min() > 0 and uv.max() < 1
            assert np.allclose(np.linalg.norm(np.concatenate(p["at"]["NORMAL"]), axis=1), 1, atol=0.002)
            counts.append(sum(map(len, p["tris"])))
            if not i:
                bounds = v.min(0), v.max(0)
                signature = clips
            else:
                assert clips == signature
                assert max(abs(v.min(0) - bounds[0]).max(), abs(v.max(0) - bounds[1]).max()) < 0.26
            for label, (start, frames, fps, loop) in clips.items():
                if label == "Still":
                    continue
                expected.add(label)
                assert fps == 30 and frames > 1
                seq = m[start : start + frames]
                assert np.ptp(seq, axis=0).max() > 0.001, (label, "frozen")
                if loop:
                    assert np.allclose(seq[0], seq[-1], atol=0.0001)
        assert counts[0] > counts[1] > counts[2]
        print(path.stem, name, counts, signature)
    assert expected == {a["name"] for a in g.j.get("animations", [])}
    print("Passed", path.name)


paths = sorted(home.glob("*/*.glb"))
missing = set(sys.argv[1:]) - {path.stem for path in paths}
if not paths or missing:
    sys.exit(f"Missing GLB exports {sorted(missing)}")
for path in paths:
    if len(sys.argv) == 1 or path.stem in sys.argv[1:]:
        verify(path)
