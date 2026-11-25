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
def shot(h, name):
    h.step(2); pygame.image.save(h.surf, '%s/%s.png' % (OUT, name)); shots.append(name)
class T(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for attempt in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        game = h.game
        errs.clear()
        for nid in ('Eirika', 'Seth'):
            u = game.get_unit(nid)
            print(nid, 'tags', u.tags, 'skills', [(s.nid, s.class_skill) for s in u.skills][:40])
            h.move_cursor_to(u.position)
            h.press('INFO'); h.run_until_state('info_menu')
            menu = game.state.current_state()
            for page in range(4):
                h.step(40); shot(h, '%s_p%d_%s' % (nid, page + 1, menu.state))
                if menu.state == 'personal_data':
                    h.press('AUX'); h.step(20); shot(h, '%s_p1_growths' % nid); h.press('AUX'); h.step(20)
                if menu.state == 'notes':
                    h.press('INFO'); h.step(45); shot(h, '%s_p4_help' % nid)
                    bbs = menu.info_graph.registry.get('notes', [])
                    print('  notes page boxes:', len(bbs), 'multi:', sum(1 for b in bbs if b.is_multiple() and len(b._help_box) > 1))
                    for bb in bbs:
                        if bb.is_multiple() and len(bb._help_box) > 1:
                            menu.info_graph.current_bb = bb; bb._page = 0
                            h.step(45); shot(h, '%s_p4_multi1' % nid)
                            h.press('AUX'); h.step(45); shot(h, '%s_p4_multi2' % nid)
                            print('  flipped to page', bb._page + 1, 'of', len(bb._help_box)); break
                    h.press('DOWN'); h.step(30); shot(h, '%s_p4_help_down' % nid)
                    h.press('BACK'); h.step(20)
                h.press('RIGHT'); h.step(40)
            h.press('BACK'); h.run_until_state('free')
t = T()
try: t.setUp(); t.runTest()
except Exception: traceback.print_exc()
finally:
    try: t.tearDown(); t.doCleanups()
    except Exception: pass
print('--- logged after reaching free')
for (lvl, msg), n in errs.most_common(15): print(n, lvl, msg)
cols = 4; rows = (len(shots) + cols - 1) // cols
sheet = pygame.Surface((480 * cols, 320 * rows))
for i, n in enumerate(shots):
    sheet.blit(pygame.transform.scale(pygame.image.load('%s/%s.png' % (OUT, n)), (480, 320)), ((i % cols) * 480, (i // cols) * 320))
pygame.image.save(sheet, OUT + '/info_sheet.png'); print(shots)
