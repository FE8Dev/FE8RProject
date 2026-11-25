"""
Starts levels headless and records every error the engine logs while their opening events run.
Run from the engine folder:

    python sweep_levels.py <project folder> <slice index> <slice count> <out.json>

Each level is started on a freshly loaded project, the way the editor's Test Chapter does, and
run until the player would take control: the map, the preparation screen or the base. Dialogue
and choices are clicked through. Nothing in the project is changed.

A level started cold has none of the earlier chapters behind it, so errors about units that are
not in the party or variables that were never set can be artefacts of the test. Errors that name
a class, item, skill or unit the project does not contain at all are real whatever the route.
"""
import collections, json, logging, os, sys, time, traceback

sys.path.insert(0, os.getcwd())
PROJECT, INDEX, COUNT, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]

from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase

STOP_STATES = {'free', 'prep_main', 'base_main', 'base', 'title_main', 'title_start', 'game_over', 'overworld', 'overworld_free',
               'prep_pick_units', 'prep_formation', 'free_roam', 'credits', 'ending'}
PRESS_STATES = {'event', 'alert', 'player_choice', 'dialog'}

context = {'event': None, 'line': None}
found = []

class Handler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR:
            try:
                found.append((context['event'], context['line'], record.getMessage()[:300]))
            except Exception:
                pass

logging.getLogger().addHandler(Handler(logging.WARNING))

class OneLevel(EngineTestCase):
    project = PROJECT
    level = None
    result = None

    def runTest(self):
        from unittest.mock import patch
        from app.events.event import Event
        h = self.start_harness()
        real = Event.run_command
        def run(event_self, command):
            context['event'] = event_self.nid
            try:
                context['line'] = command.to_plain_text()[:160]
            except Exception:
                context['line'] = command.nid
            return real(event_self, command)
        patcher = patch.object(Event, 'run_command', run)
        patcher.start(); self.addCleanup(patcher.stop)

        del found[:]
        context['event'] = context['line'] = None
        info = {'level': self.level, 'frames': 0, 'ended': None, 'crash': None}
        try:
            h.start_level(self.level)
            game = h.game
            stable = 0
            last = None
            for frame in range(90000):
                state = game.state.current()
                if state in STOP_STATES and not game.state.temp_state:
                    stable += 1
                    if stable > 20:
                        info['ended'] = state
                        break
                else:
                    stable = 0
                if state in PRESS_STATES:
                    h.press('SELECT')
                else:
                    h.step(1)
                info['frames'] = frame
            else:
                info['ended'] = 'did not settle: ' + ' > '.join(game.state.state_names()[-4:])
        except Exception as e:
            tb = traceback.extract_tb(sys.exc_info()[2])
            where = ['%s:%d %s' % (os.path.basename(f.filename), f.lineno, f.name) for f in tb[-4:]]
            info['crash'] = {'error': repr(e)[:300], 'where': where, 'event': context['event'], 'line': context['line']}
            info['ended'] = 'crashed'
        info['errors'] = [list(x) for x in found]
        OneLevel.result = info

def levels():
    from app.data.database.database import DB
    from app.data.resources.resources import RESOURCES
    from app.data.serialization.versions import CURRENT_SERIALIZATION_VERSION
    RESOURCES.load(PROJECT, CURRENT_SERIALIZATION_VERSION)
    DB.load(PROJECT, CURRENT_SERIALIZATION_VERSION)
    return [level.nid for level in DB.levels]

all_levels = levels()
ONLY = os.environ.get('SWEEP_ONLY')   # optional regex: sweep only the levels whose nid matches
if ONLY:
    import re
    all_levels = [nid for nid in all_levels if re.match(ONLY, nid)]
mine = [nid for i, nid in enumerate(all_levels) if i % COUNT == INDEX]
results = []
for nid in mine:
    started = time.time()
    case = OneLevel()
    OneLevel.level = nid
    OneLevel.result = None
    try:
        case.setUp()
        case.runTest()
    except Exception as e:
        OneLevel.result = {'level': nid, 'frames': 0, 'ended': 'crashed', 'crash': {'error': repr(e)[:300], 'where': [], 'event': None, 'line': None}, 'errors': []}
    finally:
        try:
            case.tearDown(); case.doCleanups()
        except Exception:
            pass
    info = OneLevel.result or {'level': nid, 'ended': 'no result', 'errors': [], 'crash': None, 'frames': 0}
    info['seconds'] = round(time.time() - started, 1)
    results.append(info)
    json.dump({'levels': all_levels, 'results': results}, open(OUT, 'w'), indent=1)
    print('%-10s %-28s %5d errors %6.1fs' % (nid, str(info['ended'])[:28], len(info['errors']), info['seconds']), flush=True)
