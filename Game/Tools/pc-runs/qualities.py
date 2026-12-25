"""qualities.py <folder with the speed test's files>: one line for each quality and each shadow setting, from pcruns_quality and pcruns_shadows.

A comparison measures the game as it started ("usual") and with one thing changed, back and forth. Frames a second come from the median picture.
Exit code 1 when a comparison is missing, incomplete, or wasn't drawn at 100%.
"""
import glob, json, os, sys

folder = sys.argv[1]
bad = 0


def load(tag):
    files = sorted(glob.glob(os.path.join(folder, tag + '*compare.json')))
    return json.load(open(files[0], encoding='utf-8-sig')) if files else None


def row(name, frame, draw, card, note=''):
    return f"{name:26}{1000 / frame if frame else 0:6.0f} FPS   drawing thread {draw:5.2f} ms   card {card:5.2f} ms{note}"


def full_size(d, tag):
    global bad
    size, want = (d.get('internal_res_x'), d.get('internal_res_y')), (d.get('res_x'), d.get('res_y'))
    if d.get('screen_percentage') != 100 or size != want:
        bad = 1
        print(f"{tag}: NOT DRAWN AT 100%: {d.get('screen_percentage')}%, {size[0]} x {size[1]} inside {want[0]} x {want[1]}. These numbers don't count")
    else:
        print(f"{tag}: drawn at 100%, {want[0]} x {want[1]}, {d.get('block_seconds')} s for each block")


q = load('pcruns_quality')
if not q:
    bad = 1
    print('the five qualities: no comparison file')
else:
    full_size(q, 'the five qualities')
    rows = q.get('compared', [])
    if rows:
        r = rows[0]
        print(row('as the game starts', r['frame_med_ms_usual'], r['draw_med_ms_usual'], r['gpu_med_ms_usual'], '   (has to be Ultra)'))
    seen = {}
    for r in rows:
        name = f"{r.get('choice', '?')}" if r.get('key') == 'Preset' else f"{r.get('key')}: {r.get('choice', '?')}"
        seen[name.lower()] = r
        sure = '' if abs(r.get('frame_ms_saved', 0)) > r.get('frame_ms_ci95', 0) else '   (within what two blocks differ by)'
        print(row(name, r['frame_med_ms_changed'], r['draw_med_ms_changed'], r['gpu_med_ms_changed'], sure))
    names = ' '.join(seen)
    missing = [w for w in ('low', 'medium', 'high', 'fast') if w not in names]
    if missing:
        bad = 1
        print('MISSING in the comparison: ' + ', '.join(missing) + '. Its choices were: ' + ', '.join(seen))
    high = next((r for n, r in seen.items() if 'high' in n), None)
    ultra = next((r for n, r in seen.items() if 'ultra' in n), None)
    if high:
        u = ultra['frame_med_ms_changed'] if ultra else rows[0]['frame_med_ms_usual']
        h = high['frame_med_ms_changed']
        if h > u * 1.02:
            print(f"HIGH IS SLOWER THAN ULTRA HERE: {1000 / h:.0f} against {1000 / u:.0f} FPS. High still has the expensive shadows, Ultra hasn't since look 1")
        else:
            print(f"High is not slower than Ultra here: {1000 / h:.0f} against {1000 / u:.0f} FPS")

s = load('pcruns_shadows')
if not s:
    bad = 1
    print('the shadows of Low and Medium: no comparison file')
else:
    full_size(s, 'the shadows of Low and Medium')
    rows = {str(r.get('choice', r.get('key', '?'))): r for r in s.get('compared', [])}
    for name, r in rows.items():
        print(row(name, r['frame_med_ms_changed'], r['draw_med_ms_changed'], r['gpu_med_ms_changed']))
    for q_name in ('Low', 'Medium'):
        now, cheap = (next((r for n, r in rows.items() if q_name + w in n), None) for w in ('Now', 'Cascaded'))
        if now and cheap:
            print(f"{q_name}: the cheaper shadows bring {1000 / cheap['frame_med_ms_changed'] - 1000 / now['frame_med_ms_changed']:+.0f} FPS, the card {now['gpu_med_ms_changed'] - cheap['gpu_med_ms_changed']:+.2f} ms less")
        else:
            bad = 1
            print(f"{q_name}: the pair {q_name}Now and {q_name}Cascaded isn't both in the comparison. Its choices were: " + ', '.join(rows))
sys.exit(bad)
