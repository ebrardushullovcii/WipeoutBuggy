"""Pictures on the real coast map.  python shot.py -- road|driver [percent] [samples]      FAR=1 with driver: the same crowd through a long lens, on the pair at 50 metres
Uses the scene tools of ../../new-enemies/source/shot.py. The map file is only read. The PNG goes to work, at 100 percent there is also a JPG under 400 KB in renders."""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf8').read())
OLD = ART + '/new-enemies'; text = open(THEIRS + '/shot.py', encoding='utf8').read(); first = "exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())"; assert text.count(first) == 1 and text.endswith('exec(SCENE)\n')
exec(compile(text.replace(first, 'pass')[:-len('exec(SCENE)\n')], 'shot', 'exec'))
def pair(clip_, f, d=0, where='coast'):
    """Both of them, frozen on the same frame, in the pair's space."""
    out = []
    for who, s, x in (('left', 'L', .5), ('right', 'R', -.5)):
        n = 'twin-%s_LOD%d' % (who, d); m = cast('twins-' + where, [n], clip_ + '_' + s, f, os.path.dirname(SRC))[0][n]; m.transform(Matrix.Translation((x, 0, 0))); out.append(m)
    return out
def stand(ms, q, turn=0, k=1.1): return put(ms, Matrix.Translation(on(q)) @ T(r=(0, 0, turn), s=k))
exec(SCENE)
if PCT >= 100:
    i = bpy.data.images.load(OUT + '/' + NAME + '.png'); s = S.render.image_settings; s.file_format = 'JPEG'; v = S.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; v.gamma = 1; path = os.path.dirname(SRC) + '/renders/%s.jpg' % NAME
    for q in range(94, 40, -4):
        s.quality = q; i.save_render(path)
        if os.path.getsize(path) < 395000: break
    print('JPG', path, q, os.path.getsize(path) // 1000, 'KB')
