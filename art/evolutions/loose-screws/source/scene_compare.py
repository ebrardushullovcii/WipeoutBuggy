"""Level 5 on the left, Loose Screws on the right, all eight on the wheels. Run by stage.py."""
LS = HOME + '/loose-screws.blend'; MW = AR + '/more-weapons/saw-wheels.blend'
stretch(3, 430, back=9.6, side=.2, up=6.8, look=(3.4, 0, .4))
look('kip', 'Run', 1)
car.location = road(1.2, -3.8)[0] + Z * .02; bpy.context.view_layer.update(); LEFT = car.matrix_world.copy()
other = buggy(road(1.2, 3.8)[0] + Z * .02, car.rotation_euler.z); bpy.context.view_layer.update(); RIGHT = other.matrix_world.copy()
LONG = 2.85      # level 5: the README of more-weapons has the sum, 5.2 m of reach from the middle of the car
for i, (x, y, z, a) in enumerate(((1.19, -1.045, .493, -16), (1.225, 1.04, .569, 16), (-1.19, -1.045, .493, 196), (-1.225, 1.04, .569, 164))):
    H = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(a), 4, 'Z')
    M = LEFT @ H; [place(still(MW, 'SawFish_' + n, None, 1), M) for n in ('Hub', 'Body')]
    nose = lib(MW)['SawFish_Nose']; at_ = nose.matrix_world.translation; place(still(MW, 'SawFish_Nose', None, 1), M @ Matrix.Translation(at_) @ Matrix.Scale(LONG, 4, X) @ Matrix.Translation(-at_))
    M = RIGHT @ H; place(still(LS, 'SawHub_Mesh', 'Hub_Hold', 5), M); place(still(LS, 'RoundSaw_Mesh', 'Round_Cut', 1 + 2 * i), M @ Matrix.Translation((1.32, 0, 0)))
crowd(90, [(m, s_, 5) for m in (0, 3, 6) for s_ in (-4.5, 4.5)], [], near=14, far=62)
views('compare', lens=27)
