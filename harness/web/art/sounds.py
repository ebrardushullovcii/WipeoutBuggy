"""The sounds the page may need, small and in one file. python sounds.py <repo> <out folder>

A loop gets a tenth of a second of its own end in front and of its own start behind it, so it has no gap, whatever the decoder adds to an MP3.
"""
import csv, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
repo, out = map(os.path.abspath, sys.argv[1:3]); art = os.path.join(repo, 'art', 'sound')
GROUPS = {'Super weapons', 'Mini evolutions', 'Enemies', 'Weapons', 'Things to find', 'Car tricks', 'Surfers', 'Boss: surfer king', 'Boss: shark rider', 'Boss: surf van', 'Boss: board giant', 'Loot', 'XP and waves', 'Buggy', 'Car effects', 'Menus', 'Background', 'Road items'}
# The two road songs stand in for the lands' own, which would be another 25 MB. sound.js knows that.
MUSIC = [f'music_trip{b}_{n}' for b in ('', '_b') for n in ('1_groove', '2_drive', '3_tune', '4_wild', '5_boss')] + ['music_trip_garage', 'music_trip_win', 'music_trip_lose']
jobs = []
for r in csv.DictReader(open(os.path.join(art, 'sounds.csv'), encoding='utf-8')):
    if r['Group'] not in GROUPS and not r['Group'].startswith(('Road Trip', 'Boss: ')) and r['Name'] not in MUSIC: continue
    n = int(r['Versions'] or 1)
    for v in range(1, (min(n, 3) if n < 6 or r['Name'][:3] != 'xp_' else n) + 1):
        f = f"{r['Name']}_{v:02d}" if n > 1 else r['Name']; p = os.path.join(art, r['Folder'], f + '.wav')
        if os.path.exists(p): jobs.append((f, p, r['Loop'] == 'True', r['Folder'] == 'music'))


def make(job):
    name, path, loop, music = job; rate = ['-ar', '32000', '-ac', '2', '-b:a', '64k'] if music else ['-ar', '24000', '-ac', '1', '-b:a', '40k']; t = tempfile.mktemp('.mp3'); long = 0
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', path]
    if loop:
        long = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout)
        cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', path, '-filter_complex', f'[0]asplit=3[a][b][c];[a]atrim=start={long - .1:.6f},asetpts=PTS-STARTPTS[x];[c]atrim=end=0.1[y];[x][b][y]concat=n=3:v=0:a=1']
    subprocess.run([*cmd, *rate, t], check=True); b = open(t, 'rb').read(); os.remove(t); return name, b, round(long, 5)


with ThreadPoolExecutor(3) as pool: made = list(pool.map(make, jobs))
index, blob = {}, b''.join(b for _, b, _ in made); at = 0
for name, b, long in made: index[name] = [at, len(b), long]; at += len(b)
open(os.path.join(out, 'sounds.bin'), 'wb').write(blob); json.dump(index, open(os.path.join(out, 'sounds.json'), 'w'), separators=(',', ':')); print(len(index), 'sounds', round(at / 1e6, 1), 'MB')
