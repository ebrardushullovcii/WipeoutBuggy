"""first_quality.py <Settings.json>: what the first start left there, in one line. Exit code 1 when there is nothing.

first_quality.py <Settings.json> --card 60 [DefaultGame.ini]: the mark a card needs to be that many percent of the table's RTX 4060
on the screen that first start counted with. Without a readable screen it counts with 1920 x 1080, and without the table's mark with 440.
"""
import json, re, sys

try:
    first = json.load(open(sys.argv[1], encoding='utf-8-sig')).get('firstQuality')
except Exception as e:
    first, problem = None, "can't be read, " + type(e).__name__
else:
    problem = 'has no firstQuality'

if '--card' in sys.argv:
    at = sys.argv.index('--card')
    share, gpu, dots = float(sys.argv[at + 1]), 440.0, 1.0
    try:
        ini = open(sys.argv[at + 2], encoding='utf-8-sig').read()
        gpu = float(re.search(r'^Gpu=([0-9.]+)', ini[ini.index('[WipeoutBuggy.FirstStart]'):], re.M).group(1))
    except Exception:
        pass
    size = re.fullmatch(r'(\d+)x(\d+)', str((first or {}).get('screen', '')))
    if size:
        dots = max(int(size.group(1)) * int(size.group(2)) / (1920 * 1080), .25)
    print(round(gpu * share / 100 * dots))
    sys.exit(0)
if not first:
    print(problem)
    sys.exit(1)
print(', '.join(f'{k} {first[k]}' for k in ('qual', 'rend', 'card', 'processor', 'cardMemoryMB', 'screen', 'allOfDirectX12') if k in first))
