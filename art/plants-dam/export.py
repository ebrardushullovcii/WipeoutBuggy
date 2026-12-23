"""Writes one GLB per mesh and checks each by importing it again. Uses the exporter of the coast's plants.
blender --background --factory-startup --python-exit-code 1 --python export.py [-- Birch Reed]"""
import importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('coast_export',ROOT.parent/'plants/export.py')
coast=importlib.util.module_from_spec(spec)
spec.loader.exec_module(coast)
args,pack=coast.args,coast.pack

if __name__=='__main__':
    for file in ([ROOT/(n+'.blend') for n in args()] or sorted(ROOT.glob('*.blend'))):
        pack(file)
