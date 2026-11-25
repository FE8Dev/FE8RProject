import os, sys, logging, traceback, collections
sys.path.insert(0, os.getcwd())
OUT = sys.argv[1]
from app.engine.codegen import source_generator
source_generator.generate_all()
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
import pygame as _pg
_pg.display.init(); _pg.display.set_mode((240, 160))
from app.data.resources.resources import RESOURCES as _R
_R.load('FE8R.ltproj', 1)
from app.engine import sprites as _sp
_sp.load_images()
from app.tests.engine_harness import EngineTestCase
import pygame
errs = collections.Counter()
class H(logging.Handler):
    def emit(self, r): errs[(r.levelname, r.getMessage()[:160])] += 1
logging.getLogger().addHandler(H(logging.WARNING))
shots = []
def shot(h, name):
    pygame.image.save(h.surf, '%s/%s.png' % (OUT, name)); shots.append(name)
class T(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from app.data.database.database import DB
        from app.engine import action, skill_system
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for attempt in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        game = h.game; errs.clear()
        e = game.get_unit('Eirika')
        h.click_through_events = False
        h.start_event('give_exp;Eirika;100')
        subs = []; f0 = h.frame
        for i in range(700):
            h.step(1)
            if game.state.current() == 'exp':
                es = game.state.current_state()
                lus = getattr(es, 'level_up_screen', None)
                key = (es.state.get_state(), lus.state if lus else None)
                if not subs or subs[-1][0] != key:
                    subs.append((key, h.frame - f0))
                    if lus and lus.state in ('get_next_spark', 'level_up_wait', 'first_spark') and len(shots) < 3: shot(h, 'lvl_%d' % len(shots))
                if lus and lus.state == 'level_up_wait' and 'lvl_final' not in shots: h.step(4); shot(h, 'lvl_final')
            elif game.state.current() == 'free' and i > 30: break
        print('exp sub-states (state, frame):', subs)

t = T()
try: t.setUp(); t.runTest()
except Exception: traceback.print_exc()
finally:
    try: t.tearDown(); t.doCleanups()
    except Exception: pass
print('--- logged after reaching free')
for (lvl, msg), n in errs.most_common(15): print(n, lvl, msg)
if shots:
    sheet = pygame.Surface((480 * len(shots), 320))
    for i, n in enumerate(shots):
        sheet.blit(pygame.transform.scale(pygame.image.load('%s/%s.png' % (OUT, n)), (480, 320)), (i * 480, 0))
    pygame.image.save(sheet, OUT + '/rest_sheet.png')
print(shots)
