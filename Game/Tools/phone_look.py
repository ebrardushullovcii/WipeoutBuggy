"""Shows on a PC what the phone draws: Unreal's mobile renderer with everything from Config/IOS. Pictures and numbers go to Saved/PhoneLook/<tag>.
  python Tools/phone_look.py first coast_wave+towers_35            # scenes of -SpeedTest
  python Tools/phone_look.py brighter coast_wave r.Mobile.AntiAliasing=2   # with other settings on top
  python Tools/phone_look.py car coast_wave -SpeedOwnCamera                # from behind the car. -FullMeshes: with every triangle, to compare
  python Tools/phone_look.py cost coast_wave -SpeedCompare=Shadows+PuffsGone # what each of these costs
  python Tools/phone_look.py landing drive:lap_round_new@Redwater           # a film at 60 of a drive from Tests/drives-Redwater.json, to look for flickering
  python Tools/phone_look.py boost race:SaltRushLong@500-900                # a film of one car on a track between these metres, always the same drive. The boost starts 60 m in
  python Tools/phone_look.py round film:map_dam                            # a film of 12 seconds of a full round, from behind the car
  python Tools/phone_look.py pc race:SaltRushLong@500-1200 -PC -At=520,640    # the same drive as the PC draws it on Epic. -At: a picture at each of these metres, at_<metre>.png
-FullMeshes says nothing about the roads of races: those are Nanite, and without the phone's own thinning their rough stand-in is drawn.
Prints how many triangles and draw calls each scene had. The PC's speed says little about the phone's.
"""
import json, os, re, subprocess, sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITOR = os.path.join(os.environ.get('UE_ROOT', r'D:\Epic Games\UE_5.9'), r'Engine\Binaries\Win64\UnrealEditor-Cmd.exe')
def ini(name): return open(os.path.join(GAME, 'Config', 'IOS', name), encoding='utf-8').read()

tag, scenes, more, plain = sys.argv[1], sys.argv[2], [a for a in sys.argv[3:] if a[0] != '-'], [a for a in sys.argv[3:] if a[0] == '-']
out = os.path.join(GAME, 'Saved', 'PhoneLook', tag); os.makedirs(out, exist_ok=True)
look = dict(re.findall(r'^\+CVars=([^=\s]+)=(\S+)', ini('IOSDeviceProfiles.ini'), re.M)); look.pop('r.ScreenPercentage', None); look.update(m.split('=', 1) for m in more)
engine = ['[/Script/Engine.RendererSettings]:' + l for l in re.findall(r'^r\.\S+=\S+', ini('IOSEngine.ini'), re.M)]
game = ['[WipeoutBuggy.Picture]:' + l for l in re.findall(r'^(?:LookOne|MostSurfers)=\S+', ini('IOSGame.ini'), re.M)]
# The speed test takes its pictures while it compares something. Nanite's triangle size does nothing on a phone, so every picture shows what the phone draws.
# Never look 1: that switched on the PC's sun shadows for half of the pictures, and hid for hours that the car had none.
place = []
if scenes.startswith('drive:'):
    runs, _, where = scenes[6:].partition('@')
    film = os.path.join(out, 'film.mp4')
    what = ['-benchmark', '-UseFixedTimeStep', '-FPS=60', '-DriveTest=' + runs, '-DriveTag=phone-' + tag, '-DriveVideo=' + film, '-FFmpeg=' + os.environ.get('FFMPEG', 'ffmpeg')]
    if where: place = ['/Game/Maps/' + where]
    if where and not any(a.startswith('-DriveFile=') for a in plain): what.append('-DriveFile=' + os.path.join(GAME, 'Tests', f'drives-{where}.json'))
elif scenes.startswith('race:'):
    track, _, part = scenes[5:].partition('@')
    place = ['/Game/Maps/' + track]
    what = ['-benchmark', '-UseFixedTimeStep', '-FPS=60', '-RaceTest=1', '-RacePlayer=steady', '-RaceRivals=0', '-RaceSeed=1', '-RaceTag=phone-' + tag, '-RaceVideo=' + os.path.join(out, 'film.mp4'), '-FFmpeg=' + os.environ.get('FFMPEG', 'ffmpeg')] + (['-RaceFilmAt=' + part, '-RaceFillAt=' + str(int(part.split('-')[0]) + 60)] if part else ['-RaceFullBoost'])
elif scenes.startswith('film:'):
    what = ['-benchmark', '-UseFixedTimeStep', '-FPS=60', '-SpeedTest=' + scenes[5:], '-SpeedTag=phone-' + tag, '-SpeedWarmup=8', '-SpeedSeconds=12', '-SpeedOwnCamera', '-SpeedVideo=' + os.path.join(out, 'film.mp4'), '-FFmpeg=' + os.environ.get('FFMPEG', 'ffmpeg')]
else:
    what = ['-SpeedTest=' + scenes, '-SpeedTag=phone-' + tag, '-SpeedWarmup=12', '-SpeedDumpDraws', '-SpeedSeconds=8', *([] if any(a.startswith('-SpeedCompare=') for a in plain) else ['-SpeedCompare=NaniteEdge']), '-SpeedShots=' + out]
at = next((a[4:] for a in plain if a.startswith('-At=')), ''); pc = '-PC' in plain; plain = [a for a in plain if a != '-PC' and not a.startswith('-At=')]
phone = [] if pc else ['-PhoneHeat', '-es31', '-ini:Engine:' + ','.join(engine), '-ini:Game:' + ','.join(game), '-DPCVars=' + ','.join(f'{k}={v}' for k, v in look.items())]
if pc and more: phone = ['-DPCVars=' + ','.join(more)]
code = subprocess.run([EDITOR, os.path.join(GAME, 'WipeoutBuggy.uproject'), *place, '-game', '-unattended', '-nosplash', '-nosound', '-RenderOffscreen', '-windowed', '-ResX=2390', '-ResY=1100', *phone,
    '-d3d12', '-Seed=1', *what, '-ExecCmds=t.MaxFPS 0, r.VSync 0' + (', scalability 3' if pc else ', r.Mobile.EarlyZPass, r.Mobile.AllowDistanceFieldShadows, r.ScreenPercentage'), '-abslog=' + os.path.join(out, 'log.txt')] + ([] if pc or '-FullMeshes' in plain else ['-PhoneMeshes']) + plain).returncode
if at:
    with open(os.path.join(out, 'film.places.csv')) as f: metres = [float(l.split(',')[1]) for l in f.readlines()[1:]]
    for m in at.split(','):
        n = min(range(len(metres)), key=lambda i: abs(metres[i] - float(m)))
        subprocess.run([os.environ.get('FFMPEG', 'ffmpeg'), '-v', 'error', '-y', '-ss', f'{n / 60:.4f}', '-i', os.path.join(out, 'film.mp4'), '-frames:v', '1', os.path.join(out, f'at_{m}.png')])
found = os.path.join(GAME, 'Saved', 'SpeedTests', f'phone-{tag}.json')
if os.path.exists(found):
    with open(found, encoding='utf-8-sig') as f: made = json.load(f)
    for s in made.get('scenes', []): print({k: v for k, v in s.items() if isinstance(v, (int, float, str)) and re.search('name|tri|draw|alive|gpu|fps', k, re.I)})
print('exit', code, out)
