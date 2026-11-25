"""Starts level LRF9A, whose randomizer event and generic enemies use the new class.  (run from the engine folder)"""
import collections, logging, os, sys, traceback
sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
errors = collections.Counter()
class Handler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR: errors[record.getMessage()[:140]] += 1
logging.getLogger().addHandler(Handler(logging.WARNING))
class Run(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from app.engine import unit_funcs, unit_sprite
        h = self.start_harness(); h.click_through_events = True
        h.start_level(sys.argv[1] if len(sys.argv) > 1 else 'LRF9A')
        game = h.game
        reached = False
        for _ in range(120000):
            state = game.state.current()
            if state == 'free' and not game.state.temp_state: reached = True; break
            if state in ('event', 'alert', 'player_choice'): h.press('SELECT')
            else: h.step(1)
        shifters = [u for u in game.units if u.klass.endswith('_Shifter')]
        print('reached the map:', reached, '| state', game.state.state_names()[-3:], '| units of the new class:', len(shifters), '| on the map:', sum(1 for u in shifters if u.position))
        ok = 0
        for u in shifters:
            form = 'monster' if any(s.nid == 'Form_Monster' for s in u.skills) else 'other'
            sprite = unit_sprite.load_map_sprite(u, u.team)
            good = form == 'monster' and sprite and 'Monster' in unit_funcs.usable_wtypes(u) and u.get_weapon() is not None
            ok += bool(good)
        if shifters:
            u = shifters[0]
            print('example %s: items %s, Monster rank points %s, weapon %s' % (u.nid, [i.nid for i in u.items], u.wexp.get('Monster'), u.get_weapon().nid if u.get_weapon() else None))
        print('in monster form, able to use monster weapons, and armed: %d of %d' % (ok, len(shifters)))
        import collections as _c
        print('by class:', dict(_c.Counter(u.klass for u in shifters)))
        about = {m: n for m, n in errors.items() if 'Shifter' in m or 'Fire_Dragon' in m or 'Form_' in m}
        print('errors naming the class or form skills:', sum(about.values()), '| all errors logged:', sum(errors.values()))
        for m, n in errors.most_common(6): print('   ', n, m)
run = Run()
try: run.setUp(); run.runTest()
except Exception: traceback.print_exc()
finally:
    try: run.tearDown(); run.doCleanups()
    except Exception: pass
