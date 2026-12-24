"""Films the same seconds of a speed test once per look and puts the films side by side. The car drives by itself.

python film_looks.py --game "D:/Game/WipeoutBuggy.exe" --scene merged_crowd --out D:/films ^
    --look "Now:" --look "Soft spots: -SpeedOn=SoftSpots=1"

A look is a name, a colon and what to add to the command line. The first look is always on the left.
With the editor: --game "<UnrealEditor-Cmd> <WipeoutBuggy.uproject> -game". Needs ffmpeg.
"""
import argparse
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

FONTS = ('C:/Windows/Fonts/arial.ttf', '/System/Library/Fonts/Helvetica.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--game', required=True)
    p.add_argument('--scene', default='merged_crowd')
    p.add_argument('--look', action='append', required=True)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--start', type=float, default=3, help='seconds into the scene')
    p.add_argument('--seconds', type=float, default=7)
    p.add_argument('--fps', type=int, default=60)
    p.add_argument('--size', default='1920x1080')
    p.add_argument('--more', default='', help='added to every look')
    p.add_argument('--ffmpeg', default='ffmpeg')
    p.add_argument('--keep', action='store_true', help='keep the single pictures')
    a = p.parse_args()

    # A path with spaces stays whole when it exists as it is
    game = [a.game] if Path(a.game).exists() else [w.strip('"') for w in shlex.split(a.game, posix=False)]
    width, height = a.size.split('x')
    font = next((f for f in FONTS if Path(f).exists()), None)
    made = []
    for look in a.look:
        name, _, extra = look.partition(':')
        name = name.strip()
        folder = a.out / f'{a.scene}-{re.sub("[^a-z0-9]+", "-", name.lower()).strip("-")}'
        for old in folder.glob('[0-9]*.png'):
            old.unlink()
        command = game + [f'-SpeedTest={a.scene}', '-SpeedTag=film', '-SpeedSeconds=60', f'-LookFilm={folder.resolve()}', f'-LookFilmFrom={a.start}', f'-LookFilmSeconds={a.seconds}',
                          '-benchmark', '-UseFixedTimeStep', f'-FPS={a.fps}', '-windowed', '-ForceRes', f'-ResX={width}', f'-ResY={height}', '-unattended']
        if a.scene == 'towers_35':  # far from the car, so the camera has to stay where the towers are
            command.append('-SpeedVideoLocked')
        command += shlex.split(a.more) + shlex.split(extra)
        print('Filming', name, flush=True)
        subprocess.run(command, check=False)
        count = len(list(folder.glob('[0-9]*.png')))
        if not count:
            sys.exit(f'{name}: the game saved no pictures')
        print(f'  {count} pictures', flush=True)
        made.append((name, folder))

    inputs, steps = [], []
    for i, (name, folder) in enumerate(made):
        inputs += ['-framerate', str(a.fps), '-i', str(folder / '%05d.png')]
        label = ''
        if font:
            text = re.sub(r"[^\w ,.()%-]", '', name)
            label = f",drawtext=fontfile='{font.replace(':', chr(92) + ':')}':text='{text}':x=w/40:y=h/30:fontsize=h/22:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=10"
        steps.append(f'[{i}:v]scale=trunc(iw/2)*2:trunc(ih/2)*2{label}[v{i}]')
    joined = ''.join(f'[v{i}]' for i in range(len(made)))
    steps.append(f'{joined}hstack=inputs={len(made)}[out]' if len(made) > 1 else '[v0]null[out]')
    film = a.out / f'{a.scene}.mp4'
    subprocess.run([a.ffmpeg, '-y', '-loglevel', 'error', *inputs, '-filter_complex', ';'.join(steps), '-map', '[out]', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', str(film)], check=True)
    if not a.keep:
        for _, folder in made:
            shutil.rmtree(folder)
    print('Film:', film, 'from left to right:', ', '.join(n for n, _ in made))


main()
