import json, urllib.request
def ed(f, rs):
    s = open(f).read()
    for a, b in rs:
        assert a in s, (f, a[:60])
        s = s.replace(a, b)
    open(f, 'w').write(s)

ed('../build.html', [
    ('data-f data-act="fix"', 'data-f data-noduck data-act="fix"'),
    ('data-f data-act="free"', 'data-f data-noduck data-act="free"'),
    ('data-f data-act="buy"', 'data-f data-noduck data-act="buy"'),
    ('data-f data-act="wait"', 'data-f data-noduck data-act="wait"'),
    ('.obar{height:32px', '.opt.focus{box-shadow:0 0 0 4px var(--ink),0 0 0 11px var(--cream),0 0 0 15px var(--ink)!important}.obar{height:32px'),
])
ed('../race.html', [(".trk .to{position:absolute;left:26px;bottom:18px;", ".trk .to{position:absolute;left:26px;bottom:15px;"), ("font:900 38px/1 Road}.trk", "font:900 32px/1 Road}.trk")])
ed('../README.md', [
    ("It hops onto whatever is selected, so you never lose your place on a TV.", "It hops onto whatever is selected, so you never lose your place on a TV. Where it would cover text (loot signs, buy buttons, small tiles), a thick ring does the job alone."),
    ("The 400-surfer scene and the changing cannon", "Some race pictures use a front or side camera, so the hit call overlaps the car there. With the chase camera it doesn't. The 400-surfer scene and the changing cannon"),
])
u = 'https://api.github.com/repos/game-icons/icons/git/trees/master?recursive=1'
t = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8'}), timeout=40))['tree']
print([x['path'] for x in t if x['path'].endswith('/fire.svg') or x['path'].endswith('/bullseye.svg')])
