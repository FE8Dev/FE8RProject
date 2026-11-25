"""
More tests of the table-driven weapon evolution. Run from the engine folder; the project there
must hold the short Global WeaponEvolution event and the weapon_evolution modules.

    python evo_more_tests.py

1. Turnwheel: an evolution is undone and redone.
2. Enemy phase: a rank gained while countering on the enemy's turn evolves the weapon.
3. Extra conditions: a tier with a condition is withheld until the condition holds.
4. Random ranks: every unit gets random rank gains in random order; after each one nothing is
   left pending, nothing is doubled, and the game is back at the map.
"""
import collections, importlib, logging, os, random, sys, traceback

sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase

errors = collections.Counter()

class Handler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR:
            errors[record.getMessage()[:140]] += 1

logging.getLogger().addHandler(Handler(logging.WARNING))
results = []

def report(name, ok, detail=''):
    results.append((name, ok))
    print('%s  %s%s' % ('PASS' if ok else 'FAIL', name, (' | ' + detail) if detail else ''))

class Run(EngineTestCase):
    project = 'FE8R.ltproj'

    def to_map(self, limit=6000):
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

    def held(self, unit):
        return sorted(sub.nid for item in unit.items if item.multi_item for sub in item.subitems)

    def start(self):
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
        errors.clear()
        return h.game

    def runTest(self):
        from unittest.mock import patch
        from app.data.database.database import DB
        from app.engine import action, item_funcs, unit_funcs
        from app.engine.objects.unit import UnitObject
        game = self.start()
        we = importlib.import_module('custom_components.weapon_evolution')
        assert len([e for e in DB.events if e.nid == 'Global WeaponEvolution'][0].source.split('\n')) < 10, 'the project still has the old event'

        # Class rank caps are lifted so every tier can be reached
        cap = patch.object(unit_funcs, 'get_weapon_cap', lambda unit, wt: 999)
        cap.start(); self.addCleanup(cap.stop)
        e = game.get_unit('Eirika')

        # ---- 2. enemy phase: Eirika counters with her Rapier one point short of rank C
        e.wexp['Sword'] = 119
        e.set_hp(e.get_max_hp())
        enemy = next(u for u in game.units if u.position and u.team == 'enemy' and 'Boss' not in u.tags)
        enemy.set_hp(enemy.get_max_hp())
        x, y = e.position
        spot = next(p for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if game.board.check_bounds(p) and not game.board.get_unit(p))
        action.do(action.Teleport(enemy, spot))
        turn = game.turncount
        self.h.end_turn()
        reached = False
        for _ in range(60000):
            if game.turncount == turn + 1 and game.state.current() == 'free' and not game.state.temp_state:
                reached = True
                break
            if game.state.current() in ('event', 'alert', 'player_choice'):
                self.h.press('SELECT')
            else:
                self.h.step(1)
        got = 'Gold_Estoc' in self.held(e)
        ranked = e.wexp['Sword'] >= 120
        report('rank gained on the enemy phase evolves the weapon', reached and ranked and got,
               'sword points 119 -> %s, Gold_Estoc %s, back to the player phase: %s, equipped %s'
               % (e.wexp['Sword'], 'given' if got else 'NOT given', reached, e.get_weapon().nid if e.get_weapon() else None))
        if not ranked:
            print('      (Eirika did not gain the rank in that enemy phase, so this run proved nothing)')
            e.wexp['Sword'] = 119
            action.do(action.AddWexp(e, 'Sword', 1)); self.to_map()

        # ---- 1. turnwheel: Gold_Estoc -> Noble_Rapier at rank A, undone and redone
        e.wexp['Sword'] = 239
        before = (self.held(e), e.get_weapon().nid)
        log = game.action_log
        mark = log.action_index
        action.do(action.AddWexp(e, 'Sword', 1))
        ok_map = self.to_map()
        after = (self.held(e), e.get_weapon().nid)
        steps = log.action_index - mark
        log.stop_recording()        # as the turnwheel does while it rewinds
        while log.action_index > mark:
            log.run_action_backward()
        undone = (self.held(e), e.get_weapon().nid, e.wexp['Sword'])
        for _ in range(steps):
            log.run_action_forward()
        log.start_recording()
        redone = (self.held(e), e.get_weapon().nid)
        report('turnwheel undoes an evolution', ok_map and 'Noble_Rapier' in after[0] and undone == (before[0], before[1], 239),
               'evolved to %s, undone to %s' % (after, undone))
        report('turnwheel redoes it', redone == after, 'redone to %s' % (redone,))

        # ---- 3. extra condition: Royal_Rapier at rank SS is withheld while Eirika has Eirika_Legend
        e.wexp['Sword'] = 359
        action.do(action.AddSkill(e, 'Eirika_Legend'))
        action.do(action.AddWexp(e, 'Sword', 1)); self.to_map()
        withheld = 'Royal_Rapier' not in self.held(e)
        skill = next(sk for sk in e.skills if sk.nid == 'Eirika_Legend')
        action.do(action.RemoveSkill(e, skill))
        action.do(action.AddWexp(e, 'Sword', 60)); self.to_map()   # the next rank-up
        given = 'Royal_Rapier' in self.held(e) and 'Noble_Rapier' not in self.held(e)
        report('a tier with a condition waits for it', withheld and given,
               'withheld while she has Eirika_Legend: %s; given at the next rank-up once it is gone: %s' % (withheld, given))

        # ---- 4. random ranks for every unit
        rng = random.Random(8)
        ranks = sorted(r.requirement for r in DB.weapon_ranks)
        bad = []; gains = 0; evolutions = 0
        for nid, tiers in we.CHAINS.items():
            if nid not in DB.units:
                continue
            unit = UnitObject.from_prefab(DB.units.get(nid), game.current_mode)
            game.full_register(unit)
            for wt in unit.wexp:
                unit.wexp[wt] = 0
            for arsenal in sorted({a for t in tiers for a, _ in t['adds'] + t['removes']}):
                if arsenal in DB.items and not any(i.nid == arsenal for i in unit.items):
                    item = item_funcs.create_item(unit, arsenal)
                    game.register_item(item)
                    for sub in item.subitems:
                        game.register_item(sub)
                    unit.items.append(item)
            wtypes = sorted({wt for t in tiers for wt in t['needs'] if wt in unit.wexp})
            for _ in range(14):
                wt = rng.choice(wtypes)
                higher = [r for r in ranks if r > unit.wexp[wt]]
                if not higher:
                    continue
                target = rng.choice(higher)     # may skip several ranks at once
                had = self.held(unit)
                action.do(action.AddWexp(unit, wt, target - unit.wexp[wt]))
                gains += 1
                if not self.to_map():
                    bad.append((nid, wt, target, 'did not return to the map: %s' % game.state.state_names())); break
                now = self.held(unit)
                evolutions += now != had
                doubled = [n for n, c in collections.Counter(now).items() if c > 1]
                if doubled:
                    bad.append((nid, wt, target, 'doubled %s' % doubled))
                left = [t['has'] for t, _ in we.pending(unit)]
                if left:
                    bad.append((nid, wt, target, 'still pending %s' % left))
        report('random rank gains for every unit', not bad, '%d rank gains, %d changed an arsenal, %d problems' % (gains, evolutions, len(bad)))
        for b in bad[:10]:
            print('      ', b)

        # Not the evolution's: monster names the test never sets, and an error level 0's own
        # turn-change event logs with or without any of this
        real = {m: n for m, n in errors.items() if 'Could not find var' not in m and 'set_unit_field' not in m}
        report('no errors logged', not real, '%d' % sum(real.values()))
        for m, n in list(real.items())[:8]:
            print('      ', n, m)

run = Run()
try:
    run.setUp(); run.runTest()
except Exception:
    traceback.print_exc()
    results.append(('script error', False))
finally:
    try:
        run.tearDown(); run.doCleanups()
    except Exception:
        pass
print('%d of %d passed' % (sum(ok for _, ok in results), len(results)))
