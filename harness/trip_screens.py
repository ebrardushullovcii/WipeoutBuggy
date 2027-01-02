#!/usr/bin/env python3
"""Pictures of Road Trip's own screens, without Unreal: python3 harness/trip_screens.py [out folder] [garage, for only the pages of the garage, or newcomer, for the first eight trips of somebody new]
The game paints, and a page draws the same again: words, plates, pictures and places are the real ones. Needs fontTools, Pillow and Node with Playwright."""
import pathlib, subprocess, sys
from fontTools.ttLib import TTFont
from PIL import Image

repo = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/trip_screens"); out.mkdir(parents=True, exist_ok=True)
rows = []
for f in ("BowlbyOne-Regular", "BarlowSemiCondensed-Bold", "BarlowSemiCondensed-ExtraBold", "BarlowSemiCondensed-Black"):
    font = TTFont(repo / f"art/screens/fonts/{f}.ttf"); cmap, wide, em = font.getBestCmap(), font["hmtx"], font["head"].unitsPerEm
    rows += [wide[cmap[c]][0] / em if c in cmap else 0 for c in range(256)] + [font["hhea"].ascent / em, -font["hhea"].descent / em]
(out / "widths.txt").write_text(" ".join(f"{w:.4f}" for w in rows))
photos = [p for d in ("screens/img/bg", "screens/ways", "road-trip/lands", "screens/islands") for p in sorted((repo / "art" / d).glob("*.jpg"))]
(out / "photos.txt").write_text("".join(f"{p.stem} {p} {Image.open(p).width} {Image.open(p).height}\n" for p in photos))
for old in out.glob("*.html"): old.unlink()
subprocess.run([repo / "harness/build/play", "tripscreens", repo, out] + sys.argv[2:3], check=True)
(out / "shoot.js").write_text("""const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080}});
for(const f of fs.readdirSync(__dirname).filter(f=>f.endsWith('.html'))){await p.setViewportSize({width:f.startsWith('laptop-')?1728:f.startsWith('square-')?1440:f.startsWith('wide-')?2560:1920,height:1080});await p.goto('file://'+__dirname+'/'+f);await p.evaluate(()=>window.Done);await p.screenshot({path:__dirname+'/'+f.replace('.html','.png')})}await b.close()})()""")
subprocess.run(["node", out / "shoot.js"], check=True)
print("\n".join(str(p) for p in sorted(out.glob("*.png"))))
