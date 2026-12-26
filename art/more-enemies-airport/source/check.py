"""The desert's check.py on the airport files: skeleton, clips, names and limits have to be the coast's, and the GLBs have to match. blender -b -P check.py -- small-surfer"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
borrow.run('check', [('-desert', '-airport')], globals())
