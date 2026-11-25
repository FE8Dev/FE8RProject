"""After an evolution: is the weapon in the arsenal and equipped, and does it survive a save and load?  (run from the engine folder)"""
import os, sys, logging
sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
logging.getLogger().setLevel(logging.CRITICAL)
class Run(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from app.engine import action
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for _ in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        game = h.game
        def held(unit): return sorted(sub.nid for item in unit.items if item.multi_item for sub in item.subitems)
        e = game.get_unit('Eirika')
        print('before          :', held(e), '| equipped', e.get_weapon().nid)
        e.wexp['Sword'] = 119
        action.do(action.AddWexp(e, 'Sword', 1))
        for _ in range(2000):
            if game.state.current() == 'free' and not game.state.temp_state: break
            if game.state.current() in ('event', 'alert'): h.press('SELECT')
            else: h.step(1)
        after = held(e); weapon = e.get_weapon().nid
        print('after rank C    :', after, '| equipped', weapon)
        h.round_trip()
        e2 = h.game.get_unit('Eirika')
        print('after save+load :', held(e2), '| equipped', e2.get_weapon().nid, '| sword points', e2.wexp['Sword'])
        print('RESULT:', 'OK' if held(e2) == after and e2.get_weapon().nid == weapon and 'Gold_Estoc' in after and 'Rapier' not in after else 'MISMATCH')
        # A second rank-up that is due nothing must change nothing
        action.do(action.AddWexp(e2, 'Sword', 60)); 
        for _ in range(2000):
            if h.game.state.current() == 'free' and not h.game.state.temp_state: break
            if h.game.state.current() in ('event', 'alert'): h.press('SELECT')
            else: h.step(1)
        print('after rank B    :', held(e2), '| equipped', e2.get_weapon().nid, '(no tier at 180: unchanged)' )
run = Run(); run.setUp()
try: run.runTest()
finally: run.tearDown(); run.doCleanups()
