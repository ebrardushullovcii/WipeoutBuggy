"""The three cars, in the words of last-weapons/source/cars.py. hem: where the sheet ends above the ground. kx, ky: how much of it hangs down. grow: extra cloth, so it sinks in between things."""
exec(compile(open(LAST + '/source/cars.py', encoding='utf8').read(), 'cars.py', 'exec'))
CARS = {
    'tow': dict(file='tow-truck/tow-truck.blend', coll='TOW TRUCK', skip=(), limit=400, grow=.03),
    'icecream': dict(file='ice-cream-truck/ice-cream-truck.blend', coll='ICE CREAM TRUCK', skip=(), limit=400, grow=.09, ky=.74, mesh=.075),
    'cart': dict(file='finds/shopping-cart.blend', coll='find Cart', skip=(), limit=400, grow=.03, mesh=.07, ky=.64, kx=.62),
}
