"""Short films, to see how it moves. python film.py guilty|carry|<boss>      -> ../work/<name>.mp4, 10 to 15 pictures a second (needs ffmpeg)

python film.py snow-globe|car-wash|free-samples      all ten next to each other, each in a picture of his own"""
import json
import shutil
import subprocess

from look import *

WHAT = sys.argv[1]
W, H = 720, 450
TOWER = WHAT in ('snow-globe', 'car-wash', 'free-samples')
STEP = 2 if WHAT in ('guilty', 'carry', 'car-wash') else 3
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


def ten():
    """Five enemies above, five bosses below."""
    N = J[WHAT]
    long, again = {'snow-globe': (120, 2), 'car-wash': (64, 4), 'free-samples': (228, 1)}[WHAT]
    thing = {'snow-globe': small_globe, 'car-wash': foam_hat, 'free-samples': sample}[WHAT]()
    tongue = Actor('SurferTongue') if WHAT == 'free-samples' else None
    w, h = 288, 324
    VIEW = {'tower-breaker': (1.45, 3.8), 'crowd-carrier': (2.2, 5.7), 'car-hunter': (1.6, 5.0), 'kite-surfer': (2.5, 6.8), 'small-surfer': (.75, 2.2), 'board-giant': (7.6, 17.5), 'surf-van': (5.6, 17), 'kite-captain': (5.4, 14), 'shark-rider': (4.2, 17), 'surfer-king': (8.6, 21)}
    moments = range(0, long, STEP)
    for j, (who, (z, big)) in enumerate(VIEW.items()):
        a = Actor(who)
        enemy = j < 5
        at, az = (0, -.4, z), -28
        if WHAT == 'snow-globe' and enemy:
            k = N['globe_scale'][who]
            at, big = (0, 0, 1.52 * k), 3.6 * k
        if WHAT == 'free-samples' and enemy:
            far = N['stands_from'][who]['sample_cone']
            at, az, big = (0, -far * .46, z + (.45 if who == 'small-surfer' else .15)), -62, big * (1.45 if who in ('car-hunter', 'small-surfer') else 1.15)
        camera(s, at, big, az, .13, w=w, h=h)
        cycle = {'snow-globe': 60, 'car-wash': 32}.get(WHAT) if enemy else {'free-samples': 90}.get(WHAT)      # what repeats is drawn once
        for i, t in enumerate(moments):
            if cycle and t >= cycle:
                shutil.copy('%s/%d-%04d.jpg' % (FRAMES, j, i - cycle // STEP), '%s/%d-%04d.jpg' % (FRAMES, j, i))
                continue
            if WHAT == 'snow-globe':
                moment((a, 'Trapped', t % 60) if enemy else (a, 'Souvenir', t))
                if enemy: thing.at(turn(0, 1.6 * sin(tau * t / 30), 0).to_4x4() @ Matrix.Scale(k, 4))
                else: thing.on(a, N['souvenir_globe'][who])
            if WHAT == 'car-wash':
                moment((a, 'Scrubbed', t % 32) if enemy else (a, 'Wash', t))
                if who in N['foam']: thing.on(a, N['foam'][who])
                else: thing.at(shift((0, 0, -90)))
            if WHAT == 'free-samples':
                if enemy:
                    clip, u = ('Lick', t) if t < 30 else ('LickStuck', (t - 30) % 120) if t < 200 else ('LickFree', min(25, t - 200))
                    moment((a, clip, u), (tongue, 'Tongue_%s_%s' % (clip, who), u))
                    thing.at(shift((0, -far, 0)))
                    thing.parts[1].hide_render = t < 30 or t >= 200
                    for o in tongue.meshes: o.hide_render = t >= 215
                else:
                    for o in thing.parts + tongue.meshes: o.hide_render = True
                    moment((a, 'Refuse', t % 90 if t % 90 < 89 else 0))
            s.render.filepath = '%s/%d-%04d.jpg' % (FRAMES, j, i)
            bpy.ops.render.render(write_still=True)
        for o in [a.arm] + a.meshes: o.hide_render = True
        a.stand((0, 500, 0))
        print('OUT', who, flush=True)
    for r in range(again):
        for i in range(len(moments)):
            o = Image.new('RGB', (w * 5, h * 2))
            for j in range(10): o.paste(Image.open('%s/%d-%04d.jpg' % (FRAMES, j, i)), (j % 5 * w, j // 5 * h))
            o.save('%s/%04d.jpg' % (FRAMES, r * len(moments) + i), quality=92)


if TOWER: ten()
elif WHAT == 'guilty':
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
print('OUT', WHAT, 'done')
