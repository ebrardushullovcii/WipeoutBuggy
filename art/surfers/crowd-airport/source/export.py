"""Writes ../surfer-airport.glb: 24 meshes, one skeleton, one material, 11 clips. blender -b -P export.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow; borrow.run('export.py', [('surfer-crowd', 'surfer-airport')], globals())
