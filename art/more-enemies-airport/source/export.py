"""Writes the GLB files the game reads, with the desert's export.py. blender -b -P export.py -- small-surfer kite-surfer crowd-carrier tower-breaker"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
borrow.run('export', [('-desert', '-airport'), ('[:-13]', '[:-14]')], globals())
