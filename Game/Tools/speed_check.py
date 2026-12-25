#!/usr/bin/env python3
"""Stops a change that makes the game slower, before it's merged. Needs only Python. docs/speed-check.md says how it works.

  python Game/Tools/speed_check.py count      counts what the fixed scenes ask of the processor and compares that with the limits. Needs Unreal, but no graphics card
  python Game/Tools/speed_check.py time       measures real frame times in the three fixed scenes. Only means something on the PC
  python Game/Tools/speed_check.py lint       what can be checked without Unreal: a limit that was raised says why, and what a change adds to the code

count   --only scenes,maps,late,towers,merged_towers,weapons,races   only these parts      --scenes tower_Freezer_a+race_saltrush   only these scenes
        --lap 150                 how many seconds of every race are counted. The races run in a game start of their own
        --late 30                 how many seconds of every late round are counted. They run in a game start of their own, too
        --from a-counts.json b-counts.json   compares finished runs instead of starting one. Of several it takes the highest of every count
        --once                    doesn't count a second time when something is over a limit
        --against a-counts.json   compares with a run of the code before the change instead of with the limits. For a computer whose content is older or newer
        --accept "why"            raises the limits that this run is over, and writes down why
        --tighten                 lowers every limit to what this run needs, and gives new scenes a limit. Never raises one
time    --turns 3   --seconds 20   --offscreen   --exe Packaged/Windows/WipeoutBuggy.exe (the packaged game instead of the editor's)
        --save                    these numbers are what later runs on this computer are compared with
lint    --base origin/next        what to compare the limits and the code with

Exit code 0: fine. 1: over a limit, slower, or a limit raised without a reason. 2: it couldn't run.
"""
import argparse
import datetime
import json
import math
import os
import re
import shlex
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

GAME = Path(__file__).resolve().parent.parent
REPO = GAME.parent
LIMITS = GAME / 'Tests' / 'speed-limits.json'
COUNTS = GAME / 'Tests' / 'speed-counts.json'
REPORTS = GAME / 'Saved' / 'SpeedTests'

# What the game counts, most important first. The processor is the wall, so draw orders and parts come before triangles.
WHAT = ['draw_orders', 'shadow_orders', 'drawn_parts', 'movable_parts', 'groups', 'instances', 'parts', 'ticking_parts', 'actors', 'ticking_actors', 'bodies', 'lights', 'triangles', 'picture_mb']
# Only the whole scene has these, not every owner.
WHOLE = ['instances_sent', 'groups_rebuilt', 'blocking_loads']
SAY = {'draw_orders': 'draw orders', 'shadow_orders': 'draw orders for shadows', 'drawn_parts': 'parts drawn', 'groups': 'groups', 'instances': 'instances', 'parts': 'parts in use',
       'ticking_parts': 'parts that tick', 'movable_parts': 'parts that may move', 'bodies': 'bodies that fall and roll', 'actors': 'actors', 'ticking_actors': 'actors that tick', 'lights': 'lights', 'triangles': 'triangles',
       'picture_mb': 'MB of pictures in view', 'instances_sent': 'instances sent per frame', 'groups_rebuilt': 'groups rebuilt per frame', 'blocking_loads': 'files the game stopped and waited for'}
# How far a count may go over what was measured before it's called a change: [this many percent, but at least this much].
# The same code doesn't count exactly the same twice, because the game's threads don't always finish in the same order. Runs of the same code set these: every one
# is at least the biggest difference seen (docs/speed-check.md has the numbers), and it comes on top of the highest of several runs.
# Zero means every single one counts: one more actor that ticks or one more light is never chance.
# Parts that tick get one, because some of them sleep while there's nothing to do, and a scene can catch one awake or asleep.
ROOM = {'draw_orders': [4, 8], 'shadow_orders': [5, 4], 'drawn_parts': [3, 6], 'movable_parts': [3, 4], 'bodies': [0, 2], 'groups': [3, 6], 'instances': [8, 150], 'parts': [3, 6], 'ticking_parts': [0, 1], 'actors': [0, 2],
        'ticking_actors': [0, 0], 'lights': [0, 0], 'triangles': [12, 40000], 'picture_mb': [5, 12], 'instances_sent': [12, 60], 'groups_rebuilt': [0, 1], 'blocking_loads': [0, 0]}
# The fixed scenes, in an order that loads every map once.
FIXED = ['merged_crowd', 'crowd_700', 'redwater_wave']
MAPS = ['map_coast', 'map_redwater', 'map_dam', 'map_ship', 'map_corn', 'map_airport', 'map_ski', 'map_moon']
ON_COAST = {'merged_crowd', 'map_coast'}
# Every race and its level. A race is counted over --lap seconds of driving, and its limits are for its heavy places: what only one moment in twenty needs more than.
RACES = {'race_saltrush': 'SaltRush', 'race_pipedream': 'PipeDream', 'race_downthedrain': 'DownTheDrain', 'race_abandonship': 'AbandonShip', 'race_shortcut': 'ShortCut',
         'race_finalboardingcall': 'FinalBoardingCall', 'race_blackrun': 'BlackRun'}
# The hard moment late in a round, once per map (SpeedLate.h): the last wave with 600 surfers, 200 of them around the car, 35 towers, six merged weapons, the last boss and the map's big event.
# The car drives through it and the picture is the driving camera, so like a race it's counted for longer and limited by its heavy places.
LATE = {'late_coast': 'Coast', 'late_redwater': 'Redwater', 'late_dam': 'Dam', 'late_ship': 'Ship', 'late_corn': 'Corn', 'late_airport': 'Airport', 'late_ski': 'Ski', 'late_moon': 'Moon'}
HEAVY = {**RACES, **LATE}
# A late round is 600 surfers, 35 towers and six weapons fighting for half a minute, and no two go the same way. Five counts of the same code differed by up to 18% in draw orders,
# 22% in instances, 49% in instances sent and 140% in triangles, and by 2% at most in parts and groups. So these get more room there, and a late round guards the others.
LATE_ROOM = {'draw_orders': [8, 8], 'shadow_orders': [8, 4], 'movable_parts': [5, 4], 'instances': [20, 150], 'triangles': [40, 40000], 'instances_sent': [30, 60], 'ticking_parts': [0, 2], 'picture_mb': [8, 12]}
PARTS = ['scenes', 'maps', 'late', 'towers', 'merged_towers', 'weapons', 'races']
GOAL_MS = 6.94  # 144 pictures a second


def fail(text, code=2):
    print(text)
    sys.exit(code)


# ---------------------------------------------------------------- starting the game

def find_engine(hint):
    name = {'win32': 'Win64/UnrealEditor-Cmd.exe', 'darwin': 'Mac/UnrealEditor-Cmd'}.get(sys.platform, 'Linux/UnrealEditor-Cmd')
    for place in (hint, os.environ.get('UE_ROOT'), r'D:\Epic Games\UE_5.9', r'C:\Program Files\Epic Games\UE_5.9', '/home/ue4/UnrealEngine'):
        if place and (Path(place) / 'Engine' / 'Binaries' / name).is_file():
            return Path(place) / 'Engine' / 'Binaries' / name
    fail('Unreal Engine 5.9 was not found. Set UE_ROOT to its folder, or give --engine.')


def play(program, options, log, most):
    """Runs the game until it closes by itself. Gives back how long it took."""
    line = [str(program)] + options + ['-unattended', '-nosplash', f'-abslog={log}'] + shlex.split(os.environ.get('SPEED_CHECK_ARGS', ''))
    log.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform.startswith('linux') and os.geteuid() == 0:
        # A cloud machine: Unreal refuses to run as root, and its own cache server can't start there
        if os.path.isdir('/home/user/ddc'): line.append('-DDC=(EnginePak=InstalledEnginePak, Local=(Type=FileSystem, Path=/home/user/ddc, DeprecationWarning=false))')
        subprocess.run(['chown', '-R', 'ue4', str(GAME / 'Saved')], check=False)
        line = ['sudo', '-u', 'ue4', '-H'] + line
    began = time.time()
    try:
        code = subprocess.run(line, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=most).returncode
    except subprocess.TimeoutExpired:
        fail(f'The game was still running after {most} s and was stopped. See {log}')
    if code: fail(f'The game ended with code {code}. See {log}')
    return time.time() - began


def read(path):
    with open(path, encoding='utf-8') as f: return json.load(f)


# ---------------------------------------------------------------- counting

def plan_for(only, scenes):
    """The scenes to play, Coast first, and the ones to leave out of the comparison because nobody asked for them."""
    if scenes:
        want = [s for s in scenes.replace(',', '+').split('+') if s]
        # A single tower or weapon needs the scene without it, to see what it adds
        if any(s.startswith(('tower_', 'merged_')) for s in want) and 'tower_none' not in want: want.insert(0, 'tower_none')
        if any(s.startswith('weapon_') for s in want) and 'weapon_none' not in want: want.insert(0, 'weapon_none')
        return sorted(want, key=lambda s: not (s in ON_COAST or s.startswith(('tower_', 'merged_', 'weapon_'))))
    parts = [p for p in only.split(',') if p] if only else PARTS
    for p in parts:
        if p not in PARTS: fail(f'--only knows {", ".join(PARTS)}, not {p}')
    coast = (['merged_crowd'] if 'scenes' in parts else []) + (['map_coast'] if 'maps' in parts else []) + [p for p in ('towers', 'merged_towers', 'weapons') if p in parts]
    return coast + (['crowd_700', 'redwater_wave'] if 'scenes' in parts else []) + (MAPS[1:] if 'maps' in parts else []) + (list(LATE) if 'late' in parts else []) + (list(RACES) if 'races' in parts else [])


def own(scene, base):
    """What a tower or weapon adds to the scene without it, owner by owner. The crowd is left out: it's the same crowd, only somewhere else."""
    add, who = {w: 0.0 for w in WHAT}, {}
    for owner, row in scene['by_owner'].items():
        if owner == 'Crowd': continue
        before = base['by_owner'].get(owner, {})
        more = {w: row.get(w, 0) - before.get(w, 0) for w in WHAT}
        more = {w: v for w, v in more.items() if v > 0.5}
        if more: who[owner] = {w: round(v) for w, v in more.items()}
        for w, v in more.items(): add[w] += v
    return {w: round(v) for w, v in add.items()}, who


def measured(run):
    """Every scene's numbers as the limits see them: {scene: {'counts': {...}, 'by_owner': {...}, 'note': ...}}."""
    out, scenes = {}, run['scenes']
    for name, s in scenes.items():
        thing = s.get('item', 'None')
        if thing == 'Nothing': continue
        if thing != 'None':
            base = scenes.get('weapon_none' if name.startswith('weapon_') else 'tower_none')
            if not base:
                out[name] = {'note': 'the scene without it is missing, so nobody knows what it adds'}
                continue
            counts, who = own(s, base)
            note = ''
            if name.startswith(('tower_', 'merged_')) and not s.get('towers'): note = 'found no place to stand'
            elif not counts['draw_orders'] and not counts['drawn_parts']: note = 'nothing of it was in the picture'
            out[name] = {'counts': counts, 'by_owner': who, 'note': note}
        else:
            who = {o: {w: round(v) for w, v in row.items() if v >= 0.5} for o, row in s['by_owner'].items()}
            who = dict(sorted(((o, r) for o, r in who.items() if r), key=lambda kv: -(kv[1].get('draw_orders', 0) * 4 + kv[1].get('drawn_parts', 0) + kv[1].get('parts', 0) / 8))[:12])
            # A race changes from corner to corner and a late round from moment to moment, and the slowest moments are what counts. So their numbers are those of their heavy places.
            row = {**s['counts'], **s.get('high', {})} if name in HEAVY else s['counts']
            out[name] = {'counts': {w: round(row[w], 1 if w == 'groups_rebuilt' else None) for w in WHAT + WHOLE if w in row}, 'by_owner': who, 'note': '', 'waited_for': s.get('waited_for', [])}
    return out


def highest(runs):
    """Several runs of the same code as one: of every count the highest. Who owns what comes from the first."""
    out = runs[0]
    for more in runs[1:]:
        for name, m in more.items():
            if name not in out or 'counts' not in out[name]: out[name] = m
            elif 'counts' in m: out[name]['counts'] = {w: max(v, m['counts'].get(w, v)) for w, v in out[name]['counts'].items()}
    return out


def lowest(first, second):
    """What is still there when it's counted twice: of every count the lower one."""
    for name, m in second.items():
        if name in first and 'counts' in first[name] and 'counts' in m:
            first[name]['counts'] = {w: min(v, m['counts'].get(w, v)) for w, v in first[name]['counts'].items()}
    return first


def roomy(value, what, room, scene=''):
    percent, least = LATE_ROOM[what] if scene in LATE and what in LATE_ROOM else room.get(what, ROOM[what])
    return math.ceil(max(value * (1 + percent / 100), value + least) - 1e-9)


def number(value):
    return f'{value:,.0f}' if abs(value) >= 100 or float(value).is_integer() else f'{value:,.1f}'


def grew(now, before):
    """Which owners have more than last time, biggest first."""
    if not before: return ''
    out = []
    for owner, row in now.items():
        for w in ('draw_orders', 'drawn_parts', 'groups', 'parts', 'ticking_parts', 'ticking_actors', 'lights'):
            more = row.get(w, 0) - before.get(owner, {}).get(w, 0)
            if more > 0: out.append((more * (4 if w == 'draw_orders' else 1), f'{owner} +{number(more)} {SAY[w]}'))
    return ', '.join(text for _, text in sorted(out, reverse=True)[:3])


def save(path, data, one_line_per):
    """Json with one scene per line, so two changes to different scenes merge without a clash."""
    lines = ['{']
    keys = list(data)
    for k in keys:
        end = '' if k == keys[-1] else ','
        if k == one_line_per and isinstance(data[k], dict):
            lines.append(f' {json.dumps(k)}: {{')
            names = list(data[k])
            lines += [f'  {json.dumps(n)}: {json.dumps(data[k][n], separators=(",", ":"))}{"" if n == names[-1] else ","}' for n in names]
            lines.append(' }' + end)
        elif isinstance(data[k], list) and data[k] and isinstance(data[k][0], (dict, str)):
            lines.append(f' {json.dumps(k)}: [')
            lines += [f'  {json.dumps(v, ensure_ascii=False)}{"" if i == len(data[k]) - 1 else ","}' for i, v in enumerate(data[k])]
            lines.append(' ]' + end)
        else:
            lines.append(f' {json.dumps(k)}: {json.dumps(data[k])}{end}')
    lines.append('}')
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(lines) + '\n')


ABOUT = ['How much every fixed scene of the speed test may ask of the processor. docs/speed-check.md explains it.',
         'python Game/Tools/speed_check.py count compares a run with these numbers. For a scene with one tower or weapon they are what that thing adds.',
         'Never raise a number by hand. count --accept "why" raises it and writes the reason into "raised", count --tighten lowers them after a win.',
         'A count that is over for a known reason and waits for a decision gets a line in "known", by hand: scene, what and why. count shows the reason with it, so nobody hunts for it again. Take the line out when it is decided.']


def load_limits():
    if LIMITS.is_file(): return read(LIMITS)
    return {'about': ABOUT, 'room': ROOM, 'scenes': {}, 'raised': []}


def commit():
    try: return subprocess.run(['git', '-c', 'safe.directory=*', 'rev-parse', '--short=8', 'HEAD'], cwd=REPO, capture_output=True, text=True).stdout.strip()
    except OSError: return ''


def start(plan, tag, args):
    """Plays the scenes without pictures and gives back what the game counted. The races and the late rounds each play in a start of their own, because they are counted for much longer."""
    built = lambda s: (GAME / 'Content' / 'Maps' / f'{HEAVY[s]}.umap').is_file()
    late, races, rest = [s for s in plan if s in LATE], [s for s in plan if s in RACES], [s for s in plan if s not in HEAVY]
    late_there, there = [s for s in late if built(s)], [s for s in races if built(s)]
    run, took = {'scenes': {}, 'skipped': {s: 'map not built yet' for s in late + races if not built(s)}}, 0.0
    for scenes, level, seconds, name in ((rest, 'Coast', args.seconds, tag), (late_there, LATE[late_there[0]] if late_there else '', args.late, tag + '-late'),
                                         (there, RACES[there[0]] if there else '', args.lap, tag + '-races')):
        if not scenes: continue
        one, more = start_one(scenes, level, seconds, name, args)
        run = {**one, 'scenes': {**run['scenes'], **one['scenes']}, 'skipped': {**run['skipped'], **one['skipped']}}
        took += more
    if not run['scenes'] and not rest: fail(f'None of these is in this computer\'s content: {", ".join(late + races)}')
    # One file per tag with everything in it, for --from and --against
    if there or late_there:
        with open(REPORTS / f'{tag}-counts.json', 'w', encoding='utf-8', newline='\n') as f: json.dump(run, f, separators=(',', ':'))
    return run, took


def start_one(plan, level, seconds, tag, args):
    for old in (REPORTS / f'{tag}-counts.json', REPORTS / f'{tag}.json'):
        if old.is_file(): old.unlink()
    took = play(find_engine(args.engine), [str(GAME / 'WipeoutBuggy.uproject'), f'/Game/Maps/{level}', '-game', '-nullrhi', '-nosound', '-benchmark', '-UseFixedTimeStep', '-FPS=60',
                                           f'-SpeedTest={"+".join(plan)}', '-SpeedCount', f'-SpeedTag={tag}', f'-SpeedSeconds={seconds}'], GAME / 'Saved' / 'Logs' / f'speed-{tag}.log', args.most)
    if not (REPORTS / f'{tag}-counts.json').is_file(): fail(f'The game wrote no counts. Is this branch built, with docs/speed-check/hooks.patch applied? See {GAME / "Saved" / "Logs" / f"speed-{tag}.log"}')
    run = read(REPORTS / f'{tag}-counts.json')
    report = REPORTS / f'{tag}.json'
    run['skipped'] = {s['name']: s['skipped'] for s in read(report).get('scenes', []) if s.get('skipped')} if report.is_file() else {}
    return run, took


def over_limit(now, limits):
    return {name: bad for name, m in now.items() if 'counts' in m and name in limits['scenes']
            for bad in [[(w, m['counts'][w], limits['scenes'][name][w]) for w in WHAT + WHOLE if w in limits['scenes'][name] and w in m['counts'] and m['counts'][w] > limits['scenes'][name][w]]] if bad}


def count(args):
    limits = load_limits()
    if args.against:
        if args.accept or args.tighten: fail('--against only compares two runs. It can\'t change the limits.')
        was = highest([measured(read(f)) for f in args.against])
        limits = {'room': ROOM, 'raised': [], 'scenes': {name: {w: roomy(v, w, ROOM, name) for w, v in m['counts'].items()} for name, m in was.items() if 'counts' in m and not m['note']}}
        print(f'Comparing with {", ".join(args.against)} instead of the limits.')
    if args.source:
        runs = [read(f) for f in args.source]
        return compare(runs[0], highest([measured(r) for r in runs]), None, limits, args)
    plan = plan_for(args.only, args.scenes)
    print(f'Counting {"+".join(plan)} without pictures. A tower or weapon scene takes about a second, a new map up to a minute, a race about half a minute, a late round about 20 seconds.', flush=True)
    run, took = start(plan, args.tag, args)
    now = measured(run)
    over = over_limit(now, limits)
    if over and not args.once:
        # The same code can differ a little from run to run. What is really more is more both times.
        print(f'{len(over)} scene{"" if len(over) == 1 else "s"} over a limit. Counting {"it" if len(over) == 1 else "them"} a second time, to be sure.', flush=True)
        again, more = start(plan_for('', '+'.join(over)), args.tag + '-again', args)
        now, took = lowest(now, measured(again)), took + more
    return compare(run, now, took, limits, args)


def compare(run, now, took, limits, args):
    room = {**ROOM, **{w: r for w, r in limits.get('room', {}).items() if w in ROOM}}
    before = read(COUNTS).get('scenes', {}) if COUNTS.is_file() else {}
    bad_ones = over_limit(now, limits)
    over, new, loose, odd, fine, thin = list(bad_ones.items()), [], [], [], 0, []
    for name, m in now.items():
        if m['note']: odd.append(f'{name}: {m["note"]}')
        if 'counts' not in m: continue
        limit = limits['scenes'].get(name)
        if not limit:
            new.append(name)
            continue
        if name not in bad_ones: fine += 1
        slack = [w for w in WHAT[:4] if w in limit and w in m['counts'] and roomy(roomy(roomy(m['counts'][w], w, room, name), w, room, name), w, room, name) < limit[w]]
        # Far fewer draw orders than last time is rarely a win. More often this computer's content is older and the thing's models aren't there.
        if limit.get('draw_orders', 0) >= 20 and m['counts'].get('draw_orders', 0) * 3 < limit['draw_orders']: thin.append(name)
        if slack and name not in bad_ones: loose.append(name + ' (' + ', '.join(f'{SAY[w]} {number(m["counts"][w])} of {number(limit[w])}' for w in slack[:2]) + ')')
    skipped = run.get('skipped', {})

    where = f'{run.get("platform", "?")}, {"with" if run.get("pictures") else "without"} pictures{"" if run.get("fixed_step") else ", NOT at a fixed step, so the numbers may not repeat"}'
    print(f'\nSpeed check: {len(now)} scene{"" if len(now) == 1 else "s"} counted{f" in {took:.0f} s" if took else ""} ({where}).')
    for name in FIXED + list(LATE) + list(RACES):
        if name in now and 'counts' in now[name]:
            c = now[name]['counts']
            print(f'  {name}: {number(c["draw_orders"])} draw orders, {number(c["drawn_parts"])} parts drawn, {number(c["groups"])} groups with {number(c["instances"])} instances, '
                  f'{number(c["ticking_actors"])} actors and {number(c["ticking_parts"])} parts tick, {number(c["triangles"] / 1000)}k triangles, {number(c["picture_mb"])} MB of pictures in view')
    if over:
        print(f'\nOVER THE LIMIT ({len(over)}):')
        for name, bad in over:
            why = grew(now[name]['by_owner'], before.get(name, {}).get('by_owner'))
            print(f'  {name}: ' + ', '.join(f'{number(v)} {SAY[w]} (limit {number(l)})' for w, v, l in bad) + (f'. More than last time: {why}' if why else ''))
            for k in limits.get('known', []):
                if k.get('scene') == name and any(w == k.get('what') for w, _, _ in bad): print(f'    Known, and waiting for a decision: {SAY.get(k["what"], k["what"])}. {k.get("why", "")}')
            if any(w == 'blocking_loads' for w, _, _ in bad): print('    It waited for: ' + ', '.join(now[name].get('waited_for', [])[:12]) + '. Load these before the scene starts, or in the background.')
    if odd: print(f'\nLOOK AT THESE ({len(odd)}):\n  ' + '\n  '.join(odd))
    if new: print(f'\nNo limit yet ({len(new)}): {", ".join(new[:12])}{" ..." if len(new) > 12 else ""}. --tighten gives them one.')
    if loose: print(f'\nWell under the limit ({len(loose)}): {"; ".join(loose[:6])}{" ..." if len(loose) > 6 else ""}. If that was meant, --tighten keeps it.')
    if thin: print(f'\nUnder a third of their draw orders ({len(thin)}): {", ".join(thin[:8])}{" ..." if len(thin) > 8 else ""}. If nobody made them that light, their models are missing in this computer\'s content. '
                   'Then stand-in shapes get drawn instead, other scenes can be over for that reason alone, and --against is the comparison to trust.')
    if skipped: print(f'\nNot counted ({len(skipped)}): ' + ', '.join(f'{n} ({why})' for n, why in skipped.items()))
    print(f'\n{fine} scene{"" if fine == 1 else "s"} within the limits.')

    changed = False
    if args.accept and over:
        if len(args.accept.strip()) < 12: fail('--accept needs a real sentence: what was added, and why it is worth it.', 1)
        for name, bad in over:
            for w, v, l in bad:
                limits['scenes'][name][w] = roomy(v, w, room, name)
                limits['raised'].append({'day': datetime.date.today().isoformat(), 'scene': name, 'what': w, 'from': l, 'to': limits['scenes'][name][w], 'why': args.accept.strip()})
        print(f'Raised {sum(len(b) for _, b in over)} limit(s) in {len(over)} scene(s), with the reason. Commit {LIMITS.name} and {COUNTS.name} with the change.')
        changed, over = True, []
    if args.tighten:
        lower = 0
        for name, m in now.items():
            if 'counts' not in m or m['note']: continue
            old = limits['scenes'].get(name, {})
            fresh = {w: min(roomy(m['counts'][w], w, room, name), old.get(w, math.inf)) for w in WHAT + WHOLE if w in m['counts']}
            lower += fresh != old
            limits['scenes'][name] = fresh
        print(f'{lower} scenes have new or lower limits.')
        changed = True
    if changed:
        limits['about'], limits['room'] = ABOUT, room
        save(LIMITS, limits, 'scenes')
        snap = read(COUNTS) if COUNTS.is_file() else {}
        scenes = snap.get('scenes', {})
        for name, m in now.items():
            if 'counts' in m and not m['note']: scenes[name] = {'counts': m['counts'], 'by_owner': m['by_owner']}
        save(COUNTS, {'about': 'What the scenes needed when their limits were last set, by owner. Written by speed_check.py, never by hand. It only helps to say what grew.',
                      'from': {'commit': commit(), 'platform': run.get('platform', '?'), 'pictures': bool(run.get('pictures'))}, 'scenes': scenes}, 'scenes')
    if args.table: table(now, limits)
    if over: print('\nIf the change is worth it, run it again with --accept "what was added and why". Otherwise make it lighter.')
    return 1 if over else 0


def table(now, limits):
    """For the pull request."""
    print('\n| Scene | Draw orders | Parts drawn | Groups | Instances | Ticking | Triangles |\n|---|---:|---:|---:|---:|---:|---:|')
    for name, m in now.items():
        if 'counts' not in m: continue
        c, l = m['counts'], limits['scenes'].get(name, {})
        cell = lambda w: f'{number(c[w])}' + (f' of {number(l[w])}' if w in l else '')
        print(f'| `{name}` | {cell("draw_orders")} | {cell("drawn_parts")} | {cell("groups")} | {cell("instances")} | {number(c["ticking_actors"] + c["ticking_parts"])} | {number(c["triangles"])} |')


# ---------------------------------------------------------------- real frame times

def before_file():
    home = Path(os.environ['LOCALAPPDATA']) / 'WipeoutBuggy' if os.environ.get('LOCALAPPDATA') else Path.home() / '.wipeoutbuggy'
    return home / 'SpeedCheck' / 'before.json'


def sum_turns(turns):
    """One line per scene from several turns: the best average, because other programs only ever make a turn slower, and the middle one of the slowest 1%."""
    out = {}
    for name in turns[0]:
        rows = [t[name] for t in turns if name in t]
        avg = [r['avg_ms'] for r in rows]
        out[name] = {'avg_ms': min(avg), 'low_1_ms': statistics.median(r['low_1_ms'] for r in rows), 'spread': (max(avg) - min(avg)) / min(avg) if min(avg) > 0 else 0,
                     'low_spread': (max(r['low_1_ms'] for r in rows) - min(r['low_1_ms'] for r in rows)) / max(min(r['low_1_ms'] for r in rows), 0.01),
                     'game_ms': min(r['game_avg_ms'] for r in rows), 'draw_ms': min(r['draw_avg_ms'] for r in rows), 'gpu_ms': min(r['gpu_avg_ms'] for r in rows),
                     'draw_calls': statistics.median(r.get('draw_calls_avg', 0) for r in rows), 'turns': len(rows)}
    return out


def verdict(new, old):
    """Slower only when it's more than the turns differ among themselves: 5% on average or 10% in the slowest 1%, like Version.ps1."""
    words = []
    noise = max(new['spread'], old['spread'])
    change = new['avg_ms'] / old['avg_ms'] - 1 if old['avg_ms'] > 0 else 0
    if change > max(0.05, noise * 1.5): words.append(f'SLOWER on average by {change * 100:.0f}%')
    elif change < -max(0.05, noise * 1.5): words.append(f'faster on average by {-change * 100:.0f}%')
    low_noise = max(new['low_spread'], old['low_spread'])
    low = new['low_1_ms'] / old['low_1_ms'] - 1 if old['low_1_ms'] > 0 else 0
    if low > max(0.10, low_noise * 1.5): words.append(f'SLOWER in the slowest 1% by {low * 100:.0f}%')
    elif low < -max(0.10, low_noise * 1.5): words.append(f'faster in the slowest 1% by {-low * 100:.0f}%')
    calls = new['draw_calls'] - old['draw_calls']
    if old['draw_calls'] > 0 and calls > max(15, old['draw_calls'] * 0.03): words.append(f'MORE draw calls: {old["draw_calls"]:.0f} to {new["draw_calls"]:.0f}')
    return ', '.join(words) or 'no difference'


def timing(args):
    scenes = (args.scenes or '+'.join(['crowd_700', 'merged_crowd', 'redwater_wave'])).replace(',', '+')
    show = ['-RenderOffscreen', '-windowed'] if args.offscreen else ['-fullscreen']
    options = ['/Game/Maps/Redwater'] + ([] if args.exe else ['-game']) + show + ['-ResX=1920', '-ResY=1080', '-nosound', f'-SpeedTest={scenes}', f'-SpeedSeconds={args.seconds}',
                                                                                    '-ExecCmds=t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100']
    if args.exe:
        program, reports = Path(args.exe).resolve(), Path(args.exe).resolve().parent / 'WipeoutBuggy' / 'Saved' / 'SpeedTests'
    else:
        program, reports, options = find_engine(args.engine), REPORTS, [str(GAME / 'WipeoutBuggy.uproject')] + options
    how = f'{"packaged" if args.exe else "editor"}, {"offscreen" if args.offscreen else "fullscreen"}, {args.seconds} s'
    print(f'Measuring {scenes}, {args.turns} turns of about {len(scenes.split("+")) * (args.seconds + 5) + 40} s each ({how}). Close other programs first: they make it slower and uneven.', flush=True)
    turns = []
    for turn in range(args.turns):
        tag = f'check-{turn + 1}'
        if (reports / f'{tag}.json').is_file(): (reports / f'{tag}.json').unlink()
        play(program, options + [f'-SpeedTag={tag}'], GAME / 'Saved' / 'Logs' / f'speed-{tag}.log', args.most)
        if not (reports / f'{tag}.json').is_file(): fail(f'Turn {turn + 1} wrote no report. See {GAME / "Saved" / "Logs" / f"speed-{tag}.log"}')
        turns.append({s['name']: s for s in read(reports / f'{tag}.json')['scenes'] if not s.get('skipped')})
        print(f'  turn {turn + 1}: ' + ', '.join(f'{n} {1000 / s["avg_ms"]:.0f} fps' for n, s in turns[-1].items() if s['avg_ms'] > 0), flush=True)
    return judge(sum_turns(turns), how, args.save)


def judge(new, how, keep):
    file = before_file()
    saved = read(file) if file.is_file() else {}
    old = saved.get(how, {}).get('scenes', {})
    print(f'\n{"Scene":<16}{"fps":>7}{"slowest 1%":>12}{"game":>8}{"drawing":>9}{"card":>7}{"draw calls":>12}   compared with {saved.get(how, {}).get("when", "nothing yet")}')
    worse = False
    for name, n in new.items():
        said = verdict(n, old[name]) if name in old else 'nothing to compare with'
        worse |= 'SLOWER' in said
        print(f'{name:<16}{1000 / n["avg_ms"]:>7.0f}{1000 / n["low_1_ms"]:>9.0f} fps{n["game_ms"]:>6.1f}ms{n["draw_ms"]:>7.1f}ms{n["gpu_ms"]:>5.1f}ms{n["draw_calls"]:>12.0f}   {said}')
    far = [f'{name} {1000 / n["low_1_ms"]:.0f}' for name, n in new.items() if n['low_1_ms'] > GOAL_MS]
    print(f'The goal is 144 fps in the slowest 1%. {"Every scene is there." if not far else "Not there yet: " + ", ".join(far) + "."}')
    if worse: print('SLOWER than before. Close other programs and run it again before you believe it. If it stays, find out what the change costs before it is merged.')
    if keep or not old:
        saved[how] = {'when': f'{datetime.datetime.now():%d %B, %H:%M} at {commit()}', 'scenes': new}
        file.parent.mkdir(parents=True, exist_ok=True)
        with open(file, 'w', encoding='utf-8') as f: json.dump(saved, f, indent=1)
        print(f'Saved as the numbers to compare with ({file}).')
    return 1 if worse else 0


# ---------------------------------------------------------------- without Unreal

CODE = {'an actor that can tick': re.compile(r'PrimaryActorTick\.bCanEverTick\s*=\s*true'), 'a part that can tick': re.compile(r'PrimaryComponentTick\.bCanEverTick\s*=\s*true'),
        'a place that makes a part': re.compile(r'(?:NewObject|CreateDefaultSubobject)<U\w*Component>'), 'a place that spawns an actor': re.compile(r'SpawnActor(?:Deferred)?<')}


def git(*what):
    return subprocess.run(['git', '-c', 'safe.directory=*'] + list(what), cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace')


def lint(args):
    base = args.base or (f'origin/{os.environ["GITHUB_BASE_REF"]}' if os.environ.get('GITHUB_BASE_REF') else 'origin/next')
    hosted, bad = bool(os.environ.get('GITHUB_ACTIONS')), []
    if not LIMITS.is_file(): fail(f'{LIMITS} is missing.', 1)
    limits = read(LIMITS)
    for name, row in limits['scenes'].items():
        for w, v in row.items():
            if w not in WHAT + WHOLE or not isinstance(v, (int, float)): bad.append(f'{name}: {w} is not a count this tool knows')
    for k in limits.get('known', []):
        if k.get('scene') not in limits['scenes'] or k.get('what') not in WHAT + WHOLE or len(k.get('why', '').strip()) < 12: bad.append(f'known: {k.get("scene")}, {k.get("what")} needs a scene and a count this tool knows, and a real sentence on why')
    counts = read(COUNTS).get('scenes', {}) if COUNTS.is_file() else {}
    for name, snap in counts.items():
        for w, v in snap['counts'].items():
            if v > limits['scenes'].get(name, {}).get(w, math.inf): bad.append(f'{name}: the last measurement has {number(v)} {SAY[w]}, and the limit is {number(limits["scenes"][name][w])}')
    old = git('show', f'{base}:{LIMITS.relative_to(REPO).as_posix()}')
    if old.returncode: print(f'{base} has no limits yet, so nothing was raised.')
    else:
        was = json.loads(old.stdout)
        said = [r for r in limits.get('raised', []) if r not in was.get('raised', [])]
        for name, row in limits['scenes'].items():
            for w, v in row.items():
                before = was['scenes'].get(name, {}).get(w)
                if before is None or v <= before: continue
                if not any(r['scene'] == name and r['what'] == w and r['to'] == v and len(r.get('why', '').strip()) >= 12 for r in said):
                    bad.append(f'{name}: the limit for {SAY.get(w, w)} went from {number(before)} to {number(v)} without a reason. Use count --accept "why" instead of changing the file')
        for name in was['scenes']:
            if name not in limits['scenes']:
                text = f'{name} had limits and has none now. If the scene is gone, say so in the pull request.'
                print(f'::warning::{text}' if hosted else f'Note: {text}')
        if said: print('Limits raised by this change:\n' + '\n'.join(f'  {r["scene"]}: {SAY.get(r["what"], r["what"])} {number(r["from"])} to {number(r["to"])}, because: {r["why"]}' for r in said))

    # What the change adds to the code. It only tells, because one more of these can be right.
    changed = [f for f in git('diff', '--name-only', f'{base}...HEAD', '--', 'Game/Source').stdout.split() if f.endswith(('.cpp', '.h', '.inl'))]
    for file in changed:
        new = (REPO / file).read_text(encoding='utf-8', errors='replace') if (REPO / file).is_file() else ''
        was = git('show', f'{base}:{file}')
        was = was.stdout if not was.returncode else ''
        for what, find in CODE.items():
            more = len(find.findall(new)) - len(find.findall(was))
            if more > 0:
                line = next((i + 1 for i, text in enumerate(new.splitlines()) if find.search(text)), 1)
                text = f'{file} adds {what}{f", {more} times" if more > 1 else ""}. Fine if it is needed, and the count in the scenes shows what it costs.'
                print(f'::notice file={file},line={line}::{text}' if hosted else f'Note: {text}')
    if changed and not any(f.endswith(('speed-limits.json', 'speed-counts.json')) for f in git('diff', '--name-only', f'{base}...HEAD').stdout.split()):
        text = 'This change touches the game\'s code. Counting needs Unreal, so it can\'t run here: run "python Game/Tools/speed_check.py count" where Unreal is, and say in the pull request what it said.'
        print(f'::notice::{text}' if hosted else f'Note: {text}')
    for text in bad: print(f'::error::{text}' if hosted else f'WRONG: {text}')
    print(f'{len(limits["scenes"])} scenes have limits. ' + ('Nothing is wrong with them.' if not bad else f'Wrong: {len(bad)}.'))
    return 1 if bad else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='do', required=True)
    c = sub.add_parser('count')
    c.add_argument('--only', default=''); c.add_argument('--scenes', default=''); c.add_argument('--from', dest='source', nargs='+'); c.add_argument('--once', action='store_true'); c.add_argument('--against', nargs='+'); c.add_argument('--accept', default='')
    c.add_argument('--tighten', action='store_true'); c.add_argument('--table', action='store_true'); c.add_argument('--engine'); c.add_argument('--tag', default='count')
    c.add_argument('--seconds', type=int, default=5); c.add_argument('--lap', type=int, default=150); c.add_argument('--late', type=int, default=30); c.add_argument('--most', type=int, default=3000)
    t = sub.add_parser('time')
    t.add_argument('--turns', type=int, default=3); t.add_argument('--seconds', type=int, default=20); t.add_argument('--scenes', default=''); t.add_argument('--offscreen', action='store_true')
    t.add_argument('--exe'); t.add_argument('--engine'); t.add_argument('--save', action='store_true'); t.add_argument('--most', type=int, default=900)
    l = sub.add_parser('lint')
    l.add_argument('--base', default='')
    args = p.parse_args()
    sys.exit({'count': count, 'time': timing, 'lint': lint}[args.do](args))


if __name__ == '__main__':
    main()
