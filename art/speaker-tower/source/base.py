"""The base tower: stage, flip chart and Max in powder blue. Runs inside build.py after figure.py."""
# ---- stage
lat(O, Z, [(-.8, 3.92), (STAGE - .22, 3.92), (STAGE - .20, 4.0), (STAGE - .04, 4.0), (STAGE, 3.94)], 'walnut', 56, True, colors=lambda i, j: 'gold' if j in (1, 2, 3) else 'walnut', rep=6)
planar([(3.94 * cos(tau * i / 56), 3.94 * sin(tau * i / 56)) for i in range(56)], Z * (STAGE + .012), X, Y, 'deck', 8.0); ring(Z * .10, Z, 3.95, .10, 'gold', 56, 6)
for i in range(30): a = tau * i / 30; ball(polar(a, 3.95) + Z * .50, .14, 'bulb', 9, 6)
for i in range(5):                                  # footlights
    a = radians(-90 + (i - 2) * 25); p = polar(a, 3.55) + Z * STAGE; out = polar(a); shell(p + Z * .02, (.36, .36, .36), 'gold', 0, 89, 14, 4, (out, Z.cross(out), Z), .04); ball(p - out * .12 + Z * .16, (.20, .20, .20), 'bulb', 10, 6)
p = V((-.55, -3.96, .98)); d = V((-.12, -1, .10)).normalized(); u = Z.cross(d).normalized(); slab(p, u, d.cross(u), d, rect(1.92, 1.92, .16), .14, 'navy', .03); sticker(p + d * .08, d, 1.86, 1.86, 'plate')
done('MV_Stage', O)
# ---- flip chart
CH = V((3.05, -2.87, STAGE)); cd = V((-.10, -1, .16)).normalized(); cu = Z.cross(cd).normalized(); cv = cd.cross(cu); CW, CHH = 2.46, 2.77; CT = CH + cv * 4.72
for s in (1, -1):                                   # the outer leg is longer and stands on the ground beside the stage
    foot, tip = CH + cu * s * .92 - cd * .25, CT + cu * s * .42 - cd * .16 + cv * .30
    if hypot(foot.x, foot.y) > 3.8: foot += (foot - tip) * (STAGE - .06) / (tip.z - foot.z)
    pipe([foot, tip], .10, 'handwood', 8); ball(foot + Z * .06, .15, 'rub', 8, 5)
pipe([CH + Y * 1.35, CT - cd * .22 + cv * .1], .09, 'handwood', 8); C0 = CT - cv * (CHH / 2 + .12); slab(C0 - cd * .12, cu, cv, cd, rect(CW + .26, CHH + .36, .10), .12, 'walnut', .03); slab(C0 - cd * .02, cu, cv, cd, rect(CW, CHH, .02), .10, 'paper', .01)
slab(CT + cd * .05, cu, cv, cd, rect(CW + .2, .24, .05), .16, 'gold', .03); slab(C0 - cv * (CHH / 2 + .20) + cd * .10, cu, cd, cv, rect(CW + .2, .34, .04), .10, 'walnut', .02)
for i, m in enumerate(('coral', 'navy', 'teal')): q = C0 - cv * (CHH / 2 + .09) + cd * .14 + cu * (-.8 + i * .55); rod(q, q + cu * .42, .07, m, 8, .01)
done('MV_Chart', CH, 'MV_Stage')
for n in SHEETS:                                    # one page each, a little curled at the bottom
    top_ = CT - cv * .10 + cd * .045; rows = [[top_ - cv * CHH * q + cu * CW * x + cd * .20 * max(0, q - .78) ** 1.5 * 3 for x in (-.5, .5)] for q in (1, .93, .86, .78, 0)]; hs = (1, .93, .86, .78, 0)
    grid(rows, 'sheet' + n, lambda j, i: (i, 1 - hs[j])); grid([[p - cd * .006 for p in r] for r in rows], 'paper', flip=True); done('MV_Sheet_' + n, top_, 'MV_Chart')
# ---- Max
legs(); trousers('MV_Trousers', 'suit', 'suitdark'); belly()
slab(V((0, -1.47, 5.62)), X, Z, F, rect(2.30, 1.55, .12), .12, 'navy', .02); sticker((0, -1.535, 5.62), F, 2.22, 1.47, 'panel')
for i, (x, t) in enumerate(((-.666, -40), (0, 25), (.666, 130))): c = V((x, -1.54, 5.62 + .07 * 1.47)); lat(c, F, [(0, .25), (.05, .25), (.06, .20), (.26, .18), (.30, .14)], 'gold', 16); a = radians(t); slab(c + F * .31 + V((sin(a), 0, cos(a))) * .08, V((cos(a), 0, -sin(a))), V((sin(a), 0, cos(a))), F, rect(.05, .16, 0), .03, 'coral')
done('MV_Knobs', WAIST, 'MV_Torso')
chest(); tie(); jacket('MV_Jacket', 'suit', 'suitdark'); head(); conepart('MV_Cone', MOUTH + F * .52, 1.0, 'cone', 'gold', 'MV_Head'); eyes('MV_', parent='MV_Head'); hair('MV_Hair'); headset()
arm('MV_', -1, mx(SHOULDER, -1), (-7.1, -3.2, 10.9), (-7.2, 1.0, 6.0), 'suit', 'suitdark', palm=(1, .2, -.4), shapes=('point', 'thumb', 'fist'))
arm('MV_', 1, SHOULDER, (6.9, -2.7, 7.6), (7.8, 1.6, 6.2), 'suit', 'suitdark', fingers=(.72, -.62, .30), palm=(-.10, -.45, 1), shapes=('open', 'point'), watch=True)
