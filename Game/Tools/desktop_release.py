"""Verify the two desktop packages and preserve their symbol match. See docs/version-check.md."""
import json
import math
from pathlib import Path
import struct
import uuid

import play_report


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(condition, why):
    if not condition:
        raise ValueError(why)


def at(f, pos, fmt):
    f.seek(pos)
    return struct.unpack(fmt, f.read(struct.calcsize(fmt)))


def executable_id(path):
    """Read the CodeView RSDS entry of a Win64 PE without loading or running it."""
    with path.open("rb") as f:
        pe, = at(f, 60, "<I")
        signature, machine, count = at(f, pe, "<4sHH")
        size, = at(f, pe + 20, "<H")
        require(signature == b"PE\0\0" and machine == 0x8664 and at(f, pe + 24, "<H") == (0x20b,), "Expected a Win64 game")
        debug, length = at(f, pe + 24 + 112 + 6 * 8, "<II")
        for i in range(count):
            va, raw_size, start = at(f, pe + 24 + size + i * 40 + 12, "<III")
            if not va <= debug < va + raw_size:
                continue
            for j in range(length // 28):
                kind, n, _, p = at(f, start + debug - va + j * 28 + 12, "<IIII")
                if kind == 2 and n >= 24:
                    tag, guid, age = at(f, p, "<4s16sI")
                    if tag == b"RSDS":
                        return guid, age
    raise ValueError("The game has no PDB identity")


def pdb_id(path):
    """Read the first block of MSF 7's PDB information stream (stream 1)."""
    with path.open("rb") as f:
        require(f.read(32) == b"Microsoft C/C++ MSF 7.00\r\n\x1aDS\0\0\0", "Expected an MSF 7 PDB")
        block, _, pages, size, _, table = at(f, 32, "<6I")
        require(block in (512, 1024, 2048, 4096, 8192, 16384, 32768) and pages * block <= path.stat().st_size,
                "Invalid or truncated PDB")
        def blocks(n): return (n + block - 1) // block
        require(0 < blocks(size) <= block // 4, "Invalid PDB directory")
        offsets = at(f, table * block, f"<{blocks(size)}I")
        directory = b"".join(at(f, p * block, f"{block}s")[0] for p in offsets)
        streams, first, info = struct.unpack_from("<III", directory)
        require(streams >= 2 and 28 <= info < 0xffffffff, "Missing PDB information stream")
        pos = (1 + streams + (0 if first == 0xffffffff else blocks(first))) * 4
        page, = struct.unpack_from("<I", directory, pos)
        age, guid = at(f, page * block + 8, "<I16s")
        return guid, age


def symbols(folder):
    stem = folder / "Windows/WipeoutBuggy/Binaries/Win64/WipeoutBuggy-Win64-Shipping"
    guid, age = executable_id(stem.with_suffix(".exe"))
    require((guid, age) == pdb_id(stem.with_suffix(".pdb")), "Shipping executable and PDB are from different builds")
    return f"{uuid.UUID(bytes_le=guid)}-{age}"


def number(value):
    text = str(value).lower()
    if text in ("true", "false"):
        return int(text == "true")
    return float(text)


def same(actual, expected, key):
    require(key in actual and key in expected, f"Missing setting {key}")
    try:
        matches = math.isclose(number(actual[key]), number(expected[key]), rel_tol=1e-6, abs_tol=1e-6)
    except ValueError:
        matches = actual[key] == expected[key] and actual[key] != "missing"
    require(matches, f"{key} is {actual[key]}, expected {expected[key]}")


ULTRA = {f"sg.{kind}Quality": 3 for kind in (
    "ViewDistance", "AntiAliasing", "Shadow", "GlobalIllumination", "Reflection",
    "PostProcess", "Texture", "Effects", "Foliage", "Shading")}
ULTRA.update({"sg.ResolutionQuality": 100, "r.ScreenPercentage": 100, "r.TSR.History.ScreenPercentage": 100,
              "r.AntiAliasingMethod": 4, "r.VSync": 0, "t.MaxFPS": 0, "r.Shadow.Virtual.Enable": 0,
              "r.Shadow.CSMShadowDepthReuse": 1, "r.Shadow.CSMShadowDepthReuse.SeparateDynamic": 1,
              "r.VRS.NaniteEmitGBuffer": 1, "r.Nanite.Streaming.GPURequestsBufferMinSize": 4096,
              "r.HZBOcclusion": 1, "r.AmbientOcclusionLevels": 1})
OTHER = {"r.AllowOcclusionQueries", "r.InstanceCulling.OcclusionCull", "r.GTSyncType", "r.TSR.AsyncCompute",
         "r.TSR.History.UpdateQuality", "r.TSR.RejectionAntiAliasingQuality", "r.TSR.ReprojectionField",
         "r.TSR.ShadingRejection.Flickering", "r.TSR.Resurrection", "r.FullScreenMode"}


def picture(report, stamp):
    require(report["build_config"] == stamp["config"] and report["version"] == stamp["version"], "Wrong program or stale speed result")
    require(report["friends"] is False and report["tune_keys"] is True, "Expected desktop F1 and F2")
    require([report[k] for k in ("res_x", "res_y", "internal_res_x", "internal_res_y")] == [1920, 1080] * 2,
            "Expected native 1920 x 1080")
    result = {}
    for scene in report["scenes"]:
        name = scene["name"].lower()
        require(not scene.get("skipped") and scene["frames"] > 0 and scene["look_one"] is True and scene["fast_mode"] is False,
                f"{name} must run with Look 1 and Fast mode off")
        live, wanted = scene["picture"], scene["requested"]
        require(wanted and OTHER <= live.keys() and "missing" not in live.values(), f"Incomplete picture settings for {name}")
        for expected in (ULTRA, wanted):
            for key in expected:
                same(live, expected, key)
        result[name] = (live, wanted)
    require(result.keys() == {"crowd_700", "towers_35"}, "Missing desktop speed scene")
    return result


def check_report(saved, version):
    status = read(saved / "keys.json")
    require(status["failed"] == 0 and status["stops"] >= 3, "Menu key check failed")
    reports = list((saved / "Problems").glob("*/problem.json"))
    require(len(reports) == 1, "Expected one fresh F3 report")
    file, = reports
    p = read(file)
    for key in ("format", "when", "version", "kind", "words", "fixed", "level", "map", "wave", "surfers",
                "x", "y", "z", "picture_ms", "last_minute", "last_seconds", "f1", "round"):
        require(key in p, f"F3 missing {key}")
    require(p["version"] == version, "F3 came from a different package")
    require(p["words"].strip().lower() == "test" and p["last_seconds"] and isinstance(p["f1"], list), "Incomplete F3 diagnostics")
    with (file.parent / "picture.png").open("rb") as photo:
        signature = photo.read(8)
    require(p["picture"] == "picture.png" and signature == b"\x89PNG\r\n\x1a\n",
            "Missing F3 screenshot")
    require(p["moment"] == "moment.json" and read(file.parent / "moment.json"), "Missing F3 moment")
    run = play_report.read(saved / "Runs" / Path(p["round"]).name)
    require(run["start"] and run["start"]["version"] == p["version"], "F3 could not be linked to the matching play log")


def desktop(dev, ship, proof):
    before, after = read(dev / "version.json"), read(ship / "version.json")
    require(before["config"] == "Development" and after["config"] == "Shipping", "Wrong desktop build types")
    require(before["commit"] and before["commit"] == after["commit"] and not before["uncommitted_changes"]
            and not after["uncommitted_changes"], "Expected two clean packages of the same commit")
    check = read(dev / "check.json")
    require(check["passed"] and check["version"] == before["version"], "Development checks have not passed")
    results = [picture(read(proof / stamp["config"] / "Saved/SpeedTests/desktop.json"), stamp) for stamp in (before, after)]
    for name in results[0]:
        for a, b in zip(results[0][name], results[1][name]):
            require(a.keys() == b.keys(), f"{name} uses different settings")
            for key in a:
                same(b, a, key)
    check_report(proof / "Keys/Saved", after["version"])
    print("Desktop settings, controls and F3 agree. Shipping symbols", symbols(ship))
