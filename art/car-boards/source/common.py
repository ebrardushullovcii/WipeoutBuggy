"""Finds the modelling tools of the last ride (../../map-dam/pieces/last-ride/source/kit.py). They are only read."""
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(HOME)


def tool(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ART, *path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


kit = tool('kit', 'map-dam', 'pieces', 'last-ride', 'source', 'kit.py')
