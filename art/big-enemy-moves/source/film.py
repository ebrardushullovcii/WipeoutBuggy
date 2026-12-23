"""Short films, to see how it moves. python film.py guilty|carry|<boss>      -> ../work/<name>.mp4, 10 to 15 pictures a second (needs ffmpeg)"""
import json
import shutil
import subprocess

from look import *

WHAT = sys.argv[1]
W, H = 720, 450
STEP = 2 if WHAT in ('guilty', 'carry') else 3
OUT = HOME + '/work'
FRAMES = '%s/film-%s' % (OUT, WHAT)
shutil.rmtree(FRAMES, ignore_errors=True)
os.makedirs(FRAMES)
s = fresh()
J = json.load(open(HOME + '/moves.json'))
light(s, samples=4)
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 92
n = 0


def picture():
    global n
    s.render.filepath = '%s/%04d.jpg' % (FRAMES, n)
    bpy.ops.render.render(write_still=True)
    n += 1


if WHAT == 'guilty':
    who = [Actor(w, (x, y, 0)) for w, x, y in (('kite-surfer', 5.2, 1.2), ('car-hunter', 2.6, .2), ('tower-breaker', -.1, 0), ('small-surfer', -1.9, -.9), ('crowd-carrier', -4.0, .4))]
    camera(s, (.5, 0, 2.3), 8.5, -8, .12, w=W, h=H)
    for t in range(0, 116, STEP):
        moment(*[(a, 'Caught', t) if t < 20 else (a, 'Guilty', t - 20) for a in who])
        picture()
elif WHAT == 'carry':
    g, c = Actor('muscle'), Actor('crowd-carrier')
    p = V(J['carry']['release_point'])
    camera(s, (0, -1.6, 2.4), 6.8, -38, .10, w=W, h=H)
    for a, b, long in (('Grab_Carrier', 'Grabbed', 48), ('CarryRun_Carrier', 'Carried', 72), ('Toss_Carrier', 'Tossed', 96)):
        for t in range(0, long, STEP):
            q = (t - 24) / 30
            flies = b == 'Tossed' and t > 24
            c.stand(p + V((0, -9 * q, 6 * q - 4.9 * q * q)) if flies else (0, 0, 0))
            moment((g, a, t), (c, 'Flying', (t - 24) % 26) if flies else (c, b, t))
            picture()
else:
    az, z, big = {'board-giant': (52, 6.6, 15.5), 'surf-van': (55, 5.0, 13.5), 'kite-captain': (48, 6.9, 15), 'shark-rider': (55, 4.2, 13.5), 'surfer-king': (42, 8.4, 20.5)}[WHAT]
    far = J['wrestling']['away'][WHAT]
    a, h = Actor(WHAT), Actor('hunk', (0, -far, 0), 180)
    camera(s, (0, -far * .4, z), big, az, .13, w=W, h=H)
    for t in range(0, 150, STEP):
        moment((h, 'Hunk_Wrestle', min(t, 126)), (a, 'Wrestled', t))
        picture()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS // STEP), '-i', FRAMES + '/%04d.jpg', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '%s/%s.mp4' % (OUT, WHAT)], check=True)
shutil.rmtree(FRAMES)
print('OUT', WHAT, n, 'pictures')
