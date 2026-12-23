"""Pictures on the coast map: python stage.py <scene> [percent] [samples] [folder]     scene: butt, chase ... with -above for the building view, or -all for both

Same map, light, camera, car and crowd as the road items and the weapons. The scenes are in this folder.
"""
import os

__file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(__file__), '..', '..', 'road-items', 'source', 'stage.py'), encoding='utf8').read())
