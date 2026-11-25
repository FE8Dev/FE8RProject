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
        # ---- weather
        h.run_event('add_weather;blood'); h.step(90); shot(h, 'weather_blood')
        h.run_event('remove_weather;blood')
        # ---- level up
        h.click_through_events = False
        h.start_event('give_exp;Eirika;100')
        seen = []; f0 = h.frame; took = False
        for i in range(1500):
            h.step(1)
            st = game.state.current()
            if not seen or seen[-1][0] != st: seen.append((st, h.frame - f0))
            if st == 'exp':
                es = game.state.current_state()
                lus = getattr(es, 'level_up_screen', None)
                if lus and lus.state == 'level_up_wait' and not took:
                    shot(h, 'level_up_screen'); took = True
            if st == 'free' and i > 30: break
        print('level up states (state, frame):', seen, 'Eirika level', e.level)
        # ---- upkeep protection
        upkeep_skills = [s.nid for s in DB.skills if any(c.nid == 'upkeep_damage' for c in s.components)]
        print('upkeep damage skills:', upkeep_skills[:6])
        sk = upkeep_skills[0]
        dmg = [c.value for c in DB.skills.get(sk).components if c.nid == 'upkeep_damage'][0]
        enemy = [u for u in game.units if u.position and u.team == 'enemy' and 'Boss' not in u.tags][0]
        boss = [u for u in game.units if u.position and u.team == 'enemy' and 'Boss' in u.tags]
        action.do(action.AddSkill(e, sk)); action.do(action.AddSkill(e, sk))
        action.do(action.AddSkill(enemy, sk))
        e.set_hp(min(e.get_hp(), 2)); enemy.set_hp(1)
        if boss: action.do(action.AddSkill(boss[0], sk)); boss[0].set_hp(1)
        print('before: Eirika hp', e.get_hp(), '| enemy', enemy.nid, enemy.get_hp(), '| boss', boss[0].nid if boss else None, '| skill', sk, 'dmg', dmg)
        h.click_through_events = True
        from app.engine import status_upkeep
        game.phase.current = game.phase.current  # no-op
        # run the upkeep state for the player phase directly, then the enemy phase
        game.state.change('status_upkeep'); took = False
        for i in range(2500):
            h.step(1)
            cs = game.state.current_state()
            if game.state.current() == 'status_upkeep' and getattr(cs, 'health_bar', None) and cs.state == 'running' and not took:
                h.step(12); shot(h, 'upkeep_eirika'); took = True
            if game.state.current() == 'free': break
        print('after player upkeep: Eirika hp', e.get_hp(), 'dead', e.dead, 'state', game.state.current())
        h.end_turn()
        try: h.run_until_player_turn(game.turncount + 1, max_frames=20000)
        except Exception as ex: print('  (enemy phase run:', repr(ex)[:200], ')')
        print('after enemy phase: enemy', enemy.nid, 'hp', enemy.get_hp(), 'dead', enemy.dead, '| boss', (boss[0].get_hp(), boss[0].dead) if boss else None, '| Eirika hp', e.get_hp(), 'dead', e.dead)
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
