"""What isn't part of the tower itself: the cassette, the sweatband for the other towers and its sweat. Runs inside build.py after audiobook.py."""
# the cassette in his hand, one for each set of arms. It shows only while he throws
for pre in ('MV_', 'B3_', 'B6_', 'A3_'):
    S_, E1, H1_, _ = POSE[pre + 'R']; w = (H1_ - E1).normalized(); u = F - w * F.dot(w); u = u.normalized(); cassette(H1_ + w * 1.25, u.cross(w) * -1, w, u, 1.75, m='navy'); o = done(pre + 'Tape', H1_ + w * .3, pre + 'Forearm_R'); o['shown'] = False
# the cassette for the car's roof: 0.6 m, on a rubber sucker. Origin where the sucker touches the roof
AT = V((60, 0, 0)); W1 = .62; TILT = Matrix.Rotation(radians(-14), 3, 'X'); tu, tv, tw_ = X, TILT @ Z, TILT @ F; TC = AT + Z * .385
lat(AT, Z, [(0, .20), (.02, .205), (.05, .17), (.075, .09), (.12, .055), (.16, .055)], 'orange', 18); box(AT + V((0, 0, .175)), (.40, .15, .05), 'navy', .012); cassette(TC, tu, tv, tw_, W1, m='navy', thick=.15); face_ = W1 * .075
i = len(G.vs); e = face_ + .004; G.vs.extend([TC - tu * a * W1 + tv * b * W1 * .64 - tw_ * e for a, b in ((-.43, -.24), (.43, -.24), (.43, .43), (-.43, .43))]); face([i, i + 1, i + 2, i + 3], 'label', [(.065, .245), (.935, .245), (.935, .935), (.065, .935)], False)      # readable from the driver's seat too
o = done('X_Cassette', AT)
for s, n in ((1, 'L'), (-1, 'R')):
    c = TC + tu * s * W1 * .185 - tv * W1 * .018
    for q in (1, -1): lat(c + tw_ * q * (face_ + .002), tw_ * q, [(0, .055), (.016, .055), (.018, .032), (.006, .030)], 'white', 14); [box(c + tw_ * q * (face_ + .012) + (tu * cos(a) + tv * sin(a)) * .026, (.016, .016, .014), 'white', ax=(tu * cos(a) + tv * sin(a), tw_, tv * cos(a) - tu * sin(a))) for a in [tau * k / 3 for k in range(3)]]
    o = done('X_Cassette_Reel_' + n, c, 'X_Cassette')
# the sweatband: outer radius about 1, so its scale is the size of the head it goes around
AT = V((64, 0, 0)); n = 44; prof = [(.94, -.20), (1.02, -.235), (1.085, -.17), (1.105, 0), (1.085, .17), (1.02, .235), (.94, .20)]; vv = (.02, .10, .24, .5, .76, .90, .98)
base_ = len(G.vs); G.vs.extend([AT + polar(tau * i / n, r * (1 + .008 * sin(i * 2.4))) + Z * z for r, z in prof for i in range(n)])
for j in range(len(prof) - 1):
    for i in range(n): q = (i + 1) % n; face([base_ + j * n + i, base_ + j * n + q, base_ + (j + 1) * n + q, base_ + (j + 1) * n + i], 'towel', [(tw(i * 8 / n + 1e-6), vv[j]), (tw((i + 1) * 8 / n - 1e-6), vv[j]), (tw((i + 1) * 8 / n - 1e-6), vv[j + 1]), (tw(i * 8 / n + 1e-6), vv[j + 1])])
done('X_Band', AT)
AT = V((67, 0, 0)); lat(AT - Z * .16, Z, [(0, .02), (.03, .09), (.11, .14), (.20, .12), (.32, .05), (.42, .005)], 'suit', 12); done('X_Sweat', AT)
