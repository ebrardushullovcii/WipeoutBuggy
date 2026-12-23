"""Quick look at any posed pieces: python run.py look name az el px spp [tx,ty,tz,view | -] piece:clip:frame:x:y:z:turn:size ..."""
name, az, el, px, spp, aim_ = ARGS_[:6]; s = fresh()
for q in ARGS_[6:]:
    m, c, f, x, y, z, r, k = q.split(':'); bring_in(ROOT + '/%s.blend' % FILE, [m], c, f, T([float(x), float(y), float(z)], (0, 0, float(r)), float(k)))
FLOOR = 0
t = None if aim_ == '-' else [float(x) for x in aim_.split(',')]
closeup(name, float(az), float(el), t and t[:3], t and t[3], int(px), 1.4 if t is None else 1., int(spp))
