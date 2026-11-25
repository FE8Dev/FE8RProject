"""Runs the table checker against the project: python check_table.py   (from the engine folder)"""
import os, sys, logging
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, os.getcwd()); logging.basicConfig(level=logging.CRITICAL)
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.data.resources.resources import RESOURCES
from app.data.database.database import DB
RESOURCES.load('FE8R.ltproj', 1); DB.load('FE8R.ltproj', 1)
import importlib
we = importlib.import_module('custom_components.weapon_evolution')
problems = we.check()
print('units in table:', len(we.CHAINS), '| tiers:', sum(len(v) for v in we.CHAINS.values()), '| problems:', len(problems))
for p in problems: print('  ', p)
