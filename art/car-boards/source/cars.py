"""Loads the finished cars without their stages. They are only read."""
import os

import bpy
from common import ART

FILES = {'Buggy': 'hero-buggy/buggy.blend', 'Motorcycle': 'motorcycle/motorcycle.blend', 'Monster Truck': 'monster-truck/monster-truck.blend',
         'Tow Truck': 'tow-truck/tow-truck.blend', 'Ice Cream Truck': 'ice-cream-truck/ice-cream-truck.blend', 'Shopping Cart': 'finds/shopping-cart.blend'}
STAGE = ('Backdrop', 'Beach', 'Islets', 'Palms', 'Sand', 'Sky', 'Shoreline', 'Tidal', 'Waves', 'Lost_wheel', 'Bricks', 'Receipt', 'Rack_', 'Spot_')


def load(name):
    """Gives an empty that carries the whole car, and its meshes."""
    with bpy.data.libraries.load(os.path.join(ART, FILES[name])) as (a, b): b.objects = a.objects
    root = bpy.data.objects.new(name + ' car', None); bpy.context.scene.collection.objects.link(root)
    keep = [o for o in b.objects if o and o.type in ('MESH', 'EMPTY') and 'LOD' not in o.name and (o.name.startswith('Beach pennant') or not o.name.startswith(STAGE))]
    for o in keep:
        bpy.context.scene.collection.objects.link(o); o.hide_render = False
        if o.parent not in keep: o.parent = root
    return root, [o for o in keep if o.type == 'MESH']
