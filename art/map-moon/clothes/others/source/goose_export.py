"""Writes car-hunter-moon.glb and its three lighter ones with the export of ../../../../car-hunters/source. blender -b -P goose_export.py"""
import os; HERE = os.path.dirname(os.path.abspath(__file__)); THERE = os.path.abspath(os.path.join(HERE, '../../../../car-hunters/source'))
space = {'__name__': 'goose_export', '__file__': os.path.join(HERE, 'goose_export.py')}; exec(compile(open(os.path.join(THERE, 'export.py'), encoding='utf8').read(), 'goose export', 'exec'), space); space['run']('moon')
