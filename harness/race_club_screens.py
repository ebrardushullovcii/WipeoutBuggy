#!/usr/bin/env python3
"""Plays the race club's own test and makes pictures of its screens, without Unreal: python3 harness/race_club_screens.py <maps> [out folder]
The game paints, and a page draws the same again. Needs fontTools, Pillow, and Node with Playwright. Ends with an error when the test does."""
import csv, pathlib, subprocess, sys
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

repo = pathlib.Path(__file__).resolve().parent.parent
maps = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else '/tmp/race_club'); pics = out / 'pictures'; pics.mkdir(parents=True, exist_ok=True)
for old in out.glob('*.html'): old.unlink()
rows = []
for f in ('BowlbyOne-Regular', 'BarlowSemiCondensed-Bold', 'BarlowSemiCondensed-ExtraBold', 'BarlowSemiCondensed-Black'):
    font = TTFont(repo / f'art/screens/fonts/{f}.ttf'); cmap, wide, em = font.getBestCmap(), font['hmtx'], font['head'].unitsPerEm
    rows += [wide[cmap[c]][0] / em if c in cmap else 0 for c in range(256)] + [font['hhea'].ascent / em, -font['hhea'].descent / em]
(out / 'widths.txt').write_text(' '.join(f'{w:.4f}' for w in rows))
# What Game/Tools makes for the game: round faces, and the start of every course.
for face in (repo / 'art/screens/img/rivals').glob('*.jpg'):
    im = Image.open(face).convert('RGBA').resize((176, 176)); mask = Image.new('L', (704, 704)); ImageDraw.Draw(mask).ellipse((0, 0, 703, 703), fill=255)
    im.putalpha(mask.resize((176, 176))); im.save(pics / f'rival-{face.stem}.png')
for row in csv.DictReader(open(repo / 'data/race_tracks.csv', encoding='utf-8-sig')):
    for shot in ('1-start.jpg', 'start.png'):
        f = repo / 'art' / pathlib.Path(row['Art']).parent / 'renders' / shot
        if row['Name'] != 'SaltRush' and f.exists(): Image.open(f).convert('RGB').save(pics / f"race-{row['Name'].lower()}.png"); break
failed = subprocess.run([repo / 'harness/build/play', 'raceclub', repo, maps, out]).returncode
(out / 'shoot.js').write_text("""const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch();await Promise.all([0,1,2].map(async k=>{const p=await b.newPage({viewport:{width:process.env.CLUB_PHONE?2340:1920,height:1080}});
for(const f of fs.readdirSync(__dirname).filter(f=>f.endsWith('.html')).filter((f,i)=>i%3==k)){await p.goto('file://'+__dirname+'/'+f);await p.evaluate(()=>window.Done);await p.screenshot({path:__dirname+'/'+f.replace('.html','.png')})}}));await b.close()})()""")
subprocess.run(['node', out / 'shoot.js'], check=True)
sys.exit(failed)
