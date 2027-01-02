#!/usr/bin/env python3
"""Extracts animation timings, spot tracks, and tower-interaction metadata from art/
into harness/art/{crowd,wildlife,merged,items}.json so the headless harness runs with
the same clip lengths, boss timings, small surprises, merged-tower rides, and item
throw timings as the real game — without loading meshes, textures, or bone sheets.

Requires Blender as a Python module (bpy):
  $BLENDER_PYTHON harness/art_meta.py           # all four files
  $BLENDER_PYTHON harness/art_meta.py crowd     # one or more of: crowd wildlife merged items
"""
import json
import math
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("HARNESS_REPO", HERE.parent))
ART = REPO / "art"
OUT = HERE / "art"
FPS = 30

# ---- shared Blender helpers (imported lazily so syntax check works without bpy)

def to_ue_pos(v):
    return (round(float(v[0]) * 100.0, 3), round(float(-v[1]) * 100.0, 3), round(float(v[2]) * 100.0, 3))


def mat3_to_quat(r):
    """3x3 orthogonal matrix (rows) -> (x, y, z, w) quaternion matching Game/Tools/bake_props.py."""
    t = r[0][0] + r[1][1] + r[2][2]
    if t > 0.0:
        s = math.sqrt(t + 1.0) * 2.0
        return ((r[2][1] - r[1][2]) / s, (r[0][2] - r[2][0]) / s, (r[1][0] - r[0][1]) / s, 0.25 * s)
    if r[0][0] > r[1][1] and r[0][0] > r[2][2]:
        s = math.sqrt(max(1.0 + r[0][0] - r[1][1] - r[2][2], 1e-12)) * 2.0
        return (0.25 * s, (r[0][1] + r[1][0]) / s, (r[0][2] + r[2][0]) / s, (r[2][1] - r[1][2]) / s)
    if r[1][1] > r[2][2]:
        s = math.sqrt(max(1.0 + r[1][1] - r[0][0] - r[2][2], 1e-12)) * 2.0
        return ((r[0][1] + r[1][0]) / s, 0.25 * s, (r[1][2] + r[2][1]) / s, (r[0][2] - r[2][0]) / s)
    s = math.sqrt(max(1.0 + r[2][2] - r[0][0] - r[1][1], 1e-12)) * 2.0
    return ((r[0][2] + r[2][0]) / s, (r[1][2] + r[2][1]) / s, 0.25 * s, (r[1][0] - r[0][1]) / s)


def to_ue_quat(mat4):
    """Convert Blender world Matrix 3x3 rotation to Unreal left-handed (Y-mirrored) quaternion."""
    # U * R * U where U = diag(1, -1, 1) flips sign of row 1 and col 1 off-diagonals
    m = mat4.to_3x3().normalized()
    r = [
        [float(m[0][0]), float(-m[0][1]), float(m[0][2])],
        [float(-m[1][0]), float(m[1][1]), float(-m[1][2])],
        [float(m[2][0]), float(-m[2][1]), float(m[2][2])],
    ]
    qx, qy, qz, qw = mat3_to_quat(r)
    return (round(qx, 4), round(qy, 4), round(qz, 4), round(qw, 4))


def action_count(act):
    a, b = act.frame_range
    return max(1, int(round(b - a)) + 1)


def open_blend(rel_path):
    import bpy
    full = ART / rel_path
    if not full.exists():
        return False
    bpy.ops.wm.open_mainfile(filepath=str(full))
    return True


def assign_action(obj, act):
    """Bind a Blender action (handling Blender 5.x slotted actions) to an object."""
    if not obj.animation_data:
        obj.animation_data_create()
    obj.animation_data.action = act
    slots = getattr(act, "slots", None)
    if slots:
        chosen = None
        for sl in slots:
            if getattr(sl, "name_display", "") == obj.name or getattr(sl, "identifier", "").endswith(obj.name):
                chosen = sl
                break
        if chosen is None and len(slots) > 0:
            chosen = slots[0]
        if chosen is not None:
            try:
                obj.animation_data.action_slot = chosen
            except Exception:
                pass


# ---- 1. crowd.json

CROWD_LOOPS = {
    "Run", "Idle", "Slide", "Ride", "Cheer", "Fly", "Fall", "Shuffle", "Tumble", "Drive", "Walk",
    "Doors_Drop_Loop", "Block_Loop", "Stunned", "Dash", "Down_Loop", "Swim", "Puddle_Wave", "Float",
    "Roll", "Slide_L", "Slide_R", "Belly_Loop", "Bath_Loop", "Stare_Loop", "Tick", "Stopped",
    "Bounce_Walk", "Inhale_Loop", "Air", "Tiny_Loop", "Belt", "Timber_Loop", "Mid_Roll", "Mid_Stunned",
    "Small_Run", "Small_Hang", "Small_Stunned", "Souvenir", "Wash", "Mid_Souvenir", "Mid_Wash",
    "Rubber_Run", "Rubber_Pump", "Leader_March", "Chain_Run", "Chain_Sway", "Chain_Kick", "Chain_Weak",
    "Chain_Sway_Tight", "Chain_Weak_Tight", "Comb_Run", "Comb_Flee", "Float_Fly", "Float_One",
    "Float_Fall", "Float_Run", "Tire_Roll", "Tire_Hit", "Tire_Dizzy", "Mum_Run", "Dad_Run", "Dad_Aim",
    "Sing_Run", "Sing_Song", "Build_Run", "Build_Dig", "Twin_Run", "Twin_Fight", "Twin_DragLeft",
    "Twin_DragRight", "Sneak_Run", "Sneak_Freeze", "Sneak_Shiver", "Sneak_Shame", "Hitch_Run",
    "Hitch_Idle", "Hitch_Wave", "Hitch_Ride_A", "Hitch_Ride_B",
    "Guilty", "Shaken", "Trapped", "Scrubbed", "Lick", "LickStuck", "Carried", "Flying",
    "Surfer_SlushStuck", "Surfer_Hugged", "Surfer_Cling", "Surfer_LightWalk", "Surfer_LightFly",
    "Surfer_FlumeRide", "Surfer_Copycat", "Lunch_Chew", "Lunch_ChewFast", "Mirage_Stuck", "Surfer_Baled",
    "Surfer_Tug",
}

CROWD_NAMES = {
    "KiteCaptain": {"Swoop": "Attack", "Down_Loop": "Stunned"},
    "SharkRider": {"Swim": "Run", "Bite": "Attack"},
    "SurferKing": {"Ride": "Run"},
    "RubberSurfer": {"Rubber_Run": "Run", "Rubber_Deflate": "Wipeout"},
    "SurferLeader": {"Leader_March": "Run", "Leader_Beaten": "Wipeout"},
    "WorriedMum": {"Mum_Run": "Run", "Mum_Attack": "Attack", "Mum_Hit": "Hit", "Mum_Down": "Wipeout"},
    "MelonDad": {"Dad_Run": "Run", "Dad_Hit": "Hit", "Dad_Down": "Wipeout"},
    "Beachcomber": {"Comb_Run": "Run", "Comb_Attack": "Attack", "Comb_Hit_A": "Hit", "Comb_Burst": "Wipeout"},
    "BalloonSeller": {"Float_Fly": "Run", "Float_Kick": "Attack", "Float_Land": "Wipeout"},
    "TireRoller": {"Tire_Roll": "Run", "Tire_Hit": "Hit", "Tire_Crash": "Attack", "Tire_Down": "Wipeout"},
    "Lullaby": {"Sing_Run": "Run", "Sing_Attack": "Attack", "Sing_Hit": "Hit", "Sing_Down": "Wipeout"},
    "Builder": {"Build_Run": "Run", "Build_Attack": "Attack", "Build_Hit_A": "Hit", "Build_Down": "Wipeout"},
    "Twins": {"Twin_Run": "Run", "Twin_Fight": "Idle", "Twin_Attack": "Attack", "Twin_Hit_A": "Hit", "Twin_Down": "Wipeout"},
    "Sneak": {"Sneak_Run": "Run", "Sneak_Down": "Wipeout"},
    "Hitchhiker": {"Hitch_Run": "Run", "Hitch_Idle": "Idle", "Hitch_Attack": "Attack", "Hitch_Hit": "Hit", "Hitch_Cheer": "Cheer", "Hitch_Slide": "Slide", "Hitch_GetUp": "GetUp", "Hitch_Off": "Wipeout"},
}

CROWD_SOURCES = {
    "Surfer": [
        "surfers/animated/surfer.blend",
        "more-weapons/surfer-actions.blend",
        "super-weapons/surfer-super.blend",
        "super-weapons/surfer-dance.blend",
        "lawnmower/surfer-baled.blend",
        "road-items/surfer-tug.blend",
        "merged-towers/speed-trap/surfer-guilty.blend",
        "merged-towers/snow-globe/surfer-shaken.blend",
        "merged-towers/car-wash/surfer-scrubbed.blend",
        "merged-towers/free-samples/surfer-lick.blend",
        "merged-towers/slushie-machine/surfer-slush.blend",
        "merged-towers/frankenfridge/surfer-hugged.blend",
        "merged-towers/bad-hair-day/surfer-charged.blend",
        "merged-towers/bug-zapper/surfer-light.blend",
        "merged-towers/dunk-tank/surfer-dunk.blend",
        "merged-towers/flume-of-doom/surfer-flume.blend",
        "merged-towers/wacky-walter/surfer-wacky.blend",
        "merged-towers/eel-of-fortune/surfer-jackpot.blend",
        "merged-towers/go-with-the-flow/surfer-flow.blend",
        "merged-towers/good-coach-bad-coach/surfer-coach.blend",
        "small-surprises/lunch-break/surfer-lunch.blend",
        "small-surprises/mirage/surfer-dive.blend",
    ],
    "SmallSurfer": ["more-enemies/small-surfer.blend"],
    "TowerBreaker": ["surfers/animated/tower-breaker.blend", "more-weapons/breaker-actions.blend", "super-weapons/breaker-dance.blend"],
    "CarHunter": ["more-enemies/car-hunter.blend"],
    "KiteSurfer": ["more-enemies/kite-surfer.blend"],
    "CrowdCarrier": ["more-enemies/crowd-carrier.blend"],
    "RubberSurfer": ["new-enemies/rubber.blend"],
    "SurferLeader": ["new-enemies/leader.blend"],
    "WorriedMum": ["worried-mum/worried-mum.blend"],
    "MelonDad": ["melon-dad/melon-dad-coast.blend"],
    "Beachcomber": ["beachcomber/beachcomber-coast.blend"],
    "BalloonSeller": ["balloon-seller/balloon-seller-coast.blend"],
    "TireRoller": ["tire-roller/tire-roller.blend"],
    "Lullaby": ["lullaby-singer/lullaby-coast.blend"],
    "Builder": ["sandcastle-builder/builder-coast.blend"],
    "Twins": ["get-along-twins/twins-coast.blend", "get-along-twins/twins-crowd-clips.blend"],
    "Sneak": ["cardboard-sneak/cardboard-sneak.blend"],
    "Hitchhiker": ["hitchhiker/hitchhiker-coast.blend"],
    "SurfVan": ["bosses/surf-van.blend"],
    "BoardGiant": ["bosses/board-giant.blend"],
    "KiteCaptain": ["bosses/kite-captain.blend"],
    "SharkRider": ["bosses/shark-rider.blend"],
    "SurferKing": ["bosses/surfer-king/surfer-king.blend"],
    "LordThermidor": ["bosses/lord-thermidor/lord-thermidor.blend"],
    "BigBrenda": ["bosses/big-brenda/big-brenda.blend"],
    "ExcessBaggage": ["bosses/excess-baggage/excess-baggage.blend"],
    "CuckooKlaus": ["bosses/cuckoo-klaus/cuckoo-klaus.blend"],
    "PlanetGouda": ["bosses/planet-gouda/planet-gouda.blend"],
}

AT_TOWERS = {
    "TowerBreaker": "tower-breaker",
    "CarHunter": "car-hunter",
    "KiteSurfer": "kite-surfer",
    "SmallSurfer": "small-surfer",
    "CrowdCarrier": "crowd-carrier",
    "SurfVan": "surf-van",
    "BoardGiant": "board-giant",
    "KiteCaptain": "kite-captain",
    "SharkRider": "shark-rider",
    "SurferKing": "surfer-king",
}

FRESH_WRESTLE = {
    "LordThermidor": 7.5,
    "BigBrenda": 7.0,
    "ExcessBaggage": 6.5,
    "CuckooKlaus": 6.0,
    "PlanetGouda": 8.5,
}

SURFER_TOWER_RENAME = {
    "Surfer_Caught": "Caught",
    "Surfer_Guilty": "Guilty",
    "Surfer_Shaken": "Shaken",
    "Surfer_Trapped": "Trapped",
    "Surfer_Scrubbed": "Scrubbed",
    "Surfer_Lick": "Lick",
    "Surfer_LickStuck": "LickStuck",
    "Surfer_LickFree": "LickFree",
}


def build_crowd():
    import bpy
    kinds = {}

    def init_kind(kind):
        default_looks = [{"name": f"{kind}_{i}"} for i in range(7)] if kind == "ExcessBaggage" else [{"name": kind}]
        return kinds.setdefault(kind, {"looks": default_looks, "clips": {}})

    def add_clip(kind, name, count):
        ren = CROWD_NAMES.get(kind, {})
        if kind == "Surfer":
            name = SURFER_TOWER_RENAME.get(name, name)
        out_name = ren.get(name, name)
        k = init_kind(kind)
        # Keep the raw name too if renamed (e.g. Tire_Roll + Run), matching bake_enemies.py
        for nm in ({name, out_name} if out_name != name else {name}):
            k["clips"][nm] = {
                "start": 0,
                "count": int(count),
                "fps": FPS,
                "loop": nm in CROWD_LOOPS or nm.endswith("_Loop"),
            }

    for kind, paths in CROWD_SOURCES.items():
        init_kind(kind)
        for rel in paths:
            if not open_blend(rel):
                # Try fallback glob for coast/main blend in same folder
                folder = (ART / rel).parent
                if folder.exists():
                    cands = sorted(folder.glob("*.blend"))
                    if cands and open_blend(str(cands[0].relative_to(ART))):
                        pass
                    else:
                        continue
                else:
                    continue
            for act in bpy.data.actions:
                add_clip(kind, act.name, action_count(act))

    # Big-enemy & boss reaction clips from art/big-enemy-moves/*.blend
    prefix_to_kind = {slug + "_": kind for kind, slug in AT_TOWERS.items()}
    for blend_name in ("guilty.blend", "snow-globe.blend", "car-wash.blend", "free-samples.blend", "wrestling.blend", "carry-off.blend"):
        if not open_blend(f"big-enemy-moves/{blend_name}"):
            continue
        for act in bpy.data.actions:
            for pfx, kind in prefix_to_kind.items():
                if act.name.startswith(pfx):
                    clip_name = act.name[len(pfx):]
                    add_clip(kind, clip_name, action_count(act))
                    break

    # Tower interaction distances from art/big-enemy-moves/moves.json + FRESH_WRESTLE
    moves_path = ART / "big-enemy-moves/moves.json"
    moves = json.loads(moves_path.read_text(encoding="utf-8")) if moves_path.exists() else {}
    globe_scale = moves.get("snow-globe", {}).get("globe_scale", {})
    stands_from = moves.get("free-samples", {}).get("stands_from", {})
    wrestle_away = moves.get("wrestling", {}).get("away", {})

    # Ordinary surfer (from bake_reactions.py:137)
    kinds["Surfer"]["towers"] = {"globe": 1.0, "cone": 1.93, "phony": 5.85, "wrestle": 0.0}
    for kind, who in AT_TOWERS.items():
        far = stands_from.get(who, {})
        kinds[kind]["towers"] = {
            "globe": float(globe_scale.get(who, 1.0)),
            "cone": float(far.get("sample_cone", 0.0)),
            "phony": float(far.get("big_phony", 0.0)),
            "wrestle": float(wrestle_away.get(who, 0.0)),
        }
    for kind, w in FRESH_WRESTLE.items():
        kinds[kind]["towers"] = {"globe": 1.0, "cone": 0.0, "phony": 0.0, "wrestle": float(w)}

    # Surfer-skeleton newer enemies inherit Surfer clips (matching bake_enemies.py)
    surfer_clips = kinds["Surfer"]["clips"]
    for kind in ("RubberSurfer", "SurferLeader", "WorriedMum", "MelonDad", "Beachcomber", "BalloonSeller", "TireRoller", "Lullaby", "Builder", "Twins", "Sneak", "Hitchhiker"):
        merged_clips = dict(surfer_clips)
        merged_clips.update(kinds[kind]["clips"])
        kinds[kind]["clips"] = merged_clips
        kinds[kind].setdefault("towers", dict(kinds["Surfer"]["towers"]))

    # The bosses of the new lands have no .blend, only a GLB from a script: what bake_crowd.py made of them stays.
    for kind, k in json.loads((OUT / "crowd.json").read_text(encoding="utf-8"))["kinds"].items():
        if kind in ("RiggedRita", "RedLightFred", "Lefty"):
            kinds.setdefault(kind, k)
    out = {"kinds": kinds}
    (OUT / "crowd.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"crowd.json: {len(kinds)} kinds, {sum(len(v['clips']) for v in kinds.values())} clips")


# ---- 2. wildlife.json

WILD_LOOPS = {
    "SitIdle", "Fly", "FlyGlide", "StandIdle", "ReedIdle", "GnawIdle",
    "RunLoop", "Swim", "Rest", "DashLoop", "RollLoop", "Beaver_Point",
}


def build_wildlife():
    import bpy
    pieces = {}

    def read_clips(rel):
        out = {}
        if not open_blend(rel):
            return out
        for act in bpy.data.actions:
            c = action_count(act)
            out[act.name] = [0, c, FPS, act.name in WILD_LOOPS]
        return out

    base_map = {
        "Vulture": ("wildlife/Vulture.blend", ["Vulture"]),
        "Heron": ("wildlife/Heron.blend", ["Heron"]),
        "Beaver": ("wildlife/Beaver.blend", ["Beaver"]),
        "Tumbleweed": ("wildlife/Tumbleweed.blend", ["Tumbleweed", "Gopher"]),
    }
    base_clips = {}
    for key, (rel, names) in base_map.items():
        clips = read_clips(rel)
        base_clips[key] = clips
        for n in names:
            pieces[n] = {"levels": 4, "clips": dict(clips)}

    # Small surprises extras (matching Game/Tools/bake_wildlife.py MORE)
    beaver_extra = read_clips("small-surprises/safety-inspection/beaver-inspector.blend")
    pieces["Beaver"]["clips"].update(beaver_extra)
    for extra_name in ("Checklist", "Whistle"):
        pieces[extra_name] = {"levels": 4, "clips": dict(beaver_extra)}

    derby_extra = read_clips("small-surprises/tumbleweed-derby/tumbleweed-derby.blend")
    for extra_name in ["GoldenTumbleweed", "ChestInside", *(f"StartNumber_{i:02d}" for i in range(1, 13))]:
        c = dict(base_clips["Tumbleweed"])
        c.update(derby_extra)
        pieces[extra_name] = {"levels": 4, "clips": c}

    out = {"pieces": pieces}
    (OUT / "wildlife.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"wildlife.json: {len(pieces)} pieces")


# ---- 3. merged.json

MERGED_SPECS = {
    "SlushieMachine": dict(blend="merged-towers/slushie-machine/slushie-machine.blend", aim="riptide_turn", spots=["blast"], solid=True),
    "Frankenfridge": dict(blend="merged-towers/frankenfridge/frankenfridge.blend", spots=["FF_Head"], solid=True),
    "Snowman_1": dict(blend="merged-towers/frankenfridge/snowman.blend", loop=["March"]),
    "Snowman_2": dict(blend="merged-towers/frankenfridge/snowman.blend", loop=["March"]),
    "Snowman_3": dict(blend="merged-towers/frankenfridge/snowman.blend", loop=["March"]),
    "EelOfFortune": dict(blend="merged-towers/eel-of-fortune/eel-of-fortune.blend", clips={"Spin": "Attack"}, spots=["zap"], solid=True),
    "BadHairDay": dict(blend="merged-towers/bad-hair-day/bad-hair-day.blend", spots=[], solid=True),
    "CarWash": dict(blend="merged-towers/car-wash/car-wash.blend", spots=[], solid=True),
    "Sweeper": dict(blend="merged-towers/car-wash/car-wash.blend", rig="Sweeper", loop=["Roll"]),
    "SnowGlobe": dict(blend="merged-towers/snow-globe/snow-globe.blend", spots=["rider_*"], attack_spots=["rider_*"], solid=True),
    "DunkTank": dict(blend="merged-towers/dunk-tank/dunk-tank.blend", aim="riptide_turn", spots=["bag", "splash"], solid=True),
    "WackyWalter": dict(blend="merged-towers/wacky-walter/wacky-walter.blend", spots=["bag"], solid=True),
    "FlumeOfDoom": dict(blend="merged-towers/flume-of-doom/flume-of-doom.blend", clips={"Ride": "Attack"}, spots=["FD_Ride_*"], attack_spots=["FD_Ride_*"], solid=True),
    "SpeedTrap": dict(blend="merged-towers/speed-trap/speed-trap.blend", aim="glare_turn", spots=["glare_eye"], solid=True),
    "BugZapper": dict(blend="merged-towers/bug-zapper/bug-zapper.blend", spots=["heart", "lamp", "bag"], solid=True, loop=["BagWait"]),
    "FreeSamples": dict(blend="merged-towers/free-samples/free-samples.blend", spots=["bag"], solid=True),
    "GoWithTheFlow": dict(blend="merged-towers/go-with-the-flow/go-with-the-flow.blend", clips={"Flow": "Attack"}, spots=["MV_Head", "GU_Lid"], solid=True, loop=["Faster"]),
    "FlowPool": dict(blend="merged-towers/go-with-the-flow/go-with-the-flow.blend", loop=["PoolDrift"]),
    "GoodCoachBadCoach": dict(blend="merged-towers/good-coach-bad-coach/good-coach-bad-coach.blend", clips={"Orders": "Attack"}, spots=["KK_Head", "MV_Head"], solid=True, sets={"Score": [f"Score_{n}" for n in range(6, 11)]}),
    "CoachArrows": dict(blend="merged-towers/good-coach-bad-coach/good-coach-bad-coach.blend"),
}


def spot_matches(name, patterns):
    for pat in patterns:
        if re.fullmatch(re.escape(pat).replace(r"\*", r"\d+"), name):
            return True
    return False


def sample_spots_in_blend(patterns, act, rig_name=None, aim_name=None):
    """Sample matching bones or objects across frames of an action in Blender -> UE transforms."""
    import bpy
    scene = bpy.context.scene
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    rig = None
    if rig_name:
        rig = bpy.data.objects.get(rig_name)
    if rig is None and arms:
        rig = arms[0]

    # Collect targets: (spot_name, kind ('bone'|'obj'), ref_name)
    targets = {}
    if rig and rig.pose:
        for pb in rig.pose.bones:
            if spot_matches(pb.name, patterns):
                targets[pb.name] = ("bone", pb.name)
    for o in bpy.data.objects:
        if spot_matches(o.name, patterns) and o.name not in targets:
            targets[o.name] = ("obj", o.name)

    aimed = set()
    if aim_name and rig and rig.data:
        b = rig.data.bones.get(aim_name)
        if b:
            def descendants(bone):
                res = {bone.name}
                for ch in bone.children:
                    res |= descendants(ch)
                return res
            desc = descendants(b)
            for sname, (tk, ref) in targets.items():
                if tk == "bone" and ref in desc:
                    aimed.add(sname)

    if not targets:
        return {}, sorted(aimed)

    if rig:
        assign_action(rig, act)
    else:
        for o in bpy.data.objects:
            if o.animation_data or o.name in targets:
                assign_action(o, act)

    f0 = int(round(act.frame_range[0]))
    cnt = action_count(act)
    tracks = {s: [] for s in targets}
    deps = bpy.context.evaluated_depsgraph_get()
    for k in range(cnt):
        scene.frame_set(f0 + k)
        deps.update()
        rig_eval = rig.evaluated_get(deps) if rig else None
        for sname, (tk, ref) in targets.items():
            if tk == "bone" and rig_eval:
                pb = rig_eval.pose.bones.get(ref)
                mat = rig_eval.matrix_world @ pb.matrix if pb else rig_eval.matrix_world
            else:
                obj = bpy.data.objects.get(ref)
                mat = obj.evaluated_get(deps).matrix_world if obj else None
            if mat is None:
                tracks[sname].extend([0, 0, 0, 0, 0, 0, 1])
            else:
                pos = tuple(round(x, 1) for x in to_ue_pos(mat.translation))
                q = tuple(round(x, 3) for x in to_ue_quat(mat))
                tracks[sname].extend([*pos, *q])
    return tracks, sorted(aimed)


def build_merged():
    import bpy
    models = {}
    opened = None
    for name, spec in MERGED_SPECS.items():
        if opened != spec["blend"]:
            if not open_blend(spec["blend"]):
                continue
            opened = spec["blend"]
        ren = spec.get("clips", {})
        loops = set(spec.get("loop", ()))
        spot_pats = spec.get("spots", [])
        attack_only_pats = spec.get("attack_spots", [])
        clips_out = {}
        spots_out = {}
        aimed_all = set()
        start_row = 0

        acts = sorted(bpy.data.actions, key=lambda a: a.name)
        for act in acts:
            raw = act.name
            if spec.get("rig") and not raw.startswith(spec["rig"]):
                continue
            if not spec.get("rig") and any(raw.startswith(other + "_") for other in MERGED_SPECS if other != name):
                continue
            label = raw.split("_")[-1]
            label = ren.get(raw, ren.get(label, label))
            if label in clips_out:
                continue
            cnt = action_count(act)
            is_loop = (label == "Idle" and cnt > 1) or (label in loops)
            clips_out[label] = [start_row, cnt, is_loop]
            start_row += cnt
            want_pats = [p for p in spot_pats if (p not in attack_only_pats or label == "Attack")]
            if want_pats:
                tr, am = sample_spots_in_blend(want_pats, act, rig_name=spec.get("rig"), aim_name=spec.get("aim"))
                aimed_all |= set(am)
                for sname, vals in tr.items():
                    spots_out.setdefault(sname, {})[label] = vals
            for alias in spec.get("sets", {}).get(label, ()):
                clips_out[alias] = list(clips_out[label])
                for sname in list(spots_out.keys()):
                    if label in spots_out[sname]:
                        spots_out[sname][alias] = spots_out[sname][label]

        if not clips_out:
            clips_out["Idle"] = [0, 1, False]

        models[name] = {
            "pieces": [],
            "clips": clips_out,
            "aim": spec.get("aim", ""),
            "aimed": sorted(aimed_all),
            "shadow": True,
            "solid": [[0, 0, 0]] if spec.get("solid") else [],
            "spots": spots_out,
        }

    out = {"fps": FPS, "models": models}
    (OUT / "merged.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"merged.json: {len(models)} models, {sum(len(m['spots']) for m in models.values())} spot sets")


# ---- 4. items.json

ITEM_LOOPS = re.compile(r"^(?:Goat_(?:Hold|Fly|Run|Mad)|Grandpa_(?:Sleep|Stir|Stomp)|Board_Hold)$")


def build_items():
    import bpy
    pieces = {}
    sources = [
        ("Goat", "angry-goat/angry-goat.blend", []),
        ("Grandpa", "road-items/grandpas-nap.blend", []),
        ("Springboard", "springboard/springboard.blend", ["Item_Spot"]),
    ]
    for pname, rel, spot_pats in sources:
        if not open_blend(rel):
            continue
        clips = {}
        spots = {}
        start = 0
        for act in sorted(bpy.data.actions, key=lambda a: a.name):
            cnt = action_count(act)
            clips[act.name] = [start, cnt, FPS, bool(ITEM_LOOPS.search(act.name))]
            start += cnt
            if spot_pats:
                tr, _ = sample_spots_in_blend(spot_pats, act)
                for sname, vals in tr.items():
                    spots.setdefault(sname, {})[act.name] = vals
        if pname == "Springboard":
            # Synthesize Board_Bend (24 frames between end of Board_Out and start of Board_Hold), matching bake_items.py
            clips["Board_Bend"] = [start, 24, FPS, False]
            if "Item_Spot" in spots and "Board_Out" in spots["Item_Spot"] and "Board_Hold" in spots["Item_Spot"]:
                a = spots["Item_Spot"]["Board_Out"][-7:]
                b = spots["Item_Spot"]["Board_Hold"][:7]
                bend = []
                for k in range(24):
                    t = k / 23.0
                    bend.extend([round(a[i] + (b[i] - a[i]) * t, 3) for i in range(7)])
                spots["Item_Spot"]["Board_Bend"] = bend
        first = next((c for c in clips if ITEM_LOOPS.search(c)), next(iter(clips), ""))
        pieces[pname] = {
            "mesh": f"/Game/Art/Props/Item_{pname}.Item_{pname}",
            "shadow": True,
            "first": first,
            "clips": clips,
            "spots": spots,
        }

    places_file = ART / "springboard/places.json"
    cars = json.loads(places_file.read_text(encoding="utf-8")).get("cars", {}) if places_file.exists() else {}
    out = {"pieces": pieces, "cars": cars}
    (OUT / "items.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"items.json: {len(pieces)} pieces, {len(cars)} cars")


def main():
    OUT.mkdir(exist_ok=True)
    todo = sys.argv[1:] or ["crowd", "wildlife", "merged", "items"]
    dispatch = {"crowd": build_crowd, "wildlife": build_wildlife, "merged": build_merged, "items": build_items}
    for name in todo:
        if name not in dispatch:
            sys.exit(f"Unknown target: {name} (expected one of {', '.join(dispatch)})")
        dispatch[name]()


if __name__ == "__main__":
    main()
