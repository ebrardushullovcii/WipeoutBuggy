"""Shows on a PC what the phone draws: Unreal's mobile renderer with everything from Config/IOS. Pictures and numbers go to Saved/PhoneLook/<tag>.
  python Tools/phone_look.py first coast_wave+towers_35            # scenes of -SpeedTest
  python Tools/phone_look.py brighter coast_wave r.Mobile.AntiAliasing=2   # with other settings on top
Prints how many triangles and draw calls each scene had. The PC's speed says little about the phone's.
"""
import json, os, re, subprocess, sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITOR = os.path.join(os.environ.get('UE_ROOT', r'D:\Epic Games\UE_5.9'), r'Engine\Binaries\Win64\UnrealEditor-Cmd.exe')
def ini(name): return open(os.path.join(GAME, 'Config', 'IOS', name), encoding='utf-8').read()

tag, scenes, more = sys.argv[1], sys.argv[2], sys.argv[3:]
out = os.path.join(GAME, 'Saved', 'PhoneLook', tag); os.makedirs(out, exist_ok=True)
look = dict(re.findall(r'^\+CVars=([^=\s]+)=(\S+)', ini('IOSDeviceProfiles.ini'), re.M)); look.update(m.split('=', 1) for m in more)
engine = ['[/Script/Engine.RendererSettings]:' + l for l in re.findall(r'^r\.\S+=\S+', ini('IOSEngine.ini'), re.M)]
game = ['[WipeoutBuggy.Picture]:' + l for l in re.findall(r'^(?:LookOne|MostSurfers)=\S+', ini('IOSGame.ini'), re.M)]
# Comparing look 1 with itself changes nothing here, and is how the speed test takes pictures.
code = subprocess.run([EDITOR, os.path.join(GAME, 'WipeoutBuggy.uproject'), '-game', '-unattended', '-nosplash', '-nosound', '-RenderOffscreen', '-windowed', '-ResX=1920', '-ResY=884',
    '-es31', '-d3d12', '-Seed=1', '-SpeedTest=' + scenes, '-SpeedTag=phone-' + tag, '-SpeedWarmup=12', '-SpeedDumpDraws', '-SpeedSeconds=8', '-SpeedCompare=LookOne', '-SpeedShots=' + out, '-ini:Engine:' + ','.join(engine), '-ini:Game:' + ','.join(game),
    '-DPCVars=' + ','.join(f'{k}={v}' for k, v in look.items()), '-ExecCmds=t.MaxFPS 0, r.VSync 0', '-abslog=' + os.path.join(out, 'log.txt')]).returncode
found = os.path.join(GAME, 'Saved', 'SpeedTests', f'phone-{tag}.json')
if os.path.exists(found):
    with open(found, encoding='utf-8-sig') as f: made = json.load(f)
    for s in made.get('scenes', []): print({k: v for k, v in s.items() if isinstance(v, (int, float, str)) and re.search('name|tri|draw|alive|gpu|fps', k, re.I)})
print('exit', code, out)
