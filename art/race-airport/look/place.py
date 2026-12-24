"""Puts the finished look into the plain race while the game imports it. Game/Tools/export_race.py calls place(), because Game/Tools/races/FinalBoardingCall.json names this file.

The road, the jumps, the markers and everything that stops a car stay the plain race's. Solid things only change their name to "... _Solid":
the game then keeps them for bumping into and never draws them, and the new models stand in the same places without collision."""
import os
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def place(look=os.path.join(HERE, 'look.blend')):
    db = bpy.data; cols = {c.name[:2]: c for c in bpy.context.scene.collection.children}
    # The ground gets new colours. The old ones move to a second layer, which tells the game how the car grips there
    me = db.objects['Headlands • ground'].data; n = len(me.vertices); old = me.color_attributes['Dye']; a = np.empty(n * 4, 'f'); old.data.foreach_get('color', a)
    me.color_attributes.new(name='Kind', type='BYTE_COLOR', domain='POINT').data.foreach_set('color', a)
    im = db.images.load(os.path.join(HERE, 'ground.png')); w, h = im.size
    if w * h != n: raise RuntimeError('the ground has changed: run look/paint.py and look/look.py again')
    px = np.empty(n * 4, 'f'); im.pixels.foreach_get(px); db.images.remove(im); px = px.reshape(h, w, 4)[::-1].reshape(-1, 4).copy(); px[:, :3] **= 2.2; px[:, 3] = 1; me.color_attributes['Dye'].data.foreach_set('color', px.astype('f').ravel())
    # What stops a car stays, unseen. Everything else that's plain makes room
    for c in ('02', '07', '08', '12', '13'):
        for o in list(cols[c].objects):
            if c == '07' and o.get('solid'):
                if not o.data.name.endswith('_Solid'): o.data.name = o.data.name + '_Solid'
                o.hide_render = True
            else: db.objects.remove(o)
    db.orphans_purge(do_recursive=True)
    with db.libraries.load(look) as (have, want): want.objects = have.objects; want.worlds = have.worlds
    for o in want.objects:
        c = o['look']
        if c == '09':                                                                        # what the game moves keeps its place and gets the new model
            name = o['stands_for']
            for t in [t for t in cols['09'].objects if t.name == name]: t.data = o.data
            db.objects.remove(o)
        else: cols[c].objects.link(o)
    if want.worlds: bpy.context.scene.world = want.worlds[0]
    s = bpy.context.scene; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Punchy'; s.view_settings.exposure = .7
    bpy.context.view_layer.update()
