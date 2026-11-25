"""
Records what the weapon evolution event does for a set of units, so the hand-written event
and the table-driven one can be compared step by step.

Run from the engine folder:
    EVO_MODE=old|new python evo_compare.py Unit1,Unit2 out.json

Each unit is given its arsenal, then every weapon type in its chains is walked through every
weapon rank (rank caps lifted), with the event run at each rank-up. A second pass jumps each
type straight to its top rank to show how skipped tiers are handled.
"""
import collections, json, logging, os, re, sys, traceback

sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase

MODE = os.environ.get('EVO_MODE', 'old')
UNITS = sys.argv[1].split(',')
OUT = sys.argv[2]

NEW_EVENT = "\n".join([
    "for;evo_i;__import__('custom_components.weapon_evolution', fromlist=['evolve']).evolve(unit)",
    "    sound;StageClear",
    "    alert;{e:game.memory['_evo_alerts'][{evo_i}][0]};{e:game.memory['_evo_alerts'][{evo_i}][1]}",
    "endf",
])

errors = collections.Counter()
where = ['']

class Handler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR:
            errors[(where[0], record.getMessage()[:150])] += 1

logging.getLogger().addHandler(Handler(logging.WARNING))

class Run(EngineTestCase):
    project = 'FE8R.ltproj'

    def runTest(self):
        from unittest.mock import patch
        from app.data.database.database import DB
        from app.engine import action, banner, item_funcs, unit_funcs
        from app.engine.objects.unit import UnitObject

        h = self.start_harness()
        h.click_through_events = True
        h.start_level('0')
        for _ in range(60):
            try:
                h.run_until_state('free', max_frames=1500)
                break
            except AssertionError:
                if h.state == 'player_choice':
                    h.press('SELECT'); h.step(5)
        game = h.game
        errors.clear()
        # The test swaps the units on the map for fresh copies, which would end the turn by itself
        import app.engine.config as cf
        cf.SETTINGS['autoend_turn'] = 0

        cap = patch.object(unit_funcs, 'get_weapon_cap', lambda unit, wtype: 999)
        cap.start(); self.addCleanup(cap.stop)

        event = [e for e in DB.events if e.nid == 'Global WeaponEvolution'][0]
        # The hand-written event, which also tells the test which weapon types and arsenals each
        # unit uses. OLD_EVENT_FILE names it once the project itself holds the short event
        old_file = os.environ.get('OLD_EVENT_FILE')
        if old_file:
            old_lines = json.loads(open(old_file, 'rb').read().decode('utf-8'))[0]['_source']
        else:
            old_lines = event.source.split('\n')
        event.source = NEW_EVENT if MODE == 'new' else '\n'.join(old_lines)

        # Which weapon types and arsenals each unit's block uses, read from the old event
        wtypes, arsenals = collections.defaultdict(set), collections.defaultdict(set)
        unit_nid = None
        for line in old_lines:
            m = re.match(r"\s*(el)?if;unit\.nid == '([^']+)'", line)
            if m:
                unit_nid = m.group(2)
                continue
            if unit_nid:
                wtypes[unit_nid].update(re.findall(r"wexp\['([^']+)'\]", line))
                parts = line.strip().split(';')
                if parts[0] in ('add_item_to_multiitem', 'remove_item_from_multiitem') and len(parts) >= 4:
                    arsenals[unit_nid].add(parts[2])

        banners = []
        real_append = game.alerts.append

        def settle(tag):
            for _ in range(4000):
                state = game.state.current()
                if state == 'free' and not game.state.temp_state:
                    return True
                if state == 'alert' and game.alerts:
                    alert = game.alerts[-1]
                    text = getattr(alert, 'text', None) or getattr(alert, 'string', None)
                    key = (id(alert), str(text))
                    if not banners or banners[-1][0] != key[0]:
                        banners.append(key)
                if state in ('event', 'alert', 'player_choice'):
                    h.press('SELECT')
                else:
                    h.step(1)
            raise AssertionError('stuck at %s with %s' % (tag, game.state.state_names()))

        def fresh(nid):
            unit = UnitObject.from_prefab(DB.units.get(nid), game.current_mode)
            game.full_register(unit)
            for wtype in unit.wexp:
                unit.wexp[wtype] = 0
            for arsenal in sorted(arsenals[nid]):
                if arsenal in DB.items and not any(item.nid == arsenal for item in unit.items):
                    item = item_funcs.create_item(unit, arsenal)
                    game.register_item(item)
                    for sub in item.subitems:
                        game.register_item(sub)
                    unit.items.append(item)
            return unit

        def held(unit):
            return sorted(sub.nid for item in unit.items if item.multi_item for sub in item.subitems)

        def rank_up(unit, wtype, points, tag):
            where[0] = tag
            before = held(unit)
            del banners[:]
            unit.wexp[wtype] = max(0, points - 1)
            action.do(action.AddWexp(unit, wtype, 1))
            settle(tag)
            after = held(unit)
            weapon = unit.get_weapon()
            return {'step': tag, 'added': sorted(set(after) - set(before)), 'removed': sorted(set(before) - set(after)),
                    'equipped': weapon.nid if weapon else None, 'arsenal': after, 'banners': [text for _, text in banners]}

        ranks = sorted(rank.requirement for rank in DB.weapon_ranks)
        results = {}
        for nid in UNITS:
            # Pass 1: one rank at a time
            unit = fresh(nid)
            steps = []
            for wtype in sorted(wtypes[nid]):
                if wtype in unit.wexp:
                    for points in ranks:
                        steps.append(rank_up(unit, wtype, points, '%s %s %d' % (nid, wtype, points)))
            if nid == 'Jack':
                for wtype in ('Sword', 'Lance', 'Axe'):
                    unit.wexp[wtype] = 480
                steps.append(rank_up(unit, 'Axe', 480, 'Jack all three at 480'))
            # Pass 2: straight to the top rank of each type, skipping the tiers between
            unit = fresh(nid)
            jumps = []
            for wtype in sorted(wtypes[nid]):
                if wtype in unit.wexp:
                    jumps.append(rank_up(unit, wtype, ranks[-1], '%s %s jump to %d' % (nid, wtype, ranks[-1])))
            results[nid] = {'steps': [s for s in steps if s['added'] or s['removed'] or s['banners']], 'jumps': jumps}

        json.dump({'results': results, 'errors': [[k[0], k[1], n] for k, n in errors.items()]}, open(OUT, 'w'), indent=1)
        print('mode', MODE, '| units', len(results), '| error lines', sum(errors.values()))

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
