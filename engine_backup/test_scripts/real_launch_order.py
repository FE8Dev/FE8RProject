# Follows run_engine.main()'s order, headless, to see which sprites class attributes pick up
import os, sys, json
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, os.getcwd())
import logging; logging.basicConfig(level=logging.CRITICAL)
from app.data.resources.resources import RESOURCES
from app.data.database.database import DB
from app.engine import engine
from app.engine import config as cf
from app.engine import driver
from app.engine import game_state
from app.engine.codegen import source_generator
from app.data.serialization.versions import CURRENT_SERIALIZATION_VERSION
source_generator.generate_all()
print('already imported before project load:', [m for m in ('app.engine.particles', 'app.engine.level_up', 'app.engine.health_bar', 'app.engine.ui_view') if m in sys.modules])
RESOURCES.load('FE8R.ltproj', CURRENT_SERIALIZATION_VERSION)
DB.load('FE8R.ltproj', CURRENT_SERIALIZATION_VERSION)
driver.start(DB.constants.value('title'))
game = game_state.start_game()
import pygame
from app.engine import particles, level_up
for name, surf, path in (('Blood.sprite', particles.Blood.sprite, 'FE8R.ltproj/resources/custom_sprites/particles/particle_blood_rain.png'),
                         ('LevelUpScreen.bg', level_up.SPRITES.get('level_screen'), 'FE8R.ltproj/resources/custom_sprites/exp_displays/level_screen.png'),
                         ('ExpBar.background', level_up.ExpBar.background, 'FE8R.ltproj/resources/custom_sprites/exp_displays/expbar.png')):
    print(name, 'engine has', surf.get_size(), '| project file is', pygame.image.load(path).get_size())
