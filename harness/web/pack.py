"""Puts the page, the game and the models into one file that opens with a double click. python pack.py <folder with node_modules: three and esbuild> [file to write]"""
import base64, gzip, json, pathlib, subprocess, sys
here = pathlib.Path(__file__).parent; out = here / 'out'; mods = pathlib.Path(sys.argv[1])
js = subprocess.run([str(mods / 'node_modules/.bin/esbuild'), str(here / 'page.js'), '--bundle', '--minify', '--format=esm', '--target=es2022'], env={'NODE_PATH': str(mods / 'node_modules'), 'PATH': '/usr/bin:/bin:/opt/node22/bin'}, capture_output=True, text=True)
if js.returncode: sys.exit(js.stderr)
NAMES = ('trip.wasm', 'scenery.bin', 'scenery.json', 'models.bin', 'models.json', 'icons.json', 'sounds.bin', 'sounds.json', 'screens.bin', 'screens.json', 'photos.bin', 'photos.json') + tuple(sorted(f.name for f in out.glob('car-*.glb')))
if '--site' in sys.argv:  # the same as separate files, for a web server: python pack.py <node_modules' folder> --site <folder>
    site = pathlib.Path(sys.argv[sys.argv.index('--site') + 1]); (site / 'files').mkdir(parents=True, exist_ok=True)
    (site / 'trip.js').write_bytes((out / 'trip.js').read_bytes()); (site / 'page.js').write_text(js.stdout)
    size = {}
    for f in NAMES: b = gzip.compress((out / f).read_bytes(), 9, mtime=0); size[f] = len(b); (site / 'files' / (f + '.bin')).write_bytes(b)
    # What the title needs comes all at once, and the bar shows how much of it is here.
    first = {n: size[n] for n in ('models.bin', 'trip.wasm', 'car-Buggy.glb', 'icons.json', 'scenery.bin', 'models.json', 'scenery.json', 'screens.bin', 'screens.json', 'photos.json')}
    (site / 'index.html').write_text((here / 'page.html').read_text() + '''<script>{
	const first = ''' + json.dumps(first) + ''', all = Object.values(first).reduce((a, b) => a + b), bar = document.getElementById('loaded'), word = document.getElementById('loading'), ready = {}; let have = 0;
	const load = async (n, tries = 3) => { let mine = 0; try {
		const r = await fetch('files/' + n + '.bin'); if (!r.ok) throw Error(n + ' ' + r.status);
		const count = new TransformStream({ transform(c, to) { if (first[n]) { mine += c.length; have += c.length; bar.style.width = Math.min(100, 100 * have / all) + '%'; word.textContent = have >= all ? 'Starting the engine…' : 'Packing the car… ' + Math.floor(100 * have / all) + '%'; } to.enqueue(c); } });
		return await new Response(r.body.pipeThrough(count).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
	} catch (e) { have -= mine; if (tries > 1) return load(n, tries - 1); word.textContent = 'The connection broke off. Reload the page to try again.'; throw e; } };
	for (const n in first) ready[n] = load(n), ready[n].catch(() => {});
	window.FILES = n => { const r = ready[n] || load(n); delete ready[n]; return r; };
}</script>\n<script src="trip.js"></script>\n<script type="module" src="page.js"></script>\n''')
    sys.exit()
files = ''.join(f'<script type="text/plain" id="file-{f}">{base64.b64encode(gzip.compress((out / f).read_bytes(), 9)).decode()}</script>\n' for f in NAMES)
load = '''<script>window.FILES = async n => { const s = atob(document.getElementById('file-' + n).textContent), b = new Uint8Array(s.length); for (let i = 0; i < s.length; ++i) b[i] = s.charCodeAt(i); return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };</script>\n'''
safe = lambda t: t.replace('</script', '<\\/script')
to = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else out / 'road-trip.html'
to.write_text((here / 'page.html').read_text() + files + load + '<script>' + safe((out / 'trip.js').read_text()) + '</script>\n<script type="module">' + safe(js.stdout) + '</script>\n')
print(to, round(to.stat().st_size / 1e6, 1), 'MB')
