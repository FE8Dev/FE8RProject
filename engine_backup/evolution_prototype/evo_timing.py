"""Times one rank-up's evolution event, old or new: EVO_MODE=old|new python evo_timing.py   (from the engine folder)"""
import os, sys, time, logging
sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
logging.getLogger().setLevel(logging.CRITICAL)
MODE = os.environ.get('EVO_MODE', 'old')
NEW_EVENT = "\n".join([
    "for;evo_i;__import__('custom_components.weapon_evolution', fromlist=['evolve']).evolve(unit)",
    "    sound;StageClear",
    "    alert;{e:game.memory['_evo_alerts'][{evo_i}][0]};{e:game.memory['_evo_alerts'][{evo_i}][1]}",
    "endf"])
class Run(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from app.data.database.database import DB
        from app.engine import action
        from app.events import triggers
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for _ in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        game = h.game
        event = [e for e in DB.events if e.nid == 'Global WeaponEvolution'][0]
        if MODE == 'new': event.source = NEW_EVENT
        results = {}
        for nid in ('Eirika', 'Seth'):
            unit = game.get_unit(nid)
            times = []; frames = []
            for i in range(12):
                # A rank-up that evolves nothing: the event runs and finds nothing to do
                f0 = h.frame; t0 = time.perf_counter()
                game.events.trigger(triggers.UnitWeaponRankUp(unit, 'Sword', 0, 'E'))
                for _ in range(600):
                    if game.state.current() == 'free' and not game.state.temp_state: break
                    h.step(1)
                times.append((time.perf_counter() - t0) * 1000); frames.append(h.frame - f0)
            times.sort()
            results[nid] = (times[len(times) // 2], frames[0])
        print('mode %s: ' % MODE + ', '.join('%s %.1f ms over %d frames' % (nid, ms, fr) for nid, (ms, fr) in results.items()))
run = Run(); run.setUp()
try: run.runTest()
finally: run.tearDown(); run.doCleanups()
