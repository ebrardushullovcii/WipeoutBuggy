def ed(f, rs):
    s = open(f).read()
    for a, b in rs:
        assert a in s, (f, a[:60])
        s = s.replace(a, b)
    open(f, 'w').write(s)

ed('../css/hud.css', [
    (".slot{position:relative;width:86px;height:86px}.slot.sm{width:66px;height:66px}", ".slot{position:relative;width:72px;height:72px}.slot.sm{width:58px;height:58px}"),
    (".slots{padding:14px 22px 24px 16px;", ".slots{padding:12px 20px 20px 14px;"),
    (".slots .srow+.srow{margin-top:14px}", ".slots .srow+.srow{margin-top:12px}"),
])
ed('../css/ui.css', [
    ("paint-order:stroke fill;line-height:1;filter", "paint-order:stroke fill;stroke-linejoin:round;letter-spacing:.035em;line-height:1;filter"),
    (".lined{-webkit-text-stroke:9px var(--ink);paint-order:stroke fill}", ".lined{-webkit-text-stroke:9px var(--ink);paint-order:stroke fill;stroke-linejoin:round}"),
])
ed('../js/ui.js', [("hud?[[720,.8]", "hud?[[720,.76]")])
ed('../drive.html', [
    (".shot .world>img.bg{animation:none}", ".shot .world>img.bg{animation:none}\n/* these two renders have the car off centre; the real chase camera keeps it in the middle */\n.world>img.bg.mid{width:120%;height:120%;left:41%;top:46%}"),
    ('<img class="bg" src="img/bg/${d.bg}.jpg">', '<img class="bg${/late|tank/.test(d.bg)?\' mid\':\'\'}" src="img/bg/${d.bg}.jpg">'),
])
ed('../result.html', [
    ('<div class="world"><img class="bg" src="img/bg/late.jpg">', '<div class="world"><img class="bg" style="width:120%;height:120%;left:41%;top:46%" src="img/bg/late.jpg">'),
])
ed('../build.html', [
    ("animation:blink .9s infinite}.mt .cells i.m", "animation:soft .9s infinite}@keyframes soft{50%{opacity:.6}}.mt .cells i.m"),
    ("0 0/140px 240px;animation:sea", "0 0/140px 400px repeat-x;animation:sea"),
])
