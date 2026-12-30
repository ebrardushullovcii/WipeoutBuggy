"""Mixes the sounds into a tower defense film made on a computer without sound: python3 score.py film.mp4 game.log out.mp4.
The game has to run with -MenuTest=tidefilm -TideNotes, which writes down every sound and how loud each part of the music is. Needs numpy and ffmpeg."""
import pathlib, re, subprocess, sys
import numpy as np
film, log, out = sys.argv[1:4]
sound = pathlib.Path(__file__).parents[2] / 'art/sound'; RATE = 44100
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '2', '-ar', str(RATE), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
text = pathlib.Path(log).read_text(errors='replace')
long = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', film], capture_output=True, check=True, text=True).stdout)
mix = np.zeros((int(long * RATE), 2), np.float32); kept = {}; missing = set()
for t, name, loud in re.findall(r'NOTE ([\d.]+) (\S+) ([\d.]+)', text):
    if name not in kept:
        f = sound / 'effects' / (name + '.wav'); kept[name] = load(f) if f.exists() else None
    if kept[name] is None: missing.add(name); continue
    a = int(float(t) * RATE); n = min(len(kept[name]), len(mix) - a)
    if n > 0: mix[a:a + n] += kept[name][:n] * float(loud) * .8
bars = np.array([[float(v) for v in l.split()] for l in re.findall(r'BAND ([\d. ]+)', text)])
if len(bars):
    when = np.arange(len(mix)) / RATE
    for i, name in enumerate(('music_build', 'music_battle_1_groove', 'music_battle_2_drive', 'music_battle_3_tune', 'music_battle_4_wild', 'music_battle_5_boss')):
        level = np.interp(when, bars[:, 0], bars[:, i + 1])[:, None].astype(np.float32)
        if level.max() > .01: part = load(sound / 'music' / (name + '.wav')); mix += np.resize(part, mix.shape) * level * .7
mix = np.tanh(mix * .9)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', film, '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', '-', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], input=mix.astype(np.float32).tobytes(), check=True)
print(f'{long:.1f} s, {len(kept)} sounds, loudest {np.abs(mix).max():.2f}', 'missing: ' + ' '.join(sorted(missing)) if missing else '')
