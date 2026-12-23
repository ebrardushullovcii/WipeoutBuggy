"""Check picture of the hops: python hop_look.py -> work/hop.png"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'sheet.py'), encoding='utf8').read())
begin(); collection('Look')
for f in ('surfer-hop', 'breaker-hop'):
    with bpy.data.libraries.load(ROOT + '/%s.blend' % f) as (a, b): b.objects = a.objects
    for o in b.objects: COL.objects.link(o)
F = (1, 3, 6, 10, 14, 18, 22, 24)
sheet(8, ['Surfer_BeatHop:%d:20:4:0,0,1.5:3.4:Kip' % f for f in F] + ['Breaker_BeatHop:%d:20:4:0,0,1.6:3.8:Knuckles' % f for f in F], WORK + '/hop.png', 240)
