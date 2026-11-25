import os, sys, logging, traceback, collections
sys.path.insert(0, os.getcwd())
OUT = sys.argv[1]
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
from app.data.database.database import DB
from app.engine import engine, skill_system
import pygame

errs = collections.Counter()
class H(logging.Handler):
    def emit(self, r):
        errs[(r.levelname, r.getMessage()[:160])] += 1
logging.getLogger().addHandler(H(logging.WARNING))

class T(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        h = self.start_harness()
        h.click_through_events = True
        h.start_level('0')
        try:
            for attempt in range(60):
                try:
                    h.run_until_state('free', max_frames=1500); break
                except AssertionError:
                    print('  waiting, state =', h.state)
                    if h.state == 'player_choice':
                        h.press('SELECT'); h.step(5)
            else:
                raise AssertionError('never free')
        except Exception as e:
            print('did not reach free:', repr(e)[:300], 'state=', h.state)
            pygame.image.save(h.surf, OUT + '/stuck.png'); raise
        print('reached free at frame', h.frame)
        game = h.game
        pygame.image.save(h.surf, OUT + '/map.png')
        from app.engine.info_menu.multi_desc import build_dialog_list, PageType
        units = [u for u in game.units if u.position and u.team == 'player']
        print('player units on map:', [u.nid for u in units])
        best = None
        for u in units:
            for sk in u.skills:
                try:
                    pages = build_dialog_list(sk, PageType.SKILL, unit=u)
                except Exception:
                    print('PAGE BUILD FAIL', u.nid, sk.nid); traceback.print_exc(); continue
                if len(pages) > 1:
                    print('  skill', u.nid, sk.nid, 'pages', len(pages), 'hidden' if skill_system.hidden(sk, u) else '')
                    if not best: best = u
            for it in u.items:
                try:
                    pages = build_dialog_list(it, PageType.ITEM, unit=u)
                except Exception:
                    print('PAGE BUILD FAIL', u.nid, it.nid); traceback.print_exc(); continue
                if len(pages) > 1:
                    print('  item', u.nid, it.nid, 'pages', len(pages))
        u = best or units[0]
        h.move_cursor_to(u.position)
        h.press('INFO'); h.run_until_state('info_menu')
        menu = game.state.current_state()
        for page in range(4):
            h.step(30)
            pygame.image.save(h.surf, OUT + '/info_%s_%d_%s.png' % (u.nid, page, menu.state))
            # open help, flip pages
            h.press('INFO'); h.step(40)
            bb = menu.info_graph.current_bb
            pygame.image.save(h.surf, OUT + '/info_%s_%d_help.png' % (u.nid, page))
            # walk boxes to find a multi-page one
            for bb in menu.info_graph.registry.get(menu.state, []):
                if bb.is_multiple() and len(bb._help_box) > 1:
                    menu.info_graph.current_bb = bb; bb._page = 0
                    h.step(40)
                    pygame.image.save(h.surf, OUT + '/info_%s_%d_multi_p1.png' % (u.nid, page))
                    h.press('AUX'); h.step(40)
                    print('  info page', menu.state, 'multi box pages', len(bb._help_box), 'after AUX page=', bb._page)
                    pygame.image.save(h.surf, OUT + '/info_%s_%d_multi_p2.png' % (u.nid, page))
                    break
            h.press('BACK'); h.step(20)
            h.press('RIGHT'); h.step(40)
t = T()
try:
    t.setUp(); t.runTest()
except Exception:
    traceback.print_exc()
finally:
    try: t.tearDown(); t.doCleanups()
    except Exception: pass
print('--- logged warnings/errors')
for (lvl, msg), n in errs.most_common(40): print(n, lvl, msg)
