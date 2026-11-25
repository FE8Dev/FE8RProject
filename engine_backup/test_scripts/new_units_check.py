# Drives the CURRENT FE8R engine (a scratch copy of it) headless against the real project, to check
# the four new Dragon Gate units: recruitment, weapons, training, weapon evolution, promotion, combat.
# Run with Python 3.11 from the engine copy's folder:  py -3.11 new_units_check.py [unit ...]
import os, sys, collections, logging, traceback, re, json
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, os.getcwd())
PROJECT = os.environ.get('PROJECT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'FE8R.ltproj')
UNITS = sys.argv[1:] or ['Lyrallia', 'Karu', 'Entoilan', 'Zoro']
RECRUITABLE_VIA_EVENT = set()

errs = collections.Counter()
class H(logging.Handler):
    def emit(self, r):
        try:
            if r.levelno >= logging.ERROR: errs[r.getMessage()[:170]] += 1
        except Exception: pass
logging.getLogger().addHandler(H(logging.WARNING))
logging.getLogger().setLevel(logging.WARNING)

from app.engine.codegen import source_generator
source_generator.generate_all()
from app.data.resources.resources import RESOURCES
from app.data.database.database import DB
from app.data.serialization.versions import CURRENT_SERIALIZATION_VERSION
from app.engine import engine, driver, game_state
from app.engine import config as cf
RESOURCES.load(PROJECT, CURRENT_SERIALIZATION_VERSION)
DB.load(PROJECT, CURRENT_SERIALIZATION_VERSION)
driver.start(DB.constants.value('title'))
import pygame
from unittest.mock import patch
from app.engine.input_manager import get_input_manager
from app.engine.sound import get_sound_thread
from app.constants import WINWIDTH, WINHEIGHT, FPS
FRAME_MS = 1000 // FPS
cf.SETTINGS['animation'] = 'Never'; cf.SETTINGS['mouse'] = 0; cf.SETTINGS['autoend_turn'] = 0
game = game_state.start_level(os.environ.get('LEVEL', '0'))
inp = get_input_manager()
surf = engine.create_surface((WINWIDTH, WINHEIGHT))
patch.object(engine, 'get_true_time', engine.get_time).start()

def step(n=1, events=None):
    global surf
    for _ in range(n):
        engine.constants['last_time'] = engine.constants['current_time']
        engine.constants['current_time'] += FRAME_MS
        engine.constants['delta_t'] = FRAME_MS
        raw = events or []; events = None
        event = inp.process_input(raw)
        surf, repeat = game.state.update(event, surf)
        while repeat:
            surf, repeat = game.state.update([], surf)
        get_sound_thread().update(raw)
        game.playtime += FRAME_MS

def key(kind, button): return pygame.event.Event(kind, key=cf.SETTINGS['key_' + button])
def press(button):
    step(events=[key(pygame.KEYDOWN, button)]); step(events=[key(pygame.KEYUP, button)]); step(1)
def stack(): return tuple(s.name for s in game.state.state)

def to_free(limit=40000):
    """Run until the map is free again, clicking through events. True if it got there"""
    same = 0; last = None
    for i in range(limit):
        st = stack()
        if st == ('free',) and i > 20: return True
        top = st[-1] if st else None
        if top == 'start_level_asset_loading':
            import time; time.sleep(0.02)
        if i % 5 == 0 and top in ('event', 'alert', 'player_choice', 'dialog', 'promotion_choice', 'promotion', 'class_change'):
            press('SELECT')
        else:
            step(1)
    return False

from app.events import triggers
from app.events.event import Event
from app.engine import action, item_funcs, unit_funcs
ran = []
real_run = Event.run_command
def record(self, command):
    try: ran.append((self.nid, command.nid, {k: str(v) for k, v in command.parameters.items()}))
    except Exception: pass
    return real_run(self, command)
patch.object(Event, 'run_command', record).start()
patch.object(unit_funcs, 'get_weapon_cap', lambda unit, wtype: 999).start()

def script(nid, text, unit=None):
    del ran[:]
    game.events._add_event_from_script(nid, text, triggers.GenericTrigger(unit, None, None, {}))
    return to_free()

def source_of(event_nid, answers):
    """the event's own text with each `choice;Var;...` line replaced by the answer given for Var"""
    out = []
    for line in DB.events.get_from_nid(event_nid).source.split('\n'):
        m = re.match(r'(\s*)choice;(\w+);', line)
        if m and m.group(2) in answers:
            out.append('%sgame_var;%s;%r' % (m.group(1), m.group(2), answers[m.group(2)]))
        else:
            out.append(line)
    return '\n'.join(out)

def arsenal(unit):
    names = []
    for item in unit.items:
        if getattr(item, 'multi_item', None):
            names += [s.nid for s in item.subitems]
    return names

def tree(k):
    seen, todo = [], [k]
    while todo:
        k = todo.pop(0)
        if k in seen: continue
        seen.append(k); todo += DB.classes.get(k).turns_into
    return seen

def flush(label):
    if errs:
        print('   errors during %s:' % label)
        for m, n in errs.most_common(6): print('      %dx %s' % (n, m))
    errs.clear()

report = {}
try:
    print('reached the map:', to_free(60000)); errs.clear()
    eirika = game.get_unit('Eirika')
    recruit_src = DB.events.get_from_nid('Dragons_Gate_Eirika Talk_Anna_Recruit').source
    evo_src = DB.events.get_from_nid('Global WeaponEvolution').source.split('\n')
    game.game_vars['FirstRecruitTalk'] = True; game.game_vars['FeatEnabler'] = 'Yes'
    for u in UNITS:
        print('\n==================', u)
        r = report[u] = {}
        # ---- recruitment
        in_event = ("== '%s'" % u) in recruit_src
        if in_event:
            ok = script('recruit', source_of('Dragons_Gate_Eirika Talk_Anna_Recruit', {'NewRecruit': u}), eirika)
            spoke = sum(1 for e, c, p in ran if c == 'speak')
            print(' recruitment event: finished %s | lines of dialogue %d | %sRecruited = %s' % (ok, spoke, u, game.game_vars.get(u + 'Recruited')))
        else:
            print(' recruitment event: NO BRANCH for this unit (loaded directly for the rest of the checks)')
            script('load', 'load_unit;%s;player;None' % u)
        flush('recruitment')
        unit = game.get_unit(u)
        if not unit:
            print(' UNIT DID NOT LOAD'); continue
        base = unit.klass
        r['recruit'] = in_event
        port = RESOURCES.portraits.get(unit.portrait_nid)
        print(' unit: team %s | level %d | class %s | tags %s | portrait %s' % (unit.team, unit.level, unit.klass, unit.tags, 'ok' if port else 'MISSING %r' % unit.portrait_nid))
        print(' skills:', [s.nid for s in unit.skills if not s.nid.endswith('_hide')][:14])
        print(' weapon ranks:', {k: v for k, v in unit.wexp.items() if v}, '| arsenal:', arsenal(unit))
        weapon = unit.get_weapon()
        usable = [s for s in arsenal(unit) if any(i.nid == s and item_funcs.available(unit, i) for it in unit.items for i in (getattr(it, 'subitems', None) or []))]
        print(' can use: %s | equipped: %s' % (usable, weapon.nid if weapon else 'NOTHING'))
        r['weapon'] = bool(weapon)
        # ---- training
        before = (unit.stats['STR'], eirika.stats['STR'])
        ok = script('training', source_of('Global Training_DG', {'TrainingQuestion': 'Yes', 'TrainDGUnit': u, 'TrainingSelect': 'Arm Wrestle(STR)'}), eirika)
        listed = ('%s|%s' % (u, u)) in DB.events.get_from_nid('Global Training_DG').source
        print(' training: finished %s | %s STR %d -> %d, Eirika STR %d -> %d | in the "Train with who?" list: %s'
              % (ok, u, before[0], unit.stats['STR'], before[1], eirika.stats['STR'], listed))
        r['training_list'] = listed
        flush('training')
        # ---- combat with animations on (uses the palette)
        foe = game.get_unit('102')
        try:
            spot = (eirika.position[0], eirika.position[1] - 1)
            if game.board.get_unit(spot) and game.board.get_unit(spot) is not unit:
                spot = (eirika.position[0] - 1, eirika.position[1])
            if not unit.position:
                action.do(action.ArriveOnMap(unit, spot))
            foe.set_hp(foe.get_max_hp()); foe.traveler = None
            adj = (unit.position[0], unit.position[1] - 1)
            action.do(action.Teleport(foe, adj)) if foe.position else action.do(action.ArriveOnMap(foe, adj))
            step(5)
            if weapon:
                from app.engine.combat import interaction
                from app.engine import battle_animation
                anim = RESOURCES.combat_anims.get(DB.classes.get(unit.klass).combat_anim_nid)
                pal = battle_animation.get_palette(anim, unit)
                cf.SETTINGS['animation'] = 'Always'
                hp = foe.get_hp()
                interaction.start_combat(unit, foe.position, weapon)
                ok = to_free()
                cf.SETTINGS['animation'] = 'Never'
                print(' combat with animations: finished %s | palette used %s | enemy HP %d -> %d' % (ok, pal[0] if isinstance(pal, tuple) else pal, hp, foe.get_hp()))
            unit.has_attacked = False; unit.finished = False
            action.do(action.Reset(unit))
        except Exception as e:
            print(' combat: FAILED', repr(e)[:200]); traceback.print_exc(limit=2)
        flush('combat')
        # ---- weapon evolution: raise every rank the unit's block of the event looks at
        types = []
        for line in evo_src:
            for m in re.finditer(r"u\(\"%s\"\)\.wexp\['(\w+)'\]" % u, line):
                if m.group(1) not in types: types.append(m.group(1))
        wanted = set()
        for line in evo_src:
            wanted |= set(re.findall(r"add_item_to_multiitem;%s;\w+;(\w+)" % u, line))
        got_before = set(arsenal(unit))
        for t in types:
            for _ in range(9):
                script('wexp', 'give_wexp;%s;%s;60' % (u, t))
                if os.environ.get('DEBUG'):
                    print('     %s %d -> %s | events: %s' % (t, unit.wexp[t], arsenal(unit), sorted({e for e, c, p in ran})))
        got = set(arsenal(unit))
        print(' weapon evolution: ranks raised %s | arsenal %d -> %d items | never given: %s' % (types, len(got_before), len(got), sorted(wanted - got) or 'none'))
        print('   final arsenal:', sorted(got))
        r['evolution_missing'] = sorted(wanted - got)
        flush('weapon evolution')
        # ---- promotion into every class of the tree
        results = []
        order = tree(base)[1:]
        if os.environ.get('ORDER') == 'reverse': order = order[::-1] + order[-3:]
        for target in order:
            unit.klass = base
            ok = script('promote', 'promote;%s;%s' % (u, target), unit)
            said = [p.get('Text', p.get('text', ''))[:40] for e, c, p in ran if c == 'speak' and e.startswith('Global Generic')]
            results.append((target, ok, unit.klass == target, len(said), bool(unit.get_weapon()), dict(errs)))
            if os.environ.get('DEBUG') and not said:
                print('     silent promotion to %s: commands run: %s' % (target, [(e, c, list(p.values())[:2]) for e, c, p in ran if c not in ('comment',)][:40]))
            errs.clear()
        bad = [x for x in results if not (x[1] and x[2] and x[4]) or x[5]]
        silent = [x[0] for x in results if not x[3]]
        print(' promotion: %d classes tried | problems: %s' % (len(results), [(x[0], 'finished %s, class set %s, has weapon %s' % (x[1], x[2], x[4]), list(x[5])[:2]) for x in bad] or 'none'))
        print('   classes with no promotion dialogue:', silent or 'none')
        r['promotion_bad'] = [x[0] for x in bad]; r['promotion_silent'] = silent
        unit.klass = base
        if unit.position: action.do(action.LeaveMap(unit))
except Exception:
    traceback.print_exc()
print('\nSUMMARY', json.dumps(report))
