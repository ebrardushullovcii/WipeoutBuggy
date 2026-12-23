# Runs a job of this folder with the tools of Strike! next door: python run.py package.py its-catching
import os
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, '..', '..', 'strike', 'source', 'run.py'); exec(open(__file__, encoding='utf8').read())
