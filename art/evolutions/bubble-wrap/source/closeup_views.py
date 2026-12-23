BW, BB = 'evolutions/bubble-wrap/bubble-wrap.blend', 'more-weapons/bubble-blower.blend'
PARTS = ('Wrap_Film', 'Wrap_Tape', 'Wrap_Labels', 'Wrap_Bumps_1', 'Wrap_Bumps_2', 'Wrap_Bumps_3')
def W(clip_='Wrap_Float', f=1, M=I4, parts=PARTS): return [(still(BW, n, clip_, f), M) for n in parts]
def tuba(M=I4): return [(still(BB, n, 'Tuba_Blow', 12), M @ T((-.76, -1.24, 1.165), (0, 0, 32))) for n in ('Tuba_Horn', 'Tuba_Bell', 'Tuba_Puffer', 'Tuba_Tail', 'Tuba_Fin_L', 'Tuba_Fin_R')]
def on_skin(az, extra=.20): a = radians(az); extra += .55 * (1 - smoothstep(.60, .97, cos(a))); d = V((sin(a), -cos(a), 0)); r = 1 / sqrt((d.x / 2.6) ** 2 + (d.y / 3.2) ** 2) * .985 + extra; return T((d.x * r, d.y * r, 0), (0, 0, az + 180))
VIEWS.update({
    'around-the-car': (lambda: buggy() + tuba() + W(), -32, 11, 1.4, 1.10, None), 'from-behind': (lambda: buggy() + tuba() + W(), 205, 22, 1.3, 1.10, None),
    'skin': (lambda: buggy() + tuba() + W(), 206, 9, 1.4, .95, lambda p: p.y > 1.9 and -2.6 < p.x < .3 and .2 < p.z < 2.5),
    'against-the-skin': (lambda: W('Wrap_Hit_Front', 5, parts=[n for n in PARTS if n != 'Wrap_Labels']) + [surfer(l, 'Surfer_Boing', 5, on_skin(a)) for l, a in (('luna', 0), ('bo', -34), ('coco', 36))], 178, 7, 1.5, 1.02, lambda p: p.y < -1.9 and abs(p.x) < 2.6 and p.z < 2.3),
    'surfer-boing': (lambda: [surfer(l, 'Surfer_Boing', f, T((2.0 * i, 0, 0), (0, 0, 60))) for i, (l, f) in enumerate((('coco', 4), ('coco', 9), ('coco', 13), ('coco', 18), ('coco', 24), ('coco', 37)))], 0, 8, 3.2, 1.05, None),
    'burst': (lambda: buggy() + tuba() + W('Wrap_Burst', 9, parts=('Wrap_Labels', 'Wrap_Burst')), -32, 11, 1.4, 1.05, None)})
