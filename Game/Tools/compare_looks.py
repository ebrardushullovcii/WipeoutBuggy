#!/usr/bin/env python3
"""Films the same short drive with two or three looks and joins them into one comparison video, with each look's frame rate.

Compare-Looks.ps1 calls this on Windows. It also runs by itself on the Mac and on Linux:

  python compare_looks.py --scenes map_coast --looks "Ultra; Fast"

Every look takes two starts of the game, one after the other: one that films with a fixed time step, so each look
gets exactly the same drive, and one at real speed without filming, which measures the frame rate.
docs/compare-looks.md says what a look can be made of.
"""
import argparse
import glob
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
REPO = os.path.dirname(GAME)
WINDOWS = os.name == 'nt'

# The speed test's scenes that make sense as films, and the level each one opens. Other names of -SpeedTest= work too.
MAPS = {'map_coast': 'Coast', 'map_redwater': 'Redwater', 'map_dam': 'Dam', 'map_ship': 'Ship', 'map_corn': 'Corn',
        'map_airport': 'Airport', 'map_ski': 'Ski', 'map_moon': 'Moon'}
RACES = {'race_saltrush': 'SaltRush', 'race_pipedream': 'PipeDream', 'race_downthedrain': 'DownTheDrain',
         'race_abandonship': 'AbandonShip', 'race_shortcut': 'ShortCut', 'race_finalboardingcall': 'FinalBoardingCall',
         'race_blackrun': 'BlackRun'}
FIGHTS = {'merged_crowd': 'Coast', 'crowd_700': 'Redwater'}
OTHERS = {'coast_wave': 'Coast', 'towers_35': 'Coast', 'redwater_wave': 'Redwater', 'dam_wave': 'Dam', 'crowd_400': 'Redwater',
          'crowd_1000': 'Redwater', 'crowd_1500': 'Redwater', 'merged_14': 'Redwater', 'light_shows': 'Coast', 'quiet': 'Coast',
          'endgame': 'Dam', 'endgame_redwater': 'Redwater'}
GROUPS = {'maps': list(MAPS), 'races': list(RACES), 'fights': list(FIGHTS), 'everything': list(MAPS) + list(RACES) + list(FIGHTS)}
LEVELS = {**MAPS, **RACES, **FIGHTS, **OTHERS}

# Picture quality as in Settings > Picture. Fast is High with Fast mode on top, as the settings screen does it.
QUALITY = {'low': 0, 'medium': 1, 'high': 2, 'ultra': 3, 'fast': 2}
QUALITY_GROUPS = ['ViewDistance', 'AntiAliasing', 'Shadow', 'GlobalIllumination', 'Reflection', 'PostProcess', 'Texture',
                  'Effects', 'Foliage', 'Shading', 'Landscape']

META = re.compile(r'SpeedTestMeta: .*?viewport=(\d+)x(\d+) .*?r\.ScreenPercentage=(-?[\d.]+)')
RESULT = re.compile(r'SpeedTest (\S+): (\d+) frames in ([\d.]+) s \| avg ([\d.]+) fps \(([\d.]+) ms\) \| 1% ([\d.]+) fps(?:.*?\| gpu ([\d.]+)/[\d.]+/[\d.]+)?')
running = []  # the games this script started and hasn't seen end yet


class Problem(Exception):
    """Something the person at the keyboard can fix. Printed without a traceback."""


def slug(text):
    return re.sub(r'[^A-Za-z0-9]+', '-', text).strip('-').lower() or 'look'


# ---------------------------------------------------------------- what a look is

class Look:
    def __init__(self, label):
        self.label = label
        self.slug = slug(label)
        self.quality = None      # 0 to 3, or None for the base
        self.switches = {}       # speed switch -> choice, as in -SpeedOn=
        self.console = {}        # console setting -> value
        self.tables = {}         # 'rules' or 'race_rules' -> {row: value}
        self.f1 = {}             # key of an F1 line -> value
        self.film = self.fps = self.note = None
        self.real = {}           # scene -> the real screenshot of the film's middle picture
        self.render = None       # (percent, width, height) the game rendered at, if its log says so

    def changes_play(self):
        return bool(self.tables)


def parse_looks(text, base):
    looks = []
    for part in text.split(';'):
        part = part.strip()
        if not part:
            continue
        # "Label: settings". A colon inside a setting's value doesn't count as the label's.
        label, sep, settings = part.partition(':')
        if not sep or '=' in label or ',' in label:
            label, settings = part, part
        look = Look(label.strip())
        items = [s.strip() for s in settings.split(',') if s.strip()]
        if not any(item.lower() in QUALITY or item.lower() == 'asis' for item in items) and base.lower() != 'asis':
            items.insert(0, base)
        for item in items:
            name, eq, value = (s.strip() for s in item.partition('='))
            low = name.lower()
            if not eq and low in QUALITY:
                look.quality = QUALITY[low]
                if low == 'fast':
                    look.switches.setdefault('FastMode', 1)
            elif not eq and low == 'asis':
                look.quality = None
            elif low.startswith(('rules.', 'race_rules.')):
                if not eq:
                    raise Problem(f'"{item}" needs a value, like rules.TankHealth=900')
                table, row = name.split('.', 1)
                look.tables.setdefault(table.lower(), {})[row] = value
            elif low.startswith('f1.'):
                if not eq:
                    raise Problem(f'"{item}" needs a value, like f1.SpeedSeconds=10')
                look.f1[name[3:]] = float(value)
            elif '.' in name:
                if not eq:
                    raise Problem(f'"{item}" needs a value, like r.BloomQuality=0')
                look.console[name] = value
            else:
                # A speed switch by the name it has in -SpeedCompare= and -SpeedOn=. Without a number it's choice 1, the first one that isn't "as the game comes".
                look.switches[name] = int(value) if eq else 1
        looks.append(look)
    if not 1 <= len(looks) <= 4:
        raise Problem('Give one to four looks, divided by ";". Two or three compare best.')
    slugs = [look.slug for look in looks]
    if len(set(slugs)) != len(slugs):
        raise Problem('Two looks have the same name. Give them labels: "A: Fast; B: Fast, r.BloomQuality=0"')
    return looks


def look_arguments(look, work, data_from):
    """The game's arguments that make this look, and the console commands for -ExecCmds=."""
    args, commands = [], []
    if look.quality is not None:
        commands += [f'sg.{group}Quality {look.quality}' for group in QUALITY_GROUPS] + ['sg.ResolutionQuality 100']
        has_sp = any(k.lower() == 'r.screenpercentage' for k in look.console)
        # Keep 100% explicit unless a FastMode scale preset (2=85%, 3=75%, 4=Bolder 75%) or explicit r.ScreenPercentage owns it.
        if not has_sp and look.switches.get('FastMode', 0) <= 1:
            commands.append('r.ScreenPercentage 100')
    commands += [f'{name} {value}' for name, value in look.console.items()]
    if look.switches:
        args.append('-SpeedOn=' + '+'.join(f'{key}={choice}' for key, choice in look.switches.items()))
    if look.tables:
        if not data_from or not os.path.isfile(os.path.join(data_from, 'rules.csv')):
            raise Problem(f'Look "{look.label}" changes a table, but the game\'s data folder was not found. Give it with --data.')
        folder = os.path.join(work, f'data-{look.slug}')
        if os.path.isdir(folder):
            shutil.rmtree(folder)
        shutil.copytree(data_from, folder)
        for table, rows in look.tables.items():
            change_table(os.path.join(folder, table + '.csv'), rows)
        args.append(f'-DataDir={folder}')
    if look.f1:
        file = os.path.join(work, f'tune-{look.slug}.json')
        with open(file, 'w', encoding='utf-8') as out:
            json.dump({'other': {key: {'value': value} for key, value in look.f1.items()}}, out)
        args.append(f'-TuneFile={file}')
    return args, commands


def change_table(file, rows):
    """Sets the second column of the named rows, as in data/rules.csv: Name,Value,Unit,What."""
    if not os.path.isfile(file):
        raise Problem(f'There is no table {os.path.basename(file)}')
    with open(file, encoding='utf-8-sig', newline='') as f:
        lines = f.read().split('\n')
    left = dict(rows)
    for i, line in enumerate(lines):
        cells = line.split(',', 2)
        if len(cells) >= 2 and cells[0] in left:
            cells[1] = str(left.pop(cells[0]))
            lines[i] = ','.join(cells)
    if left:
        raise Problem(f'{os.path.basename(file)} has no row called {", ".join(left)}')
    with open(file, 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(lines))


# ---------------------------------------------------------------- starting and stopping the game

def game_command(opts):
    """What starts the game, before its own arguments."""
    front = shlex.split(opts.launcher) if opts.launcher else []
    if opts.exe:
        if not os.path.isfile(opts.exe):
            raise Problem(f'There is no game at {opts.exe}')
        return front + [opts.exe], False
    engine = opts.engine or os.environ.get('UE_ROOT') or ''
    names = [('Win64', 'UnrealEditor-Cmd.exe')] if WINDOWS else [('Mac', 'UnrealEditor-Cmd'), ('Linux', 'UnrealEditor-Cmd')]
    for folder, name in names:
        editor = os.path.join(engine, 'Engine', 'Binaries', folder, name)
        if engine and os.path.isfile(editor):
            return front + [editor, os.path.join(GAME, 'WipeoutBuggy.uproject')], True
    raise Problem('Unreal Engine 5.9 not found. Give its folder with --engine or in UE_ROOT, or a packaged game with --exe.')


def windows_line(command):
    """One command line in Unreal's own way: -Key="a value with spaces". Unreal reads a quoted value, not a quoted argument."""
    parts = []
    for arg in command:
        key, eq, value = arg.partition('=')
        if ' ' not in arg and '"' not in arg:
            parts.append(arg)
        elif arg.startswith('-') and eq and ' ' not in key:
            parts.append(f'{key}="{value}"')
        else:
            parts.append(f'"{arg}"')
    return ' '.join(parts)


def kill(process):
    """Ends a game this script started, with everything it started itself, such as its ffmpeg."""
    if process.poll() is not None:
        return
    try:
        if WINDOWS:
            subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            os.killpg(process.pid, signal.SIGKILL)  # Unreal without a graphics card ignores a polite request
    except (OSError, ProcessLookupError):
        pass
    try:
        process.wait(20)
    except subprocess.TimeoutExpired:
        print(f'  Process {process.pid} did not end. Close it by hand.', file=sys.stderr)


def run_game(command, console, seconds, what):
    """One start of the game, until it closes by itself. It never outlives this script."""
    with open(console, 'wb') as out:
        if WINDOWS:
            process = subprocess.Popen(windows_line(command), stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                       creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
        else:
            process = subprocess.Popen(command, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    running.append(process)
    began = time.time()
    try:
        try:
            process.wait(seconds)
        except subprocess.TimeoutExpired:
            kill(process)
            raise Problem(f'{what} was still running after {seconds:.0f} seconds and was stopped. Its log: {console}')
    finally:
        kill(process)
        running.remove(process)
    return time.time() - began


def others_running():
    """Names of Unreal or the game running already, from whoever started them."""
    try:
        if WINDOWS:
            text = subprocess.run(['tasklist', '/FO', 'CSV', '/NH'], capture_output=True, text=True, timeout=30).stdout
            names = [line.split('","')[0].strip('"') for line in text.splitlines() if line]
        else:
            names = subprocess.run(['ps', '-A', '-o', 'comm='], capture_output=True, text=True, timeout=30).stdout.split('\n')
    except (OSError, subprocess.SubprocessError):
        return []
    return sorted({n for n in (os.path.basename(x.strip()) for x in names) if n.startswith(('UnrealEditor', 'WipeoutBuggy'))})


def free_memory_gb():
    try:
        if WINDOWS:
            import ctypes

            class Status(ctypes.Structure):
                _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('total', 'free', 'total_page', 'free_page', 'total_virtual', 'free_virtual', 'extended')]
            status = Status()
            status.length = ctypes.sizeof(Status)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
            return status.free / 2 ** 30
        with open('/proc/meminfo') as f:
            for line in f:
                if line.startswith('MemAvailable:'):
                    return int(line.split()[1]) / 2 ** 20
    except (OSError, AttributeError, ValueError):
        pass
    return None


# ---------------------------------------------------------------- the two passes of one look

def read_log(file):
    try:
        with open(file, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return ''


def why_it_failed(log):
    lines = log.splitlines()
    for i, line in enumerate(lines):
        if re.search(r'Fatal error|Unhandled Exception|Assertion failed', line):
            return ' / '.join(x.strip() for x in lines[i:i + 3])
    return ''


def film_pass(look, opts, front, is_editor, scenes, look_args, commands, work):
    """Films every scene with this look. Gives back {scene: file}."""
    for old in os.listdir(work):
        if old.startswith(f'{look.slug}.raw') or old.startswith(f'{look.slug}.raw-'):
            os.remove(os.path.join(work, old))
    clip = os.path.join(work, f'{look.slug}.raw.mp4')
    log = os.path.join(work, f'{look.slug}-film.log')
    width, height = opts.size
    args = base_arguments(opts, is_editor, scenes, width, height) + [
        '-benchmark', '-UseFixedTimeStep', f'-FPS={opts.fps}', f'-SpeedSeconds={opts.seconds:g}', f'-SpeedTag=looks-{look.slug}-film',
        f'-SpeedVideo={clip}', f'-FFmpeg={opts.ffmpeg}', f'-FilmCrf={opts.crf}', f'-FilmStill={still_frame(opts)}', f'-abslog={log}'] + look_args
    if opts.crf == 0:
        args.append('-FilmColour=full')   # the raw film keeps everything, so only the finished video costs any sharpness
    if commands:
        args.append('-ExecCmds=' + ', '.join(commands))
    command = front + args
    if opts.dry_run:
        print('  film:', windows_line(command) if WINDOWS else shlex.join(command))
        return {}
    took = run_game(command, os.path.join(work, f'{look.slug}-film.out.txt'), opts.timeout, f'Filming "{look.label}"')
    text = read_log(log)
    crash = why_it_failed(text)
    if crash:
        raise Problem(f'The game crashed while filming "{look.label}": {crash} Its log: {log}')
    finished = {m.group(1) for m in RESULT.finditer(text)}
    clips = {}
    for scene in scenes:
        file = clip if len(scenes) == 1 else os.path.join(work, f'{look.slug}.raw-{scene}.mp4')
        # Only a scene the game played to its end counts: a film that broke off is shorter than the others.
        if scene in finished and os.path.isfile(file) and os.path.getsize(file) > 1000:
            clips[scene] = file
    if not clips:
        raise Problem(f'Filming "{look.label}" made no video. Its log: {log}')
    for scene, file in clips.items():
        check_film(opts, look, scene, file)
        real = os.path.splitext(file)[0] + '.still.bmp'
        if os.path.isfile(real):
            look.real[scene] = real
    meta = META.search(text)
    if meta and float(meta.group(3)) > 0:
        percent = float(meta.group(3))
        look.render = (percent, round(int(meta.group(1)) * percent / 100), round(int(meta.group(2)) * percent / 100))
        if abs(percent - 100) > 0.5:
            print(f'  this look renders at {percent:.0f}% of the size ({look.render[1]}x{look.render[2]}) and the game scales that up. It belongs to the look.')
    print(f'  filmed {len(clips)} of {len(scenes)} in {took:.0f} s')
    return clips


def still_frame(opts):
    """The film's middle picture, which the game also saves as it is."""
    return int(opts.seconds * opts.fps / 2)


def check_film(opts, look, scene, file):
    """A film that isn't at the asked size or rate would be scaled somewhere on the way, and a comparison of sharpness is worth nothing then."""
    width, height, _, rate, frames = clip_facts(opts, file)
    if (width, height) != tuple(opts.size):
        raise Problem(f'The game filmed "{look.label}" in {scene} at {width}x{height}, not at {opts.size[0]}x{opts.size[1]}. '
                      f'Its window didn\'t get the full size: is the screen smaller than that, or scaled by Windows? Film at a --size the screen holds.')
    if rate and abs(rate - opts.fps) > 0.01:
        raise Problem(f'The film of "{look.label}" in {scene} has {rate:g} pictures a second, not {opts.fps}. The fixed time step didn\'t take.')
    wanted = round(opts.seconds * opts.fps)
    if frames and abs(frames - wanted) > 2:
        print(f'  note: the film of {scene} has {frames} pictures, {wanted} were expected')


def fps_pass(look, opts, front, is_editor, scenes, look_args, commands, work):
    """The same scenes at real speed, without filming. Gives back {scene: (fps, slowest 1%)}."""
    log = os.path.join(work, f'{look.slug}-fps.log')
    width, height = opts.size
    args = base_arguments(opts, is_editor, scenes, width, height) + [
        f'-SpeedSeconds={opts.fps_seconds:g}', f'-SpeedTag=looks-{look.slug}-fps', f'-abslog={log}'] + look_args
    args.append('-ExecCmds=' + ', '.join(['t.MaxFPS 0', 'r.VSync 0'] + commands))
    command = front + args
    if opts.dry_run:
        print('  fps: ', windows_line(command) if WINDOWS else shlex.join(command))
        return {}
    took = run_game(command, os.path.join(work, f'{look.slug}-fps.out.txt'), opts.timeout, f'Measuring "{look.label}"')
    text = read_log(log)
    found = {}
    for m in RESULT.finditer(text):
        gpu = float(m.group(7)) if m.group(7) else None
        found[m.group(1)] = (float(m.group(4)), float(m.group(6)), gpu)
    if not found:
        raise Problem(f'Measuring "{look.label}" gave no frame rate. {why_it_failed(text)} Its log: {log}')
    parts = []
    for s in scenes:
        if s in found:
            fps, low, gpu = found[s]
            parts.append(f'{s} {fps:.0f} fps (1% {low:.0f}' + (f', GPU {gpu:.1f} ms)' if gpu is not None else ')'))
    print(f'  measured in {took:.0f} s: ' + ', '.join(parts))
    return found


def base_arguments(opts, is_editor, scenes, width, height):
    args = []
    level = LEVELS.get(scenes[0])
    if level:
        args.append(f'/Game/Maps/{level}')  # starts on the first scene's level, which saves loading another one first
    if is_editor:
        args.append('-game')
    args += ['-unattended', '-nosplash', '-nosound', '-RenderOffscreen', '-windowed', '-ForceRes', f'-ResX={width}', f'-ResY={height}', '-Seed=1', '-FixedSeed',
             '-SpeedTest=' + '+'.join(scenes), f'-SpeedCam={opts.camera}']
    return args + (shlex.split(opts.extra) if opts.extra else [])


# ---------------------------------------------------------------- joining the films

def ffmpeg_run(opts, args, cwd, what):
    done = subprocess.run([opts.ffmpeg, '-y', '-hide_banner', '-loglevel', 'error'] + args, cwd=cwd, capture_output=True, text=True)
    if done.returncode:
        raise Problem(f'ffmpeg could not {what}: {done.stderr.strip()[-600:]}')


def clip_facts(opts, file):
    """Width, height, seconds, pictures a second and number of pictures of a film, read from what ffmpeg says about it."""
    text = subprocess.run([opts.ffmpeg, '-hide_banner', '-i', file], capture_output=True, text=True).stderr
    video = re.search(r'Video:.*', text)
    size = re.search(r'\b(\d{2,5})x(\d{2,5})\b', video.group(0)) if video else None
    length = re.search(r'Duration: (\d+):(\d+):([\d.]+)', text)
    if not size or not length:
        raise Problem(f'{file} is not a film ffmpeg can read')
    seconds = int(length.group(1)) * 3600 + int(length.group(2)) * 60 + float(length.group(3))
    found = re.search(r'([\d.]+) fps', video.group(0))
    rate = float(found.group(1)) if found else 0.0
    return int(size.group(1)), int(size.group(2)), seconds, rate, round(seconds * rate)


def film_codec(opts):
    """Close to lossless, because these films are there to judge sharpness. A fast fight with grass, water and a crowd falls apart at the usual
    settings, and looked like 720p. So: the processor's slow preset, no ceiling on the bitrate. About 40 to 80 Mbit/s for a wild scene, which every player shows."""
    return ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(opts.final_crf), '-threads', '4', '-pix_fmt', 'yuv444p' if opts.colour == 'full' else 'yuv420p',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']  # as the game's films say it, so players don't guess


def find_font(opts):
    places = [opts.font, os.path.join(REPO, 'art', 'screens', 'fonts', 'BarlowSemiCondensed-Bold.ttf'),
              r'C:\Windows\Fonts\segoeuib.ttf', r'C:\Windows\Fonts\arialbd.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
              '/Library/Fonts/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']
    return next((p for p in places if p and os.path.isfile(p)), None)


def find_ffmpeg(given):
    """Finds ffmpeg on PATH or in standard Windows install folders, normalized for Windows cmd/_wpopen."""
    found = shutil.which(given)
    if not found and WINDOWS and os.path.isfile(given):
        found = given
    if not found and WINDOWS and given.lower() in ('ffmpeg', 'ffmpeg.exe'):
        patterns = []
        local = os.environ.get('LOCALAPPDATA')
        if local:
            patterns.append(os.path.join(local, 'Microsoft', 'WinGet', 'Packages', '*FFmpeg*', '*', 'bin', 'ffmpeg.exe'))
            patterns.append(os.path.join(local, 'Microsoft', 'WinGet', 'Links', 'ffmpeg.exe'))
        for pf in (os.environ.get('ProgramFiles'), os.environ.get('ProgramFiles(x86)')):
            if pf:
                patterns.append(os.path.join(pf, '*ffmpeg*', 'bin', 'ffmpeg.exe'))
        for pat in patterns:
            matches = sorted(glob.glob(pat), reverse=True)
            if matches and os.path.isfile(matches[0]):
                found = matches[0]
                break
    if found and WINDOWS:
        return os.path.normpath(found)
    return found


def label_text(look, scene, first):
    """What stands on a look's part of the picture: its name, and its frame rate (+ GPU ms) if measured."""
    lines = [look.label]
    if look.render and abs(look.render[0] - 100) > 0.5:
        lines[0] += f'  (renders at {look.render[0]:.0f}%: {look.render[1]}x{look.render[2]})'
    if look.fps and scene in look.fps:
        fps, low, gpu = look.fps[scene]
        if gpu is not None:
            line = f'{fps:.0f} fps, 1% {low:.0f} | GPU {gpu:.1f} ms'
        else:
            line = f'{fps:.0f} fps, slowest 1%: {low:.0f}'
        if first is not look and first.fps and scene in first.fps and first.fps[scene][0] > 0:
            change = (fps / first.fps[scene][0] - 1) * 100
            line += f' ({change:+.0f}%)'
        lines.append(line)
    return '\n'.join(lines)


def join(opts, scene, looks, work, out, font, codec):
    """One video of a scene: the parts named in --layout, one after the other."""
    count = len(looks)
    width, height, seconds = clip_facts(opts, looks[0].film[scene])[:3]
    frames = [clip_facts(opts, look.film[scene])[4] for look in looks]
    where = {}   # look number -> (first picture, x, y, width, height) of a part of the video that shows it unscaled
    start = 0
    layouts = opts.layout if count > 1 else ['turns']
    uses = len(layouts)
    # Texts and the font lie next to the films and are named without their folder: a filter then needs no escaping, on any system.
    if font:
        shutil.copyfile(font, os.path.join(work, 'label.ttf'))
    texts = []
    for i, look in enumerate(looks):
        txt = label_text(look, scene, looks[0])
        texts.append(txt)
        with open(os.path.join(work, f'label{i}.txt'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(txt)

    def label(i, part_width):
        if not font:
            return 'null'
        longest = max((len(line) for line in texts[i].splitlines()), default=12)
        size = max(14, int(min(height / 27, part_width / max(22.0, longest * 0.68))))
        edge = max(8, size // 2)
        return (f'drawtext=fontfile=label.ttf:textfile=label{i}.txt:expansion=none:fontsize={size}:fontcolor=white:line_spacing={size // 5}'
                f':x={edge * 2}:y={edge * 2}:box=1:boxcolor=black@0.6:boxborderw={edge}')

    chains, parts = [], []
    for i in range(count):
        chains.append(f'[{i}:v]setpts=PTS-STARTPTS,setsar=1,split={uses}' + ''.join(f'[in{i}x{k}]' for k in range(uses)))
    for k, name in enumerate(layouts):
        if name == 'split':
            # Every look shows its own strip of the same picture, so nothing is scaled down.
            strip = width // count // 2 * 2
            for i in range(count):
                w = strip if i < count - 1 else width - strip * (count - 1)
                chains.append(f'[in{i}x{k}]crop={w}:{height}:{strip * i}:0,{label(i, w)}[s{k}_{i}]')
            lines = ','.join(f'drawbox=x={strip * i - 1}:y=0:w=3:h={height}:color=white@0.9:t=fill' for i in range(1, count))
            chains.append(''.join(f'[s{k}_{i}]' for i in range(count)) + f'hstack=inputs={count}:shortest=1,{lines}[p{k}]')
            parts.append(f'[p{k}]')
            for i in range(count):
                where.setdefault(i, (start, strip * i, 0, strip if i < count - 1 else width - strip * (count - 1), height))
            start += min(frames)
        elif name == 'side':
            # Whole pictures next to each other, smaller. Good for the overall impression, not for details.
            w = width // count // 2 * 2
            h = int(height * w / width) // 2 * 2
            for i in range(count):
                chains.append(f'[in{i}x{k}]scale={w}:{h}:flags=lanczos,setsar=1,{label(i, w)}[s{k}_{i}]')
            chains.append(''.join(f'[s{k}_{i}]' for i in range(count)) + f'hstack=inputs={count}:shortest=1,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,setsar=1[p{k}]')
            parts.append(f'[p{k}]')
            start += min(frames)
        else:
            # One after the other at full size.
            for i in range(count):
                chains.append(f'[in{i}x{k}]{label(i, width)}[s{k}_{i}]')
                parts.append(f'[s{k}_{i}]')
                where[i] = (start, 0, 0, width, height)   # the whole picture beats a strip
                start += frames[i]
    chains.append(''.join(parts) + f'concat=n={len(parts)}:v=1:a=0[out]')

    target = os.path.join(out, f'{scene}.mp4')
    inputs = []
    for look in looks:
        inputs += ['-i', os.path.relpath(look.film[scene], work)]
    ffmpeg_run(opts, inputs + ['-filter_complex', ';'.join(chains), '-map', '[out]'] + codec + ['-movflags', '+faststart', '-an', os.path.abspath(target)], work, f'join {scene}')
    still = os.path.join(out, f'{scene}.jpg')
    ffmpeg_run(opts, ['-ss', f'{seconds / 2:.2f}', '-i', os.path.abspath(target), '-frames:v', '1', '-q:v', '3', os.path.abspath(still)], work, f'take a picture of {scene}')
    singles = []
    for i, look in enumerate(looks):
        # Each look alone, whole and at full size, made from the raw film in one step like the video above.
        single = os.path.join(out, f'{scene}-{look.slug}.mp4')
        ffmpeg_run(opts, ['-i', os.path.relpath(look.film[scene], work), '-vf', f'setsar=1,{label(i, width)}'] + codec + ['-movflags', '+faststart', '-an', os.path.abspath(single)], work, f'finish {scene} for {look.label}')
        singles.append(single)
    return target, still, singles, where


def against_real(opts, scene, looks, where, work, out, font):
    """Holds the finished video against the real screenshots the game saved of the same moment. Gives back each look's real picture
    and how close the video comes to it, and writes <scene>-check.png: a piece of each at full size, the real picture left, the video right."""
    target = os.path.abspath(os.path.join(out, f'{scene}.mp4'))
    pictures, close, rows, inputs = [], [], [], []
    for i, look in enumerate(looks):
        real = look.real.get(scene)
        if not real:
            pictures.append(None)
            close.append(None)
            continue
        picture = os.path.join(out, f'{scene}-{look.slug}.png')
        ffmpeg_run(opts, ['-i', os.path.abspath(real), '-frames:v', '1', '-update', '1', os.path.abspath(picture)], work, 'save the real picture')
        pictures.append(picture)
        if i not in where:
            close.append(None)
            continue
        first, x, y, w, h = where[i]
        # Without the label at the top and the white lines between strips, which the real picture doesn't have.
        x, w, y, h = x + 4, (w - 8) // 2 * 2, y + h * 3 // 10 // 2 * 2, h * 7 // 10 // 2 * 2
        from_video = (f"select='eq(n,{first + still_frame(opts)})',scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=bgr24,crop={w}:{h}:{x}:{y}")
        from_real = f'format=bgr24,crop={w}:{h}:{x}:{y}'
        measured = []
        for last in ('', ',format=gray'):   # the whole picture, then its brightness alone, which is what reads as sharp or soft
            done = subprocess.run([opts.ffmpeg, '-hide_banner', '-i', target, '-i', os.path.abspath(real), '-filter_complex',
                                   f'[0:v]{from_video}{last}[a];[1:v]{from_real}{last}[b];[a][b]psnr', '-frames:v', '1', '-f', 'null', '-'], cwd=work, capture_output=True, text=True)
            found = re.search(r'PSNR.*?average:(inf|[\d.]+)', done.stderr)
            measured.append(None if not found else 99.0 if found.group(1) == 'inf' else round(float(found.group(1)), 1))
        close.append(tuple(measured) if None not in measured else None)
        # A piece from the middle at full size for the check picture.
        pw, ph = min(640, w) // 2 * 2, min(400, h) // 2 * 2
        px, py = (w - pw) // 2, (h - ph) // 2
        n = len(rows)

        def named(text, tag):
            if not font:
                return 'null'
            with open(os.path.join(work, f'check{n}{tag}.txt'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
            return f'drawtext=fontfile=label.ttf:textfile=check{n}{tag}.txt:expansion=none:fontsize=18:fontcolor=white:x=10:y=10:box=1:boxcolor=black@0.6:boxborderw=6'

        rows.append(f"[{2 * n + 1}:v]{from_real},crop={pw}:{ph}:{px}:{py},{named(look.label + ': the real picture', 'a')}[r{n}];"
                    f"[{2 * n}:v]{from_video},crop={pw}:{ph}:{px}:{py},{named(look.label + ': the video', 'b')}[v{n}];[r{n}][v{n}]hstack=inputs=2[row{n}]")
        inputs += ['-i', target, '-i', os.path.abspath(real)]   # the video once per look, so every row finds its own picture in it
    check = None
    if rows:
        check = os.path.join(out, f'{scene}-check.png')
        graph = ';'.join(rows) + ';' + ''.join(f'[row{n}]' for n in range(len(rows))) + (f'vstack=inputs={len(rows)}[out]' if len(rows) > 1 else 'null[out]')
        ffmpeg_run(opts, inputs + ['-filter_complex', graph, '-map', '[out]', '-frames:v', '1', '-update', '1', os.path.abspath(check)], work, 'make the check picture')
    return pictures, close, check


def how_close(close, opts):
    """The two PSNRs in words. The steps come from holding films of this game against its screenshots."""
    whole, bright = close
    text = f'against the real picture: brightness {bright:.0f} dB, with colour {whole:.0f} dB. '
    if bright < 36:
        return text + 'Visibly softer than the game: lower --final-crf'
    if whole < 34 and opts.colour != 'full':
        return text + 'As sharp as the game, but fine coloured points lose colour, because video stores colour at half the size. --colour full keeps them'
    return text + ('Hard to tell apart' if bright >= 40 else 'Close, fine edges a little softer')


# ---------------------------------------------------------------- the whole job

def read_options():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--scenes', default='map_coast', help='speed test scenes divided by +, or maps, races, fights, everything')
    p.add_argument('--looks', default='Ultra; Fast', help='looks divided by ";", each "Label: setting, setting"')
    p.add_argument('--base', default='Ultra', help='picture quality of a look that names none: Ultra, High, Medium, Low, or asis for this computer\'s own settings')
    p.add_argument('--seconds', type=float, default=8, help='length of each scene\'s film, 5 to 10 is enough')
    p.add_argument('--fps-seconds', type=float, default=0, help='seconds measured for the frame rate, at least 10 by default')
    p.add_argument('--size', default='1920x1080')
    p.add_argument('--fps', type=int, default=60, help='pictures per second of the film')
    p.add_argument('--layout', default='split,turns', help='parts of the video, in this order: split, side, turns')
    p.add_argument('--camera', default='auto', choices=['auto', 'drive', 'fly'], help='auto drives on maps and flies around fights')
    p.add_argument('--out', help='folder for the results, by default Game/Saved/Looks/<name>')
    p.add_argument('--name', default='last')
    p.add_argument('--no-fps', action='store_true', help='only film, don\'t measure')
    p.add_argument('--engine', help='folder of Unreal Engine 5.9')
    p.add_argument('--exe', help='a packaged game, instead of the editor\'s')
    p.add_argument('--data', help='the game\'s data folder, for looks that change rules')
    p.add_argument('--ffmpeg', default=os.environ.get('FFMPEG') or 'ffmpeg')
    p.add_argument('--font', help='a .ttf file for the labels')
    p.add_argument('--crf', type=int, default=0, help='how exact the raw film is. 0 keeps everything, with colour at full size, and is big: 50 to 80 MB a second. 4 is close to that at a fifth of the size')
    p.add_argument('--final-crf', type=int, default=12, help='how exact the finished film is. 12 is hard to tell from the game, 18 is the usual and too soft for a fight')
    p.add_argument('--colour', choices=['half', 'full'], default='half', help='full keeps colour at the full size, for thin coloured lines. Plays in VLC, mpv and browsers, not in every player')
    p.add_argument('--timeout', type=float, default=900, help='most seconds for one start of the game')
    p.add_argument('--launcher', help='put before the game\'s command, e.g. "sudo -u ue4 -H"')
    p.add_argument('--extra', help='more arguments for every start of the game')
    p.add_argument('--commands', help='console commands for every look, divided by commas, e.g. to help a weak machine')
    p.add_argument('--force', action='store_true', help='start although Unreal already runs or memory is short')
    p.add_argument('--keep', action='store_true', help='keep the work folder with the logs')
    p.add_argument('--dry-run', action='store_true', help='only print how the game would be started')
    opts = p.parse_args()

    size = re.fullmatch(r'(\d+)x(\d+)', opts.size)
    if not size:
        raise Problem('--size looks like 1920x1080')
    opts.size = (int(size.group(1)) // 2 * 2, int(size.group(2)) // 2 * 2)
    if not 3 <= opts.seconds <= 60:
        raise Problem('--seconds is between 3 and 60')
    opts.fps_seconds = opts.fps_seconds or max(opts.seconds, 10)
    opts.layout = [x.strip().lower() for x in opts.layout.split(',') if x.strip()]
    if not opts.layout or any(x not in ('split', 'side', 'turns') for x in opts.layout):
        raise Problem('--layout is made of split, side and turns')
    found = find_ffmpeg(opts.ffmpeg)
    if not found and not opts.dry_run:
        raise Problem(f'ffmpeg not found ({opts.ffmpeg}). Give it with --ffmpeg or in FFMPEG.')
    opts.ffmpeg = found or (os.path.normpath(opts.ffmpeg) if WINDOWS else opts.ffmpeg)
    scenes = []
    for name in opts.scenes.replace(',', '+').split('+'):
        name = name.strip()
        for one in GROUPS.get(name.lower(), [name]):
            if one and one not in scenes:
                scenes.append(one)
    if not scenes:
        raise Problem('Name at least one scene')
    opts.scenes = scenes
    return opts


def main():
    opts = read_options()
    looks = parse_looks(opts.looks, opts.base)
    front, is_editor = (['<game>'], True) if opts.dry_run and not (opts.exe or opts.engine or os.environ.get('UE_ROOT')) else game_command(opts)
    data_from = opts.data or (os.path.join(REPO, 'data') if is_editor else os.path.join(os.path.dirname(opts.exe or ''), 'WipeoutBuggy', 'Content', 'Data'))
    out = os.path.abspath(opts.out or os.path.join(GAME, 'Saved', 'Looks', slug(opts.name)))
    work = os.path.join(out, 'work')
    os.makedirs(work, exist_ok=True)
    if not WINDOWS:
        os.chmod(out, 0o777)
        os.chmod(work, 0o777)  # the game may run as another user

    if not opts.dry_run and not opts.force:
        others = others_running()
        if others:
            raise Problem(f'Already running: {", ".join(others)}. One heavy job at a time: wait for it or close it, or pass --force.')
        free = free_memory_gb()
        if free is not None and free < 5:
            raise Problem(f'Only {free:.1f} GB of memory are free, and the game needs about 5. Close something, or pass --force.')

    if not opts.dry_run and not opts.force and opts.crf == 0:
        # A raw film that keeps everything is big, and all of them lie there until they're joined.
        need = len(looks) * len(opts.scenes) * opts.seconds * 0.07 * (opts.size[0] * opts.size[1] / (1920 * 1080)) * (opts.fps / 60) * 1.5 + 1
        free = shutil.disk_usage(out).free / 2 ** 30
        if free < need:
            raise Problem(f'The raw films need about {need:.0f} GB in {out} and {free:.0f} GB are free. Film fewer scenes at once, or pass --crf 4, which needs a fifth of that.')

    if any(look.changes_play() for look in looks):
        print('Note: a look that changes rules plays differently, so its drive is not exactly the same one.')
    print(f'{len(looks)} looks x {len(opts.scenes)} scenes, {opts.seconds:g} s each at {opts.size[0]}x{opts.size[1]}. One game at a time, {1 if opts.no_fps else 2} starts per look.')

    for look in looks:
        print(f'{look.label}:')
        look_args, commands = look_arguments(look, work, data_from)
        commands = [c.strip() for c in (opts.commands or '').split(',') if c.strip()] + commands
        look.film = film_pass(look, opts, front, is_editor, opts.scenes, look_args, commands, work)
        if not opts.no_fps:
            look.fps = fps_pass(look, opts, front, is_editor, opts.scenes, look_args, commands, work)
    if opts.dry_run:
        return 0

    font = find_font(opts)
    if not font:
        print('No font found for the labels, so the video has none. Give one with --font.')
    codec = film_codec(opts)
    report = {'seconds': opts.seconds, 'size': f'{opts.size[0]}x{opts.size[1]}', 'film_fps': opts.fps, 'looks': [look.label for look in looks], 'scenes': []}
    missing = 0
    for scene in opts.scenes:
        have = [look for look in looks if scene in look.film]
        if len(have) < len(looks):
            missing += 1
            print(f'{scene}: left out, because not every look has a film of it. Is its level built?')
            continue
        target, still, singles, where = join(opts, scene, looks, work, out, font, codec)
        pictures, close, check = against_real(opts, scene, looks, where, work, out, font)
        entry = {'scene': scene, 'video': target, 'picture': still, 'check_picture': check, 'looks': []}
        print(f'\n{scene}')
        for look, single, picture, db in zip(looks, singles, pictures, close):
            fps, low, gpu = (look.fps or {}).get(scene, (None, None, None))
            first = (looks[0].fps or {}).get(scene, (None, None, None))[0]
            change = round((fps / first - 1) * 100, 1) if fps and first and look is not looks[0] else None
            row = {'look': look.label, 'fps': fps, 'slowest_1_fps': low, 'change_percent': change, 'video': single,
                   'real_picture': picture, 'video_against_real_picture_db': db[0] if db else None, 'brightness_against_real_picture_db': db[1] if db else None,
                   'renders_at_percent': look.render[0] if look.render else None}
            if gpu is not None:
                row['gpu_ms'] = gpu
            entry['looks'].append(row)
            if fps:
                numbers = f'{fps:6.1f} fps, 1%: {low:5.1f}' + (f' | GPU {gpu:4.1f} ms' if gpu is not None else '')
            else:
                numbers = 'not measured'
            print(f'  {look.label:<24} {numbers}' + (f'   {change:+.0f}% against {looks[0].label}' if change is not None else ''))
            if db:
                print(f'  {"":<24} {how_close(db, opts)}')
        print(f'  Video:   {target}\n  Picture: {still}')
        if check:
            print(f'  Check:   {check}  (the real picture left, the video right, at full size)')
        elif not any(pictures):
            print('  This build of the game saves no real picture with a film, so the video isn\'t checked against one.')
        elif 'side' in opts.layout:
            print('  The side layout scales the pictures, so this video isn\'t checked against the real ones. Add split or turns for that.')
        report['scenes'].append(entry)
    with open(os.path.join(out, 'report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=1)
    if not opts.keep:
        shutil.rmtree(work, ignore_errors=True)
    print(f'\nEverything is in {out}')
    return 1 if missing or not report['scenes'] else 0


def stop_everything(*_):
    raise KeyboardInterrupt


if __name__ == '__main__':
    signal.signal(signal.SIGINT, stop_everything)  # also when started in the background, where Ctrl+C is otherwise ignored
    signal.signal(signal.SIGTERM, stop_everything)
    if hasattr(signal, 'SIGBREAK'):
        signal.signal(signal.SIGBREAK, stop_everything)
    try:
        sys.exit(main())
    except Problem as problem:
        print(f'Stopped: {problem}', file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        print('Stopped by hand.', file=sys.stderr)
        sys.exit(130)
    finally:
        for left in list(running):
            kill(left)
