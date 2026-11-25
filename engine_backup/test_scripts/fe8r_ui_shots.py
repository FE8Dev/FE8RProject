import os, sys, logging, traceback, collections
sys.path.insert(0, os.getcwd())
OUT = sys.argv[1]
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
import pygame
errs = collections.Counter()
class H(logging.Handler):
    def emit(self, r): errs[(r.levelname, r.getMessage()[:140])] += 1
logging.getLogger().addHandler(H(logging.WARNING))
shots = []
def save(surf, name):
    pygame.image.save(surf, '%s/%s.png' % (OUT, name)); shots.append(name)
class T(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from app.engine import engine, health_bar, action
        from app.engine.sprites import SPRITES
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for attempt in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        game = h.game; errs.clear()
        e = game.get_unit('Eirika'); s = game.get_unit('Seth')
        enemies = [u for u in game.units if u.position and u.team == 'enemy']
        print('enemies', [(u.nid, u.position, u.get_hp()) for u in enemies][:8], 'eirika', e.position, 'seth', s.position)
        for u in (e, s, enemies[0]):
            h.move_cursor_to(u.position); h.step(40); save(h.surf.copy(), 'hover_%s' % u.nid)
        # tiers available?
        bar = health_bar.CombatHealthBar(e)
        print('hp bar tiers:', len(bar.tier_blips))
        # draw bars at various HP
        sheet = engine.create_surface((240, 160)); sheet.fill((40, 40, 60))
        class Fake:
            def __init__(self, hp, mx): self.hp, self.mx = hp, mx
            def get_hp(self): return self.hp
            def get_max_hp(self): return self.mx
        y = 8
        for hp, mx in ((30, 30), (20, 60), (80, 80), (100, 160), (240, 240), (300, 500), (700, 700), (950, 1200), (1500, 1500)):
            b = health_bar.CombatHealthBar(Fake(hp, mx)); b.update(); b.draw(sheet, 40, y); y += 17
        save(sheet, 'hp_bar_tiers')
        # forecast: find an enemy and attack with Seth
        target = min(enemies, key=lambda u: abs(u.position[0]-s.position[0]) + abs(u.position[1]-s.position[1]))
        print('target', target.nid, target.position)
        from app.engine import ui_view
        ui = game.ui_view
        surf = engine.create_surface((240, 160)); surf.fill((40, 60, 40))
        game.cursor.set_pos(target.position)
        ui.draw_attack_info(surf, s, s.get_weapon(), target); 
        for i in range(30): 
            surf.fill((40, 60, 40)); ui.draw_attack_info(surf, s, s.get_weapon(), target); h.step(1)
        save(surf, 'forecast_seth')
        ui.reset_info()
        surf = engine.create_surface((240, 160)); surf.fill((40, 60, 40))
        for i in range(30):
            surf.fill((40, 60, 40)); ui.draw_attack_info(surf, s, s.get_weapon(), target, a_assist=e); h.step(1)
        save(surf, 'forecast_seth_assist_eirika')
t = T()
try: t.setUp(); t.runTest()
except Exception: traceback.print_exc()
finally:
    try: t.tearDown(); t.doCleanups()
    except Exception: pass
print('--- logged after reaching free')
for (lvl, msg), n in errs.most_common(15): print(n, lvl, msg)
cols = 3; rows = (len(shots) + cols - 1) // cols
sheet = pygame.Surface((480 * cols, 320 * rows))
for i, n in enumerate(shots):
    sheet.blit(pygame.transform.scale(pygame.image.load('%s/%s.png' % (OUT, n)), (480, 320)), ((i % cols) * 480, (i // cols) * 320))
pygame.image.save(sheet, OUT + '/ui_sheet.png'); print(shots)
