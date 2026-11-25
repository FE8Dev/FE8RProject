"""
Compares formshift done with four classes (today) against formshift done with one class and a
form skill (the prototype). Run from the engine folder, with the prototype built into the project:

    python compare_formshift.py [unit nid, default Cormag]

Each way: a fresh copy of the unit is promoted into the Fire Dragon, then shifts form four times.
After every step the test records its form, stats, weapon rank points, usable weapon types, map
sprite, battle animation and skills. A save and reload in monster form is checked at the end.
"""
import collections, logging, os, sys, traceback

sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase

UNIT = sys.argv[1] if len(sys.argv) > 1 else 'Cormag'
errors = collections.Counter()

class Handler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR:
            errors[record.getMessage()[:150]] += 1

logging.getLogger().addHandler(Handler(logging.WARNING))

class Run(EngineTestCase):
    project = 'FE8R.ltproj'

    def to_map(self):
        h, game = self.h, self.h.game
        for _ in range(6000):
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
        from app.engine import action, battle_animation, skill_system, unit_funcs, unit_sprite
        from app.engine.objects.unit import UnitObject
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
        import app.engine.config as cf
        cf.SETTINGS['autoend_turn'] = 0
        game = h.game
        errors.clear()

        def snapshot(unit, label):
            klass = DB.classes.get(unit.klass)
            sprite = unit_sprite.load_map_sprite(unit, unit.team)
            anim = skill_system.change_animation(unit) or klass.combat_anim_nid
            form = 'monster' if (('Monster' in unit.klass) or any(s.nid == 'Form_Monster' for s in unit.skills)) else 'human'
            return {
                'step': label, 'form': form,
                'stats': dict(unit.stats),
                'wexp': {k: v for k, v in unit.wexp.items() if v},
                'usable': sorted(unit_funcs.usable_wtypes(unit)),
                'map sprite': sprite.nid if sprite else None,
                'battle anim': anim,
                'skills': sorted(s.nid for s in unit.skills if not s.nid.startswith('Form_')),
                'level': unit.level, 'movement': klass.movement_group, 'tags': sorted(klass.tags),
                '_klass': unit.klass,
            }

        def run(start_klass, target_klass, tag):
            unit = UnitObject.from_prefab(DB.units.get(UNIT), game.current_mode)
            unit.nid = unit.nid   # same nid: the newest copy replaces the older in the registry
            game.full_register(unit)
            unit.klass = start_klass
            spot = next((x, y) for x in range(game.tilemap.width) for y in range(game.tilemap.height)
                        if not game.board.get_unit((x, y)) and game.board.check_bounds((x, y)))
            action.do(action.ArriveOnMap(unit, spot))
            steps = [snapshot(unit, 'before promotion')]
            h.start_event('promote;%s;%s;silent' % (UNIT, target_klass)); self.to_map()
            steps.append(snapshot(unit, 'promoted'))
            for n in range(1, 5):
                h.start_event('trigger_script;Global Formshift_Wyvern;%s' % UNIT); self.to_map()
                steps.append(snapshot(unit, 'shift %d' % n))
            # save and reload while in the form the last shift left
            h.round_trip()
            unit2 = h.game.get_unit(UNIT)
            steps.append(snapshot(unit2, 'after save and reload'))
            action.do(action.LeaveMap(unit2))
            return steps

        old = run('T2_Wyvern_Monster_Form_Cormag_First', 'T3_Fire_Dragon_Monster_Cormag_First', 'old')
        game = h.game
        new = run('T2_Wyvern_Monster_Form_Cormag_First', 'T3_Fire_Dragon_Shifter', 'new')

        keys = ('form', 'stats', 'wexp', 'usable', 'map sprite', 'battle anim', 'skills', 'level', 'movement', 'tags')
        print('%-22s %-34s %-24s %s' % ('step', 'four classes (today)', 'one class + form skill', 'same?'))
        all_same = True
        for a, b in zip(old, new):
            diff = [k for k in keys if a[k] != b[k]]
            all_same = all_same and not diff
            print('%-22s %-34s %-24s %s' % (a['step'], a['_klass'].replace('T3_Fire_Dragon_', '..'), b['_klass'].replace('T3_Fire_Dragon_', '..') + ' / ' + b['form'],
                                           'yes' if not diff else 'DIFFERS in ' + ', '.join(diff)))
            for k in diff:
                if isinstance(a[k], dict):
                    d = {x: (a[k].get(x), b[k].get(x)) for x in sorted(set(a[k]) | set(b[k])) if a[k].get(x) != b[k].get(x)}
                    print('      %s (today, prototype): %s' % (k, d))
                else:
                    print('      %s: today %s | prototype %s' % (k, a[k], b[k]))
        print()
        s = new[2]
        print('prototype in monster form: sprite %s | anim %s | usable %s' % (new[1]['map sprite'], new[1]['battle anim'], new[1]['usable']))
        print('prototype in human form  : sprite %s | anim %s | usable %s' % (s['map sprite'], s['battle anim'], s['usable']))
        print('classes used: today %d, prototype %d' % (len({x['_klass'] for x in old[1:]}), len({x['_klass'] for x in new[1:]})))
        print('RESULT:', 'IDENTICAL AT EVERY STEP' if all_same else 'DIFFERENCES ABOVE')
        real = {m: n for m, n in errors.items() if 'set_unit_field' not in m}
        print('errors logged:', sum(real.values()))
        for m, n in list(real.items())[:8]:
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
