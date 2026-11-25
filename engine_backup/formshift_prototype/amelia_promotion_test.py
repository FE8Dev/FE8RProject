"""Promotes Amelia from her wyvern through the real promotion choice menu, once per option.  (run from the engine folder)"""
import collections, logging, os, sys, traceback
sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
logging.getLogger().setLevel(logging.CRITICAL)
class Run(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from unittest.mock import patch
        from app.data.database.database import DB
        from app.engine import action
        from app.engine.objects.unit import UnitObject
        from app.events.event import Event
        import app.engine.config as cf
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for _ in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        cf.SETTINGS['autoend_turn'] = 0
        game = h.game
        ran = []
        real = Event.run_command
        def record(self, command):
            ran.append((self.nid, command.nid, {k: str(v) for k, v in command.parameters.items()}))
            return real(self, command)
        p = patch.object(Event, 'run_command', record); p.start(); self.addCleanup(p.stop)
        options = DB.classes.get('T2_Wyvern_Amelia_Shifter').turns_into
        print('options offered:', options)
        for index, expected in enumerate(options):
            unit = UnitObject.from_prefab(DB.units.get('Amelia'), game.current_mode)
            game.full_register(unit)
            unit.klass = 'T2_Wyvern_Amelia_Shifter'
            action.do(action.AddSkill(unit, 'Form_Monster'))
            spot = next((x, y) for x in range(game.tilemap.width) for y in range(game.tilemap.height)
                        if game.board.check_bounds((x, y)) and not game.board.get_unit((x, y)))
            action.do(action.ArriveOnMap(unit, spot))
            del ran[:]
            h.start_event('promote;Amelia')
            chosen = False
            for _ in range(60000):
                state = game.state.current()
                if state == 'free' and not game.state.temp_state: break
                if state == 'promotion_choice' and not chosen:
                    h.step(30)
                    for _ in range(index): h.press('DOWN'); h.step(10)
                    h.press('SELECT'); h.step(10); h.press('SELECT'); chosen = True
                elif state in ('event', 'alert', 'player_choice'): h.press('SELECT')
                else: h.step(1)
            lines = [params.get('Text', '')[:70] for ev, cmd, params in ran if ev == 'Global GenericPostPromotion' and cmd == 'speak']
            form = 'monster' if any(s.nid == 'Form_Monster' for s in unit.skills) else 'human'
            ok = unit.klass == expected and bool(lines)
            print('%s  option %d: became %s (%s form), portrait %s, %d dialogue lines%s'
                  % ('PASS' if ok else 'FAIL', index + 1, unit.klass, form, unit.portrait_nid, len(lines), (': "%s..."' % lines[0]) if lines else ''))
            action.do(action.LeaveMap(unit))
run = Run()
try: run.setUp(); run.runTest()
except Exception: traceback.print_exc()
finally:
    try: run.tearDown(); run.doCleanups()
    except Exception: pass
