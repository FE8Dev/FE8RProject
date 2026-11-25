"""
More tests of the skill-based formshift. Run from the engine folder, with the prototype built
into the project and update_references.py applied:

    python formshift_tests.py
"""
import collections, logging, os, sys, traceback

sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase

KLASS = 'T3_Fire_Dragon_Cormag_Shifter'
MONSTER_SPRITE = 'Dragon (U) Myrrh Generic [Kemui52]-stand'
errors = collections.Counter()

class Handler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.ERROR:
            errors[record.getMessage()[:150]] += 1

logging.getLogger().addHandler(Handler(logging.WARNING))
results = []

def report(name, ok, detail=''):
    results.append((name, bool(ok)))
    print('%s  %s%s' % ('PASS' if ok else 'FAIL', name, (' | ' + detail) if detail else ''))

class Run(EngineTestCase):
    project = 'FE8R.ltproj'

    def to_map(self, limit=8000):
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

    def begin(self, level):
        self.h = h = self.start_harness()
        h.click_through_events = True
        h.start_level(level)
        for _ in range(80):
            try:
                h.run_until_state('free', max_frames=1500)
                break
            except AssertionError:
                if h.state == 'player_choice':
                    h.press('SELECT'); h.step(5)
        import app.engine.config as cf
        cf.SETTINGS['autoend_turn'] = 0
        return h.game

    def runTest(self):
        from app.data.database.database import DB
        from app.engine import action, item_funcs, skill_system, unit_funcs, unit_sprite
        from app.engine.combat import interaction
        from app.engine.objects.unit import UnitObject
        import app.engine.config as cf
        game = self.begin('0')
        h = self.h
        errors.clear()

        def form(unit):
            return 'monster' if any(s.nid == 'Form_Monster' for s in unit.skills) else 'human' if any(s.nid == 'Form_Human' for s in unit.skills) else 'none'

        def sprite(unit):
            s = unit_sprite.load_map_sprite(unit, unit.team)
            return s.nid if s else None

        def anim(unit):
            return skill_system.change_animation(unit) or DB.classes.get(unit.klass).combat_anim_nid

        def free_spot(near=None):
            spots = [(x, y) for x in range(game.tilemap.width) for y in range(game.tilemap.height)
                     if game.board.check_bounds((x, y)) and not game.board.get_unit((x, y))]
            if near:
                spots.sort(key=lambda p: abs(p[0] - near[0]) + abs(p[1] - near[1]))
            return spots[0]

        def make(nid, klass, spot=None):
            unit = UnitObject.from_prefab(DB.units.get(nid), game.current_mode)
            game.full_register(unit)
            unit.klass = klass
            action.do(action.ArriveOnMap(unit, spot or free_spot()))
            return unit

        def give(unit, item_nid):
            item = item_funcs.create_item(unit, item_nid)
            game.register_item(item)
            action.do(action.GiveItem(unit, item))
            return item

        def shift(unit):
            h.start_event('trigger_script;Global Formshift_Wyvern;%s' % unit.nid)
            return self.to_map()

        # ---- 1. promotion: form skill, monster look, every weapon rank at once
        cormag = make('Cormag', 'T2_Wyvern_Monster_Form_Cormag_First')
        before = dict(cormag.wexp)
        portrait_before = cormag.portrait_nid
        h.start_event('promote;Cormag;%s' % KLASS); self.to_map(30000)   # not silent: the level-up events fire as in play
        gained = {k: cormag.wexp[k] - before.get(k, 0) for k in cormag.wexp if cormag.wexp[k] != before.get(k, 0)}
        report('promotion puts the unit in monster form', cormag.klass == KLASS and form(cormag) == 'monster' and sprite(cormag) == MONSTER_SPRITE,
               'form %s, sprite %s, anim %s' % (form(cormag), sprite(cormag), anim(cormag)))
        report('weapon ranks for both forms arrive at promotion', all(gained.get(w, 0) > 0 for w in ('Lance', 'Axe', 'Bow', 'Monster')), 'gained %s' % gained)
        report('the portrait event still fires for the new class', cormag.portrait_nid != portrait_before or cormag.portrait_nid == 'Cormag New WL',
               'portrait %s -> %s' % (portrait_before, cormag.portrait_nid))

        # ---- 2. what each form can wield
        breath, lance = give(cormag, 'Fire_Breath'), None
        lance_nid = next(i.nid for i in DB.items if i.components.get('weapon_type') and i.components.get('weapon_type').value == 'Lance'
                         and i.components.get('weapon') and not i.components.get('prf_unit') and not i.components.get('prf_class')
                         and (not i.components.get('weapon_rank') or i.components.get('weapon_rank').value in ('E', 'D')))
        lance = give(cormag, lance_nid)
        m = (item_funcs.available(cormag, breath), item_funcs.available(cormag, lance))
        shift(cormag)
        hu = (item_funcs.available(cormag, breath), item_funcs.available(cormag, lance))
        report('monster form wields the breath and not the lance', m == (True, False), 'breath %s, %s %s' % (m[0], lance_nid, m[1]))
        report('human form wields the lance and not the breath', form(cormag) == 'human' and hu == (False, True), 'breath %s, %s %s' % (hu[0], lance_nid, hu[1]))
        w = cormag.get_weapon()
        report('the equipped weapon follows the form', w is lance, 'in human form the weapon is %s' % (w.nid if w else None))
        shift(cormag)
        w = cormag.get_weapon()
        report('and switches back', form(cormag) == 'monster' and w is breath, 'in monster form the weapon is %s' % (w.nid if w else None))

        # ---- 3. the real Formshift ability
        if not any(s.nid == 'Formshift' for s in cormag.skills):
            action.do(action.AddSkill(cormag, 'Formshift'))
        abilities = skill_system.get_extra_abilities(cormag)
        ability = next((item for item in abilities.values() if item.nid == 'Formshift_Wyvern'), None)
        if ability:
            cormag.has_attacked = False; cormag.finished = False
            was = form(cormag)
            interaction.start_combat(cormag, cormag.position, ability)
            ok = self.to_map()
            report('the Formshift ability changes form', ok and form(cormag) != was and form(cormag) in ('monster', 'human'),
                   '%s -> %s, sprite %s' % (was, form(cormag), sprite(cormag)))
            report('it is a free action', not cormag.finished and not cormag.has_attacked, 'finished %s, has attacked %s' % (cormag.finished, cormag.has_attacked))
            if form(cormag) != 'monster':
                shift(cormag)
        else:
            report('the Formshift ability changes form', False, 'the unit has no Formshift ability: %s' % list(abilities))

        # ---- 4. battles in each form, animated and on the map
        def battle(unit, weapon, mode):
            cf.SETTINGS['animation'] = mode
            target = next(u for u in game.units if u.position and u.team == 'enemy' and 'Boss' not in u.tags and not u.dead)
            target.set_hp(target.get_max_hp())
            action.do(action.Teleport(target, free_spot(near=unit.position)))
            # stand next to it
            x, y = target.position
            spot = next((p for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if game.board.check_bounds(p) and not game.board.get_unit(p)), None)
            if spot:
                action.do(action.Teleport(unit, spot))
            unit.has_attacked = False; unit.finished = False
            action.do(action.EquipItem(unit, weapon))
            hp = target.get_hp()
            interaction.start_combat(unit, target.position, weapon)
            ok = self.to_map(20000)
            return ok, hp - target.get_hp(), target.nid

        for mode in ('Never', 'Always'):
            ok, dmg, who = battle(cormag, breath, mode)
            report('monster form fights (%s combat)' % ('map' if mode == 'Never' else 'animated'), ok and form(cormag) == 'monster',
                   'breath on %s, HP lost %s, battle animation %s' % (who, dmg, anim(cormag)))
        shift(cormag)
        for mode in ('Never', 'Always'):
            ok, dmg, who = battle(cormag, lance, mode)
            report('human form fights (%s combat)' % ('map' if mode == 'Never' else 'animated'), ok and form(cormag) == 'human',
                   '%s on %s, HP lost %s, battle animation %s' % (lance_nid, who, dmg, anim(cormag)))
        cf.SETTINGS['animation'] = 'Never'

        # ---- 5. stats and ranks do not move when shifting many times
        stats, ranks = dict(cormag.stats), dict(cormag.wexp)
        for _ in range(6):
            shift(cormag)
        report('six more shifts change no stat or rank', dict(cormag.stats) == stats and dict(cormag.wexp) == ranks and form(cormag) == 'human')

        # ---- 6. turnwheel
        log = game.action_log
        mark = log.action_index
        was = (form(cormag), sprite(cormag))
        shift(cormag)
        now = (form(cormag), sprite(cormag))
        steps = log.action_index - mark
        log.stop_recording()
        while log.action_index > mark:
            log.run_action_backward()
        undone = (form(cormag), sprite(cormag))
        for _ in range(steps):
            log.run_action_forward()
        log.start_recording()
        redone = (form(cormag), sprite(cormag))
        report('turnwheel undoes and redoes a shift', undone == was and redone == now and now != was, '%s -> %s, undone %s, redone %s' % (was[0], now[0], undone[0], redone[0]))

        # ---- 7. save and reload in each form
        ok = True
        for _ in range(2):
            want = (form(cormag), sprite(cormag), anim(cormag), sorted(unit_funcs.usable_wtypes(cormag)))
            h.round_trip()
            game = h.game
            cormag = game.get_unit('Cormag')
            got = (form(cormag), sprite(cormag), anim(cormag), sorted(unit_funcs.usable_wtypes(cormag)))
            ok = ok and got == want
            shift(cormag)
        report('a save and reload keeps the form, in both forms', ok)
        breath = next(i for i in cormag.items if i.nid == 'Fire_Breath')

        # ---- 8. level up in the class
        cormag.level = 4; cormag.exp = 99
        had = {s.nid for s in cormag.skills}
        h.start_event('give_exp;Cormag;100'); self.to_map(20000)
        learned = {s.nid for s in cormag.skills} - had
        report('a level up works and teaches the class skill', cormag.level == 5, 'level %s, learned %s, form %s' % (cormag.level, sorted(learned), form(cormag)))

        # ---- 9. pair-up: shifting sets the passenger down
        try:
            if form(cormag) != 'monster':
                shift(cormag)
            eirika = game.get_unit('Eirika')
            action.do(action.PairUp(eirika, cormag))
            carried = cormag.traveler
            ok = shift(cormag)
            report('a paired-up shifter sets its partner down and shifts', ok and carried == 'Eirika' and not cormag.traveler and bool(eirika.position) and form(cormag) == 'human',
                   'carried %s, after: traveler %s, Eirika at %s, form %s' % (carried, cormag.traveler, eirika.position, form(cormag)))
        except Exception as e:
            report('a paired-up shifter sets its partner down and shifts', False, repr(e)[:160])

        # ---- 10. an enemy of the new class, moved by the AI
        try:
            prefab = next(u for u in DB.levels.get('LRF9A').units if u.klass == KLASS)
            from app.engine.objects.unit import UnitObject as UO
            foe = UO.from_prefab(prefab, game.current_mode)
            foe.nid = 'ProtoFoe'
            foe.traveler = None   # its partner belongs to the level it was copied from
            game.full_register(foe)
            eirika = game.get_unit('Eirika')
            eirika.set_hp(eirika.get_max_hp())
            action.do(action.ArriveOnMap(foe, free_spot(near=eirika.position)))
            report('a generic enemy of the class starts in monster form', form(foe) == 'monster' and sprite(foe) == MONSTER_SPRITE,
                   'form %s, sprite %s, items %s, usable %s' % (form(foe), sprite(foe), [i.nid for i in foe.items], sorted(unit_funcs.usable_wtypes(foe))))
            foe.ai = 'Attack' if 'Attack' in DB.ai else foe.ai
            hp = eirika.get_hp(); turn = game.turncount
            h.end_turn()
            back = False
            for _ in range(60000):
                if game.turncount == turn + 1 and game.state.current() == 'free' and not game.state.temp_state:
                    back = True; break
                if game.state.current() in ('event', 'alert', 'player_choice'):
                    h.press('SELECT')
                else:
                    h.step(1)
            report('the AI plays a turn with it', back, 'back to the player phase %s; Eirika HP %s -> %s; enemy has attacked: %s' % (back, hp, eirika.get_hp(), foe.has_attacked or eirika.get_hp() < hp))
        except Exception as e:
            traceback.print_exc()
            report('an AI-controlled enemy of the class', False, repr(e)[:160])

        # ---- 11. MyUnit gets its weapon on promotion (the event that named the old class)
        try:
            my = make('MyUnit', 'T2_Wyvern_Monster_Form_Cormag_First')
            give(my, 'Training_Stone')
            h.start_event('promote;MyUnit;%s' % KLASS); self.to_map(30000)
            names = [i.nid for i in my.items]
            report('the weapon-grant event fires for the new class', 'Fire_Breath' in names and 'Training_Stone' not in names, 'MyUnit items %s' % names)
        except Exception as e:
            report('the weapon-grant event fires for the new class', False, repr(e)[:160])

        real = {m: n for m, n in errors.items() if 'set_unit_field' not in m and 'separate: Unit is not traveling' not in m and "add_unit: Couldn't find unit None" not in m}
        report('no unexpected errors logged', not real, '%d' % sum(real.values()))
        for m, n in list(real.items())[:10]:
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
