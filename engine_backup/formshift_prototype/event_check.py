"""
Records every event command that runs when a unit promotes into a formshift class.
Run from the engine folder, once on a project with the old classes and once on the converted one:

    python event_check.py <project folder> old|new <out.json>

The pairs to promote come from the old project's promotion events: every branch of
GenericPostPromotion and GenericPortraitChanger that names a formshift class, with the unit its
block is for, plus MyUnit for the five weapon-grant events. In `new` mode each old class is
replaced by the class it was converted into.
"""
import collections, json, logging, os, re, sys, traceback

sys.path.insert(0, os.getcwd())
PROJECT, MODE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(open(os.path.join(HERE, 'conversion_plan.json')))
MAPPING = PLAN['mapping']
PAIRS = json.load(open(os.path.join(HERE, 'event_pairs.json')))

from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase

errors = collections.Counter()
class Handler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR:
            errors[record.getMessage()[:150]] += 1
logging.getLogger().addHandler(Handler(logging.WARNING))

class Run(EngineTestCase):
    project = PROJECT

    def to_map(self, limit=40000):
        h, game = self.h, self.h.game
        for _ in range(limit):
            state = game.state.current()
            if state == 'free' and not game.state.temp_state:
                return True
            if state in ('event', 'alert', 'player_choice'):
                h.press('SELECT')
            else:
                h.step(1)
        return False

    def runTest(self):
        from unittest.mock import patch
        from app.data.database.database import DB
        from app.engine import action
        from app.engine.objects.unit import UnitObject
        from app.events.event import Event
        import app.engine.config as cf
        self.h = h = self.start_harness()
        h.click_through_events = True
        h.start_level('0')
        for _ in range(60):
            try:
                h.run_until_state('free', max_frames=1500)
                break
            except AssertionError:
                if h.state == 'player_choice':
                    h.press('SELECT'); h.step(5)
        cf.SETTINGS['autoend_turn'] = 0
        game = h.game

        ran = []
        real_run = Event.run_command
        def record(self, command):
            if self.nid not in ('Global Formshift_Wyvern',) and not self.nid.startswith('__'):
                params = {k: str(v) for k, v in command.parameters.items()}
                ran.append([self.nid, command.nid, params, sorted(command.chosen_flags)])
            return real_run(self, command)
        patcher = patch.object(Event, 'run_command', record)
        patcher.start(); self.addCleanup(patcher.stop)

        results = {}
        for unit_nid, old_klass in PAIRS:
            target = old_klass if MODE == 'old' else MAPPING[old_klass]
            key = '%s -> %s' % (unit_nid, old_klass)
            if unit_nid not in DB.units or target not in DB.classes:
                results[key] = {'error': 'missing unit or class %s' % target}; continue
            try:
                unit = UnitObject.from_prefab(DB.units.get(unit_nid), game.current_mode)
                game.full_register(unit)
                spot = next((x, y) for x in range(game.tilemap.width) for y in range(game.tilemap.height)
                            if game.board.check_bounds((x, y)) and not game.board.get_unit((x, y)))
                action.do(action.ArriveOnMap(unit, spot))
                del ran[:]
                errors.clear()
                h.start_event('promote;%s;%s' % (unit_nid, target))
                ok = self.to_map()
                results[key] = {
                    'target': target, 'finished': ok,
                    'commands': [c for c in ran if c[1] != 'promote'],
                    'portrait': unit.portrait_nid, 'items': [i.nid for i in unit.items],
                    'arsenal': sorted(sub.nid for i in unit.items if i.multi_item for sub in i.subitems),
                    'weapon ranks': {k: v for k, v in unit.wexp.items() if v},
                    'stats': dict(unit.stats), 'level': unit.level,
                    'skills': sorted(s.nid for s in unit.skills if not s.nid.startswith('Form_')),
                    'errors': sorted(m for m in errors if 'set_unit_field' not in m),
                }
                action.do(action.LeaveMap(unit))
            except Exception as e:
                traceback.print_exc(limit=3)
                results[key] = {'error': repr(e)[:200]}
        json.dump(results, open(OUT, 'w'), indent=1)
        print('%s: %d promotions recorded, %d with errors' % (MODE, len(results), sum(1 for r in results.values() if 'error' in r)))

run = Run()
try:
    run.setUp(); run.runTest()
except Exception:
    traceback.print_exc()
finally:
    try:
        run.tearDown(); run.doCleanups()
    except Exception:
        pass
