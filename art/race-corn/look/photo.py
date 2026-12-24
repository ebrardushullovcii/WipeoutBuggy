"""Pictures of the finished race, with the same car, camera and corn as source/render.py, which this borrows.

  python look/photo.py [view ...]          from art/race-corn. PCT, SPP and OUT are optional. Views are the ones there, or the names in MORE, or drive-<station>"""
import os, sys
code = open('source/render.py').read()
for a, b in (("'race-corn.blend'", "os.getenv('SAVE_AS', 'race-corn-look.blend')"), ("'../map-corn/plants/corn.blend'", "'../map-corn/look/plants/Corn.blend'"), ("'renders'", "'work/look'")): assert a in code, a; code = code.replace(a, b)
MORE = """
VIEW |= {'11-runway': (road(JUMP_AT[2] + 34, -2), 0, 0, [road(JUMP_AT[2] + 58, 3)], [], 1.8, 1), '12-hole': (road(L + 14, 0), 0, 0, [], [], 1.8, 1), '13-over-the-fence': (road(JUMP_AT[2] + 7, 0), 1.2, .1, [], [], .6, 1), '14-over-the-tractor': (road(JUMP_AT[1] + 5, 0), 1., .1, [], [], .2, 0), '15-lap-line': (road(LAP0 - 22, 0), 0, 0, [], [], 2.2, 0), '16-butter': (road(LAP0 + 352, 0), 0, 0, [], [], 2., 0), '17-hay': (road(LAP0 + 26, 0), 0, 0, [], [], 1.8, 0), '18-ditch': (road(JUMP_AT[0] - 40, 0), 0, 0, [], [], 1.8, 0)}
AIR = {'high': ((-60, -330, 190), (190, 90, 0), 24), 'airport': ((60, 262, 34), (-300, 262, 8), 24), 'barn': ((300, 120, 45), (328, 172, 14), 28), 'west-end': ((-10, 200, 24), (-170, 248, 12), 24)}
"""
a = "o.instance_type = 'VERTS'; o.show_instancer_for_render = False;"; assert a in code; code = code.replace(a, a + " o.location.z = .17 if n == 'flat' else 0;")          # the game lays flat corn onto the lane, not onto the ground below it
i = code.index('s.render.image_settings.file_format'); code = code[:i] + MORE + code[i:]
a = "    if name == 'map':"; assert a in code
code = code.replace(a, "    if name in AIR:\n        e, to, lens = AIR[name]; corn(BOTH, (9000, 0) if name != 'barn' else e); cam.data.type = 'PERSP'; cam.data.lens = lens; cam.location = e; cam.rotation_euler = (V(to) - V(e)).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = 1600, 900\n    elif name == 'map':")
exec(compile(code, 'source/render.py', 'exec'))
