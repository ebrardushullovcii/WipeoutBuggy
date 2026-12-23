def ed(f, rs):
    s = open(f).read()
    for a, b in rs:
        assert a in s, (f, a[:60])
        s = s.replace(a, b)
    open(f, 'w').write(s)

ed('../prep.html', [
    ("shell('towers','tank-hero','blur')", "shell('towers','drive-jump','blur')"),
    ("[[1500,640]", "[[1396,590]"),
])
ed('../result.html', [
    ("scale(1.1) translate(-5%,3%)", "scale(1.2) translate(8.200%,4%)"),
    ("${car?'drive-open':'tank-hero'}.jpg", "${car?'drive-jump':'overview'}.jpg"),
    (".bts{display:flex;gap:22px;margin-top:24px}", ".bts{display:flex;gap:22px;margin-top:58px}"),
    ("top:70px;width:860px;padding:44px", "top:56px;width:860px;padding:40px"),
    (".ln.tot{border:0;font:400 32px Sign;", ".ln.tot{border:0;font:400 30px Sign;white-space:nowrap;"),
    (".burst{position:absolute;left:-30px;bottom:-30px;width:1130px", ".burst{position:absolute;left:-190px;bottom:-60px;width:1420px"),
    (".sum{left:40px;top:262px", ".sum{left:40px;top:232px"),
])
ed('tools/tank.js', [
    ("for(const st of [0,1,2,3])for(const [v,y,e] of [['front',0,4],['side',-24,8]])", "for(const st of [3])for(const [v,y,e] of [['wide',0,6]])"),
    ("[[-20,0,-20],[20,31,20]]", "[[-36,0,-10],[36,30,10]]"),
    ("shot(1400,1150", "shot(1800,900"),
])
