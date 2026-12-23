"""Atlas layout of Walkies, 2048 x 2048, origin top left. It starts as the map of the tornado drift, so everything he already wore keeps its place.
SW lists what was painted over: name: (bottom colour, top colour, roughness, metallic)"""
import os

_ = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'more-weapons', 'source', 'regions.py'), encoding='utf8').read(), _)
R = dict(_['R'])
SW = {
    'coral': ('04706c', '17b8a6', .42, 0),          # the trim of his boxers, so the red collar stands out
    'pink': ('4a2a92', '8d63dc', .45, 0), 'pinkdk': ('2c1560', '5b34a8', .45, 0), 'pinklt': ('a68bea', 'e2d8ff', .45, 0), 'foam': ('8f86ad', 'd8d2ec', .60, 0),
    'rock': ('38276a', '9a86cc', .95, 0), 'rockdk': ('281a50', '7060a4', .95, 0),       # storm cloud
    'dino': ('8e0f1c', 'e32636', .38, 0), 'dinodk': ('4c0710', '8e1220', .45, 0),       # red leather and its edge
    'dinolt': ('ffa800', 'ffd800', .40, 0),                                             # lightning
    'chrome': ('8796a4', 'f2f8fa', .18, .9),
}
R['webbing'] = R['drum']
