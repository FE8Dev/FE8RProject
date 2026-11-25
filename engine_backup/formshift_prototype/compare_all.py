"""
For every converted formshift family, runs today's class-changing flow and the skill-based flow
side by side. Run from the engine folder, with convert_all.py applied to the project:

    python compare_all.py

Each way: a fresh copy of a unit is promoted into the family, shifts form four times, then the
game is saved and reloaded. After every step the test records form, stats, weapon rank points,
usable weapon types, map sprite, battle animation, movement group, tags and skills.
Weapon rank points are compared from the first shift on: the new class grants at promotion
what the old copies granted on the first shift.
"""
import collections, json, logging, os, sys, traceback

sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase

PLAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'conversion_plan.json')))
errors = collections.Counter()

class Handler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR:
            errors[record.getMessage()[:150]] += 1

logging.getLogger().addHandler(Handler(logging.WARNING))

class Run(EngineTestCase):
    project = 'FE8R.ltproj'

    def to_map(self, limit=30000):
        h, game = self.h, self.h.game
        for _ in range(limit):
            state = game.state.current()
            if state == 'free' and not game.state.temp_state:
                return
            if state in ('event', 'alert', 'player_choice'):
                h.press('SELECT')
            else:
                h.step(1)
        raise AssertionError('stuck with %s' % game.state.state_names())

    def runTest(self):
        from app.data.database.database import DB
        from app.engine import action, skill_system, unit_funcs, unit_sprite
        from app.engine.movement import movement_funcs
        from app.engine.objects.unit import UnitObject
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
        errors.clear()

        def snapshot(unit, label):
            klass = DB.classes.get(unit.klass)
            sprite = unit_sprite.load_map_sprite(unit, unit.team)
            is_monster = any(s.nid == 'Form_Monster' for s in unit.skills) or \
                (not any(s.nid == 'Form_Human' for s in unit.skills) and bool(klass.wexp_gain.get('Monster') and klass.wexp_gain['Monster'].usable))
            return {
                'step': label, 'form': 'monster' if is_monster else 'human',
                'stats': dict(unit.stats),
                'wexp': {k: v for k, v in unit.wexp.items() if v},
                'usable': sorted(unit_funcs.usable_wtypes(unit)),
                'map sprite': sprite.nid if sprite else None,
                'battle anim': skill_system.change_animation(unit) or klass.combat_anim_nid,
                'movement': movement_funcs.get_movement_group(unit),
                'tags': sorted(unit.tags),
                'skills': sorted(s.nid for s in unit.skills if not s.nid.startswith('Form_')),
                'level': unit.level, 'name': klass.name,
                '_klass': unit.klass,
            }

        def run(unit_nid, target):
            game = h.game
            unit = UnitObject.from_prefab(DB.units.get(unit_nid), game.current_mode)
            game.full_register(unit)
            spot = next((x, y) for x in range(game.tilemap.width) for y in range(game.tilemap.height)
                        if game.board.check_bounds((x, y)) and not game.board.get_unit((x, y)))
            action.do(action.ArriveOnMap(unit, spot))
            steps = []
            h.start_event('promote;%s;%s;silent' % (unit_nid, target)); self.to_map()
            steps.append(snapshot(unit, 'promoted'))
            for n in range(1, 5):
                h.start_event('trigger_script;Global Formshift_Wyvern;%s' % unit_nid); self.to_map()
                steps.append(snapshot(unit, 'shift %d' % n))
            h.round_trip()
            unit = h.game.get_unit(unit_nid)
            steps.append(snapshot(unit, 'save and reload'))
            action.do(action.LeaveMap(unit))
            return steps

        keys = ('form', 'stats', 'wexp', 'usable', 'map sprite', 'battle anim', 'movement', 'tags', 'skills', 'level', 'name')
        identical = 0
        for item in sorted(PLAN['new'], key=lambda i: i['name']):
            unit_nid = next((u for u in ('Cormag', 'Amelia', 'Moze', 'Vespera') if u in item['entry'] and u in DB.units), 'Cormag')
            try:
                old = run(unit_nid, item['entry'])
                new = run(unit_nid, item['name'])
            except Exception as e:
                print('%-34s ERROR %s' % (item['name'], repr(e)[:200])); traceback.print_exc(limit=2)
                continue
            problems = []
            for a, b in zip(old, new):
                for k in keys:
                    if k == 'wexp' and a['step'] == 'promoted':
                        continue      # the human form's ranks come at promotion now
                    if a[k] != b[k]:
                        if isinstance(a[k], dict):
                            d = {x: (a[k].get(x), b[k].get(x)) for x in sorted(set(a[k]) | set(b[k])) if a[k].get(x) != b[k].get(x)}
                        elif isinstance(a[k], list):
                            d = {'only today': sorted(set(a[k]) - set(b[k])), 'only new': sorted(set(b[k]) - set(a[k]))}
                        else:
                            d = (a[k], b[k])
                        problems.append((a['step'], k, d))
            forms = '/'.join(s['form'][0] for s in new)
            classes_today = len({s['_klass'] for s in old})
            if not problems:
                identical += 1
            print('%-34s %-7s today %d classes -> 1 | forms %s | %s' % (item['name'], unit_nid, classes_today, forms,
                                                                       'IDENTICAL' if not problems else '%d differences' % len(problems)))
            seen = set()
            for step, k, d in problems:
                if (k, str(d)) in seen:
                    continue
                seen.add((k, str(d)))
                print('      %s, %s (today, new): %s' % (step, k, str(d)[:230]))
        print('identical: %d of %d' % (identical, len(PLAN['new'])))
        real = collections.Counter({m: n for m, n in errors.items() if 'set_unit_field' not in m and 'separate: Unit is not traveling' not in m
                                    and "add_unit: Couldn't find unit None" not in m})
        print('errors logged:', sum(real.values()))
        for m, n in real.most_common(8):
            print('   ', n, m)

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
