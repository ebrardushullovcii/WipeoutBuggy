"""The airport's own models: what falls out of Flight 9, the belts' arrows and buttons, the animals, King Kelvin in the security line and the hats. See docs/map-pieces.md."""
_still = lambda *names, **more: {n: dict(root=n + '_LOD0', **more) for n in names}
PIECES = {
    'map-airport/airport-pieces/airport-pieces': dict(
        **_still(*(f'Suitcase_{i}' for i in range(1, 6))),
        **_still('Belt_Arrow', 'Belt_Arrow_Back', 'Button_Base', 'Button_Ready', 'Button_Rest', shadow=0),
        Pigeon={}, Mole={}, **_still('Mole_Hill', shadow=0)),
    'map-airport/airport-king/airport-king': dict(King={}, **_still('Security_Gate', 'Security_Table')),
}
# Won here, worn on every map
HATS = {'map-airport/airport-hats/airport-hats': dict(Hat_CaptainCap={}, Hat_Windsock={}, Hat_ControlTower={})}
LOOPS = r'_(Walk|Idle|Fly|Line)$'
